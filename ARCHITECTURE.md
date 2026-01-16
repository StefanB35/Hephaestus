# 🏗️ ARCHITECTURE - HEPHAESTUS AIRPORT

## Vue d'ensemble

Hephaestus Airport est une application web de chatbot conversationnel spécialisée dans le transport aérien. Elle combine une **API backend FastAPI** avec un **frontend React** et un **système d'orchestration MCP** pour l'interaction avec une IA (Ollama).

```
┌─────────────────────────────────────────────────────────────┐
│                        FRONTEND (React)                      │
│                    (port 5173 - Vite/TypeScript)            │
└──────────────────────────┬──────────────────────────────────┘
                           │ HTTP REST API
                           ▼
┌─────────────────────────────────────────────────────────────┐
│                   BACKEND (FastAPI)                          │
│                 (port 8000 - Python)                         │
│  ┌────────────────────────────────────────────────────────┐ │
│  │           MCPOrchestrator                              │ │
│  │  - Analyse des messages                                │ │
│  │  - Détection d'intentions                              │ │
│  │  - Extraction de codes IATA                            │ │
│  │  - Appel aux outils (search_flights, etc.)             │ │
│  │  - Communication avec Ollama                           │ │
│  └────────────────────────────────────────────────────────┘ │
│  ┌────────────────────────────────────────────────────────┐ │
│  │           ToolRegistry                                 │ │
│  │  - search_flights                                      │ │
│  │  - get_flight_status                                   │ │
│  │  - get_airport_info                                    │ │
│  │  - compare_prices                                      │ │
│  └────────────────────────────────────────────────────────┘ │
│  ┌────────────────────────────────────────────────────────┐ │
│  │          FlightScraper                                 │ │
│  │  - Scraping Google Flights                             │ │
│  │  - API Kiwi/Skypicker                                  │ │
│  │  - Données simulées (fallback)                         │ │
│  └────────────────────────────────────────────────────────┘ │
└─────────────────────────────────────────────────────────────┘
                           │
                           ▼
          ┌────────────────────────────────┐
          │      Ollama (Modèle IA)        │
          │  (qwen2.5:1.5b par défaut)     │
          │  - Function Calling            │
          │  - Fallback Heuristique        │
          └────────────────────────────────┘
```

## 📦 Structure des dossiers

```
hephaestus-airport/
│
├── backend/                          # API Backend (FastAPI)
│   ├── app/
│   │   ├── __init__.py              # Package marker
│   │   ├── main.py                  # 🔑 Application FastAPI principale
│   │   ├── models.py                # 🔑 Modèles Pydantic (validation données)
│   │   ├── mcp/                     # Model Context Protocol
│   │   │   ├── orchestrator.py      # 🔑 Orchestrateur MCP (cœur du système)
│   │   │   ├── tools.py             # 🔑 Registre des outils
│   │   │   └── __init__.py
│   │   ├── scrapping/               # Web scraping
│   │   │   ├── flight_scrapper.py   # 🔑 Scraper de vols
│   │   │   └── __init__.py
│   │   └── __pycache__/
│   ├── test_*.py                    # Tests unitaires
│   ├── requirements.txt             # Dépendances Python
│   ├── .env                         # Variables d'environnement
│   └── venv/                        # Environnement virtuel
│
├── frontend/                        # Application Frontend (React)
│   ├── src/
│   │   ├── main.tsx                 # Point d'entrée React
│   │   ├── App.tsx                  # Composant racine
│   │   ├── index.css                # Styles globaux
│   │   └── assets/                  # Images et ressources
│   ├── public/                      # Fichiers statiques
│   ├── package.json                 # Dépendances NPM
│   ├── vite.config.ts               # Configuration Vite
│   ├── tsconfig.json                # Configuration TypeScript
│   └── .env.local                   # Configuration locale
│
├── docs/
│   └── documentation.md             # Documentation API
│
└── README.md                        # Guide de démarrage
```

## 🔑 Composants clés

### 1. **main.py** - Application FastAPI
- **Responsabilité**: Configuration de l'API et définition des routes
- **Routes principales**:
  - `GET /` - Vérification de l'état
  - `GET /health` - Health check (Ollama disponible?)
  - `POST /chat` - 🌟 Endpoint principal du chatbot
  - `GET /tools` - Liste des outils disponibles
  - `GET /models` - Liste des modèles Ollama

### 2. **MCPOrchestrator** (orchestrator.py) - 🌟 Cœur du système
- **Responsabilité**: Orchestration de l'interaction entre l'utilisateur et les outils
- **Fonctionnalités principales**:
  - Détection d'intentions (heuristique + IA)
  - Extraction de codes IATA (CDG, JFK, etc.)
  - Function calling avec Ollama
  - Mode fallback si Ollama indisponible
  - Formatting automatique des réponses
- **Flux**:
  1. Reçoit le message utilisateur
  2. Tente le function calling avec Ollama
  3. Si échec, utilise la détection heuristique
  4. Exécute l'outil approprié
  5. Formate et retourne la réponse

### 3. **ToolRegistry** (tools.py) - Gestion des outils
- **Responsabilité**: Enregistrement et exécution des outils
- **Outils disponibles**:
  - `search_flights` - Recherche de vols
  - `get_flight_status` - Statut d'un vol en temps réel
  - `get_airport_info` - Informations d'aéroport
  - `compare_prices` - Comparaison de prix
- **Format**: Compatible OpenAI/Ollama function calling

### 4. **FlightScraper** (flight_scrapper.py) - Extraction de données
- **Responsabilité**: Récupération des données sur les vols
- **Sources**:
  - Google Flights (Selenium)
  - API Kiwi/Skypicker (requêtes HTTP)
  - Données simulées (fallback robustesse)
- **Technos**: BeautifulSoup, Selenium, requests

### 5. **Modèles Pydantic** (models.py) - Validation
- `ChatRequest/ChatResponse` - Structure chat
- `Flight` - Détails d'un vol
- `Airport` - Informations d'aéroport
- `ToolCall/ToolResult` - Appels d'outils

## 🔄 Flux de conversation

```
Utilisateur tape un message
        ↓
FastAPI reçoit la requête (POST /chat)
        ↓
MCPOrchestrator.process_message()
        ↓
        ├─→ Ollama disponible?
        │   ├─ OUI: Tentative function calling natif
        │   │   ├─ L'IA décide d'utiliser un outil?
        │   │   │   ├─ OUI: Exécuter l'outil
        │   │   │   └─ NON: Mode heuristique
        │   │   └─ Fallback JSON parsing si function calling échoue
        │   │
        │   └─ NON: Mode heuristique direct
        │
        ├─→ Détection heuristique:
        │   ├─ Extraction codes IATA (normalization + stop words)
        │   ├─ Détection d'intentions (mots-clés)
        │   ├─ Correspondance approximative de villes
        │   └─ Décision d'outil
        │
        ├─→ Exécution de l'outil:
        │   ├─ ToolRegistry.execute_tool()
        │   ├─ FlightScraper.search_flights()
        │   └─ Récupération des données
        │
        └─→ Formatage de la réponse:
            ├─ Conversion codes IATA → noms complets
            ├─ Construction texte lisible
            └─ Retour au frontend
```

## 🛠️ Technologies utilisées

### Backend
- **FastAPI** - Framework web asynchrone
- **Pydantic** - Validation de données
- **Ollama** - Modèles LLM locaux (Qwen 2.5)
- **BeautifulSoup** - Scraping HTML
- **Selenium** - Scraping JavaScript-heavy
- **requests** - Requêtes HTTP
- **python-dotenv** - Gestion env vars

### Frontend
- **React 18** - Framework UI
- **TypeScript** - Typage statique
- **Vite** - Bundler moderne
- **Axios/Fetch** - Communication avec l'API

### Déploiement
- **Docker** - Containerisation (optionnel)
- **Uvicorn** - ASGI server
- **Nginx** - Reverse proxy (optionnel)

## 📊 Base de données des villes

Le système gère une base de donnéescompréhensive de plus de 200 villes/aéroports:
- **France**: Paris, Lyon, Marseille, Nice, Toulouse, etc.
- **Europe**: Londres, Madrid, Berlin, Amsterdam, Rome, etc.
- **Americas**: New York, Los Angeles, Toronto, Mexico, etc.
- **Asie**: Tokyo, Hong Kong, Singapour, Bangkok, Dubaï, etc.
- **Afrique & Océanie**: Sydney, Johannesburg, Nairobi, etc.

Chaque ville est mappée à son code IATA (ISO 4217):
```
'paris' → 'CDG'
'tokyo' → 'NRT'
'new york' → 'JFK'
```

## 🔐 Sécurité & Robustesse

1. **Validation des données** via Pydantic
2. **CORS configuré** pour le frontend
3. **Gestion des erreurs** gracieuse
4. **Fallback heuristique** si Ollama indisponible
5. **Normalisation** des entrées utilisateur
6. **Timeout** sur les scraping longs
7. **User-Agent** pour éviter blocage bots

## 🚀 Démarrage du projet

### Backend
```bash
# Installer les dépendances
pip install -r requirements.txt

# Démarrer Ollama
ollama pull qwen2.5:1.5b
ollama serve

# Dans un autre terminal, démarrer le serveur
python -m uvicorn app.main:app --reload
```

### Frontend
```bash
# Installer les dépendances
npm install

# Démarrer le serveur Vite
npm run dev
```

## 📝 Variables d'environnement

```bash
# Backend (.env)
OLLAMA_MODEL=qwen2.5:1.5b
BACKEND_HOST=0.0.0.0
BACKEND_PORT=8000
FRONTEND_URL=http://localhost:5173
SCRAPER_HEADLESS=0

# Frontend (.env.local)
VITE_API_URL=http://localhost:8000
```

## 🎯 Améliorations futures

- [ ] Support de multiples modèles IA
- [ ] Cache des résultats
- [ ] Authentification utilisateur
- [ ] Historique persistant
- [ ] Support des réservations
- [ ] Notifications en temps réel
- [ ] Tests unitaires complètement couverts
- [ ] Documentation OpenAPI interactive
