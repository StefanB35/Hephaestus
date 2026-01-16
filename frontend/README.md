# 🌐 Frontend - Hephaestus Airport

Interface web React + TypeScript pour Hephaestus Airport.

---

## 🚀 Démarrage Rapide

```bash
# Installation
npm install

# Lancement dev
npm run dev

# Accès
http://localhost:5173
```

---

## 📁 Structure

```
src/
├── main.tsx          # Point d'entrée React
├── App.tsx           # Composant principal
├── App.css           # Styles principaux
├── index.css         # Styles globaux
└── assets/           # Images, icons
```

---

## 🛠️ Développement

### Installation

```bash
# Installer dépendances
npm install

# OU avec yarn
yarn install
```

### Lancement

```bash
# Mode développement (hot reload)
npm run dev

# Build production
npm run build

# Preview build
npm run preview
```

### Linting

```bash
# Linter ESLint
npm run lint

# Auto-fix
npm run lint -- --fix

# Format avec Prettier
npm run format
```

---

## ⚙️ Configuration

### Variables d'environnement

Créer `.env.local` :

```bash
VITE_API_URL=http://localhost:8000
```

### Backend URL

Par défaut, le frontend se connecte à `http://localhost:8000`. Pour changer :

```typescript
// App.tsx
const API_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000';
```

---

## 🎨 Interface

### Composant principal : App.tsx

```typescript
- État : messages, inputValue, isLoading
- Fonction : sendMessage() pour POST /chat
- Affichage : Chat interface + formulaire
```

### Styles

- **App.css** : Styles du composant principal
- **index.css** : Styles globaux (reset, variables CSS)

---

## 🧪 Tests

```bash
# Tests unitaires
npm test

# Tests avec coverage
npm run test:coverage

# Tests UI (Vitest UI)
npm run test:ui
```

---

## 📦 Build

### Production

```bash
# Build
npm run build

# Résultat dans dist/
ls dist/
# index.html
# assets/
```

### Preview

```bash
# Tester le build localement
npm run preview
# http://localhost:4173
```

---

## 🐳 Docker

```dockerfile
FROM node:18-alpine
WORKDIR /app
COPY package*.json ./
RUN npm ci
COPY . .
RUN npm run build
EXPOSE 5173
CMD ["npm", "run", "preview"]
```

```bash
docker build -t hephaestus-frontend .
docker run -p 5173:5173 hephaestus-frontend
```

---

## 🚀 Déploiement

### Vercel (Recommandé)

```bash
# Installer CLI
npm i -g vercel

# Deploy
vercel

# Production
vercel --prod
```

### Netlify

```bash
# Installer CLI
npm i -g netlify-cli

# Deploy
netlify deploy

# Production
netlify deploy --prod
```

### VPS

```bash
# Build
npm run build

# Copier dist/ sur serveur
scp -r dist/* user@server:/var/www/hephaestus/
```

---

## 📚 Technologies

- **React 18** : UI library
- **TypeScript** : Type safety
- **Vite** : Build tool & dev server
- **CSS3** : Styling moderne

---

## 🔧 Scripts disponibles

| Script | Description |
|--------|-------------|
| `npm run dev` | Lance le serveur de développement |
| `npm run build` | Build pour production |
| `npm run preview` | Preview du build |
| `npm run lint` | Linter le code |
| `npm test` | Lancer les tests |

---

## 🐛 Dépannage

### Port déjà utilisé

```bash
# Trouver le processus
lsof -i :5173  # Mac/Linux
netstat -ano | findstr :5173  # Windows

# OU changer de port
npm run dev -- --port 3000
```

### Build échoue

```bash
# Nettoyer
rm -rf node_modules dist
npm install
npm run build
```

### Backend non accessible

Vérifier :
1. Backend tourne sur port 8000
2. CORS configuré
3. URL correcte dans le code

---

## 📝 Licence

MIT

---

## 📚 Documentation

Voir [docs/](../docs/) pour plus d'informations :
- [ARCHITECTURE.md](../docs/ARCHITECTURE.md) - Architecture frontend
- [GUIDE_COMPLET.md](../docs/GUIDE_COMPLET.md) - Guide complet
- [TROUBLESHOOTING.md](../docs/TROUBLESHOOTING.md) - Dépannage
