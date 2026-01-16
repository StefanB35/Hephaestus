# 📚 Documentation Technique Complète - Hephaestus Airport

**Projet** : Hephaestus Airport  
**Description** : Assistant conversationnel de recherche de vols propulsé par IA  
**Version** : 1.0.0  
**Date** : Janvier 2026  

---

## 📋 Table des Matières

1. [Vue d'ensemble](#vue-densemble)
2. [Architecture Système](#architecture-système)
3. [Backend - Structure et Fichiers](#backend---structure-et-fichiers)
4. [Frontend - Structure et Fichiers](#frontend---structure-et-fichiers)
5. [Configuration](#configuration)
6. [Flux de Données](#flux-de-données)
7. [APIs et Intégrations](#apis-et-intégrations)
8. [Déploiement](#déploiement)

---

## 🎯 Vue d'ensemble

### Objectif du Projet

Hephaestus Airport est un assistant intelligent qui permet de rechercher des vols en **langage naturel**. Plus besoin de remplir des formulaires complexes : l'utilisateur dialogue simplement avec l'assistant.

**Exemple** :
```
User: "Vol Paris New York demain"
Assistant: [Affiche les vols disponibles avec prix et horaires]
```

### Technologies Principales

| Composant | Technologie | Version | Rôle |
|-----------|-------------|---------|------|
| **Backend** | FastAPI | Latest | API REST asynchrone |
| **Frontend** | React + TypeScript | 18.0+ | Interface utilisateur |
| **IA** | Ollama | Local | Traitement langage naturel |
| **Data** | SerpAPI | API | Données Google Flights |
| **Build** | Vite | 5.0+ | Build tool frontend |
| **Validation** | Pydantic | 2.0+ | Validation données backend |

### Architecture Globale

```
┌────────────────────────────────────────┐
│         UTILISATEUR                    │
│    "Vol Paris New York"                │
└─────────────┬──────────────────────────┘
              │ HTTP
              ▼
┌────────────────────────────────────────┐
│    FRONTEND (React + TypeScript)       │
│    Port: 5173                          │
│    - Interface chat                    │
│    - Affichage résultats               │
└─────────────┬──────────────────────────┘
              │ POST /chat
              ▼
┌────────────────────────────────────────┐
│    BACKEND (FastAPI Python)            │
│    Port: 8000                          │
│    ┌────────────────────────────────┐  │
│    │   MCPOrchestrator              │  │
│    │   - Analyse message            │  │
│    │   - Détection intention        │  │
│    └────────────┬───────────────────┘  │
│                 │                       │
│    ┌────────────┴───────────────────┐  │
│    │   ToolRegistry                 │  │
│    │   - search_flights             │  │
│    │   - get_flight_status          │  │
│    │   - get_airport_info           │  │
│    └────────────┬───────────────────┘  │
│                 │                       │
│    ┌────────────┴───────────────────┐  │
│    │   FlightScraper                │  │
│    │   - SerpAPI integration        │  │
│    └────────────┬───────────────────┘  │
└─────────────────┼───────────────────────┘
                  │
      ┌───────────┼───────────┐
      ▼           ▼           ▼
  ┌────────┐  ┌────────┐  ┌──────────┐
  │SerpAPI │  │Ollama  │  │OurAirports│
  │Google  │  │  IA    │  │  Dataset  │
  │Flights │  │ Local  │  │   CSV     │
  └────────┘  └────────┘  └──────────┘
```

---

## 🏗️ Architecture Système

### Composants Principaux

#### 1. MCPOrchestrator
**Rôle** : Cerveau du système, analyse les messages et orchestre les outils  
**Fichier** : `backend/app/mcp/orchestrator.py`  
**Responsabilités** :
- Analyser le message utilisateur
- Détecter l'intention (recherche vol, statut, info aéroport)
- Choisir et exécuter l'outil approprié
- Formatter la réponse pour l'utilisateur

**Modes de fonctionnement** :
1. **Mode Ollama** (prioritaire) : Utilise l'IA locale pour comprendre l'intention
2. **Mode Heuristique** (fallback) : Utilise regex et patterns si Ollama indisponible

#### 2. ToolRegistry
**Rôle** : Registre centralisé de tous les outils disponibles  
**Fichier** : `backend/app/mcp/tools.py`  
**Outils enregistrés** :
- `search_flights` : Recherche de vols entre 2 aéroports
- `get_flight_status` : Statut d'un vol spécifique
- `get_airport_info` : Informations sur un aéroport

#### 3. FlightScraper
**Rôle** : Interface avec les APIs externes pour récupérer les données  
**Fichier** : `backend/app/scrapping/flight_scrapper.py`  
**Sources de données** :
- **SerpAPI** : Données Google Flights (vols temps réel)
- **OurAirports** : Informations aéroports (CSV public)

---

## 🖥️ Backend - Structure et Fichiers

### Structure des Dossiers

```
backend/
├── .env                      # Variables d'environnement (SECRET)
├── .env.example              # Template de configuration
├── requirements.txt          # Dépendances Python
├── README.md                 # Documentation backend
└── app/
    ├── __init__.py           # Package Python
    ├── main.py               # Point d'entrée FastAPI ⭐
    ├── models.py             # Modèles Pydantic ⭐
    ├── mcp/
    │   ├── __init__.py
    │   ├── orchestrator.py   # Orchestrateur MCP ⭐
    │   └── tools.py          # Registre des outils ⭐
    └── scrapping/
        ├── __init__.py
        └── flight_scrapper.py # Scraper SerpAPI ⭐
```

### 📄 Fichier: `backend/app/main.py`

**Description** : Point d'entrée de l'application FastAPI

**Responsabilités** :
- Initialiser l'API FastAPI
- Configurer CORS pour autoriser le frontend
- Définir les routes HTTP
- Gérer les requêtes et réponses

**Endpoints disponibles** :

| Endpoint | Méthode | Description | Paramètres |
|----------|---------|-------------|------------|
| `/` | GET | Informations API | - |
| `/health` | GET | Health check | - |
| `/chat` | POST | Traiter message utilisateur | `ChatRequest` |

**Code clé** :

```python
# Configuration CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialisation orchestrateur
orchestrator = MCPOrchestrator()

# Endpoint principal
@app.post("/chat")
async def chat_endpoint(request: ChatRequest) -> ChatResponse:
    result = await orchestrator.process_message(
        request.message,
        request.conversation_history
    )
    return ChatResponse(**result)
```

**Variables d'environnement utilisées** :
- `FRONTEND_URL` : URL du frontend (default: `http://localhost:5173`)
- `OLLAMA_MODEL` : Modèle Ollama à utiliser (default: `qwen2.5:1.5b`)

---

### 📄 Fichier: `backend/app/models.py`

**Description** : Modèles de données Pydantic pour validation

**Responsabilités** :
- Valider les requêtes HTTP entrantes
- Valider les réponses HTTP sortantes
- Documenter automatiquement l'API (Swagger)
- Assurer la cohérence des types

**Modèles principaux** :

#### ChatRequest
```python
class ChatRequest(BaseModel):
    message: str                              # Message utilisateur
    conversation_history: List[ChatMessage]   # Historique
```

#### ChatResponse
```python
class ChatResponse(BaseModel):
    response: str                   # Réponse formatée
    tool_used: Optional[str]        # Outil utilisé
    data: Optional[Any]             # Données brutes
    sources: Optional[List[str]]    # Sources des données
```

#### Flight
```python
class Flight(BaseModel):
    flight_number: str        # Code vol (ex: AF007)
    airline: str              # Compagnie aérienne
    departure: str            # Code IATA départ
    arrival: str              # Code IATA arrivée
    departure_time: str       # Heure départ (HH:MM)
    arrival_time: str         # Heure arrivée (HH:MM)
    price: Optional[float]    # Prix en euros
    status: Optional[str]     # Statut (on-time, delayed)
    duration: Optional[str]   # Durée (ex: 8h 15m)
```

**Validation automatique** :
- Types vérifiés à l'exécution
- Erreur 422 si validation échoue
- Documentation Swagger auto-générée

---

### 📄 Fichier: `backend/app/mcp/orchestrator.py`

**Description** : Orchestrateur MCP - Cerveau du système

**Responsabilités** :
- Analyser les messages utilisateurs
- Détecter l'intention (IA ou heuristique)
- Exécuter les outils appropriés
- Formatter les réponses

**Méthodes principales** :

#### `process_message(user_message, conversation_history)`
**Rôle** : Point d'entrée principal  
**Workflow** :
1. Tenter function calling avec Ollama
2. Si échec → fallback heuristique
3. Exécuter l'outil détecté
4. Formatter et retourner la réponse

```python
async def process_message(self, user_message: str, conversation_history: List[Dict]) -> Dict:
    # 1. Tentative Ollama
    if self.ollama_available:
        result = await self._try_ollama_function_calling(user_message, conversation_history)
        if result:
            return result
    
    # 2. Fallback heuristique
    return await self._auto_detect_and_execute(user_message, "Mode heuristique")
```

#### `_auto_detect_and_execute(user_message, fallback_response)`
**Rôle** : Détection heuristique d'intention  
**Fonctionnalités** :
- Extraction codes IATA (CDG, JFK, LHR...)
- Mapping villes → codes (Paris → CDG)
- Détection dates relatives (demain, prochain weekend)
- Extraction numéros de vol (AF007, BA456)

```python
# Extraction codes IATA
iata_codes = self._extract_iata_codes(user_message)  # ["CDG", "JFK"]

# Mapping villes → codes
city_mapping = {
    "paris": "CDG", "new york": "JFK", "londres": "LHR",
    "tokyo": "NRT", "dubai": "DXB", "los angeles": "LAX"
}

# Détection dates relatives
if "demain" in user_message.lower():
    date = (datetime.now() + timedelta(days=1)).strftime("%Y-%m-%d")
```

**Patterns de détection** :

| Pattern | Outil | Exemple |
|---------|-------|---------|
| Codes IATA × 2 | search_flights | "CDG JFK" |
| Villes × 2 | search_flights | "Paris Londres" |
| "vol" + 2 lieux | search_flights | "Vol Paris New York" |
| Numéro vol | get_flight_status | "Statut AF007" |
| "info" + code IATA | get_airport_info | "Info CDG" |

---

### 📄 Fichier: `backend/app/mcp/tools.py`

**Description** : Registre des outils disponibles

**Responsabilités** :
- Enregistrer tous les outils
- Générer les définitions pour function calling
- Exécuter les outils avec validation
- Normaliser les paramètres

**Structure d'un outil** :

```python
{
    "search_flights": {
        "description": "Recherche des vols...",
        "parameters": {
            "type": "object",
            "properties": {
                "origin": {"type": "string", "description": "..."},
                "destination": {"type": "string", "description": "..."},
                "date": {"type": "string", "description": "..."}
            },
            "required": ["origin", "destination"]
        },
        "function": self._search_flights  # Fonction d'exécution
    }
}
```

**Méthode `execute_tool(tool_name, parameters)`** :

```python
async def execute_tool(self, tool_name: str, parameters: Dict[str, Any]) -> Dict[str, Any]:
    # 1. Vérifier que l'outil existe
    if tool_name not in self.tools:
        return {"success": False, "error": "Outil inconnu"}
    
    # 2. Normaliser les paramètres
    normalized_params = self._normalize_parameters(parameters)
    
    # 3. Exécuter la fonction de l'outil
    try:
        result = await self.tools[tool_name]["function"](**normalized_params)
        return {"success": True, "data": result}
    except Exception as e:
        return {"success": False, "error": str(e)}
```

**Outils implémentés** :

#### 1. search_flights
**Paramètres** :
- `origin` (required) : Code IATA départ
- `destination` (required) : Code IATA arrivée
- `date` (optional) : Date au format YYYY-MM-DD

**Retour** :
```python
{
    "flights": [
        {
            "flight_number": "AF007",
            "airline": "Air France",
            "departure": "CDG",
            "arrival": "JFK",
            "departure_time": "14:30",
            "arrival_time": "17:45",
            "price": 524,
            "duration": "8h 15m"
        }
    ],
    "count": 1
}
```

#### 2. get_flight_status
**Paramètres** :
- `flight_number` (required) : Numéro de vol (ex: AF007)

**Retour** :
```python
{
    "flight_number": "AF007",
    "status": "on_time",
    "departure": {
        "airport": "CDG",
        "scheduled": "14:30",
        "gate": "2F"
    },
    "arrival": {
        "airport": "JFK",
        "scheduled": "17:45",
        "gate": "B12"
    }
}
```

#### 3. get_airport_info
**Paramètres** :
- `airport_code` (required) : Code IATA aéroport

**Retour** :
```python
{
    "iata_code": "CDG",
    "name": "Paris Charles de Gaulle Airport",
    "city": "Paris",
    "country": "France",
    "latitude": 49.012798,
    "longitude": 2.55
}
```

---

### 📄 Fichier: `backend/app/scrapping/flight_scrapper.py`

**Description** : Interface avec les APIs externes

**Responsabilités** :
- Rechercher des vols via SerpAPI
- Récupérer infos aéroports (OurAirports)
- Simuler statut de vols (données temps réel indisponibles)

**Méthodes principales** :

#### `search_flights(origin, destination, date)`
**Workflow** :
1. Appeler SerpAPI avec paramètres
2. Parser la réponse JSON
3. Extraire les vols (`best_flights`)
4. Formater les données

```python
def _search_flights_serpapi(self, origin: str, destination: str, date: str) -> List[dict]:
    # Paramètres SerpAPI
    params = {
        "engine": "google_flights",
        "departure_id": origin,
        "arrival_id": destination,
        "outbound_date": date,
        "api_key": self.serpapi_key
    }
    
    # Appel API
    response = requests.get("https://serpapi.com/search", params=params)
    data = response.json()
    
    # Extraction vols
    flights = []
    for option in data.get("best_flights", []):
        for flight_segment in option.get("flights", []):
            flights.append({
                "flight_number": flight_segment.get("flight_number"),
                "airline": flight_segment.get("airline"),
                # ... autres champs
            })
    
    return flights
```

**API SerpAPI** :

| Endpoint | Méthode | URL |
|----------|---------|-----|
| Google Flights | GET | https://serpapi.com/search |

**Paramètres** :
```python
{
    "engine": "google_flights",
    "departure_id": "CDG",
    "arrival_id": "JFK",
    "outbound_date": "2026-01-20",
    "currency": "EUR",
    "hl": "fr",
    "api_key": "YOUR_KEY"
}
```

**Réponse SerpAPI** :
```json
{
  "best_flights": [
    {
      "flights": [
        {
          "departure_airport": {"id": "CDG"},
          "arrival_airport": {"id": "JFK"},
          "departure_time": "14:30",
          "arrival_time": "17:45",
          "flight_number": "AF007",
          "airline": "Air France",
          "duration": 495
        }
      ],
      "price": 524,
      "total_duration": 495
    }
  ]
}
```

#### `get_airport_info(airport_code)`
**Source** : OurAirports CSV (https://ourairports.com/data/airports.csv)

**Workflow** :
1. Télécharger le CSV (si pas en cache)
2. Parser avec pandas
3. Filtrer par code IATA
4. Retourner les infos

```python
def get_airport_info(self, airport_code: str) -> dict:
    # Charger le dataset
    if not self.airports_cache:
        url = "https://ourairports.com/data/airports.csv"
        response = requests.get(url)
        self.airports_cache = pd.read_csv(StringIO(response.text))
    
    # Filtrer par code IATA
    airport = self.airports_cache[
        self.airports_cache['iata_code'] == airport_code.upper()
    ]
    
    # Retourner les données
    return {
        "iata_code": airport_code.upper(),
        "name": airport['name'].values[0],
        "city": airport['municipality'].values[0],
        "country": airport['iso_country'].values[0],
        # ...
    }
```

---

## 🌐 Frontend - Structure et Fichiers

### Structure des Dossiers

```
frontend/
├── package.json          # Dépendances npm
├── vite.config.ts        # Configuration Vite
├── tsconfig.json         # Configuration TypeScript
├── index.html            # HTML racine
├── README.md             # Documentation frontend
└── src/
    ├── main.tsx          # Point d'entrée React
    ├── App.tsx           # Composant principal ⭐
    ├── App.css           # Styles du composant
    ├── index.css         # Styles globaux
    └── assets/
        ├── icons/        # Icônes SVG
        └── logos/        # Logos de l'application
```

### 📄 Fichier: `frontend/src/App.tsx`

**Description** : Composant React principal

**Responsabilités** :
- Interface chat conversationnelle
- Gestion de l'état (messages, loading)
- Communication avec le backend via fetch
- Affichage des résultats de vols

**État du composant** :

```typescript
interface Message {
  id: string;
  role: 'user' | 'assistant';
  content: string;
  timestamp: Date;
  sources?: string[];
}

const [messages, setMessages] = useState<Message[]>([]);
const [input, setInput] = useState('');
const [isLoading, setIsLoading] = useState(false);
```

**Fonction principale `handleSend()`** :

```typescript
const handleSend = async () => {
  // 1. Ajouter le message utilisateur
  const userMessage = {
    id: Date.now().toString(),
    role: 'user',
    content: input,
    timestamp: new Date()
  };
  setMessages(prev => [...prev, userMessage]);
  
  // 2. Appeler l'API backend
  setIsLoading(true);
  const response = await fetch(`${API_BASE_URL}/chat`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({
      message: input,
      conversation_history: messages
    })
  });
  
  // 3. Parser la réponse
  const data = await response.json();
  
  // 4. Ajouter la réponse de l'assistant
  const assistantMessage = {
    id: (Date.now() + 1).toString(),
    role: 'assistant',
    content: data.response,
    timestamp: new Date(),
    sources: data.sources
  };
  setMessages(prev => [...prev, assistantMessage]);
  
  setIsLoading(false);
};
```

**Interface utilisateur** :

1. **Header** : Logo et titre
2. **Zone de messages** : Historique de conversation
3. **Input** : Champ de saisie + bouton envoyer
4. **Loading** : Animation d'avion pendant le chargement

**Affichage des vols** :
```tsx
// Le backend retourne du HTML formaté
<div dangerouslySetInnerHTML={{ __html: message.content }} />
```

**Gestion des erreurs** :
```typescript
try {
  const response = await fetch(...);
  if (!response.ok) throw new Error('API error');
  // ...
} catch (error) {
  const errorMessage = {
    role: 'assistant',
    content: '❌ Erreur de connexion au serveur'
  };
  setMessages(prev => [...prev, errorMessage]);
}
```

---

## ⚙️ Configuration

### Backend (.env)

**Fichier** : `backend/.env`

```bash
# API Keys
SERPAPI_KEY=your_serpapi_key_here

# Ollama Configuration
OLLAMA_BASE_URL=http://localhost:11434
OLLAMA_MODEL=qwen2.5:1.5b

# Server Configuration
BACKEND_PORT=8000
FRONTEND_URL=http://localhost:5173

# CORS
CORS_ORIGINS=http://localhost:5173,http://localhost:3000
```

### Frontend (.env.local)

**Fichier** : `frontend/.env.local`

```bash
VITE_API_URL=http://localhost:8000
```

### Dependencies

#### Backend (requirements.txt)
```txt
fastapi>=0.100.0
uvicorn[standard]>=0.23.0
pydantic>=2.0.0
python-dotenv>=1.0.0
requests>=2.31.0
beautifulsoup4>=4.12.0
pandas>=2.0.0
ollama>=0.1.0
```

#### Frontend (package.json)
```json
{
  "dependencies": {
    "react": "^18.0.0",
    "react-dom": "^18.0.0"
  },
  "devDependencies": {
    "@vitejs/plugin-react": "^4.0.0",
    "typescript": "^5.0.0",
    "vite": "^5.0.0"
  }
}
```

---

## 🔄 Flux de Données

### Scénario Complet : Recherche de Vol

```mermaid
sequenceDiagram
    participant U as Utilisateur
    participant F as Frontend
    participant M as Main.py
    participant O as Orchestrator
    participant T as ToolRegistry
    participant S as FlightScraper
    participant API as SerpAPI

    U->>F: "Vol Paris New York"
    F->>M: POST /chat
    M->>O: process_message()
    
    alt Ollama disponible
        O->>O: Function calling Ollama
        O->>O: Détecte tool: search_flights
    else Ollama indisponible
        O->>O: Détection heuristique
        O->>O: Extraction codes IATA
    end
    
    O->>T: execute_tool("search_flights", {origin:"CDG", dest:"JFK"})
    T->>S: search_flights("CDG", "JFK", date)
    S->>API: GET /search?engine=google_flights
    API-->>S: JSON flights data
    S-->>T: List[Flight]
    T-->>O: {success: true, data: flights}
    O->>O: Format réponse HTML
    O-->>M: ChatResponse
    M-->>F: JSON response
    F->>F: dangerouslySetInnerHTML
    F-->>U: Affichage vols
```

### Étapes Détaillées

#### 1. Frontend → Backend
```typescript
// Frontend
fetch('http://localhost:8000/chat', {
  method: 'POST',
  body: JSON.stringify({
    message: "Vol Paris New York",
    conversation_history: []
  })
})
```

#### 2. Backend → Orchestrator
```python
# main.py
@app.post("/chat")
async def chat_endpoint(request: ChatRequest):
    result = await orchestrator.process_message(
        request.message,
        request.conversation_history
    )
    return ChatResponse(**result)
```

#### 3. Orchestrator → ToolRegistry
```python
# orchestrator.py
result = await self.tool_registry.execute_tool(
    "search_flights",
    {"origin": "CDG", "destination": "JFK"}
)
```

#### 4. ToolRegistry → FlightScraper
```python
# tools.py
async def _search_flights(self, origin, destination, date=None):
    return self.scraper.search_flights(origin, destination, date)
```

#### 5. FlightScraper → SerpAPI
```python
# flight_scrapper.py
params = {
    "engine": "google_flights",
    "departure_id": "CDG",
    "arrival_id": "JFK",
    "api_key": self.serpapi_key
}
response = requests.get("https://serpapi.com/search", params=params)
```

#### 6. Formatage et Retour
```python
# orchestrator.py
formatted_response = self._build_text_response(result)
# Retourne HTML avec cartes de vols stylisées
```

---

## 🔌 APIs et Intégrations

### SerpAPI (Google Flights)

**URL** : https://serpapi.com  
**Usage** : Recherche de vols temps réel  
**Quota** : 100 recherches/mois (gratuit)

**Configuration** :
```python
# .env
SERPAPI_KEY=your_key_here
```

**Endpoint** :
```
GET https://serpapi.com/search
```

**Paramètres** :
| Paramètre | Type | Description |
|-----------|------|-------------|
| engine | string | "google_flights" |
| departure_id | string | Code IATA départ |
| arrival_id | string | Code IATA arrivée |
| outbound_date | string | Date (YYYY-MM-DD) |
| currency | string | Devise (EUR, USD...) |
| api_key | string | Clé API SerpAPI |

### 🔍 Vérification des Sources de Données

#### Source Prioritaire : SerpAPI (Données Réelles)

L'application utilise **SerpAPI** pour obtenir des données temps réel depuis Google Flights.

**Chargement de la configuration** :
```python
# flight_scrapper.py
from dotenv import load_dotenv
load_dotenv()  # CRITIQUE : Charge le fichier .env

import os
self.serpapi_key = os.getenv("SERPAPI_KEY")
```

**Workflow de requête** :
```python
def search_flights(self, origin: str, destination: str, date: str) -> List[dict]:
    # 1. Tentative SerpAPI (données réelles)
    if self.serpapi_key:
        try:
            return self._search_flights_serpapi(origin, destination, date)
        except Exception as e:
            logger.error(f"SerpAPI error: {e}")
    
    # 2. Fallback simulation (si SerpAPI échoue)
    return self._simulate_flights(origin, destination, date)
```

#### Indicateurs dans l'Application

L'orchestrateur ajoute des indicateurs visuels pour identifier la source :

**Données réelles (SerpAPI)** :
```python
if result.get("source") == "serpapi":
    response += "\n✅ Données réelles Google Flights\n"
```

**Données simulées (Fallback)** :
```python
else:
    response += "\n⚠️ Données simulées (SerpAPI non disponible)\n"
```

#### Tests de Vérification

**1. Tester la configuration SerpAPI** :
```bash
cd backend
python test_serpapi.py
```

**Résultat attendu** :
```json
{
  "status": "success",
  "flights_count": 8,
  "source": "serpapi_google_flights",
  "first_flight": {
    "airline": "JetBlue",
    "flight_number": "B6 1408",
    "price": 808
  }
}
```

**2. Vérifier la source active** :
```bash
cd backend
python test_data_source.py
```

**Sortie attendue** :
```
Clé SerpAPI: ✅ Configurée
Source: serpapi_google_flights
✅ DONNÉES RÉELLES depuis Google Flights
```

#### Différences Observable

| Caractéristique | Données Réelles (SerpAPI) | Données Simulées (Fallback) |
|------------------|---------------------------|---------------------------|
| **Cohérence** | Même vol = même prix | Prix aléatoires à chaque fois |
| **Compagnies** | Réelles (JetBlue, Air France) | Réelles + Low-cost |
| **Prix** | Vrais tarifs Google Flights | Générés (150-900€) |
| **Variations** | Prix change selon demande | Tout change à chaque recherche |
| **Badge** | "✅ Données réelles" | "⚠️ Données simulées" |
| **URL vol** | Google Flights/Skyscanner | URLs génériques |

#### Logs de Débogage

Dans les logs du backend :

**SerpAPI fonctionnel** :
```
INFO: 🌐 Appel SerpAPI: CDG → JFK
INFO: ✅ 8 vols trouvés via SerpAPI
```

**SerpAPI échoué** :
```
ERROR: ❌ SerpAPI error: Invalid API key
WARN: 📋 Utilisation de données simulées
```

#### Dépannage

**Problème : Toujours en mode simulé**

1. Vérifier que `.env` existe :
```bash
cd backend
cat .env  # Doit contenir SERPAPI_KEY=...
```

2. Vérifier que `load_dotenv()` est appelé :
```python
# Vérifier dans flight_scrapper.py
from dotenv import load_dotenv
load_dotenv()  # DOIT être avant os.getenv()
```

3. Vérifier le quota SerpAPI :
   - Dashboard : https://serpapi.com/dashboard
   - Limite gratuite : 100 recherches/mois

4. Tester manuellement :
```python
import os
from dotenv import load_dotenv

load_dotenv()
print(os.getenv("SERPAPI_KEY"))  # Doit afficher la clé
```

**Problème : Erreur API**

```python
# Logs typiques
ERROR: SerpAPI returned error: {'error': 'Invalid API key'}
```

Solutions :
- Vérifier que la clé API est valide sur https://serpapi.com/dashboard
- Vérifier qu'il reste des recherches disponibles
- Attendre 1 mois pour reset du quota (gratuit)

---

### OurAirports

**URL** : https://ourairports.com/data/airports.csv  
**Usage** : Informations aéroports  
**Quota** : Illimité (dataset public)

**Format CSV** :
```csv
id,ident,type,name,latitude_deg,longitude_deg,iata_code,municipality,iso_country
6523,LFPG,large_airport,Charles de Gaulle,49.012798,2.55,CDG,Paris,FR
```

### Ollama (IA Locale)

**URL** : http://localhost:11434  
**Usage** : Traitement langage naturel  
**Modèle** : qwen2.5:1.5b

**Installation** :
```bash
# Installer Ollama
curl -fsSL https://ollama.ai/install.sh | sh

# Pull le modèle
ollama pull qwen2.5:1.5b

# Lancer le serveur
ollama serve
```

**API** :
```python
import ollama

response = ollama.chat(
    model="qwen2.5:1.5b",
    messages=[
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": user_message}
    ],
    tools=tools_definition
)
```

---

## 🚀 Déploiement

### Développement Local

**Backend** :
```bash
cd backend
pip install -r requirements.txt
uvicorn app.main:app --reload
# http://localhost:8000
```

**Frontend** :
```bash
cd frontend
npm install
npm run dev
# http://localhost:5173
```

**Ollama** :
```bash
ollama serve
# http://localhost:11434
```

### Production avec Docker

**Backend Dockerfile** :
```dockerfile
FROM python:3.11-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY . .
EXPOSE 8000
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
```

**docker-compose.yml** :
```yaml
version: '3.8'
services:
  backend:
    build: ./backend
    ports:
      - "8000:8000"
    env_file:
      - ./backend/.env
  
  frontend:
    build: ./frontend
    ports:
      - "5173:5173"
    depends_on:
      - backend
```

**Lancer** :
```bash
docker-compose up -d
```

### Production Cloud

**Backend** : VPS (DigitalOcean, AWS EC2)
```bash
# Sur le serveur
git clone repo
cd backend
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --host 0.0.0.0 --port 8000
```

**Frontend** : Vercel/Netlify
```bash
cd frontend
npm run build
# Deploy le dossier dist/
```

---

## 📊 Métriques et Performance

### Temps de Réponse

| Opération | Temps | Détails |
|-----------|-------|---------|
| API totale | ~1.5s | De la requête à la réponse |
| SerpAPI | ~2s | Appel externe Google Flights |
| Ollama | ~0.5s | Traitement local |
| Frontend | ~100ms | Rendu React |

### Optimisations

**Backend** :
- ✅ Requêtes asynchrones (FastAPI)
- ✅ Cache dataset aéroports en mémoire
- ✅ Timeout SerpAPI : 15s
- 🔄 Cache Redis (à implémenter)

**Frontend** :
- ✅ Build optimisé Vite
- ✅ Lazy loading images
- ✅ Debounce sur input
- 🔄 Service Worker (à implémenter)

---

## 🔒 Sécurité

### Protection des Données

1. **API Keys** : Stockées dans `.env` (jamais commité)
2. **CORS** : Limité aux domaines autorisés
3. **Validation** : Pydantic pour tous les inputs
4. **Rate Limiting** : À implémenter (recommandé)

### Gestion des Erreurs

```python
try:
    result = tool_function(**parameters)
    return {"success": True, "data": result}
except ValueError as e:
    return {"success": False, "error": f"Invalid input: {e}"}
except Exception as e:
    logger.error(f"Tool error: {e}")
    return {"success": False, "error": "Internal error"}
```

---

## 📝 Standards de Code

### Python (Backend)

**Style** : PEP 8

```python
# ✅ Bon
def search_flights(origin: str, destination: str) -> List[Flight]:
    """Docstring claire."""
    if not origin:
        raise ValueError("Origin required")
    return scraper.search(origin, destination)

# ❌ Mauvais
def searchFlights(o,d):
    return scraper.search(o,d)
```

**Linting** :
```bash
black backend/app
flake8 backend/app
mypy backend/app
```

### TypeScript (Frontend)

**Style** : ESLint + Prettier

```typescript
// ✅ Bon
interface Flight {
  flightNumber: string;
  airline: string;
}

const searchFlights = async (query: string): Promise<Flight[]> => {
  // ...
};

// ❌ Mauvais
const searchFlights = async (q) => {
  // ...
};
```

---

## 🧪 Tests

### Backend (pytest)

```python
def test_search_flights():
    registry = ToolRegistry()
    result = await registry.execute_tool(
        "search_flights",
        {"origin": "CDG", "destination": "JFK"}
    )
    assert result["success"] == True
    assert len(result["data"]["flights"]) > 0
```

### Frontend (Vitest)

```typescript
describe('App', () => {
  it('renders chat interface', () => {
    render(<App />);
    expect(screen.getByPlaceholderText(/votre message/i)).toBeInTheDocument();
  });
});
```

---

## 📚 Ressources Additionnelles

**Documentation complète** : Voir dossier `docs/`
- [ARCHITECTURE.md](docs/ARCHITECTURE.md)
- [API.md](docs/API.md)
- [DEPLOYMENT.md](docs/DEPLOYMENT.md)
- [TROUBLESHOOTING.md](docs/TROUBLESHOOTING.md)

**APIs externes** :
- SerpAPI : https://serpapi.com
- OurAirports : https://ourairports.com
- Ollama : https://ollama.ai

---

*Documentation technique générée le 15 janvier 2026*  
*Version 1.0.0*