# 🤝 Guide de Contribution - Hephaestus Airport

Merci de votre intérêt pour contribuer à Hephaestus Airport ! Ce guide vous explique comment participer au projet.

---

## 📋 Table des Matières

- [Code de Conduite](#-code-de-conduite)
- [Comment Contribuer](#-comment-contribuer)
- [Signaler un Bug](#-signaler-un-bug)
- [Proposer une Fonctionnalité](#-proposer-une-fonctionnalité)
- [Soumettre une Pull Request](#-soumettre-une-pull-request)
- [Standards de Code](#-standards-de-code)
- [Tests](#-tests)
- [Documentation](#-documentation)

---

## 📜 Code de Conduite

Ce projet adhère à un code de conduite pour garantir un environnement accueillant pour tous.

### Nos engagements

- Respecter tous les contributeurs
- Accepter les critiques constructives
- Se concentrer sur ce qui est le mieux pour la communauté
- Faire preuve d'empathie envers les autres

### Comportements inacceptables

- Langage ou images à caractère sexuel
- Trolling, commentaires insultants ou désobligeants
- Harcèlement public ou privé
- Publication d'informations privées sans permission

---

## 🚀 Comment Contribuer

### 1. Fork le Projet

```bash
# Forker sur GitHub, puis cloner
git clone https://github.com/your-username/hephaestus-airport.git
cd hephaestus-airport
```

### 2. Créer une Branche

```bash
git checkout -b feature/ma-fonctionnalite
# OU
git checkout -b fix/mon-correctif
```

**Convention de nommage** :
- `feature/` : Nouvelle fonctionnalité
- `fix/` : Correction de bug
- `docs/` : Documentation
- `refactor/` : Refactoring
- `test/` : Ajout de tests

### 3. Faire les Modifications

- Code propre et commenté
- Respecter les standards du projet
- Ajouter des tests si nécessaire

### 4. Commit

```bash
git add .
git commit -m "feat: ajout recherche vols multi-escales"
```

**Convention commits** (Conventional Commits) :
```
type(scope): description

[body optionnel]

[footer optionnel]
```

**Types** :
- `feat`: Nouvelle fonctionnalité
- `fix`: Correction de bug
- `docs`: Documentation
- `style`: Formatting
- `refactor`: Refactoring
- `test`: Tests
- `chore`: Maintenance

**Exemples** :
```bash
feat(api): ajout endpoint /hotels
fix(scraper): correction timeout SerpAPI
docs(readme): mise à jour installation
refactor(orchestrator): simplification logique
test(tools): ajout tests unitaires
```

### 5. Push

```bash
git push origin feature/ma-fonctionnalite
```

### 6. Créer une Pull Request

1. Aller sur GitHub
2. Cliquer "New Pull Request"
3. Remplir le template
4. Attendre la review

---

## 🐛 Signaler un Bug

### Avant de signaler

- Vérifier que le bug n'est pas déjà signalé (Issues)
- Vérifier avec la dernière version
- Collecter les informations nécessaires

### Informations à fournir

```markdown
## Description du bug
Une description claire du bug.

## Reproduction
Étapes pour reproduire :
1. Aller sur '...'
2. Cliquer sur '...'
3. Voir l'erreur

## Comportement attendu
Ce qui devrait se passer.

## Comportement actuel
Ce qui se passe réellement.

## Environnement
- OS: [Windows 11]
- Python: [3.11.0]
- Node: [18.0.0]
- Version: [1.0.0]

## Logs
```bash
Coller les logs d'erreur
```

## Screenshots
Si applicable, ajouter des captures d'écran.
```

---

## 💡 Proposer une Fonctionnalité

### Template de proposition

```markdown
## Problème
Quel problème cette fonctionnalité résout-elle ?

## Solution proposée
Description détaillée de la fonctionnalité.

## Alternatives
Autres solutions considérées.

## Contexte additionnel
Mockups, diagrammes, exemples...
```

### Processus

1. Ouvrir une Issue avec le label `enhancement`
2. Discussion avec les mainteneurs
3. Si approuvé, assigner à quelqu'un ou prendre en charge
4. Développer et soumettre PR

---

## 📥 Soumettre une Pull Request

### Checklist

Avant de soumettre, vérifier que :

- [ ] Le code compile/build sans erreur
- [ ] Les tests passent
- [ ] Le code est commenté
- [ ] La documentation est mise à jour
- [ ] Le commit suit la convention
- [ ] La PR a une description claire

### Template PR

```markdown
## Type de changement
- [ ] Bug fix
- [ ] Nouvelle fonctionnalité
- [ ] Breaking change
- [ ] Documentation

## Description
Description détaillée des changements.

## Issue liée
Closes #123

## Tests effectués
- [ ] Tests unitaires
- [ ] Tests d'intégration
- [ ] Tests manuels

## Screenshots
Si applicable.

## Checklist
- [ ] Code propre et commenté
- [ ] Tests ajoutés/mis à jour
- [ ] Documentation mise à jour
- [ ] Pas de warnings
```

### Review Process

1. **Automated checks** : CI/CD passe
2. **Code review** : Un mainteneur review
3. **Changes requested** : Modifications demandées
4. **Approval** : PR approuvée
5. **Merge** : Fusion dans main

---

## 📏 Standards de Code

### Python (Backend)

**Style** : PEP 8

```python
# ✅ Bon
def search_flights(origin: str, destination: str) -> List[Flight]:
    """
    Recherche des vols entre deux aéroports.
    
    Args:
        origin: Code IATA de départ
        destination: Code IATA d'arrivée
        
    Returns:
        Liste des vols trouvés
    """
    if not origin or not destination:
        raise ValueError("Origin and destination required")
    
    return scraper.search(origin, destination)

# ❌ Mauvais
def searchFlights(o,d):
    return scraper.search(o,d)
```

**Linting** :
```bash
# Black (formatting)
black backend/app

# Flake8 (linting)
flake8 backend/app

# MyPy (type checking)
mypy backend/app
```

### TypeScript (Frontend)

**Style** : ESLint + Prettier

```typescript
// ✅ Bon
interface Flight {
  flightNumber: string;
  airline: string;
  price: number;
}

const searchFlights = async (query: string): Promise<Flight[]> => {
  try {
    const response = await fetch('/api/chat', {
      method: 'POST',
      body: JSON.stringify({ message: query })
    });
    return await response.json();
  } catch (error) {
    console.error('Search failed:', error);
    return [];
  }
};

// ❌ Mauvais
const searchFlights = async (q) => {
  const r = await fetch('/api/chat', {
    method: 'POST',
    body: JSON.stringify({ message: q })
  });
  return await r.json();
};
```

**Linting** :
```bash
# ESLint
npm run lint

# Prettier
npm run format
```

### Git

**Branches** :
- `main` : Production
- `develop` : Développement
- `feature/*` : Fonctionnalités
- `fix/*` : Corrections

**Commits** :
- Messages clairs et descriptifs
- Convention Conventional Commits
- Un commit = une modification logique

---

## 🧪 Tests

### Backend (pytest)

```python
# backend/tests/test_tools.py
import pytest
from app.mcp.tools import ToolRegistry

def test_search_flights():
    registry = ToolRegistry()
    result = await registry.execute_tool(
        "search_flights",
        {"origin": "CDG", "destination": "JFK"}
    )
    
    assert result["success"] == True
    assert len(result["data"]["flights"]) > 0

def test_invalid_iata_code():
    registry = ToolRegistry()
    
    with pytest.raises(ValueError):
        await registry.execute_tool(
            "search_flights",
            {"origin": "INVALID", "destination": "JFK"}
        )
```

**Lancer les tests** :
```bash
cd backend
pytest
pytest --cov=app tests/  # Avec coverage
```

### Frontend (Vitest)

```typescript
// frontend/src/App.test.tsx
import { render, screen } from '@testing-library/react';
import { describe, it, expect } from 'vitest';
import App from './App';

describe('App', () => {
  it('renders chat interface', () => {
    render(<App />);
    expect(screen.getByPlaceholderText(/votre message/i)).toBeInTheDocument();
  });

  it('sends message on submit', async () => {
    render(<App />);
    const input = screen.getByPlaceholderText(/votre message/i);
    const button = screen.getByRole('button');
    
    fireEvent.change(input, { target: { value: 'Vol Paris New York' } });
    fireEvent.click(button);
    
    await waitFor(() => {
      expect(screen.getByText(/recherche en cours/i)).toBeInTheDocument();
    });
  });
});
```

**Lancer les tests** :
```bash
cd frontend
npm test
npm run test:coverage  # Avec coverage
```

### Coverage minimum

- **Backend** : 80%
- **Frontend** : 70%

---

## 📚 Documentation

### Code

Commenter :
- Fonctions publiques (docstrings/JSDoc)
- Logique complexe
- Workarounds
- TODOs

```python
# Python
def complex_function(param: str) -> Dict[str, Any]:
    """
    Fonction complexe qui fait quelque chose.
    
    Args:
        param: Description du paramètre
        
    Returns:
        Dictionnaire avec les résultats
        
    Raises:
        ValueError: Si param est invalide
        
    Example:
        >>> complex_function("test")
        {'result': 'success'}
    """
```

```typescript
// TypeScript
/**
 * Recherche des vols via l'API.
 * 
 * @param query - Requête de recherche
 * @returns Promise avec liste de vols
 * @throws Error si la recherche échoue
 * 
 * @example
 * ```typescript
 * const flights = await searchFlights("Paris New York");
 * ```
 */
async function searchFlights(query: string): Promise<Flight[]> {
  // ...
}
```

### README et Docs

Mettre à jour si :
- Nouvelle fonctionnalité
- Changement d'API
- Nouvelle dépendance
- Nouvelle configuration

---

## 🎨 Design Guidelines

### UI/UX

- Interface intuitive
- Responsive (mobile, tablet, desktop)
- Accessibilité (WCAG 2.1)
- Performance (< 3s chargement)

### Colors

```css
/* Primary */
--primary: #667eea;
--primary-dark: #5568d3;

/* Secondary */
--secondary: #764ba2;

/* Status */
--success: #10b981;
--error: #ef4444;
--warning: #f59e0b;

/* Neutral */
--bg: #ffffff;
--text: #1f2937;
```

---

## 🏆 Reconnaissance

Les contributeurs sont listés dans :
- README.md (section Contributors)
- CONTRIBUTORS.md
- Release notes

---

## 📞 Questions ?

- **Issues** : Pour bugs et features
- **Discussions** : Pour questions générales
- **Email** : dev@hephaestus-airport.com

---

## 📄 Licence

En contribuant, vous acceptez que vos contributions soient sous licence MIT.

---

*Merci de contribuer à Hephaestus Airport ! 🙏*