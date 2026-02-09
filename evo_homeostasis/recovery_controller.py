"""
Recovery Controller - System recovery mechanisms

Part of Evo-Homeostasis bio-inspired balance system.
"""

from dataclasses import dataclass, field
from typing import Dict, List, Optional, Any
from datetime import datetime
import uuid


@dataclass
class RecoverySession:
    """Recovery session tracking"""
    id: str
    reason: str
    strategy: str
    start_time: str
    status: str  # in_progress, completed, failed, timeout
    progress: float = 0.0
    steps_completed: int = 0
    total_steps: int = 5
    target_state: Dict = field(default_factory=dict)
    result: Optional[Dict] = None
    error: Optional[str] = None
    
    def to_dict(self) -> Dict:
        return {
            "id": self.id,
            "reason": self.reason,
            "strategy": self.strategy,
            "start_time": self.start_time,
            "status": self.status,
            "progress": round(self.progress, 3),
            "steps_completed": self.steps_completed,
            "total_steps": self.total_steps,
            "target_state": self.target_state,
            "result": self.result,
            "error": self.error
        }


@dataclass
class RecoveryStrategy:
    """Recovery strategy definition"""
    name: str
    priority: int
    applicable_scenarios: List[str]
    steps: List[str]
    expected_duration: int  # seconds
    success_rate: float
    
    def to_dict(self) -> Dict:
        return {
            "name": self.name,
            "priority": self.priority,
            "applicable_scenarios": self.applicable_scenarios,
            "steps": self.steps,
            "expected_duration": self.expected_duration,
            "success_rate": round(self.success_rate, 3)
        }


class RecoveryController:
    """
    Recovery Controller - System recovery mechanisms
    
    Core responsibilities:
    - Detect recovery trigger conditions
    - Select appropriate recovery strategy
    - Execute recovery process
    - Track recovery progress
    """
    
    def __init__(
        self,
        recovery_timeout: int = 100,
        max_consecutive_recoveries: int = 3,
        graceful_degradation: bool = True,
        min_success_rate: float = 0.8
    ):
        """
        Initialize recovery controller
        
        Args:
            recovery_timeout: Recovery timeout (cycles)
            max_consecutive_recoveries: Max consecutive recovery count
            graceful_degradation: Whether to gracefully degrade
            min_success_rate: Minimum success rate
        """
        self.recovery_timeout = recovery_timeout
        self.max_consecutive_recoveries = max_consecutive_recoveries
        self.graceful_degradation = graceful_degradation
        self.min_success_rate = min_success_rate
        
        # Recovery state
        self.active_recovery: Optional[RecoverySession] = None
        self.recovery_history: List[RecoverySession] = []
        self.consecutive_recoveries = 0
        self.total_recoveries = 0
        self.successful_recoveries = 0
        
        # Strategy definitions
        self.strategies = self._define_strategies()
        
    def _define_strategies(self) -> List[RecoveryStrategy]:
        """Define recovery strategies"""
        return [
            RecoveryStrategy(
                name="energy_conservation",
                priority=1,
                applicable_scenarios=["energy_depletion", "low_resources"],
                steps=[
                    "Reduce mutation rate",
                    "Decrease parallel task count",
                    "Enable energy-saving mode",
                    "Delay non-critical tasks",
                    "Restore energy levels"
                ],
                expected_duration=20,
                success_rate=0.92
            ),
            RecoveryStrategy(
                name="load_shedding",
                priority=2,
                applicable_scenarios=["high_load", "resource_exhaustion"],
                steps=[
                    "Identify low-priority tasks",
                    "Pause non-critical tasks",
                    "Release resources",
                    "Retry failed operations",
                    "Restore normal load"
                ],
                expected_duration=15,
                success_rate=0.88
            ),
            RecoveryStrategy(
                name="gradual_recovery",
                priority=3,
                applicable_scenarios=["fatigue", "performance_degradation"],
                steps=[
                    "Reduce processing rate",
                    "Clear cache",
                    "Reset state",
                    "Gradually restore operations",
                    "Monitor recovery status"
                ],
                expected_duration=30,
                success_rate=0.85
            ),
            RecoveryStrategy(
                name="emergency_reset",
                priority=4,
                applicable_scenarios=["critical_failure", "system_hang"],
                steps=[
                    "Save critical state",
                    "Reset system components",
                    "Clear all resources",
                    "Reinitialize",
                    "Verify system health"
                ],
                expected_duration=50,
                success_rate=0.78
            )
        ]
        
    def start_recovery(
        self,
        reason: str,
        current_state: Optional[Dict[str, Any]] = None
    ) -> RecoverySession:
        """
        Start recovery process
        
        Args:
            reason: Recovery reason
            current_state: Current system state
            
        Returns:
            RecoverySession: Recovery session
        """
        # Check consecutive recovery count
        if self.consecutive_recoveries >= self.max_consecutive_recoveries:
            # Trigger emergency recovery
            strategy = self.strategies[-1]  # emergency_reset
        else:
            # Select appropriate strategy
            strategy = self._select_strategy(reason)
            
        session = RecoverySession(
            id=f"recovery_{uuid.uuid4().hex[:8]}",
            reason=reason,
            strategy=strategy.name,
            start_time=datetime.now().isoformat(),
            status="in_progress",
            total_steps=len(strategy.steps),
            target_state=current_state or {}
        )
        
        self.active_recovery = session
        self.consecutive_recoveries += 1
        self.total_recoveries += 1
        
        return session
        
    def step_recovery(self, session_id: str) -> RecoverySession:
        """
        Execute one step of recovery
        
        Args:
            session_id: Recovery session ID
            
        Returns:
            RecoverySession: Updated recovery session
        """
        session = self._get_session(session_id)
        if not session:
            raise ValueError(f"Recovery session {session_id} not found")
            
        if session.status != "in_progress":
            return session
            
        # Simulate executing one recovery step
        session.steps_completed += 1
        session.progress = session.steps_completed / session.total_steps
        
        # Check if complete
        if session.steps_completed >= session.total_steps:
            session.status = "completed"
            session.result = {
                "success": True,
                "duration": "unknown",
                "actions_taken": session.steps_completed
            }
            self.successful_recoveries += 1
            self.consecutive_recoveries = 0  # Reset consecutive count
            
        return session
        
    def complete_recovery(self, session_id: str, result: Optional[Dict] = None) -> RecoverySession:
        """
        Complete recovery process
        
        Args:
            session_id: Recovery session ID
            result: Recovery result
            
        Returns:
            RecoverySession: Updated recovery session
        """
        session = self._get_session(session_id)
        if not session:
            raise ValueError(f"Recovery session {session_id} not found")
            
        session.status = "completed"
        session.progress = 1.0
        session.steps_completed = session.total_steps
        session.result = result or {"success": True}
        
        self.successful_recoveries += 1
        self.consecutive_recoveries = 0
        
        # Move to history
        self.recovery_history.append(session)
        self.active_recovery = None
        
        return session
        
    def fail_recovery(self, session_id: str, error: str) -> RecoverySession:
        """
        Mark recovery as failed
        
        Args:
            session_id: Recovery session ID
            error: Error message
            
        Returns:
            RecoverySession: Updated recovery session
        """
        session = self._get_session(session_id)
        if not session:
            raise ValueError(f"Recovery session {session_id} not found")
            
        session.status = "failed"
        session.error = error
        session.progress = session.steps_completed / session.total_steps
        
        # Move to history
        self.recovery_history.append(session)
        self.active_recovery = None
        
        return session
        
    def get_recovery_status(self, session_id: Optional[str] = None) -> Dict:
        """
        Get recovery status
        
        Args:
            session_id: Session ID (None = current active recovery)
            
        Returns:
            Dict: Recovery status
        """
        if session_id:
            session = self._get_session(session_id)
            if session:
                return session.to_dict()
            return {"error": "Session not found"}
            
        if self.active_recovery:
            return self.active_recovery.to_dict()
            
        return {
            "active_recovery": None,
            "consecutive_recoveries": self.consecutive_recoveries,
            "total_recoveries": self.total_recoveries,
            "success_rate": (
                self.successful_recoveries / self.total_recoveries 
                if self.total_recoveries > 0 else 1.0
            )
        }
        
    def should_recover(self) -> bool:
        """
        Determine if recovery should be triggered.
        Returns True only if there's an active recovery in progress.
        """
        return self.active_recovery is not None
        
    def get_available_strategies(self) -> List[Dict]:
        """Get available recovery strategies"""
        return [s.to_dict() for s in self.strategies]
        
    def reset(self) -> None:
        """Reset controller state"""
        self.active_recovery = None
        self.consecutive_recoveries = 0
        
    def _select_strategy(self, reason: str) -> RecoveryStrategy:
        """Select appropriate recovery strategy"""
        reason_lower = reason.lower()
        
        # Match strategy based on reason
        for strategy in self.strategies:
            for scenario in strategy.applicable_scenarios:
                if scenario.lower() in reason_lower:
                    return strategy
                    
        # Default to energy conservation
        return self.strategies[0]
        
    def _get_session(self, session_id: str) -> Optional[RecoverySession]:
        """Get recovery session"""
        if self.active_recovery and self.active_recovery.id == session_id:
            return self.active_recovery
            
        for session in self.recovery_history:
            if session.id == session_id:
                return session
                
        return None
        
    def get_stats(self) -> Dict:
        """Get statistics"""
        return {
            "active_recovery": (
                self.active_recovery.id 
                if self.active_recovery else None
            ),
            "consecutive_recoveries": self.consecutive_recoveries,
            "total_recoveries": self.total_recoveries,
            "successful_recoveries": self.successful_recoveries,
            "failed_recoveries": self.total_recoveries - self.successful_recoveries,
            "success_rate": (
                self.successful_recoveries / self.total_recoveries 
                if self.total_recoveries > 0 else 1.0
            ),
            "history_length": len(self.recovery_history)
        }
