"""
Auto-Equilibrium System - Autonomous Stopping Mechanism

This module provides intelligent autonomous stopping based on:
- Equilibrium detection (Q = P)
- Multiple convergence criteria
- Safety checks and fallbacks
- Graceful degradation

Author: Evo-AI System
Version: 1.0.0
"""

import numpy as np
from typing import Dict, List, Optional, Tuple, Any, Callable
from dataclasses import dataclass, field
from enum import Enum
from abc import ABC, abstractmethod
import logging
import time

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class StopReason(Enum):
    """Reasons for autonomous stopping."""
    EQUILIBRIUM_REACHED = "equilibrium_reached"
    MAX_ITERATIONS = "max_iterations"
    STAGNATION = "stagnation"
    DIVERGENCE = "divergence"
    RESOURCE_LIMIT = "resource_limit"
    MANUAL_STOP = "manual_stop"
    SAFETY_TRIGGER = "safety_trigger"
    TIME_LIMIT = "time_limit"


class ConvergenceMode(Enum):
    """Mode of convergence detection."""
    DRIFT_MAGNITUDE = "drift_magnitude"
    POLICY_CHANGE = "policy_change"
    PERFORMANCE = "performance"
    HYBRID = "hybrid"


@dataclass
class StopConfig:
    """Configuration for auto-equilibrium system."""
    # Equilibrium detection
    equilibrium_threshold: float = 1e-5
    equilibrium_window: int = 10
    min_iterations: int = 5
    
    # Convergence criteria
    convergence_rate_threshold: float = 1e-6
    stagnation_threshold: int = 20
    stagnation_window: int = 5
    
    # Safety limits
    max_iterations: int = 1000
    max_time_seconds: float = 300.0
    max_drift_magnitude: float = 10.0
    
    # Graceful degradation
    enable_graceful_degradation: bool = True
    degradation_factor: float = 0.5
    
    # Callbacks
    on_stop_callback: Optional[Callable] = None
    on_warning_callback: Optional[Callable] = None


@dataclass
class StopReport:
    """Report from the auto-equilibrium system."""
    should_stop: bool
    stop_reason: StopReason
    confidence: float
    
    # Details
    iterations: int = 0
    time_elapsed_seconds: float = 0.0
    final_drift_magnitude: float = 0.0
    convergence_rate: float = 0.0
    
    # Additional metrics
    policy_change_rate: float = 0.0
    performance_metrics: Dict[str, float] = field(default_factory=dict)
    
    # Warnings
    warnings: List[str] = field(default_factory=list)
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            'should_stop': self.should_stop,
            'stop_reason': self.stop_reason.value,
            'confidence': self.confidence,
            'iterations': self.iterations,
            'time_elapsed': self.time_elapsed_seconds,
            'final_drift': self.final_drift_magnitude,
            'convergence_rate': self.convergence_rate,
            'policy_change_rate': self.policy_change_rate,
            'performance': self.performance_metrics,
            'warnings': self.warnings,
        }


class ConvergenceCriterion(ABC):
    """Abstract base class for convergence criteria."""
    
    @abstractmethod
    def check(self, history: List[float], current_value: float) -> Tuple[bool, float]:
        """
        Check if convergence criterion is met.
        
        Args:
            history: Historical values
            current_value: Current value
            
        Returns:
            Tuple of (is_converged, confidence_score)
        """
        pass


class DriftMagnitudeCriterion(ConvergenceCriterion):
    """Check convergence based on drift magnitude."""
    
    def __init__(self, threshold: float = 1e-5, window: int = 10):
        self.threshold = threshold
        self.window = window
    
    def check(self, history: List[float], current_value: float) -> Tuple[bool, float]:
        if len(history) < self.window:
            return False, 0.0
        
        recent = history[-self.window:]
        
        # Check if all recent values are below threshold
        is_below = all(abs(v) < self.threshold for v in recent)
        
        # Confidence based on how far below threshold
        max_recent = max(abs(v) for v in recent)
        confidence = max(0.0, 1.0 - (max_recent / self.threshold)) if self.threshold > 0 else 1.0
        
        return is_below, confidence


class PolicyChangeCriterion(ConvergenceCriterion):
    """Check convergence based on policy change rate."""
    
    def __init__(self, threshold: float = 1e-6, window: int = 5):
        self.threshold = threshold
        self.window = window
    
    def check(self, history: List[float], current_value: float) -> Tuple[bool, float]:
        if len(history) < self.window:
            return False, 0.0
        
        recent = history[-self.window:]
        
        # Calculate rate of change
        changes = [abs(recent[i] - recent[i-1]) for i in range(1, len(recent))]
        avg_change = np.mean(changes) if changes else float('inf')
        
        is_converged = avg_change < self.threshold
        confidence = max(0.0, 1.0 - (avg_change / self.threshold)) if self.threshold > 0 else 1.0
        
        return is_converged, confidence


class PerformanceCriterion(ConvergenceCriterion):
    """Check convergence based on performance metrics."""
    
    def __init__(self, target_performance: float = 0.95, window: int = 10):
        self.target_performance = target_performance
        self.window = window
    
    def check(self, history: List[float], current_value: float) -> Tuple[bool, float]:
        if len(history) < self.window:
            return False, 0.0
        
        recent = history[-self.window:]
        avg_performance = np.mean(recent)
        
        is_converged = avg_performance >= self.target_performance
        confidence = min(1.0, avg_performance / self.target_performance)
        
        return is_converged, confidence


class AutoEquilibriumSystem:
    """
    Autonomous equilibrium detection and stopping system.
    
    This system monitors multiple convergence criteria and makes
    intelligent decisions about when to stop the evolution process.
    
    Features:
    - Multi-criteria convergence detection
    - Stagnation detection
    - Divergence detection
    - Resource limit enforcement
    - Graceful degradation
    
    Mathematical Foundation:
        Equilibrium reached when:
        - |V| < threshold (drift magnitude)
        - d(policy)/dt ≈ 0 (policy change rate)
        - Performance ≥ target (optional)
    """
    
    def __init__(self, config: Optional[StopConfig] = None):
        """
        Initialize the AutoEquilibriumSystem.
        
        Args:
            config: Optional StopConfig. If None, uses default settings.
        """
        self.config = config or StopConfig()
        
        # Initialize criteria
        self._drift_criterion = DriftMagnitudeCriterion(
            threshold=self.config.equilibrium_threshold,
            window=self.config.equilibrium_window
        )
        self._policy_criterion = PolicyChangeCriterion(
            threshold=self.config.convergence_rate_threshold,
            window=self.config.stagnation_window
        )
        self._performance_criterion = PerformanceCriterion()
        
        # State tracking
        self._iteration_count: int = 0
        self._start_time: float = 0.0
        self._drift_history: List[float] = []
        self._policy_change_history: List[float] = []
        self._performance_history: List[float] = []
        self._warnings: List[str] = []
        self._is_running: bool = False
        
        logger.info("AutoEquilibriumSystem initialized")
    
    def start(self) -> None:
        """Start the equilibrium monitoring."""
        self._iteration_count = 0
        self._start_time = time.time()
        self._drift_history = []
        self._policy_change_history = []
        self._performance_history = []
        self._warnings = []
        self._is_running = True
        logger.info("AutoEquilibriumSystem started")
    
    def stop(self, reason: StopReason = StopReason.MANUAL_STOP) -> StopReport:
        """
        Stop the monitoring and generate report.
        
        Args:
            reason: Reason for stopping
            
        Returns:
            StopReport with final status
        """
        self._is_running = False
        
        report = self._generate_report(reason)
        
        if self.config.on_stop_callback:
            self.config.on_stop_callback(report)
        
        logger.info(f"AutoEquilibriumSystem stopped: {reason.value}")
        return report
    
    def update(
        self,
        drift_magnitude: float,
        policy: Optional[np.ndarray] = None,
        previous_policy: Optional[np.ndarray] = None,
        performance: Optional[float] = None
    ) -> StopReport:
        """
        Update the system with new metrics.
        
        Args:
            drift_magnitude: Current drift magnitude |V|
            policy: Current policy parameters
            previous_policy: Previous policy parameters
            performance: Current performance metric
            
        Returns:
            StopReport if stopping, None otherwise
        """
        if not self._is_running:
            raise RuntimeError("System is not running. Call start() first.")
        
        self._iteration_count += 1
        self._drift_history.append(drift_magnitude)
        
        # Track policy changes
        if policy is not None and previous_policy is not None:
            policy_change = np.linalg.norm(policy - previous_policy)
            self._policy_change_history.append(policy_change)
        
        # Track performance
        if performance is not None:
            self._performance_history.append(performance)
        
        # Check stop conditions
        report = self._check_stop_conditions()
        
        if report.should_stop:
            return self.stop(report.stop_reason)
        
        return None
    
    def _check_stop_conditions(self) -> StopReport:
        """Check all stop conditions and return report if should stop."""
        
        time_elapsed = time.time() - self._start_time
        
        # Check 1: Maximum iterations
        if self._iteration_count >= self.config.max_iterations:
            return StopReport(
                should_stop=True,
                stop_reason=StopReason.MAX_ITERATIONS,
                confidence=1.0,
                iterations=self._iteration_count,
                time_elapsed_seconds=time_elapsed,
                final_drift_magnitude=self._drift_history[-1] if self._drift_history else 0.0,
                warnings=self._warnings
            )
        
        # Check 2: Time limit
        if time_elapsed >= self.config.max_time_seconds:
            return StopReport(
                should_stop=True,
                stop_reason=StopReason.TIME_LIMIT,
                confidence=1.0,
                iterations=self._iteration_count,
                time_elapsed_seconds=time_elapsed,
                final_drift_magnitude=self._drift_history[-1] if self._drift_history else 0.0,
                warnings=self._warnings
            )
        
        # Check 3: Equilibrium detection (drift magnitude)
        drift_converged, drift_confidence = self._drift_criterion.check(
            self._drift_history, 
            self._drift_history[-1] if self._drift_history else 0.0
        )
        
        # Check 4: Policy change rate
        policy_converged, policy_confidence = self._policy_criterion.check(
            self._policy_change_history,
            self._policy_change_history[-1] if self._policy_change_history else 0.0
        )
        
        # Check 5: Performance (if available)
        perf_converged, perf_confidence = False, 0.0
        if len(self._performance_history) > 0:
            perf_converged, perf_confidence = self._performance_criterion.check(
                self._performance_history,
                self._performance_history[-1]
            )
        
        # Determine overall convergence
        min_iterations_met = self._iteration_count >= self.config.min_iterations
        
        # Require drift magnitude convergence, with policy change as backup
        if min_iterations_met and drift_converged:
            confidence = drift_confidence
            
            # If policy changes available, incorporate confidence
            if len(self._policy_change_history) > 0:
                confidence = (confidence + policy_confidence) / 2
            
            return StopReport(
                should_stop=True,
                stop_reason=StopReason.EQUILIBRIUM_REACHED,
                confidence=confidence,
                iterations=self._iteration_count,
                time_elapsed_seconds=time_elapsed,
                final_drift_magnitude=self._drift_history[-1],
                convergence_rate=self._calculate_convergence_rate(),
                policy_change_rate=np.mean(self._policy_change_history[-10:]) if self._policy_change_history else 0.0,
                performance_metrics={'final_performance': self._performance_history[-1] if self._performance_history else 0.0},
                warnings=self._warnings
            )
        
        # Check 6: Divergence detection
        if len(self._drift_history) >= self.config.stagnation_threshold:
            recent_drift = self._drift_history[-self.config.stagnation_threshold:]
            trend = recent_drift[-1] - recent_drift[0]
            
            if trend > 0 and recent_drift[-1] > self.config.max_drift_magnitude:
                self._warnings.append(f"Potential divergence detected: drift trend = {trend:.6f}")
                
                if self.config.enable_graceful_degradation:
                    logger.warning("Drift divergence detected, applying degradation")
                    return StopReport(
                        should_stop=True,
                        stop_reason=StopReason.DIVERGENCE,
                        confidence=0.8,
                        iterations=self._iteration_count,
                        time_elapsed_seconds=time_elapsed,
                        final_drift_magnitude=recent_drift[-1],
                        warnings=self._warnings
                    )
        
        # Check 7: Stagnation detection
        if len(self._policy_change_history) >= self.config.stagnation_threshold:
            recent_changes = self._policy_change_history[-self.config.stagnation_threshold:]
            avg_change = np.mean(recent_changes)
            
            if avg_change < self.config.convergence_rate_threshold:
                self._warnings.append(f"Stagnation detected: avg policy change = {avg_change:.8f}")
                
                if self.config.on_warning_callback:
                    self.config.on_warning_callback({'type': 'stagnation', 'value': avg_change})
        
        # Not ready to stop
        return StopReport(
            should_stop=False,
            stop_reason=StopReason.EQUILIBRIUM_REACHED,  # Placeholder
            confidence=0.0,
            iterations=self._iteration_count,
            time_elapsed_seconds=time_elapsed,
            final_drift_magnitude=self._drift_history[-1] if self._drift_history else 0.0,
            convergence_rate=self._calculate_convergence_rate(),
            warnings=self._warnings
        )
    
    def _calculate_convergence_rate(self) -> float:
        """Calculate the current convergence rate."""
        if len(self._drift_history) < 2:
            return 0.0
        
        recent = self._drift_history[-10:]
        if len(recent) < 2:
            return 0.0
        
        # Calculate rate of decrease
        return max(0.0, (recent[0] - recent[-1]) / (len(recent) - 1))
    
    def _generate_report(self, reason: StopReason) -> StopReport:
        """Generate a final stop report."""
        time_elapsed = time.time() - self._start_time
        
        return StopReport(
            should_stop=True,
            stop_reason=reason,
            confidence=self._calculate_confidence(),
            iterations=self._iteration_count,
            time_elapsed_seconds=time_elapsed,
            final_drift_magnitude=self._drift_history[-1] if self._drift_history else 0.0,
            convergence_rate=self._calculate_convergence_rate(),
            policy_change_rate=np.mean(self._policy_change_history[-10:]) if self._policy_change_history else 0.0,
            performance_metrics={
                'final_performance': self._performance_history[-1] if self._performance_history else 0.0,
                'avg_performance': np.mean(self._performance_history) if self._performance_history else 0.0,
            },
            warnings=self._warnings
        )
    
    def _calculate_confidence(self) -> float:
        """Calculate overall confidence in the result."""
        if not self._drift_history:
            return 0.0
        
        final_drift = abs(self._drift_history[-1])
        
        # Confidence inversely proportional to final drift
        if final_drift < self.config.equilibrium_threshold:
            return 1.0
        elif final_drift < self.config.equilibrium_threshold * 10:
            return 0.8
        elif final_drift < self.config.equilibrium_threshold * 100:
            return 0.5
        else:
            return 0.2
    
    def get_status(self) -> Dict[str, Any]:
        """
        Get the current status of the equilibrium system.
        
        Returns:
            Dictionary containing system status
        """
        return {
            'is_running': self._is_running,
            'iteration_count': self._iteration_count,
            'time_elapsed': time.time() - self._start_time if self._is_running else 0.0,
            'current_drift': self._drift_history[-1] if self._drift_history else 0.0,
            'avg_drift': np.mean(self._drift_history) if self._drift_history else 0.0,
            'convergence_rate': self._calculate_convergence_rate(),
            'warnings_count': len(self._warnings),
        }
    
    def should_continue(self) -> bool:
        """Check if the evolution should continue."""
        if not self._is_running:
            return False
        
        status = self.get_status()
        
        # Don't continue if time or iterations exceeded
        if status['time_elapsed'] >= self.config.max_time_seconds:
            return False
        if self._iteration_count >= self.config.max_iterations:
            return False
        
        return True


def create_auto_equilibrium_system(
    equilibrium_threshold: float = 1e-5,
    max_iterations: int = 1000,
    max_time_seconds: float = 300.0,
    enable_graceful_degradation: bool = True
) -> AutoEquilibriumSystem:
    """
    Factory function to create a configured AutoEquilibriumSystem.
    
    Args:
        equilibrium_threshold: Threshold for equilibrium detection
        max_iterations: Maximum iterations before forcing stop
        max_time_seconds: Maximum time in seconds
        enable_graceful_degradation: Whether to enable graceful degradation
        
    Returns:
        Configured AutoEquilibriumSystem instance
    """
    config = StopConfig(
        equilibrium_threshold=equilibrium_threshold,
        max_iterations=max_iterations,
        max_time_seconds=max_time_seconds,
        enable_graceful_degradation=enable_graceful_degradation,
    )
    
    return AutoEquilibriumSystem(config)


if __name__ == "__main__":
    # Demo usage
    system = create_auto_equilibrium_system(
        equilibrium_threshold=0.01,
        max_iterations=50
    )
    
    system.start()
    
    # Simulate evolution with convergence
    policy = np.random.randn(10)
    
    print("Simulating evolution with auto-stop...")
    
    for i in range(50):
        # Simulate converging drift
        drift = 0.1 / (i + 1) + np.random.randn() * 0.01
        previous_policy = policy.copy()
        policy = policy + np.random.randn(10) * 0.01
        
        report = system.update(drift, policy, previous_policy)
        
        if report:
            print(f"\nStop signal received at iteration {i}")
            print(f"Reason: {report.stop_reason.value}")
            print(f"Confidence: {report.confidence:.2%}")
            print(f"Final drift: {report.final_drift_magnitude:.6f}")
            break
        
        if i % 10 == 0:
            status = system.get_status()
            print(f"Iteration {i}: drift={status['current_drift']:.4f}")
    else:
        print("Reached max iterations")
    
    print("\nFinal status:", system.get_status())
