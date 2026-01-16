# 🚀 Guide de Déploiement - Hephaestus Airport

Guide complet pour déployer Hephaestus Airport en production.

---

## 📋 Vue d'ensemble

Ce guide couvre le déploiement de :
- **Backend** : FastAPI sur VPS/Cloud
- **Frontend** : React sur Vercel/Netlify
- **Ollama** : IA sur serveur dédié (optionnel)

---

## 🎯 Architecture Déploiement

```
┌─────────────────────────────────────┐
│      Vercel/Netlify (Frontend)      │
│      https://app.domain.com         │
└──────────────┬──────────────────────┘
               │ HTTPS
               ▼
┌─────────────────────────────────────┐
│       VPS/Cloud (Backend)           │
│       https://api.domain.com        │
│       Port: 8000 (via Nginx)        │
└──────────────┬──────────────────────┘
               │
    ┌──────────┼──────────┐
    ▼          ▼          ▼
┌────────┐ ┌───────┐ ┌──────────┐
│SerpAPI │ │Serveur│ │OurAirports│
│        │ │Ollama │ │   CDN     │
└────────┘ └───────┘ └──────────┘
```

---

## 🖥️ Déploiement Backend

### Option 1 : Docker (Recommandé)

#### 1.1 Créer Dockerfile

`backend/Dockerfile` :
```dockerfile
FROM python:3.11-slim

WORKDIR /app

# Dépendances
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Code
COPY . .

# Port
EXPOSE 8000

# Commande
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
```

#### 1.2 Créer docker-compose.yml

`backend/docker-compose.yml` :
```yaml
version: '3.8'

services:
  backend:
    build: .
    ports:
      - "8000:8000"
    env_file:
      - .env
    restart: unless-stopped
    volumes:
      - ./logs:/app/logs
```

#### 1.3 Build et Run

```bash
cd backend

# Build
docker build -t hephaestus-backend .

# Run
docker run -d \
  -p 8000:8000 \
  --env-file .env \
  --name hephaestus \
  hephaestus-backend

# OU avec docker-compose
docker-compose up -d
```

#### 1.4 Vérifier

```bash
# Logs
docker logs hephaestus

# Status
docker ps

# Test
curl http://localhost:8000/health
```

### Option 2 : Sans Docker

#### 2.1 Installer dépendances

```bash
cd backend

# Python venv
python -m venv venv
source venv/bin/activate  # Linux/Mac
# OU
.\venv\Scripts\activate  # Windows

# Dépendances
pip install -r requirements.txt
```

#### 2.2 Configuration .env Production

```bash
# API Keys
SERPAPI_KEY=your_production_key

# Ollama (si serveur dédié)
OLLAMA_BASE_URL=https://ollama.domain.com

# Server
BACKEND_PORT=8000

# CORS (domaine frontend)
CORS_ORIGINS=https://app.domain.com

# Logs
LOG_LEVEL=INFO
```

#### 2.3 Lancer avec Systemd

`/etc/systemd/system/hephaestus.service` :
```ini
[Unit]
Description=Hephaestus Airport Backend
After=network.target

[Service]
Type=simple
User=www-data
WorkingDirectory=/var/www/hephaestus/backend
Environment="PATH=/var/www/hephaestus/backend/venv/bin"
ExecStart=/var/www/hephaestus/backend/venv/bin/uvicorn app.main:app --host 0.0.0.0 --port 8000
Restart=always

[Install]
WantedBy=multi-user.target
```

```bash
# Activer
sudo systemctl enable hephaestus
sudo systemctl start hephaestus

# Status
sudo systemctl status hephaestus
```

### Configuration Nginx

`/etc/nginx/sites-available/hephaestus` :
```nginx
server {
    listen 80;
    server_name api.domain.com;

    location / {
        proxy_pass http://localhost:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }
}
```

```bash
# Activer
sudo ln -s /etc/nginx/sites-available/hephaestus /etc/nginx/sites-enabled/
sudo nginx -t
sudo systemctl reload nginx
```

### SSL avec Certbot

```bash
# Installer Certbot
sudo apt install certbot python3-certbot-nginx

# Obtenir certificat
sudo certbot --nginx -d api.domain.com

# Auto-renewal
sudo certbot renew --dry-run
```

---

## 🌐 Déploiement Frontend

### Option 1 : Vercel (Recommandé)

#### 1.1 Préparer le projet

`frontend/.env.production` :
```bash
VITE_API_URL=https://api.domain.com
```

`frontend/vercel.json` :
```json
{
  "version": 2,
  "builds": [
    {
      "src": "package.json",
      "use": "@vercel/static-build",
      "config": {
        "distDir": "dist"
      }
    }
  ],
  "routes": [
    {
      "src": "/(.*)",
      "dest": "/index.html"
    }
  ]
}
```

#### 1.2 Déployer

```bash
cd frontend

# Installer Vercel CLI
npm install -g vercel

# Login
vercel login

# Deploy
vercel

# Production
vercel --prod
```

**OU via GitHub** :
1. Push le code sur GitHub
2. Importer sur Vercel (https://vercel.com/new)
3. Configurer les variables d'environnement
4. Deploy automatique

### Option 2 : Netlify

#### 2.1 Préparer

`frontend/netlify.toml` :
```toml
[build]
  command = "npm run build"
  publish = "dist"

[[redirects]]
  from = "/*"
  to = "/index.html"
  status = 200

[build.environment]
  VITE_API_URL = "https://api.domain.com"
```

#### 2.2 Déployer

```bash
cd frontend

# Installer Netlify CLI
npm install -g netlify-cli

# Login
netlify login

# Deploy
netlify deploy

# Production
netlify deploy --prod
```

**OU via GitHub** :
1. Push sur GitHub
2. Importer sur Netlify (https://app.netlify.com/start)
3. Configurer build settings
4. Deploy automatique

### Option 3 : VPS

#### 3.1 Build

```bash
cd frontend
npm run build
```

#### 3.2 Copier sur serveur

```bash
# SCP
scp -r dist/* user@server:/var/www/hephaestus/frontend/

# OU rsync
rsync -avz dist/ user@server:/var/www/hephaestus/frontend/
```

#### 3.3 Nginx config

`/etc/nginx/sites-available/hephaestus-frontend` :
```nginx
server {
    listen 80;
    server_name app.domain.com;
    root /var/www/hephaestus/frontend;
    index index.html;

    location / {
        try_files $uri $uri/ /index.html;
    }

    # Cache assets
    location ~* \.(js|css|png|jpg|jpeg|gif|ico|svg)$ {
        expires 1y;
        add_header Cache-Control "public, immutable";
    }
}
```

```bash
sudo ln -s /etc/nginx/sites-available/hephaestus-frontend /etc/nginx/sites-enabled/
sudo nginx -t
sudo systemctl reload nginx
```

---

## 🤖 Déploiement Ollama

### Option 1 : Serveur Dédié (Recommandé)

**Prérequis** :
- GPU NVIDIA (recommandé)
- 8GB+ RAM
- Ubuntu 20.04+

```bash
# Installer Ollama
curl -fsSL https://ollama.ai/install.sh | sh

# Pull model
ollama pull qwen2.5:1.5b

# Lancer comme service
sudo systemctl enable ollama
sudo systemctl start ollama

# Vérifier
curl http://localhost:11434/api/tags
```

### Configuration Nginx pour Ollama

`/etc/nginx/sites-available/ollama` :
```nginx
server {
    listen 80;
    server_name ollama.domain.com;

    location / {
        proxy_pass http://localhost:11434;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
    }
}
```

### Backend .env

```bash
OLLAMA_BASE_URL=https://ollama.domain.com
```

### Option 2 : Sans Ollama (Mode Heuristique)

Si pas de GPU ou serveur dédié :

```bash
# Backend .env
OLLAMA_BASE_URL=  # Laisser vide
```

L'application utilisera automatiquement la détection heuristique.

---

## 🔒 Sécurité Production

### 1. Secrets Management

**Ne jamais commiter** :
- `.env`
- API keys
- Passwords

**Utiliser** :
- Variables d'environnement
- Secrets managers (AWS Secrets Manager, Vault)
- GitHub Secrets (pour CI/CD)

### 2. CORS

```python
# backend/app/main.py
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "https://app.domain.com",
        "https://www.domain.com"
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
```

### 3. Rate Limiting

```python
from slowapi import Limiter, _rate_limit_exceeded_handler
from slowapi.util import get_remote_address

limiter = Limiter(key_func=get_remote_address)
app.state.limiter = limiter

@app.post("/chat")
@limiter.limit("10/minute")
async def chat(request: Request, chat_request: ChatRequest):
    # ...
```

### 4. HTTPS

Toujours utiliser HTTPS en production :
- Certificat SSL (Let's Encrypt gratuit)
- Redirection HTTP → HTTPS
- HSTS headers

### 5. Firewall

```bash
# UFW (Ubuntu)
sudo ufw allow 80/tcp
sudo ufw allow 443/tcp
sudo ufw allow 22/tcp
sudo ufw enable
```

---

## 📊 Monitoring

### 1. Logs

**Backend logs** :
```python
import logging

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('logs/app.log'),
        logging.StreamHandler()
    ]
)
```

**Nginx logs** :
```nginx
access_log /var/log/nginx/hephaestus_access.log;
error_log /var/log/nginx/hephaestus_error.log;
```

### 2. Métriques

**Prometheus** :
```python
from prometheus_fastapi_instrumentator import Instrumentator

Instrumentator().instrument(app).expose(app)
```

**Grafana Dashboard** :
- Temps de réponse
- Taux d'erreur
- Utilisation CPU/RAM
- Requêtes/minute

### 3. Alertes

**Uptime monitoring** :
- UptimeRobot (gratuit)
- Pingdom
- StatusCake

**Alertes email/SMS** si :
- API down
- Erreur rate > 5%
- Quota SerpAPI > 80%

---

## 🔄 CI/CD

### GitHub Actions

`.github/workflows/deploy.yml` :
```yaml
name: Deploy

on:
  push:
    branches: [main]

jobs:
  deploy-backend:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v2
      
      - name: Deploy to VPS
        uses: appleboy/ssh-action@master
        with:
          host: ${{ secrets.VPS_HOST }}
          username: ${{ secrets.VPS_USER }}
          key: ${{ secrets.VPS_KEY }}
          script: |
            cd /var/www/hephaestus/backend
            git pull
            docker-compose up -d --build

  deploy-frontend:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v2
      
      - name: Deploy to Vercel
        uses: amondnet/vercel-action@v20
        with:
          vercel-token: ${{ secrets.VERCEL_TOKEN }}
          vercel-org-id: ${{ secrets.ORG_ID }}
          vercel-project-id: ${{ secrets.PROJECT_ID }}
          vercel-args: '--prod'
```

---

## 💾 Backup

### 1. Logs

```bash
# Rotation automatique
sudo nano /etc/logrotate.d/hephaestus

/var/www/hephaestus/backend/logs/*.log {
    daily
    missingok
    rotate 14
    compress
    delaycompress
    notifempty
}
```

### 2. Configuration

```bash
# Backup .env
cp backend/.env backend/.env.backup

# Backup automatique
0 0 * * * /usr/bin/rsync -avz /var/www/hephaestus/backend/.env /backup/
```

---

## ✅ Checklist Déploiement

### Avant déploiement

- [ ] Tests passés localement
- [ ] Variables d'environnement configurées
- [ ] CORS configuré pour domaine production
- [ ] SSL certificat obtenu
- [ ] Logs configurés
- [ ] Monitoring mis en place

### Après déploiement

- [ ] Health check OK
- [ ] Frontend accessible
- [ ] API répond correctement
- [ ] Recherche de vols fonctionne
- [ ] Logs s'écrivent
- [ ] Alertes configurées
- [ ] Backup fonctionnel

---

## 🚨 Rollback

En cas de problème :

### Backend

```bash
# Docker
docker-compose down
docker-compose up -d --build <previous_tag>

# Systemd
sudo systemctl restart hephaestus
```

### Frontend

```bash
# Vercel
vercel rollback

# Netlify
netlify rollback
```

---

## 📚 Ressources

- **Docker** : https://docs.docker.com
- **Vercel** : https://vercel.com/docs
- **Netlify** : https://docs.netlify.com
- **Nginx** : https://nginx.org/en/docs
- **Certbot** : https://certbot.eff.org

---

*Guide de Déploiement - Janvier 2026*
*Version 1.0.0*