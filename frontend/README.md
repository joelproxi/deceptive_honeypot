# Deceptive Digital Twin - Frontend

Dashboard de visualisation React pour le prototype de Honeypot de véhicule autonome.

## 🎨 Fonctionnalités

### Visualisation en Temps Réel
- **Polling automatique** : Interroge `/telemetry` toutes les 100ms
- **Jauges circulaires** : Vitesse et RPM avec animations fluides
- **Indicateur de statut** : NOMINAL (vert) ou HACKED (rouge)
- **Effets visuels** : Tremblement et fond rouge lors d'une attaque

### Simulation d'Attaque
- **Bouton "SIMULATE ATTACK"** : Envoie une injection CAN malveillante (Freins coupés)
- **Historique des menaces** : Affiche toutes les attaques détectées avec détails
- **Narratives IA** : Affiche les réponses générées par l'AI Brain

### État du Véhicule
- Vitesse actuelle et cible
- Position de l'accélérateur
- État des freins
- Vitesse actuelle

## 🚀 Installation

### Prérequis
- Node.js 18+ et npm

### Installation des dépendances

```bash
cd frontend
npm install
```

## ▶️ Lancement

```bash
npm run dev
```

Le dashboard sera accessible sur `http://localhost:5173`

**Important** : Le backend doit être lancé sur `http://localhost:8000`

## 🎨 Design

### Palette de Couleurs
- **Background** : Gradient bleu foncé (#0a0e27 → #1a1f3a)
- **Mode HACKED** : Gradient rouge (#2d0a0a → #4a0e0e)
- **Accent Primaire** : Cyan (#00d4ff)
- **Accent Secondaire** : Vert (#00ff88)
- **Danger** : Rouge (#ff3b3b)

### Effets Visuels
- **Glassmorphism** : Cartes avec backdrop-filter blur
- **Animations** :
  - Shake : Tremblement lors d'une attaque
  - Pulse : Pulsation du fond en mode HACKED
  - Smooth transitions : Transitions fluides sur toutes les valeurs
- **Hover effects** : Élévation et glow sur les cartes

## 📊 Composants

### `App.jsx`
Composant principal qui :
- Gère le polling de télémétrie
- Détecte les nouvelles menaces
- Contrôle les animations et effets visuels
- Gère la simulation d'attaque

### `Gauge.jsx`
Jauge circulaire SVG avec :
- Arc de progression animé
- Aiguille rotative
- Affichage de la valeur centrale
- Couleurs personnalisables

### `ThreatHistory.jsx`
Liste des menaces détectées avec :
- Badges de niveau de menace (HIGH, MEDIUM, LOW)
- Détails CAN (ID + données)
- Raison de la détection
- Narrative générée par l'IA

## 🔧 Configuration

### API Backend
L'URL du backend est configurée dans `App.jsx` :

```javascript
const API_URL = 'http://localhost:8000';
```

### Intervalle de Polling
Modifiable dans `App.jsx` :

```javascript
const POLL_INTERVAL = 100; // 100ms
```

## 📱 Responsive

Le dashboard est entièrement responsive :
- Desktop : Grille 2 colonnes pour les jauges
- Mobile : Colonne unique avec ajustements de taille

## 🧪 Test

### Test de Connexion
1. Lancer le backend
2. Lancer le frontend
3. Vérifier l'indicateur de connexion (coin inférieur droit)

### Test d'Attaque
1. Cliquer sur "SIMULATE BRAKE ATTACK"
2. Observer :
   - Changement de statut : NOMINAL → HACKED
   - Effet de tremblement
   - Fond rouge avec pulsation
   - Nouvelle entrée dans l'historique des menaces
   - Changement de vitesse cible

## 🎯 Flux de Données

```
Frontend (100ms polling)
   ↓
GET /telemetry
   ↓
Mise à jour des jauges et état
   ↓
Détection de nouvelles menaces
   ↓
Activation du mode HACKED + effets visuels
```

## 🛠️ Build Production

```bash
npm run build
```

Les fichiers de production seront dans `dist/`

## 📝 Structure des Fichiers

```
frontend/
├── src/
│   ├── components/
│   │   ├── Gauge.jsx          # Jauge circulaire
│   │   ├── Gauge.css
│   │   ├── ThreatHistory.jsx  # Historique des menaces
│   │   └── ThreatHistory.css
│   ├── App.jsx                # Composant principal
│   ├── App.css
│   ├── index.css              # Styles globaux
│   └── main.jsx               # Point d'entrée
├── index.html
├── package.json
└── README.md
```

## 🎨 Personnalisation

### Changer les Couleurs
Modifiez les variables dans `App.css` :

```css
/* Couleur principale */
background: linear-gradient(135deg, #00d4ff 0%, #00ff88 100%);

/* Mode HACKED */
background: linear-gradient(135deg, #2d0a0a 0%, #4a0e0e 100%);
```

### Ajouter de Nouvelles Jauges
Ajoutez simplement un nouveau composant `<Gauge />` dans `App.jsx` :

```jsx
<Gauge
  value={newValue}
  max={maxValue}
  unit="unit"
  label="Label"
  color="#00d4ff"
/>
```
