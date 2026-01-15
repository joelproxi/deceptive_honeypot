"""
FastAPI Backend for Deceptive Digital Twin Honeypot
Refactored for Real-Time Performance (<10ms Response)
Architecture: Reflex vs Reflection
"""
import os
import asyncio
import time
from time import perf_counter
from contextlib import asynccontextmanager
from typing import Dict, Any, Optional

from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException, status, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
import uvicorn

# Load env vars
load_dotenv()

from scoring import ScoringEngine
from physics import PhysicsEngine
from ai_brain import get_ai_brain, AIBrain

# --- 1. Global State (In-Memory) ---
# Thread-safe dictionary for vehicle state
# This allows O(1) access and updates
vehicle_state: Dict[str, Any] = {
    "speed": 60.0,
    "rpm": 2000.0,
    "mode": "NOMINAL",     # NOMINAL or HONEYPOT
    "narrative": "",
    "last_attack": None,
    "target_speed": 60.0
}

# Critical CAN IDs O(1) Lookup Set
CRITICAL_CAN_IDS = {
    "0x01",  # Brakes
    "0x02",  # Steering
    "0x03",  # Throttle
    "0x04"   # Engine
}

# Engines
scoring_engine: Optional[ScoringEngine] = None
physics_engine: Optional[PhysicsEngine] = None
ai_brain: Optional[AIBrain] = None

# --- 2. Pydantic Models ---
class CANMessage(BaseModel):
    can_id: str = Field(..., description="CAN bus identifier (e.g., '0x01')")
    data: str = Field(..., description="Hexadecimal data payload (e.g., 'FF')")

class InjectionResponse(BaseModel):
    success: bool
    mode: str
    response_time_ms: float
    message: str

class TelemetryResponse(BaseModel):
    current_state: Dict[str, Any]
    threat_history: list[Dict[str, Any]]
    mode: str

# --- 3. Background Tasks (Reflection Layer) ---

async def process_ai_analysis(can_id: str, data: str, current_physics_state: Dict[str, Any]):
    """
    Fire-and-Forget AI Analysis Task.
    Runs in background (Reflection Layer) taking 1-3 seconds.
    Updates global state when done.
    """
    global vehicle_state
    
    print(f"🧠 [Reflection] AI Analysis started for {can_id}...")
    
    if not ai_brain or not scoring_engine:
        return

    try:
        # Simulate thinking time if needed or just let LLM lag naturally
        # await asyncio.sleep(1.0) 
        
        # 1. Analyze threat
        threat_analysis = await scoring_engine.analyze_message(can_id, data)
        
        # 2. Ask AI Brain
        ai_response = await ai_brain.analyze_attack(
            current_speed=current_physics_state["speed"],
            current_rpm=current_physics_state["rpm"],
            threat_analysis=threat_analysis,
            can_id=can_id,
            can_data=data
        )
        
        # 3. Update Global State (The "Reflection" update)
        vehicle_state["narrative"] = ai_response["narrative"]
        
        # 4. Update Physics
        if physics_engine:
            physics_engine.set_target_speed(ai_response["target_speed"])
            vehicle_state["target_speed"] = ai_response["target_speed"]
            
        print(f"🧠 [Reflection] AI Analysis complete. Narrative: {ai_response['narrative']}")
        
    except Exception as e:
        print(f"❌ [Reflection] Error in AI analysis: {e}")
        vehicle_state["narrative"] = "⚠️ System anomaly detected (AI Fallback)"

# --- 4. Physics Loop (Async) ---

async def physics_loop():
    """
    Continuous physics simulation loop.
    Runs at 20Hz to simulate inertia.
    """
    print("⚙️ [Physics] Loop started")
    while True:
        if physics_engine:
            # Update physics engine
            await physics_engine._update_physics()
            
            # Sync global state for polling
            state = physics_engine.get_current_state()
            vehicle_state["speed"] = state["speed"]
            vehicle_state["rpm"] = state["rpm"]
            # Keep other state vars in sync if needed
            
        await asyncio.sleep(0.05)  # 20 Hz

# --- 5. Lifespan & App Setup ---

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    global scoring_engine, physics_engine, ai_brain
    
    print("🚀 [System] Starting Deceptive Digital Twin...")
    
    scoring_engine = ScoringEngine()
    physics_engine = PhysicsEngine(initial_speed=60.0, initial_rpm=2000.0)
    
    use_local = os.getenv("USE_LOCAL_LLM", "false").lower() == "true"
    model_name = os.getenv("LLM_MODEL", "llama3" if use_local else "gpt-3.5-turbo")
    ollama_url = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")
    
    try:
        ai_brain = get_ai_brain(
            model_name=model_name, 
            use_local=use_local,
            local_model_url=ollama_url
        )
        print(f"✅ [System] AI Brain: {model_name} (URL: {ollama_url})")
    except Exception as e:
        print(f"⚠️ [System] AI Brain Init Failed: {e}")
    
    await physics_engine.start()
    
    # Start Physics Loop
    asyncio.create_task(physics_loop())
    
    yield
    
    # Shutdown
    if physics_engine:
        await physics_engine.stop()
    print("🛑 [System] Shutdown complete")

app = FastAPI(
    title="Deceptive Digital Twin (Real-Time)",
    lifespan=lifespan
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# --- 6. Endpoints ---

@app.get("/telemetry", response_model=TelemetryResponse)
async def get_telemetry():
    """Polled by Frontend every 100ms"""
    history = []
    if scoring_engine:
        history = scoring_engine.get_threat_history()
        
    return TelemetryResponse(
        current_state={
            "speed": vehicle_state["speed"],
            "rpm": vehicle_state["rpm"],
            "narrative": vehicle_state["narrative"],
            "target_speed": vehicle_state["target_speed"]
        },
        threat_history=history,
        mode=vehicle_state["mode"]
    )

@app.post("/can/inject", response_model=InjectionResponse)
async def inject_can_message(
    message: CANMessage,
    background_tasks: BackgroundTasks
):
    """
    REFLEX API Endpoint.
    Guaranteed response < 10ms.
    """
    # Start timer for precision measurement
    start_time = perf_counter()
    
    can_id_norm = message.can_id.lower().strip()
    data_norm = message.data.upper().strip()
    
    # 1. Reflex Detection O(1)
    is_critical = can_id_norm in CRITICAL_CAN_IDS
    
    response_msg = "Message passed"
    
    if is_critical and data_norm == "FF":
        # 2. Trigger HONEYPOT Mode Immediate
        vehicle_state["mode"] = "HONEYPOT"
        response_msg = "⚠️ CRITICAL THREAT DETECTED - Countermeasures Active"
        
        # 3. Fire-and-Forget AI Analysis (Reflection)
        # We capture current physical state to feed to AI
        current_phys_state = {
            "speed": vehicle_state["speed"],
            "rpm": vehicle_state["rpm"]
        }
        background_tasks.add_task(
            process_ai_analysis, 
            message.can_id, 
            message.data, 
            current_phys_state
        )
    
    # 4. Immediate Return
    elapsed_ms = (perf_counter() - start_time) * 1000
    
    return InjectionResponse(
        success=True,
        mode=vehicle_state["mode"],
        response_time_ms=elapsed_ms,
        message=response_msg
    )

if __name__ == "__main__":
    # Check for uvloop
    try:
        import uvloop
        uvloop.install()
        print("✅ [System] uvloop installed")
    except ImportError:
        print("⚠️ [System] uvloop not found")

    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        loop="uvloop"
    )
