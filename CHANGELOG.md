# 📝 Changelog

Toutes les modifications notables de ce projet seront documentées dans ce fichier.

Le format est basé sur [Keep a Changelog](https://keepachangelog.com/fr/1.0.0/),
et ce projet adhère au [Semantic Versioning](https://semver.org/lang/fr/).

---

## [1.0.0] - 2026-01-15

### 🎉 Version Initiale

Premier release de Hephaestus Airport avec toutes les fonctionnalités de base.

### ✨ Ajouté

#### Backend
- **FastAPI** : API REST avec endpoints `/`, `/health`, `/chat`
- **MCPOrchestrator** : Orchestration IA avec Ollama
- **ToolRegistry** : 3 outils MCP disponibles
  - `search_flights` : Recherche de vols via SerpAPI
  - `get_flight_status` : Statut de vol (simulé)
  - `get_airport_info` : Informations aéroports (OurAirports)
- **FlightScraper** : Intégration SerpAPI (Google Flights)
- **Mode heuristique** : Fallback automatique si Ollama indisponible
- **Pydantic models** : Validation complète des données
- **CORS middleware** : Configuration sécurisée
- **Gestion erreurs** : Error handling global

#### Frontend
- **React 18** : Interface utilisateur moderne
- **TypeScript** : Type safety complet
- **Interface chat** : Conversationnelle et intuitive
- **Affichage vols** : Cartes stylisées avec prix
- **Loading states** : Indicateurs de chargement
- **Error handling** : Gestion erreurs côté client

#### IA
- **Ollama integration** : Support modèle qwen2.5:1.5b
- **Function calling** : Support natif
- **Détection heuristique** : Extraction codes IATA, dates
- **Mapping villes→codes** : Paris→CDG, New York→JFK, etc.

#### Infrastructure
- **Docker support** : Dockerfile et docker-compose
- **Environment variables** : Configuration via .env
- **Requirements.txt** : Dépendances Python
- **Package.json** : Dépendances npm

#### Documentation
- **README.md** : Vue d'ensemble et quick start
- **ARCHITECTURE.md** : Architecture technique complète
- **API.md** : Documentation API REST
- **GUIDE_COMPLET.md** : Guide utilisateur détaillé
- **SERPAPI_SETUP.md** : Configuration SerpAPI
- **DEPLOYMENT.md** : Guide de déploiement
- **CONTRIBUTING.md** : Guide de contribution
- **TROUBLESHOOTING.md** : Guide de dépannage
- **docs/README.md** : Index de documentation

### 🔧 Configuration

- **SerpAPI** : Intégration Google Flights
- **Ollama** : Modèle qwen2.5:1.5b par défaut
- **Ports** : Backend 8000, Frontend 5173
- **CORS** : localhost:5173 autorisé

### 🔒 Sécurité

- API Keys dans .env (non commité)
- CORS configuré
- Validation Pydantic
- Gestion erreurs complète

### 📊 Performance

- Temps réponse API : ~1.5s
- Recherche SerpAPI : ~2s
- Traitement Ollama : ~0.5s
- Bundle frontend : ~350KB

---

## [Unreleased]

### 🚧 En Développement

#### Prévu pour v1.1

- [ ] Tests automatisés
  - [ ] Backend (pytest)
  - [ ] Frontend (vitest)
  - [ ] Coverage > 80%
- [ ] Cache Redis
  - [ ] Cache résultats SerpAPI
  - [ ] Cache infos aéroports
- [ ] Rate limiting
  - [ ] Par IP
  - [ ] Par endpoint
- [ ] Monitoring
  - [ ] Prometheus metrics
  - [ ] Grafana dashboard
  - [ ] Alertes email/SMS
- [ ] CI/CD
  - [ ] GitHub Actions
  - [ ] Deploy automatique
  - [ ] Tests automatiques

#### Prévu pour v1.2

- [ ] Support multilingue
  - [ ] Français
  - [ ] Anglais
  - [ ] Espagnol
- [ ] Persistance conversations
  - [ ] PostgreSQL
  - [ ] Historique utilisateur
- [ ] Application mobile
  - [ ] React Native
  - [ ] iOS/Android
- [ ] Thèmes personnalisables
  - [ ] Dark mode
  - [ ] Light mode
  - [ ] Custom colors

#### Prévu pour v2.0

- [ ] Booking intégré
  - [ ] Amadeus API
  - [ ] Paiement Stripe
- [ ] Modèle IA personnalisé
  - [ ] Fine-tuning
  - [ ] Domain-specific
- [ ] Notifications push
  - [ ] Web Push API
  - [ ] Email notifications
- [ ] Visualisation carte
  - [ ] Mapbox/Leaflet
  - [ ] Routes de vols
  - [ ] Statistiques

---

## Types de Changements

- **✨ Ajouté** : Nouvelles fonctionnalités
- **🔄 Modifié** : Changements dans les fonctionnalités existantes
- **🗑️ Déprécié** : Fonctionnalités bientôt supprimées
- **🔥 Supprimé** : Fonctionnalités supprimées
- **🐛 Corrigé** : Corrections de bugs
- **🔒 Sécurité** : Correctifs de sécurité

---

## Versioning

Ce projet suit le [Semantic Versioning](https://semver.org/lang/fr/) :

- **MAJOR** (x.0.0) : Changements incompatibles avec l'API
- **MINOR** (0.x.0) : Ajout de fonctionnalités rétro-compatibles
- **PATCH** (0.0.x) : Corrections de bugs rétro-compatibles

---

## Releases

### [1.0.0] - 2026-01-15

**Tag**: `v1.0.0`  
**Commit**: `initial-release`

Premier release officiel avec :
- Backend FastAPI complet
- Frontend React complet
- Intégration SerpAPI
- Intégration Ollama
- Documentation complète

---

## Migration Guides

### De rien vers v1.0.0

Première installation, suivre [README.md](../README.md)

---

## Breaking Changes

### v1.0.0

Aucun (première version)

---

## Deprecations

### v1.0.0

Aucune (première version)

---

## Support

Versions supportées :

| Version | Support | Fin de support |
|---------|---------|----------------|
| 1.0.x   | ✅ Actif | - |

---

## Contributeurs

Merci à tous les contributeurs de cette version !

- [@your-username] - Développeur principal

---

*Ce changelog est généré et maintenu selon les standards [Keep a Changelog](https://keepachangelog.com/)*