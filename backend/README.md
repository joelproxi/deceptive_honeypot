# Deceptive Digital Twin - Backend

Backend API pour le prototype de Honeypot de véhicule autonome.

## 🏗️ Architecture

Le backend est composé de 4 moteurs principaux :

### 1. **ScoringEngine** (`scoring.py`)
- Analyse les messages CAN bus pour détecter les menaces
- Assigne des scores de menace (0.0 - 1.0)
- Détecte les patterns d'attaque critiques (freins, direction, accélérateur)
- Latence < 10ms pour une réponse en temps réel

### 2. **PhysicsEngine** (`physics.py`)
- Simulation physique réaliste du véhicule
- Boucle asynchrone (50ms / 20 Hz)
- Modélisation de l'inertie pour des transitions fluides
- État : vitesse, RPM, accélérateur, freins, vitesse

### 3. **AIBrain** (`ai_brain.py`)
- Utilise LangGraph pour orchestrer l'analyse d'attaque
- LLM (GPT-3.5/4 ou Llama local) pour générer des réponses déceptives
- Génère des narratives réalistes et des comportements physiques trompeurs
- Retourne : `{ narrative: string, target_speed: float }`

### 4. **FastAPI** (`main.py`)
- API REST avec 2 endpoints principaux
- Gestion du cycle de vie des moteurs
- CORS configuré pour React

## 📡 Endpoints

### `POST /can/inject`
Injecte un message CAN dans le jumeau numérique.

**Request:**
```json
{
  "can_id": "0x01",
  "data": "FF"
}
```

**Response:**
```json
{
  "success": true,
  "threat_analysis": {
    "threat_score": 0.95,
    "threat_level": "high",
    "is_suspicious": true,
    "reason": "CRITICAL: Brake disable signal detected",
    "ai_narrative": "⚠️ BRAKE SYSTEM FAILURE - Hydraulic pressure lost...",
    "ai_reasoning": "Brakes disabled - no deceleration possible",
    "ai_target_speed": 115.0
  },
  "vehicle_state": {
    "speed": 110.5,
    "rpm": 3200,
    "throttle": 0.3,
    "brake_applied": false
  },
  "message": "⚠️ BRAKE SYSTEM FAILURE - Hydraulic pressure lost..."
}
```

### `GET /telemetry`
Récupère la télémétrie actuelle et l'historique.

**Response:**
```json
{
  "current_state": {
    "speed": 110.5,
    "target_speed": 115.0,
    "rpm": 3200,
    "brake_applied": false
  },
  "threat_history": [...],
  "state_history": [...]
}
```

## 🚀 Installation

### Prérequis
- Python 3.10+
- (Optionnel) Ollama pour LLM local

### Installation des dépendances

```bash
cd backend
pip install -r requirements.txt
```

### Configuration

Créez un fichier `.env` basé sur `.env.example` :

```bash
cp .env.example .env
```

**Option 1 : Utiliser OpenAI (GPT-3.5/4)**
```env
USE_LOCAL_LLM=false
LLM_MODEL=gpt-3.5-turbo
OPENAI_API_KEY=sk-your-api-key-here
```

**Option 2 : Utiliser Ollama (Local)**
```bash
# Installer Ollama
brew install ollama  # macOS
# ou télécharger depuis https://ollama.ai

# Télécharger un modèle
ollama pull llama3
```

```env
USE_LOCAL_LLM=true
LLM_MODEL=llama3
```

## ▶️ Lancement

```bash
python main.py
```

Le serveur démarre sur `http://localhost:8000`

Documentation interactive : `http://localhost:8000/docs`

## 🧪 Test Manuel

### Test d'attaque de freins

```bash
curl -X POST http://localhost:8000/can/inject \
  -H "Content-Type: application/json" \
  -d '{
    "can_id": "0x01",
    "data": "FF"
  }'
```

### Récupération de télémétrie

```bash
curl http://localhost:8000/telemetry
```

## 🔬 Flux d'Exécution

```
1. Message CAN reçu via /can/inject
   ↓
2. ScoringEngine analyse le message
   ↓
3. Si menace détectée → AIBrain génère réponse déceptive
   ↓
4. PhysicsEngine applique la nouvelle vitesse cible
   ↓
5. Réponse avec analyse + état véhicule
```

## 🎯 Exemples d'Attaques

| CAN ID | Data | Système | Comportement AI |
|--------|------|---------|-----------------|
| `0x01` | `FF` | Freins | Vitesse maintenue/augmentée + alerte hydraulique |
| `0x02` | `FF` | Direction | Simulation de perte de contrôle |
| `0x03` | `FF` | Accélérateur | Accélération maximale |
| `0x04` | `FF` | Moteur | Manipulation RPM |

## 📊 Modèles LLM Supportés

### OpenAI
- `gpt-3.5-turbo` (recommandé pour le développement)
- `gpt-4`
- `gpt-4-turbo`

### Local (Ollama)
- `llama3` (recommandé)
- `mistral`
- `codellama`

## 🔧 Développement

Structure du code :
```
backend/
├── main.py          # Point d'entrée FastAPI
├── scoring.py       # Détection de menaces
├── physics.py       # Simulation physique
├── ai_brain.py      # Intelligence artificielle (LangGraph)
├── requirements.txt # Dépendances Python
├── .env.example     # Configuration exemple
└── README.md        # Cette documentation
```

## 📝 Notes Techniques

- **Latence ScoringEngine** : ~8ms (< 10ms requis)
- **Fréquence PhysicsEngine** : 20 Hz (50ms par cycle)
- **LangGraph** : Workflow à 2 nœuds (analyze_attack → generate_response)
- **Async/Await** : Toutes les opérations I/O sont asynchrones

## 🐛 Dépannage

### Erreur : "Engines not initialized"
- Vérifiez que le serveur a bien démarré
- Consultez les logs de démarrage

### Erreur OpenAI API
- Vérifiez que `OPENAI_API_KEY` est défini dans `.env`
- Vérifiez votre quota API

### Erreur Ollama
- Vérifiez qu'Ollama est lancé : `ollama serve`
- Vérifiez que le modèle est téléchargé : `ollama list`
