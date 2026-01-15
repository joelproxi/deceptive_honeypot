"""
Physics Engine for Vehicle Digital Twin Simulation
Simulates realistic vehicle physics with inertia and smooth state transitions.
"""
import asyncio
from typing import Dict, Any, Optional
from datetime import datetime
import math


class PhysicsEngine:
    """
    Simulates realistic vehicle physics to create a convincing digital twin.
    Maintains vehicle state (speed, RPM, etc.) and applies inertia for smooth transitions.
    """
    
    def __init__(
        self,
        initial_speed: float = 0.0,
        initial_rpm: float = 800.0,
        update_interval: float = 0.05  # 50ms update cycle (20 Hz)
    ):
        """
        Initialize the physics engine.
        
        Args:
            initial_speed: Starting speed in km/h
            initial_rpm: Starting engine RPM
            update_interval: Time between physics updates in seconds
        """
        self.current_speed = initial_speed
        self.target_speed = initial_speed
        self.current_rpm = initial_rpm
        self.target_rpm = initial_rpm
        
        self.update_interval = update_interval
        self.is_running = False
        self._task: Optional[asyncio.Task] = None
        
        # Physics parameters for realistic simulation
        self.acceleration_rate = 5.0  # km/h per second
        self.deceleration_rate = 8.0  # km/h per second (braking is faster)
        self.rpm_change_rate = 500.0  # RPM per second
        
        # Vehicle state
        self.brake_applied = False
        self.throttle_position = 0.0  # 0.0 to 1.0
        self.gear = 1
        
        # Telemetry history
        self.state_history: list[Dict[str, Any]] = []
        self.max_history_size = 100
        
    async def start(self) -> None:
        """Start the physics simulation loop."""
        if self.is_running:
            return
            
        self.is_running = True
        self._task = asyncio.create_task(self._simulation_loop())
        
    async def stop(self) -> None:
        """Stop the physics simulation loop."""
        self.is_running = False
        if self._task:
            self._task.cancel()
            try:
                await self._task
            except asyncio.CancelledError:
                pass
                
    async def _simulation_loop(self) -> None:
        """Main physics simulation loop running asynchronously."""
        while self.is_running:
            try:
                await self._update_physics()
                await asyncio.sleep(self.update_interval)
            except asyncio.CancelledError:
                break
            except Exception as e:
                print(f"Physics engine error: {e}")
                
    async def _update_physics(self) -> None:
        """Update vehicle physics state with smooth transitions (inertia)."""
        delta_time = self.update_interval
        
        # Calculate speed change with inertia
        speed_diff = self.target_speed - self.current_speed
        
        if abs(speed_diff) > 0.1:  # Only update if difference is significant
            if speed_diff > 0:
                # Accelerating
                max_change = self.acceleration_rate * delta_time
                speed_change = min(abs(speed_diff), max_change)
                self.current_speed += speed_change
            else:
                # Decelerating
                max_change = self.deceleration_rate * delta_time
                speed_change = min(abs(speed_diff), max_change)
                self.current_speed -= speed_change
                
        # Ensure speed doesn't go negative
        self.current_speed = max(0.0, self.current_speed)
        
        # Calculate RPM change with inertia
        rpm_diff = self.target_rpm - self.current_rpm
        
        if abs(rpm_diff) > 10:  # Only update if difference is significant
            max_rpm_change = self.rpm_change_rate * delta_time
            rpm_change = min(abs(rpm_diff), max_rpm_change)
            
            if rpm_diff > 0:
                self.current_rpm += rpm_change
            else:
                self.current_rpm -= rpm_change
                
        # Keep RPM in realistic range
        self.current_rpm = max(800.0, min(7000.0, self.current_rpm))
        
        # Simulate realistic RPM based on speed and gear
        self._sync_rpm_to_speed()
        
        # Store state in history
        self._record_state()
        
    def _sync_rpm_to_speed(self) -> None:
        """Synchronize RPM with current speed based on gear ratio."""
        # Simplified gear ratio simulation
        gear_ratios = {
            1: 100,  # Low gear: high RPM per km/h
            2: 70,
            3: 50,
            4: 35,
            5: 25   # High gear: low RPM per km/h
        }
        
        if self.current_speed > 0:
            ratio = gear_ratios.get(self.gear, 50)
            expected_rpm = 800 + (self.current_speed * ratio)
            
            # Smooth transition to expected RPM
            self.target_rpm = expected_rpm
        else:
            self.target_rpm = 800.0  # Idle RPM
            
    def _record_state(self) -> None:
        """Record current state to history."""
        state = {
            "speed": round(self.current_speed, 2),
            "rpm": round(self.current_rpm, 0),
            "throttle": round(self.throttle_position, 2),
            "brake_applied": self.brake_applied,
            "gear": self.gear,
            "timestamp": datetime.utcnow().isoformat()
        }
        
        self.state_history.append(state)
        
        # Limit history size
        if len(self.state_history) > self.max_history_size:
            self.state_history.pop(0)
            
    def set_target_speed(self, speed: float) -> None:
        """Set target speed for smooth transition."""
        self.target_speed = max(0.0, min(200.0, speed))  # Limit to 0-200 km/h
        
    def apply_brake(self, intensity: float = 1.0) -> None:
        """
        Apply brakes to the vehicle.
        
        Args:
            intensity: Brake intensity from 0.0 to 1.0
        """
        self.brake_applied = True
        # Braking reduces target speed based on intensity
        self.target_speed = self.current_speed * (1.0 - intensity)
        
    def release_brake(self) -> None:
        """Release the brakes."""
        self.brake_applied = False
        
    def set_throttle(self, position: float) -> None:
        """
        Set throttle position.
        
        Args:
            position: Throttle position from 0.0 (closed) to 1.0 (full)
        """
        self.throttle_position = max(0.0, min(1.0, position))
        # Throttle affects target speed
        max_speed = 180.0  # Maximum speed in km/h
        self.target_speed = max_speed * self.throttle_position
        
    def get_current_state(self) -> Dict[str, Any]:
        """Get the current vehicle state."""
        return {
            "speed": round(self.current_speed, 2),
            "target_speed": round(self.target_speed, 2),
            "rpm": round(self.current_rpm, 0),
            "target_rpm": round(self.target_rpm, 0),
            "throttle": round(self.throttle_position, 2),
            "brake_applied": self.brake_applied,
            "gear": self.gear,
            "is_running": self.is_running,
            "timestamp": datetime.utcnow().isoformat()
        }
        
    def get_state_history(self) -> list[Dict[str, Any]]:
        """Get the vehicle state history."""
        return self.state_history
