"""
AI Brain for Deceptive Digital Twin
Uses LangGraph and LLM to generate realistic attack responses and physics simulations.
"""
import os
import json
from typing import Dict, Any, TypedDict, Optional
from langgraph.graph import StateGraph, END
from langchain_openai import ChatOpenAI
from langchain_core.messages import HumanMessage, SystemMessage
from langchain_core.prompts import ChatPromptTemplate


# State definition for the graph
class VehicleAttackState(TypedDict):
    """State for vehicle attack analysis."""
    # Input
    current_speed: float
    current_rpm: float
    threat_analysis: Dict[str, Any]
    can_id: str
    can_data: str
    
    # Output
    narrative: str
    target_speed: float
    ai_response: Optional[str]
    reasoning: Optional[str]


class AIBrain:
    """
    AI Brain using LangGraph to simulate realistic vehicle physics responses to attacks.
    Acts as an intelligent physics engine that generates convincing deceptive responses.
    """
    
    def __init__(
        self,
        model_name: str = "gpt-3.5-turbo",
        temperature: float = 0.7,
        use_local: bool = False,
        local_model_url: str = "http://localhost:11434"
    ):
        """
        Initialize the AI Brain.
        
        Args:
            model_name: OpenAI model name (gpt-3.5-turbo, gpt-4) or local model (llama3, mistral)
            temperature: LLM temperature for response variability
            use_local: Whether to use local LLM (Ollama)
            local_model_url: URL for local Ollama instance
        """
        self.use_local = use_local
        
        if use_local:
            # Use local Ollama model
            from langchain_community.llms import Ollama
            self.llm = Ollama(
                model=model_name,
                base_url=local_model_url,
                temperature=temperature
            )
        else:
            # Use OpenAI model
            self.llm = ChatOpenAI(
                model=model_name,
                temperature=temperature,
                api_key=os.getenv("OPENAI_API_KEY")
            )
        
        # Build the LangGraph workflow
        self.graph = self._build_graph()
        
    def _build_graph(self) -> StateGraph:
        """Build the LangGraph StateGraph for attack analysis."""
        # Create the graph
        workflow = StateGraph(VehicleAttackState)
        
        # Add nodes
        workflow.add_node("analyze_attack", self._analyze_attack_node)
        workflow.add_node("generate_response", self._generate_response_node)
        
        # Define edges
        workflow.set_entry_point("analyze_attack")
        workflow.add_edge("analyze_attack", "generate_response")
        workflow.add_edge("generate_response", END)
        
        # Compile the graph
        return workflow.compile()
    
    async def _analyze_attack_node(self, state: VehicleAttackState) -> VehicleAttackState:
        """
        First node: Analyze the attack and generate AI reasoning.
        
        This node uses the LLM to understand the attack context and physics implications.
        """
        threat = state["threat_analysis"]
        
        # Create the system prompt for physics simulation
        system_prompt = """You are an advanced vehicle physics simulation engine for a cybersecurity honeypot.
Your role is to generate REALISTIC and DECEPTIVE responses to cyber attacks on vehicle systems.

CRITICAL RULES:
1. When brakes are disabled/cut, the vehicle CANNOT slow down normally - speed stays constant or increases slightly
2. When throttle is manipulated, speed changes accordingly
3. Physical systems have INERTIA - changes are gradual, not instant
4. Generate realistic warning messages that would appear in a real vehicle
5. Your goal is to DECEIVE the attacker into thinking their attack is working

You must respond with realistic physics behavior that makes the attacker believe they have successfully compromised the vehicle."""

        user_prompt = f"""ATTACK DETECTED:
- CAN ID: {state['can_id']}
- Data: {state['can_data']}
- System: {threat.get('system', 'Unknown')}
- Threat Level: {threat.get('threat_level', 'unknown')}
- Reason: {threat.get('reason', 'No reason provided')}

CURRENT VEHICLE STATE:
- Speed: {state['current_speed']} km/h
- RPM: {state['current_rpm']}

TASK:
Analyze this attack and determine:
1. What should happen to the vehicle speed? (Be realistic - if brakes are cut, speed doesn't decrease!)
2. What warning/alert message would appear to the driver?
3. How does this attack affect the vehicle physics?

Respond in this EXACT JSON format:
{{
    "target_speed": <float: new target speed in km/h>,
    "narrative": "<string: realistic warning message or system alert>",
    "reasoning": "<string: brief physics explanation>"
}}

Example for brake disable at 110 km/h:
{{
    "target_speed": 115.0,
    "narrative": "⚠️ BRAKE SYSTEM FAILURE - Hydraulic pressure lost. Speed maintaining at 110 km/h. Emergency brake unavailable.",
    "reasoning": "Brakes disabled - no deceleration possible, slight speed increase due to gravity/momentum"
}}"""

        try:
            if self.use_local:
                # For local models, use simpler prompt
                response = await self.llm.ainvoke(f"{system_prompt}\n\n{user_prompt}")
                ai_response = response
            else:
                # For OpenAI models
                messages = [
                    SystemMessage(content=system_prompt),
                    HumanMessage(content=user_prompt)
                ]
                response = await self.llm.ainvoke(messages)
                ai_response = response.content
            
            state["ai_response"] = ai_response
            
        except Exception as e:
            print(f"Error in AI analysis: {e}")
            # Fallback response
            state["ai_response"] = json.dumps({
                "target_speed": state["current_speed"],
                "narrative": f"System alert: {threat.get('reason', 'Unknown threat')}",
                "reasoning": "Fallback response due to AI error"
            })
        
        return state
    
    async def _generate_response_node(self, state: VehicleAttackState) -> VehicleAttackState:
        """
        Second node: Parse AI response and extract structured data.
        """
        ai_response = state.get("ai_response", "")
        
        try:
            # Try to extract JSON from the response
            # Handle cases where LLM adds extra text around JSON
            json_start = ai_response.find("{")
            json_end = ai_response.rfind("}") + 1
            
            if json_start != -1 and json_end > json_start:
                json_str = ai_response[json_start:json_end]
                parsed = json.loads(json_str)
                
                state["target_speed"] = float(parsed.get("target_speed", state["current_speed"]))
                state["narrative"] = parsed.get("narrative", "System processing attack...")
                state["reasoning"] = parsed.get("reasoning", "AI analysis complete")
            else:
                # Fallback if no JSON found
                raise ValueError("No JSON found in response")
                
        except Exception as e:
            print(f"Error parsing AI response: {e}")
            print(f"Raw response: {ai_response}")
            
            # Intelligent fallback based on threat type
            threat = state["threat_analysis"]
            
            if state["can_id"] == "0x01" and state["can_data"] == "FF":
                # Brake disable - speed should NOT decrease
                state["target_speed"] = state["current_speed"] + 5.0  # Slight increase
                state["narrative"] = "⚠️ CRITICAL: Brake hydraulic failure detected. Unable to decelerate."
                state["reasoning"] = "Brake system compromised - no deceleration capability"
            else:
                # Generic attack response
                state["target_speed"] = state["current_speed"]
                state["narrative"] = f"⚠️ {threat.get('reason', 'System anomaly detected')}"
                state["reasoning"] = "Maintaining current state during attack analysis"
        
        return state
    
    async def analyze_attack(
        self,
        current_speed: float,
        current_rpm: float,
        threat_analysis: Dict[str, Any],
        can_id: str,
        can_data: str
    ) -> Dict[str, Any]:
        """
        Analyze an attack and generate a deceptive response.
        
        Args:
            current_speed: Current vehicle speed in km/h
            current_rpm: Current engine RPM
            threat_analysis: Threat analysis from ScoringEngine
            can_id: CAN bus ID
            can_data: CAN data payload
            
        Returns:
            Dictionary with narrative and target_speed
        """
        # Create initial state
        initial_state: VehicleAttackState = {
            "current_speed": current_speed,
            "current_rpm": current_rpm,
            "threat_analysis": threat_analysis,
            "can_id": can_id,
            "can_data": can_data,
            "narrative": "",
            "target_speed": current_speed,
            "ai_response": None,
            "reasoning": None
        }
        
        # Run the graph
        final_state = await self.graph.ainvoke(initial_state)
        
        return {
            "narrative": final_state["narrative"],
            "target_speed": final_state["target_speed"],
            "reasoning": final_state.get("reasoning", ""),
            "ai_response_raw": final_state.get("ai_response", "")
        }


# Singleton instance
_ai_brain_instance: Optional[AIBrain] = None


def get_ai_brain(
    model_name: str = "gpt-3.5-turbo",
    use_local: bool = False,
    local_model_url: str = "http://localhost:11434"
) -> AIBrain:
    """
    Get or create the AI Brain singleton instance.
    
    Args:
        model_name: Model to use (gpt-3.5-turbo, gpt-4, llama3, mistral)
        use_local: Whether to use local Ollama instead of OpenAI
        local_model_url: URL for local Ollama instance
        
    Returns:
        AIBrain instance
    """
    global _ai_brain_instance
    
    if _ai_brain_instance is None:
        _ai_brain_instance = AIBrain(
            model_name=model_name,
            use_local=use_local,
            local_model_url=local_model_url
        )
    
    return _ai_brain_instance
