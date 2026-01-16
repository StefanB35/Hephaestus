# 🔌 Documentation API - Hephaestus Airport

Documentation complète de l'API REST du backend.

---

## 📍 Endpoints

### Base URL

```
http://localhost:8000
```

En production :
```
https://api.hephaestus-airport.com
```

---

## 🏥 Health Check

### `GET /`

Page d'accueil simple.

**Réponse**:
```json
{
  "message": "Hephaestus Airport API",
  "version": "1.0.0",
  "status": "running"
}
```

### `GET /health`

Vérifier l'état du service.

**Réponse**:
```json
{
  "status": "healthy",
  "timestamp": "2026-01-15T10:30:00Z",
  "services": {
    "ollama": "connected",
    "serpapi": "available"
  }
}
```

---

## 💬 Chat

### `POST /chat`

Point d'entrée principal pour interagir avec l'assistant.

**Headers**:
```
Content-Type: application/json
```

**Body**:
```json
{
  "message": "Vol Paris New York demain",
  "conversation_history": [
    {
      "role": "user",
      "content": "Bonjour"
    },
    {
      "role": "assistant",
      "content": "Bonjour ! Comment puis-je vous aider ?"
    }
  ]
}
```

**Paramètres**:

| Champ | Type | Requis | Description |
|-------|------|--------|-------------|
| `message` | string | Oui | Message de l'utilisateur |
| `conversation_history` | array | Non | Historique de conversation (default: []) |

**conversation_history** :
- Array d'objets avec `role` ("user" ou "assistant") et `content` (string)
- Permet à l'IA de garder le contexte
- Limité à 10 derniers messages pour performance

**Réponse Success (200)** :
```json
{
  "response": "Voici les vols disponibles de Paris (CDG) à New York (JFK) pour le 16 janvier 2026:\n\n<div style='background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); padding: 20px; border-radius: 12px; color: white; margin: 10px 0;'>\n  <div style='font-size: 20px; font-weight: bold;'>✈️ AF007 - Air France</div>\n  <div style='margin: 10px 0;'>\n    <span>🛫 CDG 14:30</span>\n    <span style='margin: 0 10px;'>→</span>\n    <span>🛬 JFK 17:45</span>\n  </div>\n  <div style='font-size: 24px; color: #ffd700; font-weight: bold;'>524€</div>\n  <div style='margin-top: 5px; opacity: 0.9;'>Durée: 8h 15m</div>\n</div>",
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
        "price": 524,
        "duration": "8h 15m",
        "status": "on_time"
      },
      {
        "flight_number": "DL407",
        "airline": "Delta",
        "departure": "CDG",
        "arrival": "JFK",
        "departure_time": "16:45",
        "arrival_time": "19:30",
        "price": 489,
        "duration": "7h 45m",
        "status": "on_time"
      }
    ],
    "count": 2
  },
  "sources": ["SerpAPI"]
}
```

**Champs de réponse** :

| Champ | Type | Description |
|-------|------|-------------|
| `response` | string | Réponse formatée (HTML) pour affichage |
| `tool_used` | string | Nom de l'outil MCP utilisé (null si conversation simple) |
| `data` | object | Données brutes retournées par l'outil |
| `sources` | array | Sources des données (ex: ["SerpAPI", "OurAirports"]) |

**Réponse Error (400)** :
```json
{
  "detail": "Invalid request format"
}
```

**Réponse Error (500)** :
```json
{
  "detail": "Internal server error",
  "error": "SerpAPI timeout"
}
```

---

## 🛠️ Outils MCP

Les outils MCP sont utilisés automatiquement par l'orchestrateur selon le message utilisateur. Ils ne sont pas exposés directement via l'API mais voici leur documentation pour comprendre le comportement.

### 1. search_flights

**Description** : Rechercher des vols entre deux aéroports

**Paramètres** :
```json
{
  "origin": "CDG",
  "destination": "JFK",
  "date": "2026-01-16"
}
```

| Paramètre | Type | Requis | Format | Description |
|-----------|------|--------|--------|-------------|
| `origin` | string | Oui | IATA 3 lettres | Code aéroport de départ |
| `destination` | string | Oui | IATA 3 lettres | Code aéroport d'arrivée |
| `date` | string | Non | YYYY-MM-DD | Date du vol (default: aujourd'hui) |

**Exemples d'utilisation** :
```
"Vol Paris New York"
"Cherche des vols CDG vers JFK"
"Vols pour Londres demain"
"Trouve-moi un vol pour Tokyo le 20 janvier"
```

**Retour** :
```json
{
  "success": true,
  "data": {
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
    "count": 1,
    "source": "serpapi_google_flights"
  }
}
```

### 2. get_flight_status

**Description** : Obtenir le statut en temps réel d'un vol

**Paramètres** :
```json
{
  "flight_number": "AF007"
}
```

| Paramètre | Type | Requis | Format | Description |
|-----------|------|--------|--------|-------------|
| `flight_number` | string | Oui | XX000 | Numéro de vol (compagnie + numéro) |

**Exemples d'utilisation** :
```
"Statut du vol AF007"
"Où est le vol DL407 ?"
"Mon vol BA178 est-il à l'heure ?"
```

**Retour** :
```json
{
  "success": true,
  "data": {
    "flight_number": "AF007",
    "status": "on_time",
    "departure": {
      "airport": "CDG",
      "scheduled": "14:30",
      "estimated": "14:30",
      "gate": "2F"
    },
    "arrival": {
      "airport": "JFK",
      "scheduled": "17:45",
      "estimated": "17:40",
      "gate": "B12"
    },
    "aircraft": "Boeing 777-300ER",
    "delay": 0
  }
}
```

**Note** : Actuellement simulé car SerpAPI ne fournit pas de données de tracking en temps réel.

### 3. get_airport_info

**Description** : Informations détaillées sur un aéroport

**Paramètres** :
```json
{
  "airport_code": "CDG"
}
```

| Paramètre | Type | Requis | Format | Description |
|-----------|------|--------|--------|-------------|
| `airport_code` | string | Oui | IATA 3 lettres | Code IATA de l'aéroport |

**Exemples d'utilisation** :
```
"Info sur l'aéroport CDG"
"Parle-moi de JFK"
"Où se trouve l'aéroport LHR ?"
```

**Retour** :
```json
{
  "success": true,
  "data": {
    "iata_code": "CDG",
    "name": "Paris Charles de Gaulle Airport",
    "city": "Paris",
    "country": "France",
    "country_code": "FR",
    "latitude": 49.012798,
    "longitude": 2.55,
    "type": "large_airport"
  }
}
```

**Source** : Dataset OurAirports (https://ourairports.com/data/)

---

## 📝 Modèles de Données

### ChatRequest

```typescript
interface ChatRequest {
  message: string;
  conversation_history?: ChatMessage[];
}

interface ChatMessage {
  role: "user" | "assistant";
  content: string;
}
```

### ChatResponse

```typescript
interface ChatResponse {
  response: string;
  tool_used?: string;
  data?: any;
  sources?: string[];
}
```

### Flight

```typescript
interface Flight {
  flight_number: string;
  airline: string;
  departure: string;
  arrival: string;
  departure_time: string;
  arrival_time: string;
  price?: number;
  status?: string;
  duration?: string;
}
```

### Airport

```typescript
interface Airport {
  iata_code: string;
  name: string;
  city: string;
  country: string;
  country_code: string;
  latitude: number;
  longitude: number;
  type: string;
}
```

---

## 🔐 Authentification

Actuellement, l'API est **publique** sans authentification. Pour la production, il est recommandé d'implémenter :

- **API Keys** : Header `X-API-Key`
- **JWT Tokens** : Bearer authentication
- **Rate Limiting** : Par IP ou par clé API

---

## 🚨 Codes d'Erreur

| Code | Signification | Description |
|------|---------------|-------------|
| 200 | OK | Requête réussie |
| 400 | Bad Request | Format de requête invalide |
| 404 | Not Found | Endpoint introuvable |
| 422 | Validation Error | Erreur de validation Pydantic |
| 500 | Internal Server Error | Erreur serveur interne |
| 503 | Service Unavailable | Service externe indisponible (SerpAPI, Ollama) |

**Format erreur** :
```json
{
  "detail": "Description de l'erreur",
  "error": "Message technique (optionnel)"
}
```

---

## 🔄 Exemples Complets

### Exemple 1 : Recherche de vols simple

**Requête** :
```bash
curl -X POST http://localhost:8000/chat \
  -H "Content-Type: application/json" \
  -d '{
    "message": "Vol Paris New York"
  }'
```

**Réponse** :
```json
{
  "response": "Voici les vols disponibles...",
  "tool_used": "search_flights",
  "data": {
    "flights": [...]
  },
  "sources": ["SerpAPI"]
}
```

### Exemple 2 : Conversation avec contexte

**Requête** :
```bash
curl -X POST http://localhost:8000/chat \
  -H "Content-Type: application/json" \
  -d '{
    "message": "Et pour demain ?",
    "conversation_history": [
      {
        "role": "user",
        "content": "Vol Paris New York"
      },
      {
        "role": "assistant",
        "content": "Voici les vols disponibles..."
      }
    ]
  }'
```

**Réponse** :
```json
{
  "response": "Pour demain, voici les vols Paris-New York...",
  "tool_used": "search_flights",
  "data": {
    "flights": [...]
  },
  "sources": ["SerpAPI"]
}
```

### Exemple 3 : Info aéroport

**Requête** :
```bash
curl -X POST http://localhost:8000/chat \
  -H "Content-Type: application/json" \
  -d '{
    "message": "Info sur l'aéroport CDG"
  }'
```

**Réponse** :
```json
{
  "response": "L'aéroport Paris Charles de Gaulle (CDG) se trouve à Paris, France...",
  "tool_used": "get_airport_info",
  "data": {
    "iata_code": "CDG",
    "name": "Paris Charles de Gaulle Airport",
    "city": "Paris",
    "country": "France"
  },
  "sources": ["OurAirports"]
}
```

### Exemple 4 : Statut de vol

**Requête** :
```bash
curl -X POST http://localhost:8000/chat \
  -H "Content-Type: application/json" \
  -d '{
    "message": "Statut du vol AF007"
  }'
```

**Réponse** :
```json
{
  "response": "Le vol AF007 est à l'heure. Départ prévu à 14:30 de CDG...",
  "tool_used": "get_flight_status",
  "data": {
    "flight_number": "AF007",
    "status": "on_time",
    "departure": {...},
    "arrival": {...}
  },
  "sources": ["Simulation"]
}
```

---

## ⚡ Limites et Quotas

### SerpAPI

- **Plan gratuit** : 100 recherches/mois
- **Timeout** : 10 secondes
- **Rate limit** : Non spécifié par défaut

### Ollama

- **Local** : Pas de limite
- **Timeout** : 5 secondes
- **Fallback** : Détection heuristique si indisponible

### API Backend

- **Rate limiting** : À implémenter
- **Payload max** : 1 MB
- **Timeout requête** : 30 secondes

---

## 🧪 Tester l'API

### Swagger UI

```
http://localhost:8000/docs
```

Interface interactive pour tester tous les endpoints.

### ReDoc

```
http://localhost:8000/redoc
```

Documentation alternative plus lisible.

### Postman Collection

Importer cette collection dans Postman :

```json
{
  "info": {
    "name": "Hephaestus Airport API",
    "schema": "https://schema.getpostman.com/json/collection/v2.1.0/collection.json"
  },
  "item": [
    {
      "name": "Health Check",
      "request": {
        "method": "GET",
        "url": "http://localhost:8000/health"
      }
    },
    {
      "name": "Chat - Search Flights",
      "request": {
        "method": "POST",
        "url": "http://localhost:8000/chat",
        "header": [
          {
            "key": "Content-Type",
            "value": "application/json"
          }
        ],
        "body": {
          "mode": "raw",
          "raw": "{\n  \"message\": \"Vol Paris New York\"\n}"
        }
      }
    }
  ]
}
```

---

## 📚 Documentation Complémentaire

- **[ARCHITECTURE.md](ARCHITECTURE.md)** : Architecture technique
- **[GUIDE_COMPLET.md](GUIDE_COMPLET.md)** : Guide complet
- **[README.md](../README.md)** : Vue d'ensemble du projet

---

*Documentation API - Janvier 2026*
*Version 1.0.0*