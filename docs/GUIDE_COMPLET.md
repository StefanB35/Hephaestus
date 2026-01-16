# 🛫 HEPHAESTUS AIRPORT - DOCUMENTATION COMPLÈTE

> **Date de mise à jour :** 15 janvier 2026  
> **Version :** 1.0.0  
> **Architecture :** SerpAPI + Ollama IA

---

## 📋 Vue d'ensemble

**Hephaestus Airport** est une application intelligente de recherche de vols utilisant **SerpAPI** pour accéder aux données Google Flights et **Ollama** pour l'intelligence artificielle conversationnelle.

### 🎯 Fonctionnalités principales

- 🤖 **Assistant IA conversationnel** avec détection automatique des intentions
- ✈️ **Recherche de vols** via Google Flights (SerpAPI)
- 📊 **Informations aéroports** avec dataset OurAirports
- 🔍 **Statut des vols** en temps réel
- 💬 **Interface chat moderne** React + TypeScript
- 🌐 **API REST** complète avec FastAPI

---

## 🏗️ Architecture technique

### Stack technologique

```
┌─────────────────────────────────────────────┐
│           FRONTEND (React + Vite)           │
│  - Interface chat conversationnelle         │
│  - React 18 + TypeScript                    │
│  - Vite pour build rapide                   │
└──────────────────┬──────────────────────────┘
                   │ HTTP/REST
┌──────────────────▼──────────────────────────┐
│          BACKEND (FastAPI Python)           │
│  - Orchestrateur MCP (IA + Outils)          │
│  - Ollama pour traitement langage naturel   │
│  - FlightScraper pour recherche vols        │
└──────────────────┬──────────────────────────┘
                   │
        ┌──────────┴──────────┐
        │                     │
┌───────▼────────┐   ┌────────▼──────────┐
│   SerpAPI      │   │   OurAirports     │
│ Google Flights │   │   Dataset CSV     │
└────────────────┘   └───────────────────┘
```

### Structure des dossiers

```
hephaestus-airport/
├── backend/                    # API Python FastAPI
│   ├── app/
│   │   ├── main.py            # Point d'entrée FastAPI
│   │   ├── models.py          # Modèles Pydantic
│   │   ├── mcp/               # Orchestrateur MCP
│   │   │   ├── orchestrator.py  # Logique IA
│   │   │   └── tools.py          # Registre outils
│   │   └── scrapping/         # Scraping vols
│   │       └── flight_scrapper.py
│   ├── requirements.txt       # Dépendances Python
│   └── .env                   # Configuration
│
├── frontend/                   # Interface React
│   ├── src/
│   │   ├── App.tsx            # Composant principal
│   │   ├── main.tsx           # Point d'entrée
│   │   └── assets/            # Images, logos
│   ├── package.json           # Dépendances Node
│   └── vite.config.ts         # Config Vite
│
└── docs/                       # Documentation
    └── documentation.md        # Ce fichier
```

---

## ⚙️ Installation et configuration

### 1. Prérequis système

- **Python 3.11+** avec pip
- **Node.js 18+** avec npm
- **Ollama** (optionnel, pour IA locale)
- **Clé SerpAPI** (gratuit : 100 recherches/mois)

### 2. Installation Ollama (optionnel)

```bash
# Télécharger depuis https://ollama.com
ollama pull qwen2.5:1.5b

# Vérifier l'installation
ollama list
```

### 3. Configuration backend

#### Créer le fichier `.env`

```bash
cd backend
```

Créer `backend/.env` :

```env
# IA Ollama (optionnel)
OLLAMA_HOST=http://localhost:11434
OLLAMA_MODEL=qwen2.5:1.5b

# Backend FastAPI
BACKEND_HOST=0.0.0.0
BACKEND_PORT=8000

# Frontend (CORS)
FRONTEND_URL=http://localhost:5173

# SerpAPI (OBLIGATOIRE)
SERPAPI_KEY=votre_cle_serpapi_ici

# Scraping
SCRAPING_TIMEOUT=10
USER_AGENT=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36
```

#### Obtenir une clé SerpAPI

1. Aller sur https://serpapi.com
2. Créer un compte gratuit
3. Copier la clé API
4. Coller dans `SERPAPI_KEY` du fichier `.env`

#### Installer les dépendances

```bash
# Installation dépendances Python
pip install -r requirements.txt
```

### 4. Configuration frontend

```bash
cd frontend

# Installation dépendances Node.js
npm install
```

Créer `frontend/.env.local` (optionnel) :

```env
VITE_API_URL=http://localhost:8000
```

---

## 🚀 Lancement de l'application

### Méthode 1 : Lancement manuel (développement)

#### Terminal 1 - Backend

```bash
cd backend
python -m uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

Backend accessible sur : **http://localhost:8000**

#### Terminal 2 - Frontend

```bash
cd frontend
npm run dev
```

Frontend accessible sur : **http://localhost:5173**

### Méthode 2 : Lancement automatique (PowerShell)

Créer `start.ps1` à la racine :

```powershell
# Lancer backend en arrière-plan
Start-Process powershell -ArgumentList "-Command cd backend; python -m uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload"

# Attendre 3 secondes
Start-Sleep -Seconds 3

# Lancer frontend
cd frontend
npm run dev
```

Puis exécuter :

```bash
.\start.ps1
```

---

## 📡 API Endpoints

### Vue d'ensemble

| Méthode | Endpoint | Description |
|---------|----------|-------------|
| GET | `/` | Informations API |
| GET | `/health` | Vérification santé |
| POST | `/chat` | Chat conversationnel |

### Détails des endpoints

#### `GET /`

**Description :** Informations générales sur l'API

**Réponse :**
```json
{
  "message": "Hephaestus Airport API",
  "status": "running",
  "model": "qwen2.5:1.5b",
  "tools_available": ["search_flights", "get_flight_status", "get_airport_info"]
}
```

#### `GET /health`

**Description :** Vérification de santé du service

**Réponse :**
```json
{
  "status": "healthy",
  "ollama_available": true,
  "serpapi_configured": true
}
```

#### `POST /chat`

**Description :** Envoyer un message à l'assistant IA

**Request Body :**
```json
{
  "message": "Vols Paris New York demain",
  "conversation_history": [
    {
      "role": "user",
      "content": "Bonjour"
    },
    {
      "role": "assistant",
      "content": "Bonjour! Comment puis-je vous aider?"
    }
  ]
}
```

**Response :**
```json
{
  "response": "J'ai trouvé 15 vols de Paris (CDG) vers New York (JFK) pour demain...",
  "tool_used": "search_flights",
  "data": {
    "flights": [
      {
        "flight_number": "AF007",
        "airline": "Air France",
        "departure": "CDG",
        "arrival": "JFK",
        "departure_time": "14:30",
        "arrival_time": "17:45",
        "price": 524.99,
        "duration": "8h15m"
      }
    ],
    "count": 15,
    "source": "serpapi_google_flights"
  },
  "sources": ["https://www.google.com/travel/flights"]
}
```

---

## 🛠️ Outils disponibles

L'orchestrateur MCP dispose de 3 outils principaux :

### 1. `search_flights`

**Description :** Recherche de vols via Google Flights (SerpAPI)

**Paramètres :**
- `origin` (requis) : Code IATA départ (ex: CDG, JFK)
- `destination` (requis) : Code IATA arrivée (ex: LHR, NRT)
- `date` (optionnel) : Date YYYY-MM-DD (défaut: demain)

**Exemple d'utilisation :**
```json
{
  "tool_name": "search_flights",
  "parameters": {
    "origin": "CDG",
    "destination": "JFK",
    "date": "2026-01-20"
  }
}
```

### 2. `get_flight_status`

**Description :** Statut d'un vol en temps réel

**Paramètres :**
- `flight_number` (requis) : Numéro de vol (ex: AF1234)

**Exemple d'utilisation :**
```json
{
  "tool_name": "get_flight_status",
  "parameters": {
    "flight_number": "AF123"
  }
}
```

### 3. `get_airport_info`

**Description :** Informations détaillées sur un aéroport

**Paramètres :**
- `airport_code` (requis) : Code IATA (ex: CDG, JFK)

**Exemple d'utilisation :**
```json
{
  "tool_name": "get_airport_info",
  "parameters": {
    "airport_code": "CDG"
  }
}
```

---

## 🤖 Intelligence artificielle

### Ollama (optionnel)

**Modèle par défaut :** `qwen2.5:1.5b`

**Fonctionnalités :**
- Compréhension du langage naturel
- Détection automatique des codes IATA
- Extraction des intentions utilisateur
- Génération de réponses contextuelles

**Mode dégradé :** Si Ollama n'est pas disponible, l'application utilise un mode heuristique avec détection de patterns et mots-clés.

### Détection automatique

L'orchestrateur détecte automatiquement :
- **Codes IATA** : CDG, JFK, LHR, etc.
- **Villes** : Paris → CDG, New York → JFK
- **Intentions** : vol, statut, aéroport, info
- **Dates** : demain, aujourd'hui, 20/01/2026

---

## 💬 Exemples d'utilisation

### Via l'interface web

1. Ouvrir http://localhost:5173
2. Taper dans le chat :

**Recherche de vols :**
- "Vols Paris New York demain"
- "Je cherche un vol CDG vers JFK"
- "Avions pour Londres depuis Paris"

**Statut de vol :**
- "Statut vol AF123"
- "Où est le vol BA456"
- "Retard AF007"

**Informations aéroport :**
- "Info aéroport CDG"
- "Horaires Charles de Gaulle"
- "Terminaux JFK"

### Via cURL (API directe)

```bash
curl -X POST http://localhost:8000/chat \
  -H "Content-Type: application/json" \
  -d '{
    "message": "Vols Paris New York demain",
    "conversation_history": []
  }'
```

---

## 🔍 Codes aéroports IATA

### Principaux aéroports

| Code | Aéroport | Ville | Pays |
|------|----------|-------|------|
| CDG | Charles de Gaulle | Paris | France |
| ORY | Orly | Paris | France |
| LHR | Heathrow | Londres | UK |
| JFK | John F. Kennedy | New York | USA |
| LAX | Los Angeles International | Los Angeles | USA |
| DXB | Dubai International | Dubai | UAE |
| NRT | Narita | Tokyo | Japon |
| FRA | Frankfurt am Main | Frankfurt | Allemagne |
| AMS | Amsterdam Schiphol | Amsterdam | Pays-Bas |
| MAD | Madrid-Barajas | Madrid | Espagne |

**Référence complète :** https://www.iata.org/en/publications/directories/code-search/

---

## 🔧 Configuration avancée

### Variables d'environnement backend

```env
# IA Ollama
OLLAMA_HOST=http://localhost:11434      # URL serveur Ollama
OLLAMA_MODEL=qwen2.5:1.5b              # Modèle IA à utiliser

# Backend
BACKEND_HOST=0.0.0.0                   # Host serveur (0.0.0.0 = toutes interfaces)
BACKEND_PORT=8000                      # Port d'écoute

# Frontend
FRONTEND_URL=http://localhost:5173     # URL frontend pour CORS

# SerpAPI
SERPAPI_KEY=your_key_here              # Clé API SerpAPI (OBLIGATOIRE)

# Scraping
SCRAPING_TIMEOUT=10                    # Timeout requêtes HTTP (secondes)
USER_AGENT=Mozilla/5.0...              # User-Agent HTTP
```

### Modèles Ollama alternatifs

```bash
# Modèles recommandés par taille

# Petit (< 1GB RAM)
ollama pull qwen2.5:1.5b              # Défaut, rapide

# Moyen (2-4GB RAM)
ollama pull llama3.2:latest           # Plus précis
ollama pull mistral:7b                # Excellent français

# Grand (8GB+ RAM)
ollama pull llama3.1:8b               # Très performant
```

Modifier dans `.env` :
```env
OLLAMA_MODEL=llama3.2:latest
```

---

## 🐛 Débogage et logs

### Logs backend

Le backend affiche des logs détaillés dans le terminal :

```
🔍 Recherche de vols: CDG → JFK
✅ 15 vols trouvés via SerpAPI
💭 Analyse de la requête: 'Vols Paris New York'
🔧 Utilisation de l'outil: search_flights
✅ Outil exécuté avec succès
```

**Légende des émojis :**
- 🔍 Recherche en cours
- ✅ Succès
- ❌ Erreur
- ⚠️ Avertissement
- 💭 Traitement IA
- 🔧 Exécution outil
- 📡 Requête API

### Problèmes courants

#### 1. Erreur "SerpAPI key not configured"

**Solution :** Vérifier que `SERPAPI_KEY` est défini dans `backend/.env`

```bash
grep SERPAPI_KEY backend/.env
```

#### 2. Backend ne démarre pas

**Solution :** Vérifier les dépendances Python

```bash
cd backend
pip install -r requirements.txt
```

#### 3. Frontend ne se connecte pas

**Solution :** Vérifier que le backend tourne sur le bon port

```bash
curl http://localhost:8000/health
```

#### 4. Ollama non disponible

**Message :** `Ollama indisponible - utilisation du mode heuristique`

**Solution :** L'application fonctionne en mode dégradé. Pour activer Ollama :

```bash
ollama serve
ollama pull qwen2.5:1.5b
```

#### 5. CORS Error

**Solution :** Vérifier `FRONTEND_URL` dans `backend/.env`

```env
FRONTEND_URL=http://localhost:5173
```

---

## 📊 Limites et quotas

### SerpAPI (gratuit)

- **100 recherches/mois** gratuites
- Au-delà : 50$/mois pour 5000 recherches
- Monitoring : https://serpapi.com/dashboard

### OurAirports

- **Dataset public gratuit** (CSV)
- Mise à jour quotidienne
- Aucune limite de requêtes

### Ollama

- **Gratuit et illimité**
- Exécution locale (pas de réseau)
- Performances dépendent du matériel

---

## 🚀 Déploiement production

### Option 1 : Docker (recommandé)

**Créer `Dockerfile` backend :**

```dockerfile
FROM python:3.11-slim

WORKDIR /app
COPY backend/ .
RUN pip install -r requirements.txt

EXPOSE 8000
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
```

**Créer `docker-compose.yml` :**

```yaml
version: '3.8'

services:
  backend:
    build: .
    ports:
      - "8000:8000"
    environment:
      - SERPAPI_KEY=${SERPAPI_KEY}
      - OLLAMA_HOST=http://ollama:11434
    depends_on:
      - ollama
      
  ollama:
    image: ollama/ollama
    ports:
      - "11434:11434"
      
  frontend:
    build: ./frontend
    ports:
      - "80:80"
    depends_on:
      - backend
```

**Lancer :**

```bash
docker-compose up -d
```

### Option 2 : Serveur Linux

```bash
# Backend avec systemd
sudo nano /etc/systemd/system/hephaestus-backend.service
```

```ini
[Unit]
Description=Hephaestus Airport Backend
After=network.target

[Service]
Type=simple
User=www-data
WorkingDirectory=/var/www/hephaestus/backend
Environment="PATH=/var/www/hephaestus/venv/bin"
ExecStart=/var/www/hephaestus/venv/bin/uvicorn app.main:app --host 0.0.0.0 --port 8000

[Install]
WantedBy=multi-user.target
```

```bash
sudo systemctl enable hephaestus-backend
sudo systemctl start hephaestus-backend
```

**Frontend avec nginx :**

```bash
cd frontend
npm run build

sudo cp -r dist/* /var/www/html/hephaestus/
```

Configurer nginx (`/etc/nginx/sites-available/hephaestus`) :

```nginx
server {
    listen 80;
    server_name hephaestus.example.com;
    
    location / {
        root /var/www/html/hephaestus;
        try_files $uri $uri/ /index.html;
    }
    
    location /api {
        proxy_pass http://localhost:8000;
        proxy_set_header Host $host;
    }
}
```

---

## 📈 Monitoring et métriques

### Endpoints de monitoring

```bash
# Santé application
curl http://localhost:8000/health

# Informations système
curl http://localhost:8000/
```

### Métriques importantes

- **Temps de réponse API** : < 2 secondes
- **Taux de succès SerpAPI** : > 95%
- **Disponibilité backend** : > 99%
- **Nombre de requêtes/jour** : Surveiller quota SerpAPI

### Logs structurés

Les logs backend incluent :
- Timestamp
- Niveau (INFO, WARNING, ERROR)
- Message descriptif
- Données contextuelles

---

## 🔐 Sécurité

### Bonnes pratiques appliquées

✅ **Variables d'environnement** pour secrets  
✅ **CORS configuré** pour frontend autorisé uniquement  
✅ **Validation Pydantic** côté serveur  
✅ **Timeouts** sur toutes les requêtes externes  
✅ **User-Agent** personnalisé pour scraping  

### Recommandations production

- 🔒 Utiliser HTTPS (certificat SSL/TLS)
- 🔑 Rotation régulière des clés API
- 🛡️ Firewall pour limiter accès backend
- 📝 Logs d'audit pour traçabilité
- 🚫 Rate limiting pour prévenir abus

---

## 📚 Ressources et liens

### Documentation externe

- **SerpAPI** : https://serpapi.com/search-api
- **Ollama** : https://ollama.com/library
- **FastAPI** : https://fastapi.tiangolo.com
- **React** : https://react.dev
- **Codes IATA** : https://www.iata.org/en/publications/directories/code-search/

### Support et communauté

- **Issues GitHub** : Pour rapporter bugs
- **Discussions** : Pour questions générales
- **Pull Requests** : Contributions bienvenues

---

## 📝 Changelog

### Version 1.0.0 (15/01/2026)

**Nouveautés :**
- ✨ Interface chat conversationnelle
- ✨ Recherche vols via SerpAPI
- ✨ Intégration Ollama IA
- ✨ Mode heuristique sans IA
- ✨ Dataset OurAirports intégré

**Fonctionnalités :**
- 🔍 Recherche de vols multi-critères
- 📊 Informations aéroports détaillées
- ✈️ Statut vols temps réel
- 💬 Conversation naturelle
- 🎯 Détection automatique IATA

---

## 📄 Licence

**Hephaestus Airport** © 2026  
Projet développé pour Epitech

---

*Documentation complète - Mise à jour 15 janvier 2026*  
*Pour toute question : contact@hephaestus-airport.fr*