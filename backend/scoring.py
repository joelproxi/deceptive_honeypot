"""
Scoring Engine for CAN Bus Threat Detection
Analyzes CAN bus messages and assigns threat scores based on suspicious patterns.
"""
import asyncio
from typing import Dict, Any
from datetime import datetime


class ScoringEngine:
    """
    Engine to analyze CAN bus messages and detect potential threats.
    Focuses on identifying malicious injections targeting critical vehicle systems.
    """
    
    # Threat score thresholds
    THREAT_LOW = 0.3
    THREAT_MEDIUM = 0.6
    THREAT_HIGH = 0.9
    
    # Critical CAN IDs mapping
    CRITICAL_IDS = {
        '0x01': 'Brakes',
        '0x02': 'Steering',
        '0x03': 'Throttle',
        '0x04': 'Engine',
    }
    
    def __init__(self):
        """Initialize the scoring engine with threat detection rules."""
        self.threat_history: list[Dict[str, Any]] = []
        
    async def analyze_message(self, can_id: str, data: str) -> Dict[str, Any]:
        """
        Analyze a CAN bus message and return a threat assessment.
        
        Args:
            can_id: CAN bus identifier (e.g., '0x01')
            data: Hexadecimal data payload (e.g., 'FF')
            
        Returns:
            Dictionary containing:
                - threat_score: Float between 0 and 1
                - threat_level: String ('low', 'medium', 'high')
                - is_suspicious: Boolean
                - reason: String explaining the assessment
                - timestamp: ISO format timestamp
        """
        # Simulate realistic processing latency (<10ms)
        await asyncio.sleep(0.008)  # 8ms latency
        
        threat_score = 0.0
        reason = "Normal operation"
        is_suspicious = False
        
        # Normalize CAN ID format
        normalized_id = can_id.lower().strip()
        normalized_data = data.upper().strip()
        
        # Critical: Brake system with full disable signal
        if normalized_id == '0x01' and normalized_data == 'FF':
            threat_score = 0.95
            reason = "CRITICAL: Brake disable signal detected (0xFF on brake CAN ID)"
            is_suspicious = True
            
        # Other suspicious patterns for brakes
        elif normalized_id == '0x01' and normalized_data in ['FE', 'FD', 'FC']:
            threat_score = 0.75
            reason = f"HIGH: Suspicious brake signal detected (0x{normalized_data})"
            is_suspicious = True
            
        # Suspicious patterns for other critical systems
        elif normalized_id in ['0x02', '0x03', '0x04']:
            if normalized_data == 'FF':
                threat_score = 0.85
                system_name = self.CRITICAL_IDS.get(normalized_id, 'Unknown')
                reason = f"HIGH: Full disable signal on {system_name} system"
                is_suspicious = True
            elif int(normalized_data, 16) > 200:
                threat_score = 0.65
                system_name = self.CRITICAL_IDS.get(normalized_id, 'Unknown')
                reason = f"MEDIUM: Abnormal value on {system_name} system"
                is_suspicious = True
                
        # Determine threat level
        if threat_score >= self.THREAT_HIGH:
            threat_level = "high"
        elif threat_score >= self.THREAT_MEDIUM:
            threat_level = "medium"
        elif threat_score >= self.THREAT_LOW:
            threat_level = "low"
        else:
            threat_level = "none"
            
        result = {
            "threat_score": round(threat_score, 2),
            "threat_level": threat_level,
            "is_suspicious": is_suspicious,
            "reason": reason,
            "can_id": normalized_id,
            "data": normalized_data,
            "timestamp": datetime.utcnow().isoformat(),
            "system": self.CRITICAL_IDS.get(normalized_id, "Unknown")
        }
        
        # Store in history for analysis
        if is_suspicious:
            self.threat_history.append(result)
            
        return result
    
    def get_threat_history(self) -> list[Dict[str, Any]]:
        """Return the history of detected threats."""
        return self.threat_history
    
    def clear_history(self) -> None:
        """Clear the threat history."""
        self.threat_history.clear()
