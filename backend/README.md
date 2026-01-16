# 🖥️ Backend - Hephaestus Airport

Backend FastAPI pour l'application Hephaestus Airport.

---

## 🚀 Démarrage Rapide

```bash
# Installation
pip install -r requirements.txt

# Configuration
cp .env.example .env
# Éditer .env et ajouter votre SERPAPI_KEY

# Lancement
uvicorn app.main:app --reload

# Accès
http://localhost:8000
```

---

## 📁 Structure

```
app/
├── main.py              # Point d'entrée FastAPI
├── models.py            # Modèles Pydantic
├── mcp/
│   ├── orchestrator.py  # Orchestrateur IA
│   └── tools.py         # Registre outils MCP
└── scrapping/
    └── flight_scrapper.py  # Intégration SerpAPI
```

---

## ⚙️ Configuration

### Variables d'environnement (.env)

```bash
# API Keys
SERPAPI_KEY=your_key_here

# Ollama (optionnel)
OLLAMA_BASE_URL=http://localhost:11434
OLLAMA_MODEL=qwen2.5:1.5b

# Server
BACKEND_PORT=8000

# CORS
CORS_ORIGINS=http://localhost:5173
```

---

## 📍 Endpoints

| Endpoint | Méthode | Description |
|----------|---------|-------------|
| `/` | GET | Page d'accueil |
| `/health` | GET | Health check |
| `/chat` | POST | Traiter message utilisateur |

**Documentation interactive** : http://localhost:8000/docs

---

## 🛠️ Développement

### Installation dev

```bash
# Créer venv
python -m venv venv
source venv/bin/activate  # Linux/Mac
.\venv\Scripts\activate   # Windows

# Installer dépendances
pip install -r requirements.txt

# Lancer
uvicorn app.main:app --reload --log-level debug
```

### Tests

```bash
# Tests unitaires
pytest

# Avec coverage
pytest --cov=app tests/

# Linting
black app/
flake8 app/
mypy app/
```

---

## 🐳 Docker

```bash
# Build
docker build -t hephaestus-backend .

# Run
docker run -p 8000:8000 --env-file .env hephaestus-backend

# Docker Compose
docker-compose up -d
```

---

## 📚 Documentation

Voir [docs/](../docs/) pour la documentation complète :
- [ARCHITECTURE.md](../docs/ARCHITECTURE.md) - Architecture backend
- [API.md](../docs/API.md) - Documentation API
- [DEPLOYMENT.md](../docs/DEPLOYMENT.md) - Déploiement

---

## 🔧 Outils MCP

### search_flights

```python
{
  "origin": "CDG",
  "destination": "JFK",
  "date": "2026-01-20"
}
```

### get_flight_status

```python
{
  "flight_number": "AF007"
}
```

### get_airport_info

```python
{
  "airport_code": "CDG"
}
```

---

## 🐛 Dépannage

### Port déjà utilisé

```bash
# Trouver le processus
lsof -i :8000  # Linux/Mac
netstat -ano | findstr :8000  # Windows

# Tuer
kill -9 <PID>  # Linux/Mac
taskkill /PID <PID> /F  # Windows
```

### ModuleNotFoundError

```bash
pip install -r requirements.txt
```

### SerpAPI error

Vérifier que `SERPAPI_KEY` est correctement configurée dans `.env`

---

## 📝 Licence

MIT