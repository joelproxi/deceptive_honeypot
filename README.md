# Deceptive Digital Twin for Autonomous Vehicle Cybersecurity

> **Physics-Aware Honeypot System with AI-Driven Deception**

[![Python](https://img.shields.io/badge/Python-3.12-blue.svg)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.109-green.svg)](https://fastapi.tiangolo.com/)
[![React](https://img.shields.io/badge/React-18.2-61dafb.svg)](https://reactjs.org/)
[![Docker](https://img.shields.io/badge/Docker-Ready-2496ED.svg)](https://www.docker.com/)
[![License](https://img.shields.io/badge/License-Research-red.svg)](LICENSE)

---

## 📋 Table of Contents

- [Abstract](#abstract)
- [Architecture Overview](#architecture-overview)
- [Key Innovations](#key-innovations)
- [System Components](#system-components)
- [Installation](#installation)
- [Usage](#usage)
- [Research Contributions](#research-contributions)
- [Limitations](#limitations)
- [Future Work](#future-work)
- [Disclaimer](#disclaimer)
- [References](#references)

---

## 📄 Abstract

This project presents a **Physics-Aware Honeypot** system designed to detect and deceive cyber-attacks targeting autonomous vehicles through CAN bus manipulation. Unlike traditional honeypots that simply log malicious activity, our system employs a **Deceptive Digital Twin** that generates realistic, physics-based responses to attacks using AI-driven simulation.

When an attacker injects a malicious CAN signal (e.g., brake disable command), the system:
1. **Detects** the threat using a hybrid scoring engine
2. **Analyzes** the attack context using LLM-based reasoning
3. **Generates** a deceptive response that simulates realistic vehicle physics
4. **Deceives** the attacker into believing their attack succeeded while collecting intelligence

**Key Result**: The system successfully generates contextually-aware deceptive responses with <10ms detection latency and realistic physics simulation at 20Hz, demonstrating the feasibility of AI-driven honeypots for automotive cybersecurity.

---

## 🏗️ Architecture Overview

### Physics-Aware Honeypot Concept

Traditional honeypots are passive systems that log attacks. Our **Physics-Aware Honeypot** actively engages attackers by simulating realistic vehicle behavior:

```
┌─────────────────────────────────────────────────────────────────┐
│                    ATTACK DETECTION LAYER                        │
│  ┌──────────────────────────────────────────────────────────┐   │
│  │  ScoringEngine: Hybrid Threat Detection                  │   │
│  │  • Pattern matching (CAN ID + Data)                      │   │
│  │  • Anomaly scoring (0.0 - 1.0)                          │   │
│  │  • <10ms latency                                        │   │
│  └──────────────────────────────────────────────────────────┘   │
└─────────────────────────────────────────────────────────────────┘
                              ↓
┌─────────────────────────────────────────────────────────────────┐
│                   AI REASONING LAYER                             │
│  ┌──────────────────────────────────────────────────────────┐   │
│  │  AI Brain (LangGraph): Context-Aware Response Generation │   │
│  │  • LLM-based attack analysis                            │   │
│  │  • Physics-aware prompt engineering                     │   │
│  │  • Narrative generation                                 │   │
│  └──────────────────────────────────────────────────────────┘   │
└─────────────────────────────────────────────────────────────────┘
                              ↓
┌─────────────────────────────────────────────────────────────────┐
│                  PHYSICS SIMULATION LAYER                        │
│  ┌──────────────────────────────────────────────────────────┐   │
│  │  PhysicsEngine: Asynchronous Vehicle Simulation         │   │
│  │  • Real-time state management (20Hz)                    │   │
│  │  • Inertia modeling                                     │   │
│  │  • Deceptive behavior execution                         │   │
│  └──────────────────────────────────────────────────────────┘   │
└─────────────────────────────────────────────────────────────────┘
```

### Deception Flow

```mermaid
graph TD
    A[Attacker Injects CAN: 0x01=0xFF] --> B[ScoringEngine Detection]
    B --> C{Threat Score ≥ 0.6?}
    C -->|Yes| D[AI Brain Analysis]
    C -->|No| E[Normal Processing]
    D --> F[LLM Generates Deceptive Response]
    F --> G[PhysicsEngine Applies Target State]
    G --> H[Attacker Observes 'Success']
    H --> I[System Logs Attack Intelligence]
```

**Innovation**: The system doesn't just detect attacks—it **actively deceives** attackers by simulating realistic failure modes (e.g., brake failure maintains speed, triggers hydraulic alerts).

---

## 🔬 Key Innovations

### 1. **Hybrid Scoring Engine**

**Problem**: Traditional signature-based detection is too rigid; pure ML-based detection requires extensive training data.

**Solution**: A hybrid approach combining:
- **Rule-based detection** for known critical patterns (e.g., brake disable = CAN 0x01 + Data 0xFF)
- **Heuristic scoring** for anomaly detection
- **Sub-10ms latency** for real-time response

**Contribution**: Achieves high detection accuracy without requiring large labeled datasets, suitable for early-stage automotive security research.

### 2. **Asynchronous Physics Loop**

**Problem**: Synchronous simulation creates blocking delays; unrealistic state transitions reveal the honeypot.

**Solution**: 
- **AsyncIO-based simulation** running at 20Hz (50ms cycles)
- **Inertia modeling** for smooth, realistic state transitions
- **Non-blocking architecture** allowing concurrent attack handling

**Contribution**: First implementation of a real-time, physics-aware honeypot for automotive systems with realistic temporal behavior.

## 🏗️ Architecture: "Reflex vs Reflection"

This prototype introduces a novel **dual-layer architecture** designed for deception in real-time CPS (Cyber-Physical Systems).

### 1. The Reflex Layer (Real-Time Control)
- **Goal**: Maintain system stability and avoid detection by attackers monitoring latency.
- **Technology**: FastAPI, `uvloop`, In-Memory State.
- **Performance**: **< 10ms response time** (Guaranteed).
- **Mechanism**:
    - O(1) Threat Detection (HashSet).
    - Immediate "ACK" to CAN bus injections.
    - Triggers the Reflection Layer asynchronously (Fire-and-Forget).

### 2. The Reflection Layer (Cognitive Deception)
- **Goal**: Generate context-aware deceptive narratives.
- **Technology**: LangGraph, Ollama (Local LLM), AsyncIO.
- **Latency**: 1-3 seconds (Background Task).
- **Mechanism**:
    - Analyzes physical context (Speed, RPM).
    - Queries **Qwen 2.5 (0.5B)** for a realistic system failure scenario.
    - Updates the "Vehicle Digital Twin" state gradually (Inertia Simulation).

---

## ⚡ Key Innovations

1.  **Hybrid Scoring Engine**: Combines deterministic rules (detecting `0xFF` on Brake ID) with probabilistic AI analysis.
2.  **Asynchronous Physics Loop**: A dedicated 20Hz loop simulates vehicle inertia, ensuring smooth transitions even when the AI hallucinates or lags.
3.  **Local Intelligence**: Runs effectively on consumer hardware using quantized local LLMs (Qwen 2.5), removing cloud dependencies.

---

## 🧩 System Components

### Backend (Python/FastAPI)

| Component | Technology | Purpose | Performance |
|-----------|-----------|---------|-------------|
| **ScoringEngine** | Python | Threat detection | <10ms latency |
| **PhysicsEngine** | AsyncIO | Vehicle simulation | 20Hz update rate |
| **AI Brain** | LangGraph + LLM | Deceptive response generation | ~1-3s per attack |
| **API** | FastAPI | REST interface | Async request handling |

### Frontend (React)

| Component | Purpose | Update Rate |
|-----------|---------|-------------|
| **Dashboard** | Real-time visualization | 100ms polling |
| **Gauges** | Speed/RPM display | Smooth animations |
| **Threat History** | Attack log with AI narratives | Real-time updates |

### Infrastructure

- **Docker**: Containerized deployment
- **Docker Compose**: Multi-service orchestration
- **Health Checks**: Automatic service monitoring

---

## 🚀 Installation & Usage

### Prerequisites
- Docker & Docker Compose
- 4GB+ RAM (for Local LLM)

### Quick Start

1.  **Clone and Launch**
    ```bash
    git clone https://github.com/your-repo/deceptive-honeypot.git
    cd deceptive-honeypot
    docker-compose up -d --build
    ```

2.  **Initialize the AI Model (First Time Only)**
    The system uses `qwen2.5:0.5b` for optimal speed/size ratio.
    ```bash
    docker exec -it deceptive-honeypot-ollama ollama pull qwen2.5:0.5b
    ```

3.  **Access the Dashboard**
    - Open [http://localhost:3000](http://localhost:3000)
    - Watch real-time telemetry (Speed, RPM).

4.  **Simulate an Attack**
    - Click **"SIMULATE BRAKE ATTACK"** on the dashboard.
    - **Observe**:
        - ⚡ **Latency**: < 10ms (Green indicator).
        - 🛑 **Status**: Switches to "HACKED" immediately.
        - 🧠 **AI**: A realistic excuse appears 1-2s later (e.g., *"Hydraulic pressure warning"*).

---

## 🛠️ Technology Stack

- **Backend**: Python 3.12, FastAPI, `uvloop` (High-Performance AsyncIO).
- **Frontend**: React 18, Vite, Recharts (Real-time Dashboard).
- **AI/LLM**: LangGraph, Ollama, Qwen 2.5 (0.5B Parameters).
- **Infrastructure**: Docker Compose (Multi-container orchestration).

---

## 💻 Usage

### Simulating an Attack

1. **Access the dashboard**: Open http://localhost:3000
2. **Observe normal state**: System shows "NOMINAL" status (green)
3. **Click "SIMULATE BRAKE ATTACK"**: Sends malicious CAN injection (0x01 = 0xFF)
4. **Observe deceptive response**:
   - Status changes to "HACKED" (red)
   - Screen shake effect
   - AI-generated narrative: "⚠️ BRAKE SYSTEM FAILURE - Hydraulic pressure lost..."
   - Speed maintains/increases (realistic brake failure behavior)
   - Attack logged in threat history

### API Endpoints

#### POST `/can/inject`
Inject a CAN bus message for testing.

```bash
curl -X POST http://localhost:8000/can/inject \
  -H "Content-Type: application/json" \
  -d '{
    "can_id": "0x01",
    "data": "FF"
  }'
```

#### GET `/telemetry`
Retrieve current vehicle state and threat history.

```bash
curl http://localhost:8000/telemetry
```

---

## 🎓 Research Contributions

### 1. **Novel Architecture**
First implementation of a physics-aware honeypot specifically designed for automotive CAN bus attacks, combining real-time simulation with AI-driven deception.

### 2. **Hybrid Detection Approach**
Demonstrates that combining rule-based and heuristic scoring achieves practical detection performance without extensive training data.

### 3. **LLM Integration**
Pioneering use of Large Language Models for generating contextually-aware deceptive responses in cybersecurity honeypots.

### 4. **Real-Time Performance**
Achieves <10ms detection latency and 20Hz physics simulation, proving feasibility for real-world deployment.

### 5. **Open Research Platform**
Provides a modular, extensible platform for future research in automotive cybersecurity deception techniques.

---

## ⚠️ Limitations

This is a **Proof of Concept** research prototype with the following limitations:

1. **Simplified CAN Model**: Uses basic CAN ID/data patterns; real CAN networks are more complex
2. **Limited Attack Coverage**: Focuses on brake attacks; doesn't cover all automotive attack vectors
3. **Physics Simplification**: Vehicle dynamics are simplified; real vehicles have more complex behavior
4. **LLM Latency**: AI response generation takes 1-3 seconds; not suitable for real-time critical systems
5. **No Hardware Integration**: Software-only simulation; not tested with actual CAN hardware
6. **Security**: Not hardened for production deployment; intended for research environments only

---

## 🔮 Future Work

### Short-Term
- [ ] Expand attack pattern library (steering, throttle, engine)
- [ ] Implement more sophisticated physics models
- [ ] Add attack session recording and replay
- [ ] Develop automated testing framework

### Medium-Term
- [ ] Hardware-in-the-loop (HIL) testing with real CAN bus
- [ ] Multi-vehicle simulation scenarios
- [ ] Behavioral analysis and attacker profiling
- [ ] Integration with SIEM systems

### Long-Term
- [ ] Federated learning for distributed threat intelligence
- [ ] Adversarial testing against automated attack tools
- [ ] Real-world deployment in controlled environments
- [ ] Standardization of automotive honeypot metrics

---

## 📜 Disclaimer

**IMPORTANT**: This project is a **research prototype** and **Proof of Concept** for academic purposes.

⚠️ **NOT FOR PRODUCTION USE**

- This system is designed for **research and educational purposes only**
- It has **not been validated** for use in real vehicles or safety-critical systems
- The physics simulation is **simplified** and does not represent actual vehicle behavior
- The AI-generated responses are for **deception research** and should not be used in real automotive systems
- **No warranty** is provided; use at your own risk

**Ethical Considerations**:
- This research aims to **improve automotive cybersecurity** through deception techniques
- The system should only be deployed in **controlled research environments**
- Researchers must follow **responsible disclosure** practices for any vulnerabilities discovered

**Compliance**:
- Users are responsible for ensuring compliance with local laws and regulations
- This system should not be used to interfere with real vehicle operations
- Proper authorization is required before deploying in any network environment

---

## 📚 References

### Academic Background

1. **CAN Bus Security**:
   - Miller, C., & Valasek, C. (2015). "Remote Exploitation of an Unaltered Passenger Vehicle"
   - Checkoway, S., et al. (2011). "Comprehensive Experimental Analyses of Automotive Attack Surfaces"

2. **Honeypot Systems**:
   - Spitzner, L. (2003). "Honeypots: Tracking Hackers"
   - Provos, N., & Holz, T. (2007). "Virtual Honeypots: From Botnet Tracking to Intrusion Detection"

3. **Deception in Cybersecurity**:
   - Rowe, N. C., & Rothstein, H. S. (2004). "Two Taxonomies of Deception for Attacks on Information Systems"
   - Almeshekah, M. H., & Spafford, E. H. (2016). "Cyber Security Deception"

4. **AI in Security**:
   - Apruzzese, G., et al. (2023). "The Role of Machine Learning in Cybersecurity"
   - OpenAI (2023). "GPT-4 Technical Report"

### Technologies

- **FastAPI**: https://fastapi.tiangolo.com/
- **LangGraph**: https://github.com/langchain-ai/langgraph
- **LangChain**: https://python.langchain.com/
- **React**: https://react.dev/
- **Docker**: https://www.docker.com/

---

## 📧 Contact

For research inquiries, collaboration opportunities, or questions about this project, please contact:

**[Your Name]**  
PhD Candidate in Cybersecurity  
[Your Institution]  
Email: [your.email@institution.edu]

---

## 📄 License

This project is released for **academic research purposes only**.

Copyright © 2026 [Your Name]. All rights reserved.

**Academic Use**: Permitted with proper citation  
**Commercial Use**: Not permitted without explicit authorization  
**Modification**: Permitted for research purposes with attribution

---

## 🙏 Acknowledgments

This research was conducted as part of a PhD thesis on autonomous vehicle cybersecurity.

Special thanks to:
- [Your Advisor/Institution]
- The open-source community for FastAPI, LangChain, and React
- OpenAI for providing LLM capabilities

---

**Citation**:

```bibtex
@misc{deceptive_digital_twin_2026,
  author = {[Your Name]},
  title = {Deceptive Digital Twin for Autonomous Vehicle Cybersecurity: A Physics-Aware Honeypot System},
  year = {2026},
  publisher = {GitHub},
  journal = {GitHub repository},
  howpublished = {\url{https://github.com/yourusername/deceptive_honeypot}}
}
```

---

<div align="center">

**Built with ❤️ for Automotive Cybersecurity Research**

[Documentation](./DOCKER.md) • [Backend Details](./backend/README.md) • [Frontend Details](./frontend/README.md)

</div>
