# 📚 Documentation Hephaestus Airport

Bienvenue dans la documentation complète de **Hephaestus Airport**, l'assistant intelligent de recherche de vols propulsé par IA.

---

## 🗂️ Table des Matières

### 📖 Guides Principaux

| Document | Description | Public cible |
|----------|-------------|--------------|
| [README.md](../README.md) | Vue d'ensemble et démarrage rapide | Tous |
| [GUIDE_COMPLET.md](GUIDE_COMPLET.md) | Guide utilisateur complet | Utilisateurs |
| [ARCHITECTURE.md](ARCHITECTURE.md) | Architecture technique détaillée | Développeurs |
| [API.md](API.md) | Documentation API REST | Développeurs |

### ⚙️ Configuration & Déploiement

| Document | Description | Public cible |
|----------|-------------|--------------|
| [SERPAPI_SETUP.md](SERPAPI_SETUP.md) | Configuration SerpAPI | Tous |
| [DEPLOYMENT.md](DEPLOYMENT.md) | Guide de déploiement production | DevOps |

### 🤝 Contribution & Support

| Document | Description | Public cible |
|----------|-------------|--------------|
| [CONTRIBUTING.md](CONTRIBUTING.md) | Guide de contribution | Contributeurs |
| [TROUBLESHOOTING.md](TROUBLESHOOTING.md) | Dépannage et solutions | Tous |

---

## 🚀 Par où commencer ?

### Je suis utilisateur

1. **[README.md](../README.md)** - Vue d'ensemble du projet
2. **[SERPAPI_SETUP.md](SERPAPI_SETUP.md)** - Obtenir une clé API
3. **[GUIDE_COMPLET.md](GUIDE_COMPLET.md)** - Guide d'utilisation détaillé
4. **[TROUBLESHOOTING.md](TROUBLESHOOTING.md)** - En cas de problème

### Je suis développeur

1. **[README.md](../README.md)** - Installation et démarrage
2. **[ARCHITECTURE.md](ARCHITECTURE.md)** - Comprendre l'architecture
3. **[API.md](API.md)** - Documentation de l'API
4. **[CONTRIBUTING.md](CONTRIBUTING.md)** - Contribuer au projet

### Je veux déployer en production

1. **[SERPAPI_SETUP.md](SERPAPI_SETUP.md)** - Configuration API
2. **[DEPLOYMENT.md](DEPLOYMENT.md)** - Guide de déploiement
3. **[TROUBLESHOOTING.md](TROUBLESHOOTING.md)** - Résolution de problèmes

---

## 📋 Résumé des Documents

### README.md

**Type** : Documentation principale  
**Contenu** :
- Présentation du projet
- Installation rapide
- Technologies utilisées
- Exemples d'utilisation
- Roadmap

**Quand le lire** : En premier, pour comprendre le projet

---

### GUIDE_COMPLET.md

**Type** : Guide utilisateur détaillé  
**Contenu** :
- Installation complète (Backend + Frontend + Ollama)
- Configuration détaillée
- Guide d'utilisation avec exemples
- API endpoints expliqués
- Cas d'usage avancés
- Deployment
- FAQ

**Quand le lire** : Pour utiliser l'application de A à Z

---

### ARCHITECTURE.md

**Type** : Documentation technique  
**Contenu** :
- Architecture globale (diagrammes)
- Structure des dossiers
- Flux de données (sequence diagrams)
- Composants principaux :
  - main.py (FastAPI)
  - models.py (Pydantic)
  - orchestrator.py (MCP)
  - tools.py (Registry)
  - flight_scrapper.py (SerpAPI)
  - App.tsx (React)
- Intégrations externes (SerpAPI, Ollama, OurAirports)
- Configuration détaillée
- Sécurité
- Performance
- Évolutions futures

**Quand le lire** : Pour comprendre comment fonctionne le code

---

### API.md

**Type** : Référence API  
**Contenu** :
- Endpoints disponibles (`/`, `/health`, `/chat`)
- Outils MCP :
  - search_flights
  - get_flight_status
  - get_airport_info
- Modèles de données (TypeScript interfaces)
- Exemples de requêtes/réponses
- Codes d'erreur
- Authentification (future)
- Limites et quotas
- Tests avec Swagger/ReDoc/Postman

**Quand le lire** : Pour intégrer ou appeler l'API

---

### SERPAPI_SETUP.md

**Type** : Guide de configuration  
**Contenu** :
- Qu'est-ce que SerpAPI ?
- Création de compte
- Obtention clé API
- Configuration backend (.env)
- Vérification configuration
- Plans et tarifs (Gratuit, Developer, Production)
- Surveillance utilisation
- Gestion erreurs (clé invalide, quota, timeout)
- Configuration avancée (vols aller-retour, cache)
- Alternatives (Amadeus, Skyscanner, Kiwi)

**Quand le lire** : Avant de lancer l'application

---

### DEPLOYMENT.md

**Type** : Guide DevOps  
**Contenu** :
- Architecture déploiement
- Backend :
  - Docker (Dockerfile, docker-compose)
  - Sans Docker (systemd)
  - Nginx configuration
  - SSL avec Certbot
- Frontend :
  - Vercel (recommandé)
  - Netlify
  - VPS
- Ollama :
  - Serveur dédié
  - Mode heuristique
- Sécurité production :
  - Secrets management
  - CORS
  - Rate limiting
  - HTTPS
  - Firewall
- Monitoring (logs, métriques, alertes)
- CI/CD (GitHub Actions)
- Backup
- Rollback

**Quand le lire** : Pour déployer en production

---

### CONTRIBUTING.md

**Type** : Guide contributeur  
**Contenu** :
- Code de conduite
- Comment contribuer (fork, branch, commit, PR)
- Signaler un bug (template)
- Proposer une fonctionnalité (template)
- Standards de code :
  - Python (PEP 8, Black, Flake8, MyPy)
  - TypeScript (ESLint, Prettier)
  - Git (branches, commits)
- Tests :
  - Backend (pytest)
  - Frontend (Vitest)
  - Coverage minimum
- Documentation (docstrings, JSDoc)
- Design guidelines (UI/UX, colors)

**Quand le lire** : Pour contribuer au projet

---

### TROUBLESHOOTING.md

**Type** : Guide de dépannage  
**Contenu** :
- Backend :
  - Ne démarre pas
  - ImportError
  - Port déjà utilisé
  - CORS Error
  - ValidationError
- Frontend :
  - npm install échoue
  - npm run dev échoue
  - Page blanche
  - Ne se connecte pas
  - Build échoue
- Ollama :
  - Non disponible
  - Modèle non trouvé
  - Lent
- SerpAPI :
  - Clé invalide
  - Quota dépassé
  - Pas de résultats
  - Timeout
- Réseau :
  - Cannot connect
  - SSL/TLS errors
- Performance :
  - Backend lent
  - Frontend lent
  - Mémoire élevée
- Debugging (logs, outils)

**Quand le lire** : En cas de problème

---

## 🔍 Recherche Rapide

### Je cherche...

**"Comment installer ?"**
→ [README.md](../README.md) section "Démarrage Rapide"

**"Comment configurer SerpAPI ?"**
→ [SERPAPI_SETUP.md](SERPAPI_SETUP.md)

**"Comment utiliser l'API ?"**
→ [API.md](API.md)

**"Comment fonctionne l'architecture ?"**
→ [ARCHITECTURE.md](ARCHITECTURE.md)

**"Comment déployer en production ?"**
→ [DEPLOYMENT.md](DEPLOYMENT.md)

**"J'ai une erreur..."**
→ [TROUBLESHOOTING.md](TROUBLESHOOTING.md)

**"Je veux contribuer"**
→ [CONTRIBUTING.md](CONTRIBUTING.md)

**"Guide complet d'utilisation"**
→ [GUIDE_COMPLET.md](GUIDE_COMPLET.md)

---

## 📊 Diagramme de Navigation

```
┌─────────────────────────────────────────────┐
│            README.md (Start here)            │
│         Vue d'ensemble + Quick start         │
└────────────┬────────────────────────────────┘
             │
      ┌──────┴──────┐
      │             │
      ▼             ▼
┌──────────┐  ┌─────────────┐
│Utilisateur│  │ Développeur │
└──────┬────┘  └──────┬──────┘
       │              │
       ▼              ▼
┌─────────────┐  ┌──────────────┐
│SERPAPI_SETUP│  │ ARCHITECTURE │
└──────┬──────┘  └──────┬───────┘
       │              │
       ▼              ▼
┌─────────────┐  ┌──────────────┐
│GUIDE_COMPLET│  │    API.md    │
└──────┬──────┘  └──────┬───────┘
       │              │
       └──────┬───────┘
              │
              ▼
      ┌──────────────┐
      │TROUBLESHOOTING│
      └──────────────┘
              │
              ▼
      ┌──────────────┐
      │  DEPLOYMENT  │ (Production)
      └──────────────┘
              │
              ▼
      ┌──────────────┐
      │ CONTRIBUTING │ (Contribute)
      └──────────────┘
```

---

## 📞 Support

### Documentation

Si vous ne trouvez pas ce que vous cherchez dans la documentation :

1. **Rechercher** dans tous les fichiers (Ctrl+F dans GitHub)
2. **Vérifier** [TROUBLESHOOTING.md](TROUBLESHOOTING.md)
3. **Consulter** [GUIDE_COMPLET.md](GUIDE_COMPLET.md)

### Issues

Pour signaler un bug ou proposer une amélioration :

1. **Vérifier** que l'issue n'existe pas déjà
2. **Créer** une nouvelle issue sur GitHub
3. **Utiliser** les templates fournis

### Contact

- **GitHub Issues** : https://github.com/your-username/hephaestus-airport/issues
- **Discussions** : https://github.com/your-username/hephaestus-airport/discussions
- **Email** : support@hephaestus-airport.com

---

## 📝 Mises à Jour

**Dernière mise à jour** : Janvier 2026  
**Version** : 1.0.0

### Changelog Documentation

- **v1.0.0** (Janvier 2026)
  - Documentation complète initiale
  - 8 fichiers de documentation
  - Architecture, API, Deployment, Troubleshooting
  - Guides utilisateur et contributeur

---

## 🌟 Contribuer à la Documentation

La documentation peut toujours être améliorée !

**Pour contribuer** :
1. Lire [CONTRIBUTING.md](CONTRIBUTING.md)
2. Fork le projet
3. Modifier/ajouter la documentation
4. Soumettre une PR

**Types de contributions appréciées** :
- Corrections de typos
- Clarifications
- Exemples supplémentaires
- Traductions
- Screenshots/diagrams

---

*Documentation Hephaestus Airport - Janvier 2026*