"""
Homeostatic Regulator - Maintain system balance

Part of Evo-Homeostasis bio-inspired balance system.
"""

from dataclasses import dataclass
from typing import Dict, List, Optional


@dataclass
class Adjustment:
    """System adjustment recommendation"""
    magnitude: float  # Adjustment magnitude (-1 to 1), negative = reduce, positive = increase
    action: str  # Action type
    reason: str  # Reason for adjustment
    confidence: float  # Confidence level
    
    def to_dict(self) -> Dict:
        return {
            "magnitude": round(self.magnitude, 3),
            "action": self.action,
            "reason": self.reason,
            "confidence": round(self.confidence, 3)
        }


@dataclass
class BalanceStatus:
    """Balance status report"""
    current_load: float
    target_load: float
    deviation: float
    is_balanced: bool
    adjustment_needed: bool
    recommendations: List[str]
    
    def to_dict(self) -> Dict:
        return {
            "current_load": round(self.current_load, 3),
            "target_load": round(self.target_load, 3),
            "deviation": round(self.deviation, 3),
            "is_balanced": self.is_balanced,
            "adjustment_needed": self.adjustment_needed,
            "recommendations": self.recommendations
        }


class HomeostaticRegulator:
    """
    Homeostatic Regulator - Maintain balance between system load and performance
    
    Core responsibilities:
    - Monitor system load
    - Compare with target load
    - Generate adjustment recommendations
    - Apply adjustments
    """
    
    def __init__(
        self,
        target_load: float = 0.6,
        load_tolerance: float = 0.1,
        adjustment_rate: float = 0.05,
        performance_weight: float = 0.6,
        load_weight: float = 0.4
    ):
        """
        Initialize homeostatic regulator
        
        Args:
            target_load: Target load level (0-1)
            load_tolerance: Load tolerance range
            adjustment_rate: Adjustment rate
            performance_weight: Performance metric weight
            load_weight: Load metric weight
        """
        self.target_load = target_load
        self.load_tolerance = load_tolerance
        self.adjustment_rate = adjustment_rate
        self.performance_weight = performance_weight
        self.load_weight = load_weight
        
        # State tracking
        self.load_history: List[float] = []
        self.adjustment_history: List[Adjustment] = []
        self.balance_score = 1.0
        
    def get_adjustment(
        self,
        current_load: float,
        performance_metrics: Optional[Dict] = None,
        context: Optional[Dict] = None
    ) -> Adjustment:
        """
        Get system adjustment recommendation
        
        Args:
            current_load: Current system load (0-1)
            performance_metrics: Performance metrics (like latency, error_rate)
            context: Additional context information
            
        Returns:
            Adjustment: Adjustment recommendation
        """
        # Record load history
        self.load_history.append(current_load)
        if len(self.load_history) > 100:
            self.load_history.pop(0)
            
        # Calculate deviation from target
        deviation = current_load - self.target_load
        absolute_deviation = abs(deviation)
        
        # Check if adjustment is needed
        if absolute_deviation <= self.load_tolerance:
            return Adjustment(
                magnitude=0.0,
                action="maintain",
                reason="System load is within acceptable range",
                confidence=0.95
            )
            
        # Calculate adjustment magnitude (negative = reduce, positive = increase)
        magnitude = self._calculate_adjustment_magnitude(
            deviation, 
            current_load,
            performance_metrics or {}
        )
        
        # Determine adjustment action
        action = self._determine_action(deviation, current_load)
        
        # Calculate confidence
        confidence = self._calculate_confidence(
            deviation,
            current_load,
            len(self.load_history)
        )
        
        adjustment = Adjustment(
            magnitude=magnitude,
            action=action,
            reason=self._get_reason(deviation, current_load),
            confidence=confidence
        )
        
        # Record adjustment history
        self.adjustment_history.append(adjustment)
        if len(self.adjustment_history) > 50:
            self.adjustment_history.pop(0)
            
        return adjustment
        
    def apply_adjustment(self, adjustment: Adjustment) -> bool:
        """
        Apply adjustment
        
        Args:
            adjustment: Adjustment recommendation
            
        Returns:
            bool: Whether successfully applied
        """
        if adjustment.magnitude == 0.0:
            return True
            
        # In real system, this would trigger events or APIs
        # For now just record
        self.balance_score = max(0.0, min(1.0, 
            self.balance_score + adjustment.magnitude * self.adjustment_rate
        ))
        
        return True
        
    def get_balance_status(self) -> BalanceStatus:
        """Get current balance status"""
        if not self.load_history:
            return BalanceStatus(
                current_load=0.0,
                target_load=self.target_load,
                deviation=0.0,
                is_balanced=True,
                adjustment_needed=False,
                recommendations=["No data available"]
            )
            
        current_load = self.load_history[-1]
        deviation = current_load - self.target_load
        absolute_deviation = abs(deviation)
        
        is_balanced = absolute_deviation <= self.load_tolerance
        
        recommendations = []
        if current_load > self.target_load + self.load_tolerance:
            recommendations.append("Consider reducing system load")
            recommendations.append("Implement load shedding for low-priority tasks")
        elif current_load < self.target_load - self.load_tolerance:
            recommendations.append("System has capacity for more work")
            recommendations.append("Consider scaling up operations")
            
        return BalanceStatus(
            current_load=current_load,
            target_load=self.target_load,
            deviation=deviation,
            is_balanced=is_balanced,
            adjustment_needed=not is_balanced,
            recommendations=recommendations
        )
        
    def reset(self) -> None:
        """Reset regulator state"""
        self.load_history.clear()
        self.adjustment_history.clear()
        self.balance_score = 1.0
        
    def _calculate_adjustment_magnitude(
        self,
        deviation: float,
        current_load: float,
        performance_metrics: Dict
    ) -> float:
        """Calculate adjustment magnitude"""
        # Base adjustment magnitude
        # When load is above target (deviation > 0), we need to REDUCE (negative magnitude)
        # When load is below target (deviation < 0), we need to INCREASE (positive magnitude)
        base_magnitude = -deviation * self.adjustment_rate
        
        # Adjust based on performance metrics
        performance_factor = 1.0
        if performance_metrics:
            if performance_metrics.get('latency', 0) > 200:
                performance_factor *= 1.5
            if performance_metrics.get('error_rate', 0) > 0.05:
                performance_factor *= 2.0
                
        # Adjust based on load level (farther from target = more aggressive)
        load_factor = 1.0
        if abs(current_load - self.target_load) > 0.3:
            load_factor = 1.5
            
        magnitude = base_magnitude * performance_factor * load_factor
        
        # Clamp to reasonable range
        return max(-1.0, min(1.0, magnitude))
        
    def _determine_action(self, deviation: float, current_load: float) -> str:
        """Determine adjustment action"""
        if deviation > self.load_tolerance:
            # Load is above target, need to reduce
            if current_load > 0.9:
                return "emergency_reduce"
            elif current_load > 0.75:
                return "aggressive_reduce"
            else:
                return "gradual_reduce"
        elif deviation < -self.load_tolerance:
            # Load is below target, can increase
            if current_load < 0.2:
                return "scale_up"
            elif current_load < 0.4:
                return "gradual_increase"
            else:
                return "maintain"
        else:
            return "maintain"
                
    def _calculate_confidence(
        self,
        deviation: float,
        current_load: float,
        history_length: int
    ) -> float:
        """Calculate adjustment confidence"""
        # Confidence based on history length
        history_factor = min(1.0, history_length / 10)
        
        # Confidence based on deviation magnitude
        deviation_factor = 1.0 - min(1.0, abs(deviation) / 0.5)
        
        # Confidence based on load level
        load_factor = 1.0 - abs(current_load - 0.5) * 0.5
        
        confidence = history_factor * 0.3 + deviation_factor * 0.4 + load_factor * 0.3
        
        return max(0.5, min(0.95, confidence))
        
    def _get_reason(self, deviation: float, current_load: float) -> str:
        """Get adjustment reason description"""
        if abs(deviation) > 0.3:
            severity = "significantly"
        elif abs(deviation) > 0.15:
            severity = "moderately"
        else:
            severity = "slightly"
            
        direction = "above" if deviation > 0 else "below"
        
        return f"System load is {direction} target level ({severity})"
        
    def get_stats(self) -> Dict:
        """Get statistics"""
        status = self.get_balance_status()
        
        return {
            "target_load": self.target_load,
            "current_load": status.current_load,
            "deviation": status.deviation,
            "is_balanced": status.is_balanced,
            "balance_score": self.balance_score,
            "adjustments_made": len(self.adjustment_history),
            "avg_adjustment_magnitude": (
                sum(a.magnitude for a in self.adjustment_history) / 
                max(len(self.adjustment_history), 1)
            ) if self.adjustment_history else 0
        }
