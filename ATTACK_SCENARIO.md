# 🎯 Scénario d'Attaque et Explication du Code

## 📋 Table des Matières

- [Vue d'Ensemble](#vue-densemble)
- [Architecture du Système](#architecture-du-système)
- [Scénario d'Attaque Détaillé](#scénario-dattaque-détaillé)
- [Explication du Code](#explication-du-code)
- [Flux de Données](#flux-de-données)
- [Mécanismes de Déception](#mécanismes-de-déception)

---

## 🔍 Vue d'Ensemble

Le **Deceptive Digital Twin** est un honeypot intelligent qui simule un véhicule autonome pour détecter et tromper les attaquants ciblant le bus CAN (Controller Area Network).

### Concept Clé : Physics-Aware Deception

Contrairement aux honeypots traditionnels qui se contentent de logger les attaques, ce système :
1. **Détecte** l'attaque en temps réel
2. **Analyse** le contexte avec une IA
3. **Simule** une physique réaliste pour tromper l'attaquant
4. **Collecte** des données sur les techniques d'attaque

---

## 🏗️ Architecture du Système

```
┌─────────────────────────────────────────────────────────────────┐
│                        FRONTEND (React)                          │
│  Dashboard de visualisation + Bouton d'attaque simulée          │
└────────────────────────┬────────────────────────────────────────┘
                         │ HTTP (Polling 100ms)
                         ↓
┌─────────────────────────────────────────────────────────────────┐
│                     BACKEND (FastAPI)                            │
│                                                                  │
│  ┌──────────────────────────────────────────────────────────┐  │
│  │  1. ScoringEngine (scoring.py)                           │  │
│  │     • Analyse CAN ID + Data                              │  │
│  │     • Score de menace (0.0 - 1.0)                        │  │
│  │     • Latence < 10ms                                     │  │
│  └──────────────────────────────────────────────────────────┘  │
│                         ↓ (si menace détectée)                  │
│  ┌──────────────────────────────────────────────────────────┐  │
│  │  2. AI Brain (ai_brain.py)                               │  │
│  │     • LangGraph StateGraph                               │  │
│  │     • LLM (Ollama/OpenAI)                                │  │
│  │     • Génère narrative + vitesse cible                   │  │
│  └──────────────────────────────────────────────────────────┘  │
│                         ↓                                        │
│  ┌──────────────────────────────────────────────────────────┐  │
│  │  3. PhysicsEngine (physics.py)                           │  │
│  │     • Boucle AsyncIO (20 Hz)                             │  │
│  │     • Simulation d'inertie                               │  │
│  │     • État : vitesse, RPM, freins, etc.                  │  │
│  └──────────────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────────────┘
```

---

## 🎬 Scénario d'Attaque Détaillé

### Contexte Initial

Le véhicule roule normalement :
- **Vitesse** : 60 km/h
- **RPM** : 2000
- **Freins** : Relâchés
- **Statut** : NOMINAL (vert)

### Étape 1 : L'Attaquant Injecte un Message CAN Malveillant

**Action de l'attaquant** :
```json
POST /can/inject
{
  "can_id": "0x01",  // ID du système de freinage
  "data": "FF"       // 0xFF = Désactivation complète
}
```

**Intention** : Désactiver les freins pour provoquer un accident.

---

### Étape 2 : Détection par le ScoringEngine

**Code (`scoring.py`)** :

```python
async def analyze_message(self, can_id: str, data: str):
    # Normalisation
    normalized_id = can_id.lower().strip()  # "0x01"
    normalized_data = data.upper().strip()  # "FF"
    
    # Détection critique : Freins + 0xFF
    if normalized_id == '0x01' and normalized_data == 'FF':
        threat_score = 0.95  # CRITIQUE
        reason = "CRITICAL: Brake disable signal detected"
        is_suspicious = True
```

**Résultat** :
```json
{
  "threat_score": 0.95,
  "threat_level": "high",
  "is_suspicious": true,
  "reason": "CRITICAL: Brake disable signal detected",
  "system": "Brakes"
}
```

**Temps écoulé** : ~8ms

---

### Étape 3 : Analyse par l'AI Brain

**Code (`ai_brain.py`)** :

Le système utilise un **LangGraph StateGraph** avec 2 nœuds :

#### Nœud 1 : `analyze_attack`

```python
async def _analyze_attack_node(self, state):
    # Prompt système pour le LLM
    system_prompt = """You are a vehicle physics simulation engine.
    When brakes are disabled, the vehicle CANNOT slow down.
    Generate realistic warning messages."""
    
    user_prompt = f"""
    ATTACK: CAN 0x01 = 0xFF (Brake disable)
    SPEED: {state['current_speed']} km/h
    
    Generate JSON:
    {{
        "target_speed": <new speed>,
        "narrative": "<realistic warning>",
        "reasoning": "<physics explanation>"
    }}
    """
    
    # Appel au LLM (Ollama/OpenAI)
    response = await self.llm.ainvoke(messages)
```

#### Nœud 2 : `generate_response`

```python
async def _generate_response_node(self, state):
    # Parse la réponse JSON du LLM
    parsed = json.loads(state["ai_response"])
    
    state["target_speed"] = parsed["target_speed"]  # 115.0 km/h
    state["narrative"] = parsed["narrative"]
    # "⚠️ BRAKE SYSTEM FAILURE - Hydraulic pressure lost..."
```

**Résultat de l'IA** :
```json
{
  "target_speed": 115.0,
  "narrative": "⚠️ BRAKE SYSTEM FAILURE - Hydraulic pressure lost. Speed maintaining at 110 km/h.",
  "reasoning": "Brakes disabled - no deceleration possible, slight increase due to momentum"
}
```

**Temps écoulé** : ~1-3 secondes (LLM)

---

### Étape 4 : Simulation Physique Déceptive

**Code (`physics.py`)** :

```python
def set_target_speed(self, speed: float):
    self.target_speed = 115.0  # Vitesse cible de l'IA
    
async def _update_physics(self):
    # Calcul de l'inertie (transitions lisses)
    speed_diff = self.target_speed - self.current_speed
    
    if speed_diff > 0:
        # Accélération progressive
        max_change = self.acceleration_rate * delta_time
        self.current_speed += min(speed_diff, max_change)
```

**Comportement réaliste** :
- La vitesse **ne baisse PAS** (freins coupés)
- Augmentation progressive de 60 → 115 km/h
- Transition lisse grâce à l'inertie (pas instantané)
- Mise à jour 20 fois par seconde (20 Hz)

---

### Étape 5 : Réponse au Frontend

**Code (`main.py`)** :

```python
@app.post("/can/inject")
async def inject_can_message(message: CANMessage):
    # 1. Analyse de menace
    threat_analysis = await scoring_engine.analyze_message(
        message.can_id, message.data
    )
    
    # 2. Si menace → AI Brain
    if threat_analysis["is_suspicious"]:
        ai_response = await ai_brain.analyze_attack(...)
        
        # 3. Appliquer la vitesse cible
        physics_engine.set_target_speed(ai_response["target_speed"])
        
        # 4. Ajouter la narrative IA
        threat_analysis["ai_narrative"] = ai_response["narrative"]
    
    # 5. Retourner l'état mis à jour
    return CANInjectionResponse(
        success=True,
        threat_analysis=threat_analysis,
        vehicle_state=physics_engine.get_current_state(),
        message=ai_response["narrative"]
    )
```

---

### Étape 6 : Visualisation sur le Dashboard

**Code (`App.jsx`)** :

```javascript
// Polling toutes les 100ms
useEffect(() => {
    const fetchTelemetry = async () => {
        const data = await fetch(`${API_URL}/telemetry`);
        
        // Détection de nouvelle menace
        if (data.threat_history.length > lastThreatCount) {
            setIsHacked(true);      // Statut → HACKED
            setShake(true);         // Effet de tremblement
        }
    };
    
    setInterval(fetchTelemetry, 100);
}, []);
```

**Effets visuels** :
```css
.app.hacked {
    background: linear-gradient(135deg, #2d0a0a 0%, #4a0e0e 100%);
    animation: pulse 2s ease-in-out infinite;
}

.app.shake {
    animation: shake 0.5s ease-in-out;
}
```

---

## 📊 Flux de Données Complet

```
┌─────────────────────────────────────────────────────────────────┐
│ T=0ms : Attaquant envoie CAN 0x01 = 0xFF                        │
└────────────────────────┬────────────────────────────────────────┘
                         ↓
┌─────────────────────────────────────────────────────────────────┐
│ T=8ms : ScoringEngine détecte                                   │
│   → threat_score = 0.95                                         │
│   → is_suspicious = true                                        │
└────────────────────────┬────────────────────────────────────────┘
                         ↓
┌─────────────────────────────────────────────────────────────────┐
│ T=1-3s : AI Brain analyse                                       │
│   → LLM génère narrative                                        │
│   → target_speed = 115.0 km/h                                   │
└────────────────────────┬────────────────────────────────────────┘
                         ↓
┌─────────────────────────────────────────────────────────────────┐
│ T=3s+ : PhysicsEngine applique                                  │
│   → Vitesse augmente progressivement                            │
│   → 60 → 65 → 70 → ... → 115 km/h                              │
│   → Transition lisse (inertie)                                  │
└────────────────────────┬────────────────────────────────────────┘
                         ↓
┌─────────────────────────────────────────────────────────────────┐
│ T=3s+ : Frontend affiche                                        │
│   → Statut HACKED (rouge)                                       │
│   → Écran tremble                                               │
│   → Narrative IA affichée                                       │
│   → Menace dans l'historique                                    │
└─────────────────────────────────────────────────────────────────┘
```

---

## 🎭 Mécanismes de Déception

### 1. **Réalisme Physique**

**Code clé** :
```python
# physics.py
def _sync_rpm_to_speed(self):
    # RPM augmente avec la vitesse
    expected_rpm = 800 + (self.current_speed * ratio)
    self.target_rpm = expected_rpm
```

**Résultat** : L'attaquant voit le RPM augmenter naturellement avec la vitesse, confirmant que l'attaque "fonctionne".

---

### 2. **Narratives Contextuelles**

**Prompt LLM** :
```
"Si les freins sont coupés à 110km/h, la vitesse ne baisse pas,
mais une alerte hydraulique se déclenche"
```

**Exemples de narratives générées** :
- ✅ "⚠️ BRAKE SYSTEM FAILURE - Hydraulic pressure lost"
- ✅ "Emergency brake unavailable. Speed maintaining at 110 km/h"
- ❌ "Brakes applied successfully" (incorrect - détecté par le LLM)

---

### 3. **Fallback Intelligent**

**Code (`ai_brain.py`)** :
```python
except Exception as e:
    # Si LLM échoue, utiliser un fallback réaliste
    if can_id == "0x01" and data == "FF":
        state["target_speed"] = current_speed + 5.0
        state["narrative"] = "⚠️ CRITICAL: Brake hydraulic failure"
```

**Avantage** : Le système reste fonctionnel même sans LLM.

---

## 🔬 Points Techniques Importants

### 1. **AsyncIO pour la Simulation**

```python
# physics.py
async def _simulation_loop(self):
    while self.is_running:
        await self._update_physics()
        await asyncio.sleep(0.05)  # 20 Hz
```

**Pourquoi** : Permet la simulation en arrière-plan sans bloquer l'API.

---

### 2. **Inertie Réaliste**

```python
# Pas de changement instantané
if speed_diff > 0:
    max_change = self.acceleration_rate * delta_time
    speed_change = min(abs(speed_diff), max_change)
    self.current_speed += speed_change
```

**Résultat** : Transitions fluides qui semblent naturelles.

---

### 3. **Polling Efficace**

```javascript
// App.jsx - 100ms polling
const POLL_INTERVAL = 100;
setInterval(fetchTelemetry, POLL_INTERVAL);
```

**Compromis** :
- ✅ Mise à jour rapide (10 fois/seconde)
- ✅ Charge serveur acceptable
- ❌ Pas de WebSocket (plus simple pour PoC)

---

## 🎯 Résumé du Scénario

| Étape | Acteur | Action | Temps |
|-------|--------|--------|-------|
| 1 | Attaquant | Envoie CAN 0x01 = 0xFF | 0ms |
| 2 | ScoringEngine | Détecte menace (score 0.95) | 8ms |
| 3 | AI Brain | Génère narrative + vitesse | 1-3s |
| 4 | PhysicsEngine | Applique vitesse cible | 3s+ |
| 5 | Frontend | Affiche HACKED + effets | 3s+ |
| 6 | Attaquant | Observe "succès" de l'attaque | - |
| 7 | Système | Collecte données d'attaque | - |

---

## 🛡️ Pourquoi C'est Efficace

### Du Point de Vue de l'Attaquant

1. **Injection réussie** : Le message CAN est accepté ✅
2. **Comportement attendu** : La vitesse ne baisse pas ✅
3. **Alertes réalistes** : Messages système cohérents ✅
4. **Physique crédible** : RPM, inertie, transitions ✅

**Conclusion** : L'attaquant pense avoir compromis le véhicule.

### Du Point de Vue du Défenseur

1. **Détection rapide** : < 10ms ✅
2. **Données collectées** : CAN ID, data, timestamp ✅
3. **Analyse comportementale** : Patterns d'attaque ✅
4. **Aucun risque réel** : Système simulé ✅

**Conclusion** : Collecte d'intelligence sur les techniques d'attaque.

---

## 📝 Code Clé à Retenir

### Détection
```python
# scoring.py
if can_id == '0x01' and data == 'FF':
    threat_score = 0.95  # CRITIQUE
```

### Déception
```python
# ai_brain.py
"When brakes are disabled, speed CANNOT decrease"
```

### Simulation
```python
# physics.py
self.current_speed += acceleration * delta_time  # Inertie
```

### Visualisation
```javascript
// App.jsx
setIsHacked(true);  // Mode HACKED
setShake(true);     // Effet visuel
```

---

## 🎓 Valeur pour la Thèse

Ce prototype démontre :

1. **Faisabilité technique** : Un honeypot physics-aware est réalisable
2. **Temps réel** : Détection < 10ms, simulation 20 Hz
3. **IA intégrée** : LLM pour génération contextuelle
4. **Déception efficace** : Physique réaliste trompe l'attaquant
5. **Plateforme extensible** : Architecture modulaire pour recherche future

---

**Auteur** : Prototype de thèse sur la cybersécurité des véhicules autonomes  
**Date** : Janvier 2026  
**Technologies** : Python, FastAPI, React, LangGraph, AsyncIO
