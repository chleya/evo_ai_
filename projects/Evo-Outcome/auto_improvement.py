"""
Auto-Improvement: Closed-Loop Optimization System

This module provides automatic parameter tuning and self-improvement
capabilities for the Evo ecosystem, specifically designed to improve
Evo-Loop success rates from 50% to 80%+.

Key Features:
- Automatic parameter tuning based on outcome analysis
- Success rate monitoring and improvement tracking
- Adaptive learning rate adjustment
- Evo-Loop integration for closed-loop optimization
"""

from dataclasses import dataclass, field
from datetime import datetime, timedelta
from enum import Enum
from typing import Any, Dict, List, Optional, Callable, Tuple
from collections import defaultdict
import json
import random
import threading
from pathlib import Path

# Use RLock for reentrant locking to avoid deadlocks when methods call each other
_ThreadLock = threading.RLock


class ImprovementStatus(Enum):
    """Status of auto-improvement process."""
    ACTIVE = "active"
    STALLED = "stalled"
    CONVERGED = "converged"
    DEGRADED = "degraded"


class TuningStrategy(Enum):
    """Strategies for parameter tuning."""
    GRADUAL = "gradual"  # Small incremental changes
    AGGRESSIVE = "aggressive"  # Larger changes when stalled
    EXPLORATORY = "exploratory"  # Random exploration when stuck
    CONSERVATIVE = "conservative"  # Minimal changes, focus on stability


@dataclass
class ParameterConfig:
    """Configuration for a tunable parameter."""
    name: str
    current_value: float
    min_value: float
    max_value: float
    step_size: float
    weight: float  # Importance for success rate


@dataclass
class ImprovementResult:
    """Result of an improvement cycle."""
    timestamp: datetime
    success_rate_before: float
    success_rate_after: float
    change: float
    parameters_adjusted: List[str]
    improvement_status: ImprovementStatus
    recommendations: List[str]


class AutoImprovementEngine:
    """
    Automatic parameter tuning engine.
    
    Features:
    - Outcome-driven parameter adjustment
    - Success rate monitoring and tracking
    - Adaptive tuning strategies
    - Evo-Loop integration
    """
    
    def __init__(
        self,
        target_success_rate: float = 0.8,
        min_improvement_threshold: float = 0.01,
        stall_detection_window: int = 10,
        max_consecutive_failures: int = 5
    ):
        """
        Initialize the Auto-Improvement Engine.
        
        Args:
            target_success_rate: Target success rate (default: 80%)
            min_improvement_threshold: Minimum improvement to count as progress
            stall_detection_window: Number of cycles to detect stalls
            max_consecutive_failures: Max failures before aggressive tuning
        """
        self.target_success_rate = target_success_rate
        self.min_improvement_threshold = min_improvement_threshold
        self.stall_detection_window = stall_detection_window
        self.max_consecutive_failures = max_consecutive_failures
        
        # Tunable parameters
        self.parameters: Dict[str, ParameterConfig] = {}
        
        # Tracking
        self.success_rate_history: List[float] = []
        self.improvement_history: List[ImprovementResult] = []
        self._lock = _ThreadLock()
        
        # State
        self.current_strategy = TuningStrategy.GRADUAL
        self.stall_count = 0
        self.consecutive_failures = 0
        self.is_active = True
        
        # Evo-Loop integration
        self.evo_loop_adapter: Optional[Callable] = None
        
        # Callbacks
        self.on_improvement: Optional[Callable[[ImprovementResult], None]] = None
        self.on_parameter_change: Optional[Callable[[str, float, float], None]] = None
    
    def register_parameter(
        self,
        name: str,
        current_value: float,
        min_value: float,
        max_value: float,
        step_size: float = 0.05,
        weight: float = 1.0
    ) -> None:
        """Register a parameter for automatic tuning."""
        self.parameters[name] = ParameterConfig(
            name=name,
            current_value=current_value,
            min_value=min_value,
            max_value=max_value,
            step_size=step_size,
            weight=weight
        )
    
    def unregister_parameter(self, name: str) -> None:
        """Remove a parameter from automatic tuning."""
        if name in self.parameters:
            del self.parameters[name]
    
    def set_evo_loop_adapter(self, adapter: Callable) -> None:
        """
        Set the Evo-Loop adapter for parameter application.
        
        Args:
            adapter: Function that applies parameter changes to Evo-Loop
                    Signature: (param_name: str, new_value: float) -> bool
        """
        self.evo_loop_adapter = adapter
    
    def record_outcome(self, success: bool, context: Optional[Dict] = None) -> None:
        """Record an outcome for success rate tracking."""
        with self._lock:
            self.success_rate_history.append(1.0 if success else 0.0)
            
            # Keep only recent history
            if len(self.success_rate_history) > 100:
                self.success_rate_history = self.success_rate_history[-100:]
    
    def record_outcomes(self, outcomes: List[bool]) -> None:
        """Record multiple outcomes at once."""
        with self._lock:
            self.success_rate_history.extend([1.0 if o else 0.0 for o in outcomes])
            
            # Keep only recent history
            if len(self.success_rate_history) > 100:
                self.success_rate_history = self.success_rate_history[-100:]
    
    def get_current_success_rate(self, window: Optional[int] = None) -> float:
        """
        Get the current success rate.
        
        Args:
            window: Optional window size (uses all history if None)
            
        Returns:
            Current success rate (0.0 to 1.0)
        """
        with self._lock:
            history = self.success_rate_history[-window:] if window else self.success_rate_history
        
        if not history:
            return 0.5  # Default to neutral
        
        return sum(history) / len(history)
    
    def _calculate_success_rate_change(self) -> Tuple[float, float]:
        """Calculate success rate change over recent history."""
        current_rate = self.get_current_success_rate()
        
        if len(self.success_rate_history) < self.stall_detection_window:
            return current_rate, 0.0
        
        # Compare current window to previous window
        window = self.stall_detection_window
        previous_rate = sum(
            self.success_rate_history[-(window * 2):-window]
        ) / window if len(self.success_rate_history) >= window * 2 else 0.5
        
        change = current_rate - previous_rate
        return current_rate, change
    
    def _detect_stall(self, change: float) -> bool:
        """Detect if improvement has stalled."""
        return abs(change) < self.min_improvement_threshold
    
    def _select_tuning_strategy(self, change: float) -> TuningStrategy:
        """Select appropriate tuning strategy based on conditions."""
        if self.consecutive_failures >= self.max_consecutive_failures:
            self.stall_count += 1
            if self.stall_count >= 2:
                return TuningStrategy.EXPLORATORY
            return TuningStrategy.AGGRESSIVE
        
        if self._detect_stall(change):
            self.stall_count += 1
            if self.stall_count >= 3:
                return TuningStrategy.EXPLORATORY
            return TuningStrategy.AGGRESSIVE
        
        return TuningStrategy.GRADUAL
    
    def _calculate_parameter_adjustment(
        self,
        param: ParameterConfig,
        success_rate: float,
        strategy: TuningStrategy
    ) -> float:
        """
        Calculate the adjustment for a parameter.
        
        Args:
            param: Parameter configuration
            success_rate: Current success rate
            strategy: Selected tuning strategy
            
        Returns:
            Adjustment value (to be added to current)
        """
        # Base adjustment on distance from target
        target_gap = self.target_success_rate - success_rate
        
        # Direction: if below target, adjust parameters that might help
        direction = 1.0 if target_gap > 0 else -1.0
        
        # Calculate step size based on strategy
        if strategy == TuningStrategy.GRADUAL:
            step = param.step_size * 0.5
        elif strategy == TuningStrategy.AGGRESSIVE:
            step = param.step_size * 1.5
        elif strategy == TuningStrategy.EXPLORATORY:
            step = param.step_size * 2.0
        else:  # CONSERVATIVE
            step = param.step_size * 0.25
        
        # Apply parameter weight
        adjustment = direction * step * param.weight
        
        # Check bounds
        new_value = param.current_value + adjustment
        if new_value < param.min_value:
            adjustment = param.min_value - param.current_value
        elif new_value > param.max_value:
            adjustment = param.max_value - param.current_value
        
        return adjustment
    
    def _apply_parameter_change(self, name: str, adjustment: float) -> bool:
        """Apply a parameter change."""
        if name not in self.parameters:
            return False
        
        param = self.parameters[name]
        new_value = param.current_value + adjustment
        
        # Clamp to bounds
        new_value = max(param.min_value, min(param.max_value, new_value))
        
        # Apply change
        param.current_value = new_value
        
        # Notify Evo-Loop if adapter is set
        if self.evo_loop_adapter:
            try:
                success = self.evo_loop_adapter(name, new_value)
                if not success:
                    # Revert if Evo-Loop rejected the change
                    param.current_value -= adjustment
                    return False
            except Exception as e:
                print(f"[Auto-Improvement] Evo-Loop adapter error: {e}")
                param.current_value -= adjustment
                return False
        
        # Notify callback
        if self.on_parameter_change:
            try:
                self.on_parameter_change(name, param.current_value, adjustment)
            except Exception:
                pass
        
        return True
    
    def run_improvement_cycle(self) -> ImprovementResult:
        """
        Run a single improvement cycle.
        
        This analyzes current success rate, adjusts parameters if needed,
        and returns the result of the cycle.
        
        Returns:
            ImprovementResult with cycle details
        """
        # Get current state
        current_rate, change = self._calculate_success_rate_change()
        
        # Select strategy
        strategy = self._select_tuning_strategy(change)
        self.current_strategy = strategy
        
        # Track adjustments
        adjusted_params = []
        improvements = []
        
        if current_rate < self.target_success_rate - self.min_improvement_threshold:
            # Need to improve - adjust parameters
            
            # Sort parameters by weight (most important first)
            sorted_params = sorted(
                self.parameters.values(),
                key=lambda p: p.weight,
                reverse=True
            )
            
            for param in sorted_params:
                adjustment = self._calculate_parameter_adjustment(
                    param, current_rate, strategy
                )
                
                if abs(adjustment) > param.step_size * 0.1:  # Significant change
                    if self._apply_parameter_change(param.name, adjustment):
                        adjusted_params.append(param.name)
                        improvements.append(
                            f"Adjusted {param.name} by {adjustment:+.3f}"
                        )
        
        # Determine improvement status
        if current_rate >= self.target_success_rate:
            status = ImprovementStatus.CONVERGED
            recommendations = [
                "Target success rate achieved!",
                "Consider reducing adjustment intensity for stability",
                "Monitor for degradation over time"
            ]
        elif change > self.min_improvement_threshold:
            status = ImprovementStatus.ACTIVE
            self.consecutive_failures = 0
            self.stall_count = max(0, self.stall_count - 1)
            recommendations = [
                "Improvement trend detected",
                "Continue current tuning approach",
                "Monitor parameter sensitivity"
            ]
        elif self._detect_stall(change):
            status = ImprovementStatus.STALLED
            self.consecutive_failures += 1
            recommendations = [
                "Improvement stalled - consider strategy change",
                "Increase exploration or adjustment magnitude",
                "Review parameter interactions"
            ]
        else:
            status = ImprovementStatus.DEGRADED
            self.consecutive_failures += 1
            recommendations = [
                "Success rate degraded",
                "Review recent parameter changes",
                "Consider rolling back recent adjustments"
            ]
        
        # Create result
        result = ImprovementResult(
            timestamp=datetime.now(),
            success_rate_before=max(0, current_rate - change),
            success_rate_after=current_rate,
            change=change,
            parameters_adjusted=adjusted_params,
            improvement_status=status,
            recommendations=recommendations
        )
        
        # Store result
        with self._lock:
            self.improvement_history.append(result)
            
            # Keep only recent history
            if len(self.improvement_history) > 50:
                self.improvement_history = self.improvement_history[-50:]
        
        # Notify callback
        if self.on_improvement:
            try:
                self.on_improvement(result)
            except Exception:
                pass
        
        return result
    
    def get_improvement_stats(self) -> Dict[str, Any]:
        """Get improvement statistics."""
        with self._lock:
            current_rate = self.get_current_success_rate()
            _, change = self._calculate_success_rate_change()
            
            recent_results = self.improvement_history[-10:]
            
            success_count = sum(
                1 for r in recent_results
                if r.improvement_status in [ImprovementStatus.ACTIVE, ImprovementStatus.CONVERGED]
            )
            
            return {
                "current_success_rate": current_rate,
                "target_success_rate": self.target_success_rate,
                "gap_to_target": self.target_success_rate - current_rate,
                "recent_change": change,
                "improvement_trend": self._get_trend_direction(),
                "current_strategy": self.current_strategy.value,
                "stall_count": self.stall_count,
                "consecutive_failures": self.consecutive_failures,
                "is_active": self.is_active,
                "total_improvement_cycles": len(self.improvement_history),
                "success_rate_last_10": success_count / len(recent_results) if recent_results else 0,
                "registered_parameters": list(self.parameters.keys()),
                "parameter_values": {
                    name: param.current_value
                    for name, param in self.parameters.items()
                }
            }
    
    def _get_trend_direction(self) -> str:
        """Get the direction of improvement trend."""
        if len(self.success_rate_history) < 5:
            return "unknown"
        
        recent = self.success_rate_history[-5:]
        older = self.success_rate_history[-10:-5] if len(self.success_rate_history) >= 10 else recent
        
        recent_avg = sum(recent) / len(recent)
        older_avg = sum(older) / len(older) if older else recent_avg
        
        diff = recent_avg - older_avg
        
        if diff > 0.02:
            return "improving"
        elif diff < -0.02:
            return "declining"
        else:
            return "stable"
    
    def set_active(self, active: bool) -> None:
        """Enable or disable auto-improvement."""
        self.is_active = active
    
    def reset(self) -> None:
        """Reset the improvement engine state."""
        with self._lock:
            self.success_rate_history.clear()
            self.improvement_history.clear()
            self.stall_count = 0
            self.consecutive_failures = 0
            self.current_strategy = TuningStrategy.GRADUAL
    
    def export_state(self, filepath: Path) -> None:
        """Export engine state to file."""
        state = {
            "timestamp": datetime.now().isoformat(),
            "parameters": {
                name: {
                    "current_value": param.current_value,
                    "min_value": param.min_value,
                    "max_value": param.max_value,
                    "step_size": param.step_size,
                    "weight": param.weight
                }
                for name, param in self.parameters.items()
            },
            "success_rate_history": self.success_rate_history[-100:],
            "settings": {
                "target_success_rate": self.target_success_rate,
                "min_improvement_threshold": self.min_improvement_threshold,
                "stall_detection_window": self.stall_detection_window,
                "max_consecutive_failures": self.max_consecutive_failures
            }
        }
        
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(state, f, indent=2, ensure_ascii=False)
    
    def import_state(self, filepath: Path) -> None:
        """Import engine state from file."""
        with open(filepath, 'r', encoding='utf-8') as f:
            state = json.load(f)
        
        # Restore parameters
        self.parameters.clear()
        for name, data in state.get("parameters", {}).items():
            self.register_parameter(
                name=name,
                current_value=data["current_value"],
                min_value=data["min_value"],
                max_value=data["max_value"],
                step_size=data.get("step_size", 0.05),
                weight=data.get("weight", 1.0)
            )
        
        # Restore history
        self.success_rate_history = state.get("success_rate_history", [])
        
        # Restore settings
        self.target_success_rate = state.get("settings", {}).get(
            "target_success_rate", 0.8
        )


class EvoLoopImprover:
    """
    Specialized improver for Evo-Loop success rate.
    
    This class wraps the AutoImprovementEngine with Evo-Loop specific
    configuration and integration.
    """
    
    # Default Evo-Loop parameters that affect success rate
    DEFAULT_PARAMETERS = {
        "task_selection_threshold": {
            "default": 0.5,
            "min": 0.2,
            "max": 0.8,
            "step": 0.05,
            "weight": 1.0
        },
        "exploration_rate": {
            "default": 0.3,
            "min": 0.0,
            "max": 0.5,
            "step": 0.05,
            "weight": 0.8
        },
        "risk_tolerance": {
            "default": 0.5,
            "min": 0.0,
            "max": 1.0,
            "step": 0.1,
            "weight": 0.6
        },
        "retry_threshold": {
            "default": 0.4,
            "min": 0.1,
            "max": 0.7,
            "step": 0.05,
            "weight": 0.7
        },
        "success_weight": {
            "default": 0.6,
            "min": 0.3,
            "max": 0.9,
            "step": 0.05,
            "weight": 0.9
        }
    }
    
    def __init__(
        self,
        target_success_rate: float = 0.8,
        evo_loop_adapter: Optional[Callable] = None
    ):
        """
        Initialize EvoLoopImprover.
        
        Args:
            target_success_rate: Target success rate (default: 80%)
            evo_loop_adapter: Adapter function for Evo-Loop integration
        """
        self.engine = AutoImprovementEngine(
            target_success_rate=target_success_rate,
            min_improvement_threshold=0.02,
            stall_detection_window=10,
            max_consecutive_failures=5
        )
        
        # Register default parameters
        for param_name, config in self.DEFAULT_PARAMETERS.items():
            self.engine.register_parameter(
                name=param_name,
                current_value=config["default"],
                min_value=config["min"],
                max_value=config["max"],
                step_size=config["step"],
                weight=config["weight"]
            )
        
        # Set adapter if provided
        if evo_loop_adapter:
            self.engine.set_evo_loop_adapter(evo_loop_adapter)
    
    def record_evo_loop_outcome(self, success: bool, **context) -> None:
        """
        Record an Evo-Loop task outcome.
        
        Args:
            success: Whether the task succeeded
            **context: Additional context (task_type, error, etc.)
        """
        self.engine.record_outcome(success)
    
    def record_evo_loop_outcomes(self, outcomes: List[bool]) -> None:
        """Record multiple Evo-Loop outcomes."""
        self.engine.record_outcomes(outcomes)
    
    def improve(self) -> ImprovementResult:
        """Run an improvement cycle and return the result."""
        return self.engine.run_improvement_cycle()
    
    def get_stats(self) -> Dict[str, Any]:
        """Get improvement statistics."""
        return self.engine.get_improvement_stats()
    
    def get_current_parameters(self) -> Dict[str, float]:
        """Get current parameter values."""
        return {
            name: param.current_value
            for name, param in self.engine.parameters.items()
        }
    
    def get_recommendations(self) -> List[str]:
        """Get improvement recommendations."""
        stats = self.engine.get_improvement_stats()
        return [
            f"Current success rate: {stats['current_success_rate']:.1%} "
            f"(target: {stats['target_success_rate']:.1%})",
            f"Gap to target: {stats['gap_to_target']:+.1%}",
            f"Trend: {stats['improvement_trend']}",
            f"Strategy: {stats['current_strategy']}",
            "",
            "Parameter Values:",
            *[
                f"  - {name}: {value:.3f}"
                for name, value in stats['parameter_values'].items()
            ]
        ]


def create_auto_improvement_system(
    target_success_rate: float = 0.8,
    evo_loop_adapter: Optional[Callable] = None
) -> EvoLoopImprover:
    """
    Create an auto-improvement system for Evo-Loop.
    
    Args:
        target_success_rate: Target success rate (default: 80%)
        evo_loop_adapter: Optional adapter for Evo-Loop integration
        
    Returns:
        Configured EvoLoopImprover instance
    """
    return EvoLoopImprover(
        target_success_rate=target_success_rate,
        evo_loop_adapter=evo_loop_adapter
    )


if __name__ == "__main__":
    # Demo usage
    print("=" * 60)
    print("Auto-Improvement System Demo")
    print("Target: Improve Evo-Loop success rate from 50% to 80%+")
    print("=" * 60)
    
    # Create system
    improver = create_auto_improvement_system(target_success_rate=0.8)
    
    # Simulate Evo-Loop adapter
    def evo_loop_adapter(param_name: str, value: float) -> bool:
        print(f"  [Evo-Loop] Applying: {param_name} = {value:.3f}")
        return True
    
    improver.engine.set_evo_loop_adapter(evo_loop_adapter)
    
    # Simulate some outcomes (starting at 50% success rate)
    print("\n1. Recording simulated outcomes (50% baseline)...")
    baseline_outcomes = [i % 2 == 0 for i in range(20)]  # 50% success
    improver.record_evo_loop_outcomes(baseline_outcomes)
    
    stats = improver.get_stats()
    print(f"   Current success rate: {stats['current_success_rate']:.1%}")
    
    # Run improvement cycles
    print("\n2. Running improvement cycles...")
    for i in range(5):
        # Simulate some improvement
        if i < 2:
            # Initial improvement
            outcomes = [random.random() > 0.35 for _ in range(10)]
        elif i < 4:
            # Continued improvement
            outcomes = [random.random() > 0.25 for _ in range(10)]
        else:
            # Near target
            outcomes = [random.random() > 0.15 for _ in range(10)]
        
        improver.record_evo_loop_outcomes(outcomes)
        result = improver.improve()
        
        print(f"\n   Cycle {i + 1}:")
        print(f"     - Success rate: {result.success_rate_before:.1%} → "
              f"{result.success_rate_after:.1%} ({result.change:+.1%})")
        print(f"     - Status: {result.improvement_status.value}")
        print(f"     - Adjusted: {', '.join(result.parameters_adjusted) or 'none'}")
    
    # Final stats
    print("\n3. Final Statistics:")
    print("-" * 40)
    for line in improver.get_recommendations():
        print(f"   {line}")
    
    print("\n" + "=" * 60)
    print("Auto-Improvement system initialized")
    print("=" * 60)
