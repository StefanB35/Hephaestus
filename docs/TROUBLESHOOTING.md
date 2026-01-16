# 🔧 Guide de Dépannage - Hephaestus Airport

Solutions aux problèmes courants rencontrés avec Hephaestus Airport.

---

## 📋 Table des Matières

- [Backend](#-backend)
- [Frontend](#-frontend)
- [Ollama](#-ollama)
- [SerpAPI](#-serpapi)
- [Réseau](#-réseau)
- [Performance](#-performance)

---

## 🖥️ Backend

### Problème : Backend ne démarre pas

**Symptômes** :
```bash
$ uvicorn app.main:app --reload
ERROR: Error loading ASGI app...
```

**Solutions** :

1. **Vérifier les dépendances** :
```bash
cd backend
pip install -r requirements.txt
```

2. **Vérifier la structure** :
```bash
ls app/
# Doit contenir: main.py, models.py, mcp/, scrapping/
```

3. **Vérifier Python version** :
```bash
python --version
# Doit être 3.11+
```

4. **Vérifier le .env** :
```bash
cat .env
# Doit contenir: SERPAPI_KEY=...
```

### Problème : ImportError

**Symptômes** :
```python
ImportError: No module named 'fastapi'
```

**Solutions** :

1. **Réinstaller les dépendances** :
```bash
pip install --upgrade -r requirements.txt
```

2. **Vérifier l'environnement virtuel** :
```bash
# Activer venv
source venv/bin/activate  # Linux/Mac
.\venv\Scripts\activate  # Windows
```

3. **Vérifier PYTHONPATH** :
```bash
export PYTHONPATH="${PYTHONPATH}:/path/to/backend"
```

### Problème : Port déjà utilisé

**Symptômes** :
```
ERROR: [Errno 98] Address already in use
```

**Solutions** :

1. **Trouver le processus** :
```bash
# Linux/Mac
lsof -i :8000

# Windows
netstat -ano | findstr :8000
```

2. **Tuer le processus** :
```bash
# Linux/Mac
kill -9 <PID>

# Windows
taskkill /PID <PID> /F
```

3. **Utiliser un autre port** :
```bash
uvicorn app.main:app --port 8001
```

### Problème : CORS Error

**Symptômes** :
```
Access to fetch at 'http://localhost:8000' from origin 'http://localhost:5173' has been blocked by CORS policy
```

**Solutions** :

1. **Vérifier le .env** :
```bash
CORS_ORIGINS=http://localhost:5173,http://localhost:3000
```

2. **Vérifier main.py** :
```python
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
```

3. **Redémarrer le backend** :
```bash
uvicorn app.main:app --reload
```

### Problème : Pydantic ValidationError

**Symptômes** :
```
pydantic.error_wrappers.ValidationError: 1 validation error for ChatRequest
```

**Solutions** :

1. **Vérifier le format de la requête** :
```json
{
  "message": "Vol Paris New York",
  "conversation_history": []
}
```

2. **Vérifier les types** :
```python
# message doit être string
# conversation_history doit être array
```

3. **Tester avec curl** :
```bash
curl -X POST http://localhost:8000/chat \
  -H "Content-Type: application/json" \
  -d '{"message": "test"}'
```

---

## 🌐 Frontend

### Problème : npm install échoue

**Symptômes** :
```
npm ERR! code ENOENT
npm ERR! syscall open
```

**Solutions** :

1. **Nettoyer le cache** :
```bash
npm cache clean --force
rm -rf node_modules package-lock.json
npm install
```

2. **Vérifier Node version** :
```bash
node --version
# Doit être 18+
```

3. **Utiliser npm ci** :
```bash
npm ci
```

### Problème : npm run dev échoue

**Symptômes** :
```
Error: Cannot find module 'vite'
```

**Solutions** :

1. **Réinstaller Vite** :
```bash
npm install vite --save-dev
```

2. **Vérifier package.json** :
```json
{
  "scripts": {
    "dev": "vite",
    "build": "vite build"
  }
}
```

### Problème : Page blanche

**Symptômes** :
- Page charge mais rien ne s'affiche
- Console vide ou erreurs React

**Solutions** :

1. **Vérifier la console** :
```
F12 → Console
```

2. **Vérifier le build** :
```bash
npm run build
npm run preview
```

3. **Vérifier App.tsx** :
```typescript
// Doit avoir un export default
export default function App() {
  return <div>...</div>
}
```

### Problème : Frontend ne se connecte pas au backend

**Symptômes** :
```
Failed to fetch
```

**Solutions** :

1. **Vérifier que backend tourne** :
```bash
curl http://localhost:8000/health
```

2. **Vérifier l'URL dans le code** :
```typescript
// App.tsx
const response = await fetch('http://localhost:8000/chat', {
  // ...
});
```

3. **Vérifier CORS** (voir section Backend)

### Problème : Build échoue

**Symptômes** :
```
ERROR: Build failed with 1 error
```

**Solutions** :

1. **Vérifier les erreurs TypeScript** :
```bash
npm run type-check
```

2. **Vérifier les imports** :
```typescript
// ✅ Bon
import React from 'react'

// ❌ Mauvais
import React from 'React'  // Casse incorrecte
```

3. **Nettoyer et rebuild** :
```bash
rm -rf dist
npm run build
```

---

## 🤖 Ollama

### Problème : Ollama non disponible

**Symptômes** :
```python
Failed to connect to Ollama at http://localhost:11434
```

**Solutions** :

1. **Vérifier si Ollama tourne** :
```bash
curl http://localhost:11434/api/tags
```

2. **Démarrer Ollama** :
```bash
# Linux/Mac
ollama serve

# Windows
ollama serve
```

3. **Vérifier le port** :
```bash
# .env
OLLAMA_BASE_URL=http://localhost:11434
```

4. **Mode fallback** :
L'application fonctionne sans Ollama (détection heuristique)

### Problème : Modèle non trouvé

**Symptômes** :
```
Error: model 'qwen2.5:1.5b' not found
```

**Solutions** :

1. **Pull le modèle** :
```bash
ollama pull qwen2.5:1.5b
```

2. **Lister les modèles** :
```bash
ollama list
```

3. **Utiliser un autre modèle** :
```bash
# .env
OLLAMA_MODEL=llama3.2
```

### Problème : Ollama lent

**Symptômes** :
- Réponse > 5 secondes
- CPU/RAM élevé

**Solutions** :

1. **Utiliser un modèle plus léger** :
```bash
ollama pull qwen2.5:1.5b  # Au lieu de 7b
```

2. **Augmenter le timeout** :
```python
# orchestrator.py
response = ollama.chat(
    model=model,
    messages=messages,
    timeout=10  # Au lieu de 5
)
```

3. **Utiliser mode heuristique** :
```bash
# .env
OLLAMA_BASE_URL=  # Laisser vide
```

---

## 🔑 SerpAPI

### Problème : Clé API invalide

**Symptômes** :
```json
{
  "error": "Invalid API key"
}
```

**Solutions** :

1. **Vérifier la clé dans .env** :
```bash
cat backend/.env
# SERPAPI_KEY=votre_vraie_clé
```

2. **Vérifier qu'il n'y a pas d'espaces** :
```bash
# ❌ Mauvais
SERPAPI_KEY= d616083...

# ✅ Bon
SERPAPI_KEY=d616083...
```

3. **Régénérer une clé** :
- https://serpapi.com/dashboard
- Generate new API key

### Problème : Quota dépassé

**Symptômes** :
```json
{
  "error": "You have reached your monthly limit of 100 searches"
}
```

**Solutions** :

1. **Vérifier l'utilisation** :
- https://serpapi.com/dashboard

2. **Attendre le reset** :
- Quota reset le 1er du mois

3. **Upgrader le plan** :
- https://serpapi.com/pricing

4. **Implémenter un cache** :
```python
from functools import lru_cache

@lru_cache(maxsize=100)
def search_flights_cached(origin, destination, date):
    return search_flights(origin, destination, date)
```

### Problème : Pas de résultats

**Symptômes** :
```json
{
  "best_flights": []
}
```

**Solutions** :

1. **Vérifier les codes IATA** :
```python
# ✅ Valides
CDG, JFK, LHR, LAX

# ❌ Invalides
Paris, New York, Londres
```

2. **Vérifier la date** :
```python
# Format: YYYY-MM-DD
"2026-01-20"  # ✅
"20/01/2026"  # ❌
```

3. **Essayer une route populaire** :
```bash
curl "https://serpapi.com/search?engine=google_flights&departure_id=CDG&arrival_id=JFK&api_key=YOUR_KEY"
```

### Problème : Timeout

**Symptômes** :
```
requests.exceptions.Timeout: HTTPSConnectionPool
```

**Solutions** :

1. **Augmenter le timeout** :
```python
response = requests.get(url, params=params, timeout=30)
```

2. **Vérifier la connexion** :
```bash
ping serpapi.com
```

3. **Retry logic** :
```python
import time

for attempt in range(3):
    try:
        response = requests.get(url, params=params, timeout=10)
        break
    except requests.Timeout:
        if attempt < 2:
            time.sleep(2)
        else:
            raise
```

---

## 🌐 Réseau

### Problème : Cannot connect to backend

**Symptômes** :
```
Failed to fetch
net::ERR_CONNECTION_REFUSED
```

**Solutions** :

1. **Vérifier que backend tourne** :
```bash
curl http://localhost:8000/health
```

2. **Vérifier le port** :
```bash
# Backend
netstat -an | grep 8000

# Frontend
netstat -an | grep 5173
```

3. **Vérifier le firewall** :
```bash
# Windows
netsh advfirewall firewall add rule name="Backend" dir=in action=allow protocol=TCP localport=8000

# Linux
sudo ufw allow 8000
```

### Problème : SSL/TLS errors

**Symptômes** :
```
SSL: CERTIFICATE_VERIFY_FAILED
```

**Solutions** :

1. **Mettre à jour certifi** :
```bash
pip install --upgrade certifi
```

2. **Ignorer SSL (DEV seulement)** :
```python
import urllib3
urllib3.disable_warnings()
```

3. **Utiliser HTTP en dev** :
```
http://localhost:8000
```

---

## ⚡ Performance

### Problème : Backend lent

**Symptômes** :
- Réponse > 5 secondes
- CPU élevé

**Solutions** :

1. **Profiler le code** :
```python
import cProfile
cProfile.run('search_flights("CDG", "JFK")')
```

2. **Activer le cache** :
```python
from functools import lru_cache

@lru_cache(maxsize=100)
def get_airport_info(code):
    # ...
```

3. **Utiliser async/await** :
```python
async def search_flights(...):
    results = await asyncio.gather(
        api_call_1(),
        api_call_2()
    )
```

4. **Vérifier les logs** :
```bash
tail -f logs/app.log
```

### Problème : Frontend lent

**Symptômes** :
- Chargement > 3 secondes
- UI qui lag

**Solutions** :

1. **Analyser le bundle** :
```bash
npm run build
npx vite-bundle-visualizer
```

2. **Lazy loading** :
```typescript
const HeavyComponent = lazy(() => import('./HeavyComponent'));
```

3. **Optimiser les images** :
```bash
# Compresser
npm install imagemin
```

4. **React DevTools Profiler** :
- F12 → Profiler
- Enregistrer une session
- Analyser les renders

### Problème : Mémoire élevée

**Symptômes** :
```
MemoryError: Unable to allocate array
```

**Solutions** :

1. **Limiter le cache** :
```python
@lru_cache(maxsize=50)  # Au lieu de 100
```

2. **Nettoyer les ressources** :
```python
def __del__(self):
    self.cleanup()
```

3. **Surveiller** :
```python
import psutil
print(f"Memory: {psutil.virtual_memory().percent}%")
```

---

## 🔍 Debugging

### Activer les logs détaillés

**Backend** :
```python
# main.py
import logging
logging.basicConfig(level=logging.DEBUG)
```

**Frontend** :
```typescript
// App.tsx
console.log('Request:', request);
console.log('Response:', response);
```

### Outils utiles

- **Backend** :
  - FastAPI Docs: http://localhost:8000/docs
  - Postman/Insomnia pour tester API
  - Python debugger (pdb)

- **Frontend** :
  - React DevTools
  - Network tab (F12)
  - Console (F12)

### Tester les composants isolément

**Backend** :
```python
# test.py
from app.mcp.orchestrator import MCPOrchestrator

orchestrator = MCPOrchestrator()
result = await orchestrator.process_message("Vol Paris New York", [])
print(result)
```

**Frontend** :
```bash
npm test
```

---

## 📞 Besoin d'aide ?

Si aucune solution ne fonctionne :

1. **Vérifier les Issues GitHub** :
   - https://github.com/your-username/hephaestus-airport/issues

2. **Créer une Issue** :
   - Décrire le problème
   - Fournir les logs
   - Indiquer l'environnement

3. **Discussions** :
   - https://github.com/your-username/hephaestus-airport/discussions

4. **Email** :
   - support@hephaestus-airport.com

---

*Guide de Dépannage - Janvier 2026*
*Version 1.0.0*