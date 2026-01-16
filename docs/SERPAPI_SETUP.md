# 🔑 Configuration SerpAPI - Hephaestus Airport

Guide complet pour configurer SerpAPI et accéder aux données Google Flights.

---

## 📋 Qu'est-ce que SerpAPI ?

**SerpAPI** est un service qui permet d'accéder aux résultats de recherche Google de manière structurée via une API. Pour Hephaestus Airport, nous utilisons spécifiquement le moteur **Google Flights**.

### Avantages

- ✅ **Données réelles** : Accès direct à Google Flights
- ✅ **API simple** : Requêtes REST standard
- ✅ **Plan gratuit** : 100 recherches/mois
- ✅ **Structuré** : JSON formaté
- ✅ **Fiable** : Données à jour en temps réel

---

## 🚀 Étape 1 : Créer un compte

1. **Aller sur** : https://serpapi.com

2. **S'inscrire** :
   - Cliquer sur "Sign Up" en haut à droite
   - Renseigner email et mot de passe
   - OU se connecter via Google/GitHub

3. **Vérifier l'email** :
   - Cliquer sur le lien de confirmation reçu par email

---

## 🔑 Étape 2 : Obtenir la clé API

1. **Se connecter** à https://serpapi.com

2. **Accéder au Dashboard** :
   - Après connexion, vous êtes redirigé vers le tableau de bord
   - OU aller directement sur https://serpapi.com/dashboard

3. **Copier la clé** :
   ```
   Vous verrez votre API Key affichée :
   
   API Key: d6160832ed42bdb4e82107d7afa6b70c958d5a59a412bc29c8bedc96445d4146
   
   [Copy to clipboard]
   ```

4. **Garder la clé secrète** :
   - ⚠️ Ne jamais partager votre clé API
   - ⚠️ Ne jamais la commiter dans Git
   - ✅ Toujours la stocker dans `.env`

---

## ⚙️ Étape 3 : Configurer le Backend

### Créer le fichier .env

```bash
cd backend
```

Si le fichier `.env` n'existe pas, créez-le :

**Windows (PowerShell)** :
```powershell
New-Item -Path .env -ItemType File
```

**Linux/Mac** :
```bash
touch .env
```

### Ajouter la clé API

Ouvrir `backend/.env` et ajouter :

```bash
# SerpAPI Configuration
SERPAPI_KEY=your_actual_key_here

# Ollama Configuration (optionnel)
OLLAMA_BASE_URL=http://localhost:11434
OLLAMA_MODEL=qwen2.5:1.5b

# Server Configuration
BACKEND_PORT=8000
FRONTEND_PORT=5173

# CORS
CORS_ORIGINS=http://localhost:5173
```

**Remplacer** `your_actual_key_here` par votre vraie clé SerpAPI.

### Exemple complet

```bash
SERPAPI_KEY=d6160832ed42bdb4e82107d7afa6b70c958d5a59a412bc29c8bedc96445d4146
OLLAMA_BASE_URL=http://localhost:11434
OLLAMA_MODEL=qwen2.5:1.5b
BACKEND_PORT=8000
FRONTEND_PORT=5173
CORS_ORIGINS=http://localhost:5173
```

---

## ✅ Étape 4 : Vérifier la configuration

### Tester la clé API

**Méthode 1 : curl**

```bash
curl "https://serpapi.com/search?engine=google_flights&departure_id=CDG&arrival_id=JFK&outbound_date=2026-01-20&api_key=YOUR_KEY"
```

**Méthode 2 : Python**

```python
import requests
import os

url = "https://serpapi.com/search"
params = {
    "engine": "google_flights",
    "departure_id": "CDG",
    "arrival_id": "JFK",
    "outbound_date": "2026-01-20",
    "api_key": os.getenv("SERPAPI_KEY")
}

response = requests.get(url, params=params)
print(response.json())
```

**Réponse attendue** :
```json
{
  "search_metadata": {
    "id": "...",
    "status": "Success"
  },
  "best_flights": [
    {
      "flights": [...],
      "price": 524
    }
  ]
}
```

### Vérifier dans l'application

1. **Démarrer le backend** :
   ```bash
   cd backend
   uvicorn app.main:app --reload
   ```

2. **Tester l'endpoint health** :
   ```bash
   curl http://localhost:8000/health
   ```

3. **Tester une recherche** :
   ```bash
   curl -X POST http://localhost:8000/chat \
     -H "Content-Type: application/json" \
     -d '{"message": "Vol Paris New York"}'
   ```

Si vous obtenez des résultats de vols, la configuration est correcte ! ✅

---

## 📊 Plans SerpAPI

### Plan Gratuit (Free)

- **100 recherches/mois**
- **API Access** : Oui
- **Support** : Community
- **Prix** : $0/mois

**Idéal pour** :
- Développement
- Tests
- Petits projets personnels

### Plan Developer

- **5,000 recherches/mois**
- **API Access** : Oui
- **Support** : Email
- **Prix** : $50/mois

**Idéal pour** :
- Prototypes
- Petites applications
- POC

### Plan Production

- **15,000 recherches/mois**
- **API Access** : Oui
- **Support** : Priority
- **Prix** : $130/mois

**Idéal pour** :
- Applications en production
- Trafic moyen
- Entreprises

### Plan Scale

- **30,000+ recherches/mois**
- **API Access** : Oui
- **Support** : Dedicated
- **Prix** : Sur devis

**Idéal pour** :
- Grosses applications
- Trafic élevé
- Enterprise

---

## 📈 Surveiller l'utilisation

### Dashboard SerpAPI

1. **Aller sur** : https://serpapi.com/dashboard

2. **Voir l'utilisation** :
   - Nombre de recherches effectuées ce mois
   - Quota restant
   - Historique des requêtes

3. **Analyser les requêtes** :
   - Détails de chaque recherche
   - Temps de réponse
   - Erreurs éventuelles

### Dans le code

Ajouter un compteur local :

```python
# backend/app/scrapping/flight_scrapper.py

import logging

class FlightScraper:
    def __init__(self):
        self.request_count = 0
        
    def search_flights(self, origin, destination, date=None):
        self.request_count += 1
        logging.info(f"SerpAPI request #{self.request_count}")
        
        # ... reste du code
```

---

## 🚨 Gestion des erreurs

### Erreur : Clé invalide

```json
{
  "error": "Invalid API key"
}
```

**Solution** :
1. Vérifier que la clé est correcte dans `.env`
2. Vérifier qu'il n'y a pas d'espaces avant/après
3. Régénérer une nouvelle clé sur le dashboard

### Erreur : Quota dépassé

```json
{
  "error": "You have reached your monthly limit"
}
```

**Solution** :
1. Attendre le mois prochain (reset automatique)
2. OU upgrader vers un plan payant
3. OU créer un nouveau compte (pas recommandé)

### Erreur : Timeout

```json
{
  "error": "Request timeout"
}
```

**Solution** :
1. Vérifier votre connexion internet
2. Augmenter le timeout dans le code :
   ```python
   response = requests.get(url, params=params, timeout=30)
   ```

### Erreur : Pas de résultats

```json
{
  "best_flights": []
}
```

**Solution** :
1. Vérifier les codes IATA (CDG, JFK, etc.)
2. Vérifier la date (format YYYY-MM-DD)
3. Essayer une autre route

---

## 🔧 Configuration Avancée

### Paramètres optionnels

```python
params = {
    "engine": "google_flights",
    "departure_id": "CDG",
    "arrival_id": "JFK",
    "outbound_date": "2026-01-20",
    "api_key": api_key,
    
    # Optionnels
    "currency": "EUR",           # Devise (EUR, USD, GBP...)
    "hl": "fr",                  # Langue (fr, en, es...)
    "travel_class": "1",         # 1=Economy, 2=Premium, 3=Business, 4=First
    "adults": "1",               # Nombre de passagers
    "type": "1"                  # 1=One-way, 2=Round-trip
}
```

### Vols aller-retour

```python
params = {
    "engine": "google_flights",
    "departure_id": "CDG",
    "arrival_id": "JFK",
    "outbound_date": "2026-01-20",
    "return_date": "2026-01-27",  # Date de retour
    "type": "2",                   # Round-trip
    "api_key": api_key
}
```

### Cache des résultats

Pour économiser les requêtes, implémenter un cache :

```python
from functools import lru_cache
from datetime import datetime, timedelta

@lru_cache(maxsize=100)
def search_flights_cached(origin, destination, date):
    # Cache pendant 1 heure
    return search_flights(origin, destination, date)
```

---

## 🔄 Alternatives à SerpAPI

Si vous dépassez le quota ou cherchez une alternative :

### 1. Amadeus API

- **Avantages** : Données officielles, plus de fonctionnalités
- **Inconvénients** : Plus complexe, nécessite OAuth
- **Plan gratuit** : 2000 requêtes/mois
- **URL** : https://developers.amadeus.com

### 2. Skyscanner API

- **Avantages** : API dédiée aux vols
- **Inconvénients** : Pas de plan gratuit
- **Prix** : Sur devis
- **URL** : https://partners.skyscanner.net

### 3. Kiwi.com API

- **Avantages** : Simple, données low-cost
- **Inconvénients** : Limité aux partenaires Kiwi
- **Plan gratuit** : Limité
- **URL** : https://tequila.kiwi.com

---

## 📚 Ressources

- **Documentation SerpAPI** : https://serpapi.com/google-flights-api
- **Pricing** : https://serpapi.com/pricing
- **Dashboard** : https://serpapi.com/dashboard
- **Support** : support@serpapi.com

---

## 💡 Conseils

1. **Économiser les requêtes** :
   - Implémenter un cache
   - Grouper les recherches
   - Utiliser le mode dégradé (heuristique) si possible

2. **Sécurité** :
   - Toujours utiliser `.env` pour les clés
   - Ajouter `.env` au `.gitignore`
   - Ne jamais exposer la clé côté client

3. **Performance** :
   - Timeout à 10 secondes recommandé
   - Retry logic en cas d'erreur temporaire
   - Monitoring des quotas

4. **Production** :
   - Prévoir un plan payant
   - Mettre en place des alertes de quota
   - Fallback sur cache si quota atteint

---

*Configuration SerpAPI - Janvier 2026*
*Version 1.0.0*