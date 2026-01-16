# Imports des modules standards Python
from typing import List, Dict, Any, Optional  # Typage des fonctions
import unicodedata  # Normalisation Unicode (pour ignorer les accents)
from difflib import get_close_matches  # Correspondance approximative de chaînes
from app.mcp.tools import ToolRegistry  # Registre des outils disponibles
import json  # Sérialisation/désérialisation JSON
import os  # Accès aux variables d'environnement
import re  # Expressions régulières

# Tentative d'import du client Ollama (peut ne pas être installé)
try:
    import ollama  # type: ignore
except Exception:
    ollama = None  # Si Ollama n'est pas disponible, utiliser None

class MCPOrchestrator:
    """
    Orchestrateur MCP - Gère l'interaction entre l'IA et les outils.
    Responsable de :
    - Analyser les requêtes utilisateur
    - Décider quels outils utiliser
    - Exécuter les outils
    - Formatter les réponses
    """
    
    def __init__(self):
        # Récupère le modèle Ollama depuis les variables d'environnement, par défaut "qwen2.5:1.5b"
        self.model = os.getenv("OLLAMA_MODEL", "qwen2.5:1.5b")
        # Initialise le registre des outils disponibles
        self.tool_registry = ToolRegistry()
        # Vérifie si Ollama est disponible et accessible
        self.ollama_available = self._check_ollama()
        # Construit le prompt système pour l'IA
        self.system_prompt = self._build_system_prompt()

    def _check_ollama(self) -> bool:
        """
        Vérifie si Ollama est installé et joignable.
        Retourne True si Ollama est disponible, False sinon.
        """
        # Vérifier si le module ollama a pu être importé
        if not ollama:
            return False
        try:
            # Essayer de lister les modèles disponibles (teste la connexion)
            ollama.list()
            return True
        except Exception:
            # Si une erreur se produit, Ollama n'est pas accessible
            return False
    
    def _build_system_prompt(self) -> str:
        """
        Construit le prompt système qui explique à l'IA comment utiliser les outils.
        Ce prompt guide l'IA sur :
        - Quand utiliser chaque outil
        - Le format de réponse attendu (JSON structuré)
        - Les exemples d'utilisation
        """
        # Générer la liste des descriptions d'outils à partir du registre
        tools_description = "\n".join([
            f"- {name}: {info['description']}"
            for name, info in self.tool_registry.tools.items()
        ])
        
        # Retourner le prompt complet avec les outils disponibles
        return f"""Tu es un assistant intelligent spécialisé dans le transport aérien.
Tu DOIS utiliser les outils disponibles pour répondre aux questions sur les vols.

OUTILS DISPONIBLES:
{tools_description}

INSTRUCTIONS CRITIQUES:
1. Si l'utilisateur demande des vols → UTILISE search_flights
2. Si l'utilisateur demande un statut de vol → UTILISE get_flight_status
3. Si l'utilisateur demande des infos d'aéroport → UTILISE get_airport_info
4. Si l'utilisateur demande une comparaison de prix → UTILISE compare_prices
5. TOUJOURS extraire les codes IATA (CDG=Paris, JFK=New York, LHR=Londres, NRT=Tokyo, DXB=Dubai, etc.)
6. Si tu manques d'infos, dis à l'utilisateur ce dont tu as besoin

FORMAT DE RÉPONSE OBLIGATOIRE en JSON:
{{
    "intent": "search_flights" | "get_flight_status" | "get_airport_info" | "compare_prices" | "info",
    "tool_name": "nom_outil_ou_null",
    "parameters": {{paramètres}},
    "response": "réponse_utilisateur"
}}

EXEMPLES:
- Utilisateur: "Vols Paris New York" → tool_name: "search_flights", parameters: {{"origin": "CDG", "destination": "JFK"}}
- Utilisateur: "Statut AF123" → tool_name: "get_flight_status", parameters: {{"flight_number": "AF123"}}
- Utilisateur: "Info CDG" → tool_name: "get_airport_info", parameters: {{"airport_code": "CDG"}}
- Utilisateur: "Compare prix Paris Londres" → tool_name: "compare_prices", parameters: {{"origin": "CDG", "destination": "LHR"}}

Réponds TOUJOURS au format JSON ci-dessus, sans explications supplémentaires."""
    
    async def process_message(
        self,
        user_message: str,
        conversation_history: List[Dict[str, str]] = None
    ) -> Dict[str, Any]:
        """
        Traite un message utilisateur et retourne une réponse.
        Gère le function calling (appel aux outils) si nécessaire.
        
        Args:
            user_message: Le message de l'utilisateur à traiter
            conversation_history: L'historique des messages précédents
            
        Returns:
            Dict contenant la réponse, l'outil utilisé et les données
        """
        # Initialiser l'historique s'il n'existe pas
        if conversation_history is None:
            conversation_history = []

        # Si Ollama n'est pas disponible, utiliser la détection automatique
        if not self.ollama_available:
            print("⚠️  Ollama indisponible - utilisation du mode heuristique")
            return self._auto_detect_and_execute(user_message, "Réponse générée sans modèle")
        
        # Construire les messages pour Ollama (système + historique + message actuel)
        messages = [
            {"role": "system", "content": self.system_prompt}
        ]
        
        # Ajouter l'historique des messages précédents
        messages.extend(conversation_history)
        
        # Ajouter le message actuel de l'utilisateur
        messages.append({"role": "user", "content": user_message})
        
        # Afficher le message en cours d'analyse
        print(f"\n💭 Analyse de la requête: '{user_message}'")
        
        try:
            # Essayer d'utiliser le function calling natif (disponible en Ollama 0.6+)
            print("🔧 Tentative d'utilisation du function calling...")
            
            response = ollama.chat(
                model=self.model,
                messages=messages,
                tools=self.tool_registry.get_tools_definition()
            )
            
            # Vérifier si l'IA veut utiliser un outil (contient des tool_calls)
            if response.get('message', {}).get('tool_calls'):
                print("✅ L'IA a identifié des outils à utiliser via function calling")
                # Traiter les appels aux outils
                return await self._handle_tool_calls(response, messages)
            else:
                # Pas de tool_calls -> tenter la détection heuristique + outils
                print("💬 Réponse directe sans outil, tentative heuristique")
                return self._auto_detect_and_execute(
                    user_message,
                    fallback_response=response.get('message', {}).get('content', "")
                )
        
        except Exception as e:
            print(f"⚠️  Function calling native non supportée: {e}")
            print("🔄 Utilisation du mode fallback avec extraction de JSON...")
            # Marquer Ollama comme indisponible si function calling échoue
            self.ollama_available = False
            
            # Mode fallback: utiliser un prompt structuré
            return await self._process_with_fallback(user_message, messages)
    
    async def _process_with_fallback(
        self,
        user_message: str,
        messages: List[Dict[str, str]]
    ) -> Dict[str, Any]:
        """
        Mode fallback si le function calling n'est pas supporté.
        L'IA génère du JSON structuré que nous parsons.
        
        Args:
            user_message: Le message de l'utilisateur
            messages: La liste des messages (système + historique + message actuel)
            
        Returns:
            Dict contenant la réponse traitée et les résultats
        """
        # Si Ollama n'est pas disponible, utiliser la détection automatique
        if not self.ollama_available:
            return self._auto_detect_and_execute(user_message, "Réponse générée sans modèle")

        # Construire les messages pour Ollama (sans dupliquer le système prompt)
        messages_fallback = [
            {"role": "system", "content": self.system_prompt}
        ] + messages[1:]  # Skip le premier system prompt pour éviter la duplication
        
        try:
            # Appeler Ollama pour obtenir une réponse structurée en JSON
            response = ollama.chat(
                model=self.model,
                messages=messages_fallback
            )
            
            # Extraire le contenu de la réponse
            response_text = response['message']['content']
            print(f"📝 Réponse brute (premiers 300 chars): {response_text[:300]}...")
            
            # Essayer d'extraire du JSON de manière intelligente
            parsed = self._extract_json(response_text)
            
            if parsed:
                print(f"✅ JSON parsé: intent={parsed.get('intent')}, tool={parsed.get('tool_name')}")
                
                # Extraire les informations du JSON parsé
                tool_name = parsed.get('tool_name')
                parameters = parsed.get('parameters', {})
                user_response = parsed.get('response', "Résultats trouvés")
                
                # Exécuter l'outil si un nom d'outil valide a été identifié
                if tool_name and tool_name in self.tool_registry.tools:
                    print(f"🛠️  Exécution: {tool_name} avec {parameters}")
                    try:
                        # Exécuter l'outil via le registre
                        result = self.tool_registry.execute_tool(tool_name, parameters)
                        
                        # Vérifier si l'exécution a réussi
                        if not result.get('success', False):
                            print(f"⚠️  Outil échoué: {result.get('error')}")
                            return {
                                "response": user_response or response_text,
                                "tool_used": None,
                                "data": None
                            }
                        
                        # Retourner les résultats de l'outil
                        return {
                            "response": user_response or "Résultats trouvés",
                            "tool_used": tool_name,
                            "data": result
                        }
                    except Exception as e:
                        print(f"❌ Erreur exécution outil: {e}")
                        return {
                            "response": f"Erreur lors de l'exécution de {tool_name}: {str(e)}",
                            "tool_used": None,
                            "data": None
                        }
                else:
                    # Pas d'outil identifié, juste retourner la réponse
                    print(f"ℹ️  Pas de tool_name valide, réponse directe")
                    return {
                        "response": user_response or response_text,
                        "tool_used": None,
                        "data": None
                    }
            else:
                print(f"⚠️  Pas de JSON valide trouvé, utilisation de la détection automatique")
                # Fallback: essayer de détecter l'intention nous-même avec heuristique
                return self._auto_detect_and_execute(user_message, response_text)
        
        except Exception as e:
            print(f"❌ Erreur fallback: {e}")
            import traceback
            traceback.print_exc()
            return {
                "response": f"Erreur: {str(e)}",
                "tool_used": None,
                "data": None
            }
    
    def _extract_json(self, text: str) -> Optional[Dict[str, Any]]:
        """
        Extrait du JSON valide d'un texte qui peut contenir du texte supplémentaire.
        Parcourt le texte de la première accolade jusqu'à trouver un JSON valide.
        
        Args:
            text: Le texte brut potentiellement contenant du JSON
            
        Returns:
            Le dictionnaire JSON parsé, ou None si aucun JSON valide n'est trouvé
        """
        # Chercher la première accolade ouvrante
        start_idx = text.find('{')
        if start_idx == -1:
            # Pas d'accolade trouvée
            return None
        
        # Essayer de trouver le JSON valide en commençant par la fin
        # Progresser de la fin vers le début pour maximiser la longueur du JSON
        for end_idx in range(len(text), start_idx, -1):
            # Extraire la candidate JSON
            json_candidate = text[start_idx:end_idx]
            try:
                # Essayer de parser le JSON
                parsed = json.loads(json_candidate)
                # Vérifier que c'est bien un dictionnaire
                if isinstance(parsed, dict):
                    return parsed
            except json.JSONDecodeError:
                # Ce n'est pas du JSON valide, continuer
                continue
        
        # Aucun JSON valide n'a été trouvé
        return None
    
    def _auto_detect_and_execute(self, user_message: str, fallback_response: str) -> Dict[str, Any]:
        """
        Détecte l'intention automatiquement (sans IA) et exécute l'outil approprié.
        Utilise une approche heuristique avec:
        - Extraction de codes IATA (3 lettres majuscules)
        - Détection de villes avec correspondance approximative
        - Analyse de mots-clés pour identifier l'intention
        
        Args:
            user_message: Le message de l'utilisateur à analyser
            fallback_response: La réponse par défaut si aucune intention n'est détectée
            
        Returns:
            Dict contenant la réponse et les données
        """
        # Convertir le message en minuscules et majuscules pour les comparaisons
        message_lower = user_message.lower()
        message_upper = user_message.upper()
        
        # Extraire les codes IATA et villes détectées
        iata_codes = self._extract_iata_codes(message_upper)
        
        print(f"🔍 Détection automatique - Codes IATA trouvés: {iata_codes}")
        
        # Si au moins deux codes/villes détectés -> recherche de vols
        # (l'utilisateur veut probablement une recherche)
        if len(iata_codes) >= 2:
            print(f"✅ Recherche systématique: search_flights")
            result = self.tool_registry.execute_tool('search_flights', {
                'origin': iata_codes[0],
                'destination': iata_codes[1]
            })
            response_text = self._build_text_response('search_flights', result, fallback_response)
            # Extraire les sources des résultats
            sources = result.get('data', {}).get('sources', []) if result.get('success') else []
            return {
                "response": response_text,
                "tool_used": "search_flights",
                "data": result,
                "sources": sources
            }

        # Si un seul code/ville détecté -> supposer destination avec CDG comme origine
        if len(iata_codes) == 1:
            origin_default = 'CDG'  # Paris par défaut
            destination_code = iata_codes[0]
            print(f"✅ Destination détectée ({destination_code}), origine par défaut: {origin_default}")
            result = self.tool_registry.execute_tool('search_flights', {
                'origin': origin_default,
                'destination': destination_code
            })
            response_text = self._build_text_response('search_flights', result, fallback_response)
            sources = result.get('data', {}).get('sources', []) if result.get('success') else []
            return {
                "response": response_text,
                "tool_used": "search_flights",
                "data": result,
                "sources": sources
            }
        
        # Détection du statut de vol (mots-clés: statut, delay, retard, etc.)
        elif any(word in message_lower for word in ['statut', 'status', 'où', 'delay', 'retard', 'embarquement']):
            # Chercher un numéro de vol (ex: AF123, BA456)
            flight_match = re.search(r'([A-Z]{2}\d{1,4})', user_message)
            if flight_match:
                flight_num = flight_match.group(1)
                print(f"✅ Intention détectée: get_flight_status({flight_num})")
                result = self.tool_registry.execute_tool('get_flight_status', {
                    'flight_number': flight_num
                })
                response_text = self._build_text_response('get_flight_status', result, fallback_response)
                return {
                    "response": response_text,
                    "tool_used": "get_flight_status",
                    "data": result
                }
        
        # Détection d'informations d'aéroport
        elif any(word in message_lower for word in ['aéroport', 'airport', 'info', 'informations', 'terminal', 'porte']):
            if iata_codes:
                print(f"✅ Intention détectée: get_airport_info({iata_codes[0]})")
                result = self.tool_registry.execute_tool('get_airport_info', {
                    'airport_code': iata_codes[0]
                })
                response_text = self._build_text_response('get_airport_info', result, fallback_response)
                return {
                    "response": response_text,
                    "tool_used": "get_airport_info",
                    "data": result
                }
        
        # Détection de comparaison de prix
        elif any(word in message_lower for word in ['compare', 'prix', 'price', 'moins cher', 'meilleur prix', 'tarif']):
            if len(iata_codes) >= 2:
                print(f"✅ Intention détectée: compare_prices")
                result = self.tool_registry.execute_tool('compare_prices', {
                    'origin': iata_codes[0],
                    'destination': iata_codes[1]
                })
                response_text = self._build_text_response('compare_prices', result, fallback_response)
                # Extraire les sources
                sources = result.get('data', {}).get('sources', []) if result.get('success') else []
                return {
                    "response": response_text,
                    "tool_used": "compare_prices",
                    "data": result,
                    "sources": sources
                }
        
        # Aucune intention détectée -> retourner la réponse fallback
        print(f"ℹ️  Aucune intention détectée, réponse directe")
        return {
            "response": fallback_response,
            "tool_used": None,
            "data": None
        }

    def _normalize_tool_params(self, raw_params: Any) -> Dict[str, Any]:
        """
        Convertit les paramètres reçus via function calling en dict exploitable.
        Gère les cas où les paramètres peuvent être:
        - Un dictionnaire (cas normal)
        - Une chaîne JSON (doit être parsée)
        - None ou autre (retour d'un dictionnaire vide)
        
        Args:
            raw_params: Les paramètres bruts reçus par function calling
            
        Returns:
            Un dictionnaire contenant les paramètres normalisés
        """
        # Cas 1: Pas de paramètres
        if raw_params is None:
            return {}
        # Cas 2: Déjà un dictionnaire
        if isinstance(raw_params, dict):
            return raw_params
        # Cas 3: Chaîne JSON à parser
        if isinstance(raw_params, str):
            try:
                parsed = json.loads(raw_params)
                # Vérifier que le résultat est un dictionnaire
                return parsed if isinstance(parsed, dict) else {}
            except json.JSONDecodeError:
                # Le JSON n'est pas valide
                return {}
        # Cas par défaut: retourner un dictionnaire vide
        return {}

    def _extract_iata_codes(self, message_upper: str) -> List[str]:
        """
        Extrait des codes IATA fiables et détecte des villes courantes.
        Stratégie:
        - Ignore les faux positifs (MOI, NEW, EST...)
        - Mappe des villes vers des aéroports (Paris→CDG, New York→JFK, etc.)
        - Gère les fautes de frappe avec correspondance approximative (~75% de ressemblance)
        - Normalise les accents et majuscules/minuscules
        
        Args:
            message_upper: Le message en majuscules à analyser
            
        Returns:
            Liste des codes IATA extraits et détectés (max 2-3 codes)
        """
        # Fonction pour normaliser et comparer sans accents
        def normalize_lower(s: str) -> str:
            s = unicodedata.normalize('NFKD', s)  # Décomposer les caractères accentués
            s = s.encode('ascii', 'ignore').decode('ascii')  # Supprimer les accents
            return s.lower()

        # Normaliser le message pour la comparaison
        msg_lower_norm = normalize_lower(message_upper)

        # Dictionnaire complet: ville → code IATA
        CITY_TO_IATA = {
            # France - Aéroports majeurs et secondaires
            'paris': 'CDG', 'paris cdg': 'CDG', 'paris orly': 'ORY', 'orly': 'ORY', 'roissy': 'CDG',
            'lyon': 'LYS', 'marseille': 'MRS', 'nice': 'NCE', 'toulouse': 'TLS',
            'nantes': 'NTE', 'bordeaux': 'BOD', 'strasbourg': 'SXB', 'montpellier': 'MPL',
            'lille': 'LIL', 'perpignan': 'PGF', 'biarritz': 'BIQ', 'ajaccio': 'AJA',
            'bastia': 'BIA', 'grenoble': 'GNB', 'angers': 'ANE', 'avignon': 'AVN',
            'brest': 'BES', 'caen': 'CFR', 'clermont ferrand': 'CFE', 'dijon': 'DIJ',
            'havre': 'LTM', 'lourdes': 'LDE', 'nimes': 'FNI', 'orleans': 'ORE',
            'poitiers': 'PIS', 'reims': 'RMS', 'rennes': 'RNS', 'toulon': 'TLN',
            'tours': 'TUF', 'valence': 'VAL', 'la reunion': 'RUN', 'reunion': 'RUN',
            'mayotte': 'DZA', 'guadeloupe': 'PTP', 'martinique': 'FDF', 'guyane': 'CAY',
            
            # Europe
            'londres': 'LHR', 'london': 'LHR', 'madrid': 'MAD', 'barcelone': 'BCN', 'barcelona': 'BCN',
            'rome': 'FCO', 'milano': 'MXP', 'milan': 'MXP', 'zurich': 'ZRH', 'geneve': 'GVA',
            'bruxelles': 'BRU', 'brussels': 'BRU', 'amsterdam': 'AMS', 'berlin': 'BER',
            'vienne': 'VIE', 'prague': 'PRG', 'budapest': 'BUD', 'varsovie': 'WAW', 'warsaw': 'WAW',
            'lisbonne': 'LIS', 'lisbon': 'LIS', 'athenes': 'ATH', 'athens': 'ATH',
            'istanbul': 'IST', 'dublin': 'DUB', 'edinbourg': 'EDI', 'manchester': 'MAN',
            'munich': 'MUC', 'francfort': 'FRA', 'hambourg': 'HAM', 'cologne': 'CGN',
            'stockholm': 'ARN', 'copenhague': 'CPH', 'oslo': 'OSL', 'helsinki': 'HEL',
            'oslo': 'OSL', 'reykjavik': 'KEF', 'luzern': 'ZRH', 'innsbruck': 'INN',
            'thessalonique': 'SKG', 'sofia': 'SOF', 'bucarest': 'OTP', 'belgrade': 'BEG',
            'ljubljana': 'LJU', 'zagreb': 'ZAG', 'nice': 'NCE', 'turin': 'TRN',
            'venise': 'VCE', 'bologne': 'BLQ', 'naples': 'NAP', 'palerme': 'PMO',
            'malte': 'MLA', 'valette': 'MLA', 'chypre': 'LCA',
            
            # Americas
            'new york': 'JFK', 'nyc': 'JFK', 'miami': 'MIA', 'los angeles': 'LAX',
            'san francisco': 'SFO', 'chicago': 'ORD', 'boston': 'BOS', 'philadelphia': 'PHL',
            'washington': 'DCA', 'atlanta': 'ATL', 'denver': 'DEN', 'seattle': 'SEA',
            'vancouver': 'YVR', 'montreal': 'YUL', 'toronto': 'YYZ', 'mexico': 'MEX',
            'cancun': 'CUN', 'monterrey': 'MTY', 'buenos aires': 'AEP', 'sao paulo': 'GIG',
            'rio de janeiro': 'GIG', 'santiago': 'SCL', 'lima': 'LIM', 'bogota': 'BOG',
            'quito': 'UIO', 'caracas': 'CCS',
            
            # Middle East & North Africa
            'dubai': 'DXB', 'abu dhabi': 'AUH', 'doha': 'DOH', 'casablanca': 'CMN',
            'marrakech': 'RAK', 'fes': 'FEZ', 'agadir': 'AGA', 'rabat': 'RBA',
            'tunis': 'TUN', 'alger': 'ALG', 'beyrouth': 'BEY', 'amman': 'AMM',
            'tel aviv': 'TLV', 'jerusalem': 'TLV', 'ryad': 'RUH', 'jeddah': 'JED',
            'kuwait': 'KWI', 'bahrein': 'BAH', 'muscat': 'MCT', 'bagdad': 'BGW',
            
            # Asie
            'tokyo': 'NRT', 'osaka': 'KIX', 'hong kong': 'HKG', 'singapour': 'SIN',
            'bangkok': 'BKK', 'kuala lumpur': 'KUL', 'jakarta': 'CGK', 'manila': 'MNL',
            'seoul': 'ICN', 'seoul': 'ICN', 'shanghai': 'PVG', 'pekin': 'PEI', 'beijing': 'PEI',
            'delhi': 'DEL', 'mumbai': 'BOM', 'bombay': 'BOM', 'bangalore': 'BLR',
            'calcutta': 'CCU', 'kolkata': 'CCU', 'bangkok': 'BKK', 'hanoi': 'HAN',
            'ho chi minh': 'SGN', 'saigon': 'SGN', 'phnom penh': 'PNH', 'phuket': 'HKT',
            'chiang mai': 'CNX', 'penang': 'PEN', 'bali': 'DPS', 'denpasar': 'DPS',
            
            # Afrique
            'johannesburg': 'JNB', 'cape town': 'CPT', 'nairobi': 'NBO', 'kigali': 'KGL',
            'accra': 'ACC', 'lagos': 'LOS', 'dakar': 'DSS', 'addis abeba': 'ADD',
            'khartoum': 'KRT', 'caire': 'CAI', 'casablanca': 'CMN', 'marrakech': 'RAK',
            
            # Océanie
            'sydney': 'SYD', 'melbourne': 'MEL', 'brisbane': 'BNE', 'perth': 'PER',
            'auckland': 'AKL', 'christchurch': 'CHC', 'fiji': 'NAN', 'tahiti': 'PPT'
        }

        # Ensemble des codes IATA valides (codes majeurs + complémentaires)
        KNOWN_IATA = set(CITY_TO_IATA.values()) | {
            'CDG','ORY','JFK','EWR','LGA','LHR','LGW','NRT','HND','DXB','DOH','IST','BCN','MAD','FCO','MXP','ZRH','GVA','BRU',
            'RUN','MRS','LYS','NCE','TLS','NTE','BOD','SXB','MIA','LAX','SFO','YUL','YYZ','CMN','SIN','HKG',
            'MPL','LIL','PGF','BIQ','AJA','BIA','GNB','ANE','AVN','BES','CFR','CFE','DIJ','LTM','LDE','FNI','ORE',
            'PIS','RMS','RNS','TLN','TUF','VAL','DZA','PTP','FDF','CAY','LIS','ATH','EDI','MAN','MUC','FRA','HAM',
            'CGN','ARN','CPH','OSL','HEL','KEF','INN','SKG','SOF','OTP','BEG','LJU','ZAG','TRN','VCE','BLQ','NAP',
            'PMO','MLA','LCA','ORD','BOS','PHL','DCA','ATL','DEN','SEA','YVR','MEX','CUN','MTY','AEP','GIG',
            'SCL','LIM','BOG','UIO','CCS','AUH','BAH','MCT','BGW','KWI','KIX','KUL','CGK','MNL','ICN','PVG',
            'PEI','DEL','BOM','BLR','CCU','HAN','SGN','PNH','HKT','CNX','PEN','DPS','JNB','CPT','NBO','KGL',
            'ACC','LOS','DSS','ADD','KRT','CAI','SYD','MEL','BNE','PER','AKL','CHC','NAN','PPT','AMS','BER',
            'VIE','PRG','BUD','WAW','DUB','BKK','RAK','FEZ','AGA','RBA','TUN','ALG','BEY','AMM','TLV','RUH','JED'
        }

        # Étape 1: Détecter les villes présentes dans le message (avec correspondance approximative)
        detected_codes: List[str] = []
        city_list = list(CITY_TO_IATA.keys())
        
        # Chercher les correspondances exactes
        for city in city_list:
            if city in msg_lower_norm:
                # Correspondance exacte trouvée
                code = CITY_TO_IATA[city]
                if code not in detected_codes:
                    detected_codes.append(code)
        
        # Extraire les mots du message (alphanumérique uniquement)
        words = re.findall(r'\b[a-z]+\b', msg_lower_norm)
        
        # Chercher les correspondances approximatives pour chaque mot
        for word in words:
            if len(word) >= 3:  # Ignorer les mots trop courts (peuvent être des faux positifs)
                # Trouver les villes proches avec un cutoff de 75%
                close_matches = get_close_matches(word, city_list, n=1, cutoff=0.75)
                for city in close_matches:
                    code = CITY_TO_IATA[city]
                    if code not in detected_codes:
                        print(f"🔤 Correction approximative: '{word}' → '{city}' → {code}")
                        detected_codes.append(code)

        # Étape 2: Extraire les codes IATA explicites (ex: CDG, JFK)
        raw_codes = re.findall(r'\b([A-Z]{3})\b', message_upper)
        # Mots à ignorer (faux positifs courants)
        stopwords = {"SUR", "VOL", "LES", "DES", "AUX", "UNE", "UN", "PAR", "MOI", "NEW", "EST"}
        for code in raw_codes:
            # Vérifier que c'est un code IATA valide ET pas un mot courant
            if code in KNOWN_IATA and code not in stopwords and code not in detected_codes:
                detected_codes.append(code)

        return detected_codes

    def _build_text_response(self, tool_name: str, result: Dict[str, Any], default_text: str) -> str:
        """
        Construit une réponse lisible sans passer par le modèle IA.
        Formate les résultats des outils de manière textuelle appropriée.
        
        Args:
            tool_name: Le nom de l'outil qui a été exécuté
            result: Les résultats retournés par l'outil
            default_text: Le texte par défaut si la construction échoue
            
        Returns:
            Une chaîne de caractères formatée contenant la réponse utilisateur
        """
        # Mapping inverse: IATA -> nom d'aéroport complet
        IATA_TO_CITY = {
            # France
            'CDG': 'Paris Charles de Gaulle', 'ORY': 'Paris Orly', 'LYS': 'Lyon Saint-Exupéry', 
            'MRS': 'Marseille Provence', 'NCE': 'Nice Côte d\'Azur',
            'TLS': 'Toulouse Blagnac', 'NTE': 'Nantes Atlantique', 'BOD': 'Bordeaux Mérignac', 
            'SXB': 'Strasbourg Entzheim',
            'MPL': 'Montpellier Méditerranée', 'LIL': 'Lille Lesquin', 'PGF': 'Perpignan Rivesaltes', 
            'BIQ': 'Biarritz Pays Basque',
            'AJA': 'Ajaccio Napoléon Bonaparte', 'BIA': 'Bastia Poretta', 'GNB': 'Grenoble Alpes Isère', 
            'ANE': 'Angers Loire', 'AVN': 'Avignon Provence',
            'BES': 'Brest Bretagne', 'CFR': 'Caen Carpiquet', 'CFE': 'Clermont-Ferrand Auvergne', 
            'DIJ': 'Dijon Bourgogne',
            'LTM': 'Le Havre Octeville', 'LDE': 'Lourdes Tarbes Pyrénées', 'FNI': 'Nîmes Alès Camargue', 
            'ORE': 'Orléans',
            'PIS': 'Poitiers Biard', 'RMS': 'Reims Champagne', 'RNS': 'Rennes Bretagne', 
            'TLN': 'Toulon Hyères',
            'TUF': 'Tours Val de Loire', 'VAL': 'Valence Chabeuil', 'RUN': 'La Réunion Roland Garros',
            'DZA': 'Mayotte Dzaoudzi', 'PTP': 'Guadeloupe Pointe-à-Pitre', 'FDF': 'Martinique Aimé Césaire', 
            'CAY': 'Guyane Cayenne',
            # Europe
            'LHR': 'Londres Heathrow', 'MAD': 'Madrid Barajas', 'BCN': 'Barcelone El Prat', 
            'FCO': 'Rome Fiumicino', 'MXP': 'Milan Malpensa',
            'ZRH': 'Zurich', 'GVA': 'Genève Cointrin', 'BRU': 'Bruxelles Zaventem', 
            'AMS': 'Amsterdam Schiphol', 'BER': 'Berlin Brandenburg',
            'VIE': 'Vienne Schwechat', 'PRG': 'Prague Václav Havel', 'BUD': 'Budapest Ferenc Liszt', 
            'WAW': 'Varsovie Chopin',
            'LIS': 'Lisbonne Portela', 'ATH': 'Athènes Elefthérios-Venizélos', 'IST': 'Istanbul', 
            'DUB': 'Dublin',
            'EDI': 'Édimbourg', 'MAN': 'Manchester', 'MUC': 'Munich Franz-Josef-Strauss', 
            'FRA': 'Francfort',
            'HAM': 'Hambourg', 'CGN': 'Cologne Bonn', 'ARN': 'Stockholm Arlanda', 
            'CPH': 'Copenhague Kastrup',
            'OSL': 'Oslo Gardermoen', 'HEL': 'Helsinki Vantaa', 'KEF': 'Reykjavik Keflavík', 
            'INN': 'Innsbruck',
            'SKG': 'Thessalonique', 'SOF': 'Sofia', 'OTP': 'Bucarest Henri-Coandă', 
            'BEG': 'Belgrade Nikola Tesla',
            'LJU': 'Ljubljana', 'ZAG': 'Zagreb', 'TRN': 'Turin', 'VCE': 'Venise Marco Polo',
            'BLQ': 'Bologne', 'NAP': 'Naples', 'PMO': 'Palerme', 'MLA': 'Malte Luqa', 
            'LCA': 'Chypre Larnaca',
            # Americas
            'JFK': 'New York JFK', 'MIA': 'Miami International', 'LAX': 'Los Angeles International', 
            'SFO': 'San Francisco International',
            'ORD': 'Chicago O\'Hare', 'BOS': 'Boston Logan', 'PHL': 'Philadelphie International', 
            'DCA': 'Washington Reagan',
            'ATL': 'Atlanta Hartsfield-Jackson', 'DEN': 'Denver International', 'SEA': 'Seattle-Tacoma', 
            'YVR': 'Vancouver International',
            'YUL': 'Montréal Trudeau', 'YYZ': 'Toronto Pearson', 'MEX': 'Mexico City', 
            'CUN': 'Cancun International',
            'MTY': 'Monterrey', 'AEP': 'Buenos Aires Aeroparque', 'GIG': 'Rio de Janeiro Galeão',
            'SCL': 'Santiago Arturo Merino Benítez', 'LIM': 'Lima Jorge Chávez', 
            'BOG': 'Bogotá El Dorado', 'UIO': 'Quito Mariscal Sucre', 'CCS': 'Caracas Maiquetía',
            # Middle East & North Africa
            'DXB': 'Dubai International', 'AUH': 'Abu Dhabi International', 'DOH': 'Doha Hamad', 
            'CMN': 'Casablanca Mohammed V',
            'RAK': 'Marrakech Menara', 'FEZ': 'Fès Saïss', 'AGA': 'Agadir Al Massira', 
            'RBA': 'Rabat Salé',
            'TUN': 'Tunis Carthage', 'ALG': 'Alger Houari Boumédiène', 'BEY': 'Beyrouth Rafic Hariri', 
            'AMM': 'Amman Queen Alia',
            'TLV': 'Tel Aviv Ben Gourion', 'RUH': 'Riyad King Khalid', 'JED': 'Jeddah King Abdulaziz', 
            'KWI': 'Koweït International',
            'BAH': 'Bahreïn International', 'MCT': 'Mascate International', 'BGW': 'Bagdad International',
            # Asie
            'NRT': 'Tokyo Narita', 'KIX': 'Osaka Kansai', 'HKG': 'Hong Kong International', 
            'SIN': 'Singapour Changi',
            'BKK': 'Bangkok Suvarnabhumi', 'KUL': 'Kuala Lumpur International', 
            'CGK': 'Jakarta Soekarno-Hatta', 'MNL': 'Manille Ninoy Aquino',
            'ICN': 'Séoul Incheon', 'PVG': 'Shanghai Pudong', 'PEI': 'Pékin Capital', 
            'DEL': 'Delhi Indira Gandhi',
            'BOM': 'Mumbai Chhatrapati Shivaji', 'BLR': 'Bangalore Kempegowda', 'CCU': 'Calcutta', 
            'HAN': 'Hanoï Noi Bai',
            'SGN': 'Ho Chi Minh Tan Son Nhat', 'PNH': 'Phnom Penh International', 
            'HKT': 'Phuket International', 'CNX': 'Chiang Mai International',
            'PEN': 'Penang International', 'DPS': 'Bali Ngurah Rai',
            # Afrique
            'JNB': 'Johannesburg O. R. Tambo', 'CPT': 'Cape Town International', 
            'NBO': 'Nairobi Jomo Kenyatta', 'KGL': 'Kigali International',
            'ACC': 'Accra Kotoka', 'LOS': 'Lagos Murtala Muhammed', 'DSS': 'Dakar Blaise Diagne', 
            'ADD': 'Addis-Abeba Bole',
            'KRT': 'Khartoum International', 'CAI': 'Caire International',
            # Océanie
            'SYD': 'Sydney Kingsford Smith', 'MEL': 'Melbourne Tullamarine', 'BNE': 'Brisbane', 
            'PER': 'Perth',
            'AKL': 'Auckland', 'CHC': 'Christchurch', 'NAN': 'Fiji Nadi', 'PPT': 'Tahiti Faa\'a'
        }
        
        # Vérifier si le résultat est valide et la requête a réussi
        if not result or not result.get("success", True):
            return default_text

        # Extraire les données du résultat
        data = result.get("data", {}) if isinstance(result, dict) else {}

        # Format 1: Résultats de recherche de vols
        if tool_name == 'search_flights' and isinstance(data, dict):
            # Récupérer la liste des vols
            flights = data.get("flights", []) if isinstance(data.get("flights", []), list) else []
            if flights:
                # Récupérer les codes aéroports
                origin = data.get('origin', 'N/A')
                destination = data.get('destination', 'N/A')
                # Convertir les codes IATA en noms complets d'aéroports
                origin_name = IATA_TO_CITY.get(origin, origin)
                destination_name = IATA_TO_CITY.get(destination, destination)
                
                # Récupérer le type de source affichée à l'utilisateur
                data_source = data.get('data_source', 'unknown')

                # Ajouter un badge simple pour indiquer la provenance des données
                if data_source == 'serpapi_google_flights':
                    source_badge = "✅ Données réelles Google Flights"
                else:
                    source_badge = "⚠️ Source inconnue"

                # En-tête clair, sans HTML superflu pour rester lisible côté frontend
                response = f"✈️ {len(flights)} vols trouvés de {origin_name} à {destination_name}\n"
                response += f"{source_badge}\n\n"

                # Détail des vols en texte brut (pas de liens, pas de carte HTML)
                for i, flight in enumerate(flights, 1):
                    airline = flight.get('airline', 'N/A')
                    flight_num = flight.get('flight_number', 'N/A')
                    dep_time = flight.get('departure_time', 'N/A')
                    arr_time = flight.get('arrival_time', 'N/A')
                    price = flight.get('price', 'N/A')
                    duration = flight.get('duration', 'N/A')
                    dep_date = flight.get('departure_date', 'N/A')

                    # Date utilisateur-friendly (JJ/MM/AAAA), sinon valeur brute
                    try:
                        from datetime import datetime
                        date_obj = datetime.strptime(dep_date, "%Y-%m-%d")
                        formatted_date = date_obj.strftime("%d/%m/%Y")
                    except:
                        formatted_date = dep_date

                    # Bloc condensé et lisible pour chaque vol
                    response += f"- Vol {i}: {airline} {flight_num} | {price}€\n"
                    response += f"  Départ : {origin_name} à {dep_time} le {formatted_date}\n"
                    response += f"  Arrivée: {destination_name} à {arr_time}\n"
                    response += f"  Durée  : {duration}\n\n"
                return response

        # Format 2: Statut d'un vol
        if tool_name == 'get_flight_status' and isinstance(data, dict):
            return (
                f"📋 Statut du vol {data.get('flight_number', 'N/A')}:\n"
                f"- Statut: {data.get('status', 'inconnu')}\n"
                f"- Terminal: {data.get('terminal', 'N/A')}\n"
                f"- Porte: {data.get('gate', 'N/A')}"
            )

        # Format 3: Informations d'aéroport
        if tool_name == 'get_airport_info' and isinstance(data, dict):
            return (
                f"🏢 {data.get('name', 'Aéroport')}:\n"
                f"- Ville: {data.get('city', 'N/A')}\n"
                f"- Pays: {data.get('country', 'N/A')}\n"
                f"- Statut: {data.get('status', 'N/A')}\n"
                f"- Retards: {data.get('delays', 'N/A')}"
            )

        # Format 4: Comparaison de prix
        if tool_name == 'compare_prices' and isinstance(data, dict):
            # Récupérer les données de comparaison
            cheapest = data.get('cheapest') or {}
            most_expensive = data.get('most_expensive') or {}
            avg = data.get('average_price', 'N/A')
            total = data.get('total_options', 0)
            
            # Construire la réponse de comparaison
            response = f"💰 Comparaison des prix ({total} options):\n"
            # Ajouter le vol le moins cher
            if cheapest:
                response += f"- Vol le moins cher: {cheapest.get('airline', 'N/A')} {cheapest.get('flight_number', 'N/A')} à {cheapest.get('price', 'N/A')}€\n"
            # Ajouter le vol le plus cher
            if most_expensive:
                response += f"- Vol le plus cher: {most_expensive.get('airline', 'N/A')} {most_expensive.get('flight_number', 'N/A')} à {most_expensive.get('price', 'N/A')}€\n"
            # Ajouter le prix moyen
            response += f"- Prix moyen: {avg}€"
            
            return response

        # Retourner le texte par défaut si aucun format ne correspond
        return default_text
    
    async def _handle_tool_calls(
        self,
        initial_response: Dict[str, Any],
        messages: List[Dict[str, str]]
    ) -> Dict[str, Any]:
        """
        Gère les appels aux outils demandés par l'IA via function calling.
        
        Args:
            initial_response: La réponse initiale de l'IA contenant les tool_calls
            messages: L'historique des messages
            
        Returns:
            Dict contenant la réponse combinée et les résultats de tous les outils
        """
        # Extraire les appels aux outils de la réponse initiale
        tool_calls = initial_response['message']['tool_calls']
        tools_used = []  # Liste des noms d'outils utilisés
        all_results = []  # Tous les résultats des outils
        
        # Ajouter le message de l'assistant avec les tool calls à l'historique
        messages.append(initial_response['message'])
        
        # Exécuter chaque outil demandé par l'IA
        for tool_call in tool_calls:
            # Extraire le nom de l'outil et les arguments bruts
            tool_name = tool_call.get('function', {}).get('name')
            raw_params = tool_call.get('function', {}).get('arguments')
            # Normaliser les paramètres
            tool_params = self._normalize_tool_params(raw_params)
            if not tool_name:
                continue
            
            print(f"🛠️  Exécution: {tool_name} avec {tool_params}")
            
            # Exécuter l'outil via le registre
            result = self.tool_registry.execute_tool(tool_name, tool_params)
            
            # Ajouter l'outil utilisé et son résultat
            tools_used.append(tool_name)
            all_results.append(result)
            
            # Ajouter le résultat de l'outil aux messages pour continuer la conversation
            messages.append({
                "role": "tool",
                "content": json.dumps(result.get('data', {}), ensure_ascii=False)
            })
        
        # Construire une réponse unifiée à partir de tous les résultats
        print("🧱 Construction de la réponse standardisée...")
        response_text: Optional[str] = None
        # Chercher la première réponse valide
        for result in all_results:
            tool_name = result.get('tool_used')
            if tool_name:
                built = self._build_text_response(tool_name, result, "Résultats trouvés")
                # Utiliser la première réponse construite trouvée
                if built and not response_text:
                    response_text = built
        # Par défaut, utiliser un message générique
        if not response_text:
            response_text = "Résultats trouvés"

        # Extraire toutes les sources disponibles dans les résultats
        all_sources = []
        for result in all_results:
            if result.get('success') and isinstance(result.get('data'), dict):
                sources = result['data'].get('sources', [])
                if sources:
                    all_sources.extend(sources)
        
        return {
            "response": response_text,
            "tool_used": ", ".join(tools_used) if tools_used else None,
            "data": all_results if all_results else None,
            "sources": all_sources if all_sources else None
        }
    
    def get_available_tools(self) -> List[str]:
        """
        Retourne la liste des noms des outils disponibles.
        
        Returns:
            Liste contenant les noms de tous les outils enregistrés
        """
        return list(self.tool_registry.tools.keys())