# 🚀 Hephaestus Airport

**Assistant conversationnel de recherche de vols propulsé par IA**

Recherchez des vols en langage naturel, sans formulaires compliqués !

```
User: "Vol Paris New York demain"
Assistant: [Affiche les vols disponibles avec prix et horaires]
```

---

## 🎯 Démarrage Rapide

### 1. **Lancer tout le projet** ⚡

```powershell
.\start.ps1
```

Ce script lance automatiquement :
- ✅ Backend (FastAPI) sur http://localhost:8000
- ✅ Frontend (React) sur http://localhost:5173
- ✅ Ollama (IA locale) sur http://localhost:11434

### 2. **Arrêter tout le projet** 🛑

```powershell
.\stop.ps1
```

---

## 📋 Prérequis

Avant d'utiliser `start.ps1`, installez :

### 1. Python 3.11+
```powershell
python --version  # Vérifier l'installation
```

### 2. Node.js 18+
```powershell
node --version  # Vérifier l'installation
```

### 3. Ollama
```powershell
# Windows : Télécharger depuis https://ollama.ai
# Puis installer le modèle :
ollama pull qwen2.5:1.5b
```

### 4. Configuration initiale

#### Backend
```powershell
cd backend
python -m venv venv
.\venv\Scripts\activate
pip install -r requirements.txt
```

Créer le fichier `.env` :
```bash
SERPAPI_KEY=your_key_here
OLLAMA_MODEL=qwen2.5:1.5b
FRONTEND_URL=http://localhost:5173
```

#### Frontend
```powershell
cd frontend
npm install
```

---
---

## 🏗️ Architecture

```
┌─────────────────────────────────────┐
│   Frontend (React + TypeScript)    │
│   Port: 5173                        │
└──────────────┬──────────────────────┘
               │ POST /chat
               ▼
┌─────────────────────────────────────┐
│   Backend (FastAPI + Python)       │
│   Port: 8000                        │
│   ┌───────────────────────────────┐ │
│   │  MCPOrchestrator              │ │
│   │  - Analyse message            │ │
│   │  - Détection intention        │ │
│   └───────────────────────────────┘ │
│   ┌───────────────────────────────┐ │
│   │  ToolRegistry                 │ │
│   │  - search_flights             │ │
│   │  - get_flight_status          │ │
│   │  - get_airport_info           │ │
│   └───────────────────────────────┘ │
└──────────────┬──────────────────────┘
               │
   ┌───────────┼──────────┐
   ▼           ▼          ▼
┌────────┐ ┌────────┐ ┌──────────┐
│SerpAPI │ │Ollama  │ │OurAirports│
│Flights │ │  IA    │ │  Dataset │
└────────┘ └────────┘ └──────────┘
```

---

## 📚 Documentation

- **[Documentation Technique Complète](TECHNICAL_DOCUMENTATION.md)** - Guide technique complet
- **[Backend README](backend/README.md)** - Documentation backend
- **[Frontend README](frontend/README.md)** - Documentation frontend (si existant)

Documentation additionnelle dans le dossier `docs/` :
- Architecture système
- Guide API
- Guide de déploiement
- Troubleshooting

---

## 🔧 Développement Manuel

Si vous préférez lancer les serveurs séparément :

### Backend
```powershell
cd backend
.\venv\Scripts\activate
uvicorn app.main:app --reload
# http://localhost:8000
# Docs: http://localhost:8000/docs
```

### Frontend
```powershell
cd frontend
npm run dev
# http://localhost:5173
```

### Ollama
```powershell
ollama serve
# http://localhost:11434
```

---

## 🧪 Tests

### Backend
```powershell
cd backend
.\venv\Scripts\activate
pytest
```

### Frontend
```powershell
cd frontend
npm test
```

---

## 🌟 Fonctionnalités

✅ Recherche de vols en langage naturel  
✅ Détection automatique des aéroports  
✅ Support des dates relatives ("demain", "prochain weekend")  
✅ Informations sur les aéroports  
✅ Statut des vols (simulation)  
✅ Interface chat moderne  
✅ IA locale avec Ollama  
✅ Fallback heuristique si IA indisponible  

---

## 📊 Technologies

| Composant | Technologie |
|-----------|-------------|
| **Backend** | FastAPI + Python 3.11 |
| **Frontend** | React 18 + TypeScript |
| **IA** | Ollama (qwen2.5:1.5b) |
| **Data** | SerpAPI (Google Flights) |
| **Build** | Vite |
| **Validation** | Pydantic |

---

## 🔑 Variables d'Environnement

### Backend (`.env`)
```bash
# API Keys
SERPAPI_KEY=your_serpapi_key_here

# Ollama
OLLAMA_BASE_URL=http://localhost:11434
OLLAMA_MODEL=qwen2.5:1.5b

# Server
BACKEND_PORT=8000
FRONTEND_URL=http://localhost:5173
```

### Frontend (`.env.local`)
```bash
VITE_API_URL=http://localhost:8000
```

---

## 🐛 Troubleshooting

### Le script start.ps1 ne s'exécute pas
```powershell
# Autoriser l'exécution de scripts PowerShell
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
```

### Port déjà utilisé
```powershell
# Vérifier les ports occupés
Get-NetTCPConnection -LocalPort 8000,5173,11434

# Tuer un processus spécifique
Stop-Process -Id <PID> -Force
```

### Ollama ne démarre pas
```powershell
# Vérifier l'installation
ollama --version

# Réinstaller si nécessaire depuis https://ollama.ai
```

### SerpAPI ne retourne pas de résultats
- Vérifiez votre clé API dans `.env`
- Vérifiez votre quota : https://serpapi.com/dashboard
- Version gratuite : 100 recherches/mois

---

## � Vérification des Données

### Source des Données : Google Flights (SerpAPI)

L'application utilise **des données 100% réelles** provenant de Google Flights via SerpAPI.

#### Indicateurs Visuels

**Données réelles** :
```
✈️ 8 vols trouvés de Paris Charles de Gaulle à New York JFK
✅ Données réelles Google Flights
```

**Données simulées** (fallback si SerpAPI indisponible) :
```
✈️ 6 vols trouvés de Paris Charles de Gaulle à New York JFK
⚠️ Données simulées (SerpAPI non disponible)
```

#### Tester la Source des Données

```bash
cd backend
python test_data_source.py
```

**Résultat attendu** :
```
Clé SerpAPI: ✅ Configurée
Source: serpapi_google_flights
✅ DONNÉES RÉELLES depuis Google Flights
```

#### Variations Normales

✅ **Avec données réelles** :
- Prix peuvent varier légèrement entre 2 recherches
- Vols peuvent être ajoutés/retirés selon disponibilité
- Horaires restent cohérents pour un même vol

❌ **Avec données simulées** (problème) :
- Vols complètement différents à chaque recherche
- Prix aléatoires et incohérents
- Badge "Données simulées" affiché

#### Commandes de Test

```bash
# Tester la configuration SerpAPI
cd backend
python test_serpapi.py

# Vérifier la source des données
python test_data_source.py
```

---

## �📝 Licence

MIT License - Voir [LICENSE](LICENSE)

---

## 🤝 Contribution

Voir [CONTRIBUTING.md](docs/CONTRIBUTING.md)

---

## 📧 Contact

Pour toute question ou suggestion, ouvrez une issue sur GitHub.

---

**Made with ❤️ by Epitech Students**
npm run build
# Deploy dist/ sur Vercel ou Netlify
```

### Variables d'environnement Production

```bash
SERPAPI_KEY=prod_key
OLLAMA_BASE_URL=https://ollama.your-domain.com
CORS_ORIGINS=https://your-frontend.com
```

---

## 📈 Roadmap

### v1.1 (Court terme)
- [ ] Tests automatisés (pytest, vitest)
- [ ] Cache Redis
- [ ] Rate limiting
- [ ] Monitoring

### v1.2 (Moyen terme)
- [ ] Support multilingue
- [ ] Persistance conversations
- [ ] Application mobile
- [ ] Thèmes personnalisables

### v2.0 (Long terme)
- [ ] Booking intégré
- [ ] Modèle IA custom
- [ ] Notifications push
- [ ] Visualisation carte

---

## 🤝 Contribution

Les contributions sont les bienvenues !

1. Fork le projet
2. Créer une branche (`git checkout -b feature/AmazingFeature`)
3. Commit les changements (`git commit -m 'Add AmazingFeature'`)
4. Push vers la branche (`git push origin feature/AmazingFeature`)
5. Ouvrir une Pull Request

---

## 📝 Licence

Ce projet est sous licence MIT. Voir [LICENSE](LICENSE) pour plus d'informations.

---

## 👥 Auteurs

- **Stéfan Beaulieu** - *Développeur principal*

---

## 🙏 Remerciements

- **Ollama** - IA locale open source
- **SerpAPI** - Accès données Google Flights
- **OurAirports** - Dataset aéroports public
- **FastAPI** - Framework web moderne
- **React** - UI library

---

## 📞 Support

- **Issues** : [GitHub Issues](https://github.com/your-username/hephaestus-airport/issues)
- **Documentation** : [docs/](docs/)
- **Email** : support@hephaestus-airport.com

---

<div align="center">

**Fait avec ❤️ par l'équipe Hephaestus**

⭐ Star ce projet si vous l'aimez !

</div>
