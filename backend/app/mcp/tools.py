# ============================================================================
# HEPHAESTUS AIRPORT - REGISTRE DES OUTILS (TOOL REGISTRY)
# ============================================================================
# Fichier: backend/app/mcp/tools.py
# Description: Enregistrement et gestion des outils disponibles pour l'agent IA
# Responsabilités:
#   - Enregistrer tous les outils disponibles
#   - Générer les définitions au format OpenAI/Ollama function calling
#   - Exécuter les outils avec les paramètres appropriés
#   - Normaliser et valider les paramètres

from typing import Callable, Dict, Any, List  # Types pour typage
from app.scrapping.flight_scrapper import FlightScraper  # Module de scraping
import json  # Parsage JSON

class ToolRegistry:
    """
    Registre centralisé de tous les outils disponibles pour l'agent IA.
    Chaque outil a:
    - Une description (pour le système prompt)
    - Des paramètres (schéma JSON)
    - Une fonction d'exécution (implémentation)
    """
    
    def __init__(self):
        """
        Initialise le registre des outils.
        Crée une instance du scraper et enregistre tous les outils.
        """
        # Initialiser le scraper de vols
        self.scraper = FlightScraper()
        # Enregistrer tous les outils disponibles
        self.tools: Dict[str, Dict[str, Any]] = self._register_tools()
    
    def _register_tools(self) -> Dict[str, Dict[str, Any]]:
        """
        Enregistre tous les outils disponibles.
        Le format est compatible avec le function calling d'Ollama et OpenAI.
        
        Returns:
            Dictionnaire des outils avec description, paramètres et fonction
        """
        return {
            # ================================================================
            # OUTIL 1: Recherche de vols
            # ================================================================
            "search_flights": {
                "description": "Recherche des vols disponibles entre deux aéroports pour une date donnée",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "origin": {
                            "type": "string",
                            "description": "Code IATA de l'aéroport de départ (ex: CDG, JFK)"
                        },
                        "destination": {
                            "type": "string",
                            "description": "Code IATA de l'aéroport d'arrivée (ex: NRT, LHR)"
                        },
                        "date": {
                            "type": "string",
                            "description": "Date du vol au format YYYY-MM-DD (optionnel)"
                        }
                    },
                    "required": ["origin", "destination"]
                },
                "function": self._search_flights
            },
            
            # ================================================================
            # OUTIL 2: Statut d'un vol
            # ================================================================
            "get_flight_status": {
                "description": "Récupère le statut actuel d'un vol spécifique (retard, embarquement, etc.)",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "flight_number": {
                            "type": "string",
                            "description": "Numéro du vol (ex: AF1234, BA456)"
                        }
                    },
                    "required": ["flight_number"]
                },
                "function": self._get_flight_status
            },
            
            # ================================================================
            # OUTIL 3: Informations d'aéroport
            # ================================================================
            "get_airport_info": {
                "description": "Récupère des informations sur un aéroport (nom, ville, statut, retards)",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "airport_code": {
                            "type": "string",
                            "description": "Code IATA de l'aéroport (ex: CDG, JFK)"
                        }
                    },
                    "required": ["airport_code"]
                },
                "function": self._get_airport_info
            },
            
            # ================================================================
            # OUTIL 4: Comparaison de prix
            # ================================================================
            "compare_prices": {
                "description": "Compare les prix des vols pour trouver les meilleures options",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "origin": {
                            "type": "string",
                            "description": "Code IATA de l'aéroport de départ"
                        },
                        "destination": {
                            "type": "string",
                            "description": "Code IATA de l'aéroport d'arrivée"
                        }
                    },
                    "required": ["origin", "destination"]
                },
                "function": self._compare_prices
            }
        }
    
    def get_tools_definition(self) -> List[Dict[str, Any]]:
        """
        Retourne la définition des outils au format OpenAI/Ollama function calling.
        Ce format est utilisé pour instruire l'IA quels outils elle peut utiliser.
        
        Returns:
            Liste des outils au format function calling
        """
        tools_def = []
        # Pour chaque outil enregistré, construire la définition au format OpenAI
        for tool_name, tool_info in self.tools.items():
            tools_def.append({
                "type": "function",
                "function": {
                    "name": tool_name,
                    "description": tool_info["description"],
                    "parameters": tool_info["parameters"]
                }
            })
        return tools_def
    
    def execute_tool(self, tool_name: str, parameters: Any) -> Dict[str, Any]:
        """
        Exécute un outil avec les paramètres fournis.
        
        Args:
            tool_name: Nom de l'outil à exécuter
            parameters: Paramètres pour l'outil (dict, str JSON, ou autre)
            
        Returns:
            Dict avec success, data, error, et tool_used
        """
        # Vérifier que l'outil existe
        if tool_name not in self.tools:
            return {
                "success": False,
                "error": f"Outil '{tool_name}' non trouvé"
            }
        
        try:
            # Récupérer la fonction de l'outil
            tool_function = self.tools[tool_name]["function"]
            # Normaliser les paramètres (nettoyer et filtrer)
            normalized_params = self._normalize_parameters(tool_name, parameters)
            # Exécuter l'outil avec les paramètres normalisés
            result = tool_function(**normalized_params)
            # Retourner le résultat avec succès
            return {
                "success": True,
                "data": result,
                "tool_used": tool_name
            }
        except Exception as e:
            # Retourner l'erreur
            return {
                "success": False,
                "error": str(e),
                "tool_used": tool_name
            }

    def _normalize_parameters(self, tool_name: str, parameters: Any) -> Dict[str, Any]:
        """
        Nettoie et valide les paramètres reçus.
        Convertit les strings JSON en dict, supprime les paramètres invalides.
        
        Args:
            tool_name: Nom de l'outil (pour accéder aux propriétés valides)
            parameters: Paramètres bruts (dict, str JSON, ou autre)
            
        Returns:
            Dict contenant uniquement les paramètres valides
        """
        # Essayer de parser si c'est une string JSON
        if isinstance(parameters, str):
            try:
                parameters = json.loads(parameters)
            except json.JSONDecodeError:
                parameters = {}  # Si le parsing échoue, utiliser dict vide
        
        # Si ce n'est pas un dict après le parsing, utiliser dict vide
        if not isinstance(parameters, dict):
            parameters = {}

        # Récupérer les propriétés attendues pour cet outil
        expected_props = self.tools[tool_name]["parameters"]["properties"]
        # Retourner uniquement les paramètres valides (filtrage)
        return {k: v for k, v in parameters.items() if k in expected_props}
    
    # ========================================================================
    # IMPLÉMENTATIONS DES OUTILS
    # ========================================================================
    
    def _search_flights(self, origin: str, destination: str, date: str = None) -> Dict[str, Any]:
        """
        Implémentation de l'outil search_flights.
        Recherche des vols et retourne la vraie source utilisée.
        """
        # Appeler le scraper pour rechercher les vols
        flights = self.scraper.search_flights(origin, destination, date)
        
        # Construire les URLs de sources basées sur la VRAIE source utilisée
        sources = []
        if date:
            date_formatted = date
        else:
            from datetime import datetime, timedelta
            date_formatted = (datetime.now() + timedelta(days=1)).strftime("%Y-%m-%d")
        
        # Déterminer la source réelle basée sur les vols retournés
        if flights and len(flights) > 0:
            source_type = flights[0].get("source", "unknown")
            
            # Récupérer les codes IATA exacts utilisés dans les résultats
            actual_origin = flights[0].get("departure", origin).upper()
            actual_destination = flights[0].get("arrival", destination).upper()
            
            # Convertir la date au format sans tirets pour les URLs (YYYYMMDD)
            date_url = date_formatted.replace('-', '')
            
            if source_type == "serpapi_google_flights":
                # SerpAPI (Google Flights) - URL exacte avec les codes IATA et date utilisés
                google_url = f"https://www.google.com/travel/flights?tfs=CBwQAhokEgoyMDI2LTAxLTIxagcIARID{actual_origin}cgcIARID{actual_destination}&hl=fr&curr=EUR"
                # Alternative : URL de recherche directe
                google_url = f"https://www.google.com/travel/flights/search?tfs=CBwQAhotagcIARID{actual_origin}EgoyMDI2LTAxLTIxcgcIARID{actual_destination}&hl=fr&curr=EUR"
                # URL simple et fonctionnelle
                google_url = f"https://www.google.com/travel/flights?q=vol+{actual_origin}+{actual_destination}+{date_formatted}"
                sources.append(google_url)
            elif source_type == "kiwi_api":
                # API Kiwi - URL exacte avec codes IATA et date
                kiwi_url = f"https://www.kiwi.com/fr/search/results/{actual_origin}/{actual_destination}/{date_url}"
                sources.append(kiwi_url)
            else:
                # Autre source ou inconnue - URL Google Flights par défaut
                google_url = f"https://www.google.com/travel/flights?q=vol+{actual_origin}+{actual_destination}+{date_formatted}"
                sources.append(google_url)
        
        # Retourner les vols avec métadonnées ET le type de source
        return {
            "flights": flights,
            "count": len(flights),
            "origin": origin,
            "destination": destination,
            "sources": sources,
            "data_source": source_type  # Type de source pour affichage dans l'interface
        }
    
    def _get_flight_status(self, flight_number: str) -> Dict[str, Any]:
        """
        Implémentation de l'outil get_flight_status.
        Récupère le statut en temps réel d'un vol.
        """
        status = self.scraper.get_flight_status(flight_number)
        return status
    
    def _get_airport_info(self, airport_code: str) -> Dict[str, Any]:
        """
        Implémentation de l'outil get_airport_info.
        Récupère les informations d'un aéroport.
        """
        info = self.scraper.get_airport_info(airport_code)
        return info
    
    def _compare_prices(self, origin: str, destination: str) -> Dict[str, Any]:
        """
        Implémentation de l'outil compare_prices.
        Compare les prix et retourne les options les moins chères et les plus chères.
        """
        # Rechercher les vols
        flights = self.scraper.search_flights(origin, destination)
        
        if not flights:
            return {"message": "Aucun vol trouvé"}
        
        # Trier les vols par prix
        sorted_flights = sorted(flights, key=lambda x: x.get("price", float('inf')))
        
        # Récupérer le vol le moins cher et le plus cher
        cheapest = sorted_flights[0]
        most_expensive = sorted_flights[-1]
        # Calculer le prix moyen
        average_price = sum(f.get("price", 0) for f in flights) / len(flights)
        
        # Construire les sources
        from datetime import datetime, timedelta
        date_formatted = (datetime.now() + timedelta(days=7)).strftime("%Y-%m-%d")
        
        sources = [
            f"https://www.google.com/travel/flights?q=Flights%20from%20{origin}%20to%20{destination}%20on%20{date_formatted}",
            f"https://www.skyscanner.com/transport/flights/{origin}/{destination}/{date_formatted.replace('-', '')}/",
            f"https://www.kayak.com/flights/{origin}-{destination}/{date_formatted}",
            f"https://www.momondo.com/flight-search/{origin}-{destination}/{date_formatted}",
            f"https://www.google.com/search?q=flights+from+{origin}+to+{destination}+{date_formatted}",
            f"https://api.skypicker.com/flights?flyFrom={origin}&to={destination}&dateFrom={date_formatted}&dateTo={date_formatted}"
        ]
        
        # Retourner la comparaison de prix
        return {
            "cheapest": cheapest,
            "most_expensive": most_expensive,
            "average_price": round(average_price, 2),
            "total_options": len(flights),
            "all_flights": sorted_flights,
            "sources": sources
        }