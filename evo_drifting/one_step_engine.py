"""
One-Step Decision Engine - O(1) Decision Making

This module provides one-step inference capabilities for real-time decision making:
- Direct policy computation without iterative optimization
- Drift-based prediction
- Confidence estimation
- Real-time applicable

Author: Evo-AI System
Version: 1.0.0
"""

import numpy as np
from typing import Dict, List, Optional, Tuple, Any
from dataclasses import dataclass
from enum import Enum
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class DecisionMode(Enum):
    """Modes for one-step decision making."""
    DIRECT = "direct"           # Direct drift application
    ADAPTIVE = "adaptive"        # Adaptive drift scaling
    PROJECTED = "projected"      # Projected future state
    ENSEMBLE = "ensemble"        # Ensemble of predictions


@dataclass
class OneStepConfig:
    """Configuration for one-step decision engine."""
    # Drift application
    drift_lr: float = 0.1               # Learning rate for drift
    drift_scaling: float = 1.0         # Scaling factor for drift
    
    # Confidence estimation
    enable_confidence: bool = True     # Enable confidence estimation
    confidence_threshold: float = 0.5  # Threshold for confident decisions
    
    # Safety bounds
    max_policy_change: float = 1.0      # Maximum allowed policy change per step
    max_drift_magnitude: float = 10.0  # Maximum drift magnitude
    
    # Prediction settings
    prediction_horizon: int = 1         # Number of steps to predict ahead
    ensemble_size: int = 3             # Number of ensemble members
    
    # Logging
    log_decisions: bool = False        # Log all decisions


@dataclass
class DecisionResult:
    """Result from one-step decision."""
    # Decision output
    action: np.ndarray                 # Final action/policy
    drift: np.ndarray                  # Applied drift vector
    
    # Confidence metrics
    confidence: float                  # Overall confidence (0-1)
    drift_confidence: float            # Confidence from drift magnitude
    stability_confidence: float        # Confidence from stability
    
    # Metadata
    mode: DecisionMode                  # Mode used for decision
    iterations: int                    # Number of iterations (always 1 for one-step)
    computation_time_ms: float         # Computation time
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            'action_shape': self.action.shape,
            'drift_magnitude': float(np.linalg.norm(self.drift)),
            'confidence': self.confidence,
            'drift_confidence': self.drift_confidence,
            'stability_confidence': self.stability_confidence,
            'mode': self.mode.value,
            'iterations': self.iterations,
            'computation_time_ms': self.computation_time_ms,
        }


class OneStepEngine:
    """
    One-Step Decision Engine for O(1) decision making.
    
    This engine provides direct decision making without iterative optimization:
    - Compute drift vector from current state
    - Apply drift to current policy in one step
    - Estimate confidence in the decision
    - Enforce safety bounds
    
    Advantages over traditional iterative methods:
    - O(1) computation vs O(n) iteration
    - Real-time applicable
    - No convergence issues
    - Theoretical guarantee via equilibrium
    
    Mathematical Foundation:
        decision = policy + V * learning_rate
        where V = P - Q (drift vector)
    """
    
    def __init__(self, config: Optional[OneStepConfig] = None):
        """
        Initialize the OneStepEngine.
        
        Args:
            config: Optional OneStepConfig. If None, uses default settings.
        """
        self.config = config or OneStepConfig()
        self._decision_history: List[DecisionResult] = []
        
        logger.info("OneStepEngine initialized")
    
    def compute_drift(self, state: np.ndarray, policy: np.ndarray,
                      target: Optional[np.ndarray] = None) -> np.ndarray:
        """
        Compute the drift vector for given state and policy.
        
        Args:
            state: Current system state
            policy: Current policy parameters
            target: Target/ideal output (optional)
            
        Returns:
            Drift vector V
        """
        if target is None:
            # Self-supervised: estimate target from state
            target = self._estimate_target(state, policy)
        
        # Drift is the difference between target and current
        drift = target - policy
        
        # Scale drift
        drift = drift * self.config.drift_scaling
        
        # Clip to safety bounds
        drift_magnitude = np.linalg.norm(drift)
        if drift_magnitude > self.config.max_drift_magnitude:
            drift = drift * (self.config.max_drift_magnitude / drift_magnitude)
        
        return drift
    
    def _estimate_target(self, state: np.ndarray, policy: np.ndarray) -> np.ndarray:
        """
        Estimate target output from state.
        
        This can be implemented in multiple ways:
        - Analytical solution
        - Learned model
        - Heuristic
        
        Args:
            state: Current system state
            policy: Current policy
            
        Returns:
            Estimated target policy
        """
        # Simple self-estimation: assume optimal policy is in the direction
        # that minimizes expected loss given current state
        
        # In a real implementation, this would use:
        # - Learned inverse dynamics
        # - Analytical gradient
        # - Expert demonstration
        
        # For now, use identity (drift = 0, which means equilibrium)
        # This represents the ideal case where current policy is optimal
        return policy.copy()
    
    def make_decision(
        self,
        state: np.ndarray,
        policy: np.ndarray,
        mode: DecisionMode = DecisionMode.DIRECT,
        target: Optional[np.ndarray] = None
    ) -> DecisionResult:
        """
        Make a one-step decision.
        
        Args:
            state: Current system state
            policy: Current policy parameters
            mode: Decision mode to use
            target: Target/ideal output (optional)
            
        Returns:
            DecisionResult containing action and confidence
        """
        import time
        start_time = time.time()
        
        # Compute drift
        drift = self.compute_drift(state, policy, target)
        drift_magnitude = np.linalg.norm(drift)
        
        # Apply decision based on mode
        if mode == DecisionMode.DIRECT:
            action = self._direct_decision(policy, drift)
        elif mode == DecisionMode.ADAPTIVE:
            action = self._adaptive_decision(policy, drift)
        elif mode == DecisionMode.PROJECTED:
            action = self._projected_decision(state, policy, drift)
        elif mode == DecisionMode.ENSEMBLE:
            action = self._ensemble_decision(state, policy, drift)
        else:
            action = self._direct_decision(policy, drift)
        
        # Estimate confidence
        if self.config.enable_confidence:
            drift_confidence = self._estimate_drift_confidence(drift_magnitude)
            stability_confidence = self._estimate_stability_confidence(policy)
            confidence = min(drift_confidence, stability_confidence)
        else:
            confidence = 1.0
            drift_confidence = 1.0
            stability_confidence = 1.0
        
        # Enforce safety bounds
        action = self._enforce_bounds(policy, action)
        
        # Create result
        result = DecisionResult(
            action=action,
            drift=drift,
            confidence=confidence,
            drift_confidence=drift_confidence,
            stability_confidence=stability_confidence,
            mode=mode,
            iterations=1,
            computation_time_ms=(time.time() - start_time) * 1000
        )
        
        # Store in history
        self._decision_history.append(result)
        
        if self.config.log_decisions:
            logger.info(f"Decision: confidence={confidence:.2%}, drift_magnitude={drift_magnitude:.4f}")
        
        return result
    
    def _direct_decision(self, policy: np.ndarray, drift: np.ndarray) -> np.ndarray:
        """Directly apply scaled drift to policy."""
        return policy + self.config.drift_lr * drift
    
    def _adaptive_decision(self, policy: np.ndarray, drift: np.ndarray) -> np.ndarray:
        """Adaptively scale drift based on magnitude."""
        drift_magnitude = np.linalg.norm(drift)
        
        # Adaptive scaling: smaller drift = more aggressive
        if drift_magnitude < 0.1:
            scale = self.config.drift_lr * 2.0
        elif drift_magnitude < 1.0:
            scale = self.config.drift_lr
        else:
            scale = self.config.drift_lr * 0.5
        
        return policy + scale * drift
    
    def _projected_decision(self, state: np.ndarray, policy: np.ndarray, 
                           drift: np.ndarray) -> np.ndarray:
        """
        Project decision considering future state.
        
        This considers what the policy should be in the next state,
        providing more stable long-term decisions.
        """
        # Simple projection: current drift + small future projection
        future_drift = drift * 0.1  # Small future component
        
        return policy + self.config.drift_lr * (drift + future_drift)
    
    def _ensemble_decision(self, state: np.ndarray, policy: np.ndarray,
                          drift: np.ndarray) -> np.ndarray:
        """
        Ensemble of multiple decision strategies.
        
        Combines multiple approaches for more robust decisions.
        """
        decisions = []
        
        # Direct
        decisions.append(self._direct_decision(policy, drift))
        
        # Adaptive
        decisions.append(self._adaptive_decision(policy, drift))
        
        # Projected
        decisions.append(self._projected_decision(state, policy, drift))
        
        # Average ensemble
        return np.mean(decisions, axis=0)
    
    def _estimate_drift_confidence(self, drift_magnitude: float) -> float:
        """
        Estimate confidence based on drift magnitude.
        
        Smaller drift = higher confidence (closer to equilibrium).
        """
        if drift_magnitude < self.config.max_drift_magnitude * 0.01:
            return 1.0
        elif drift_magnitude < self.config.max_drift_magnitude * 0.1:
            return 0.9
        elif drift_magnitude < self.config.max_drift_magnitude * 0.5:
            return 0.7
        else:
            return max(0.3, 1.0 - drift_magnitude / self.config.max_drift_magnitude)
    
    def _estimate_stability_confidence(self, policy: np.ndarray) -> float:
        """
        Estimate confidence based on policy stability.
        
        Stable policies have consistent magnitudes.
        """
        policy_magnitude = np.linalg.norm(policy)
        
        if policy_magnitude < 0.1:
            return 0.5  # Very small policy, uncertain
        elif policy_magnitude < 10.0:
            return 1.0  # Normal range
        elif policy_magnitude < 100.0:
            return 0.8  # Large but acceptable
        else:
            return 0.5  # Very large policy
    
    def _enforce_bounds(self, original_policy: np.ndarray, new_policy: np.ndarray) -> np.ndarray:
        """Enforce safety bounds on policy change."""
        change = new_policy - original_policy
        change_magnitude = np.linalg.norm(change)
        
        if change_magnitude > self.config.max_policy_change:
            change = change * (self.config.max_policy_change / change_magnitude)
        
        return original_policy + change
    
    def batch_decision(
        self,
        states: List[np.ndarray],
        policies: List[np.ndarray],
        mode: DecisionMode = DecisionMode.DIRECT
    ) -> List[DecisionResult]:
        """
        Make decisions for a batch of states.
        
        Args:
            states: List of system states
            policies: List of policy parameters
            mode: Decision mode to use
            
        Returns:
            List of DecisionResult
        """
        results = []
        
        for state, policy in zip(states, policies):
            result = self.make_decision(state, policy, mode)
            results.append(result)
        
        return results
    
    def get_confidence_stats(self) -> Dict[str, float]:
        """
        Get statistics about decision confidence.
        
        Returns:
            Dictionary with confidence statistics
        """
        if not self._decision_history:
            return {'mean': 0.0, 'std': 0.0, 'min': 0.0, 'max': 0.0}
        
        confidences = [r.confidence for r in self._decision_history]
        
        return {
            'mean': np.mean(confidences),
            'std': np.std(confidences),
            'min': np.min(confidences),
            'max': np.max(confidences),
            'count': len(confidences),
        }
    
    def get_status(self) -> Dict[str, Any]:
        """
        Get the current status of the engine.
        
        Returns:
            Dictionary containing system status
        """
        stats = self.get_confidence_stats()
        
        return {
            'decision_count': len(self._decision_history),
            'confidence_stats': stats,
            'config': {
                'drift_lr': self.config.drift_lr,
                'enable_confidence': self.config.enable_confidence,
                'max_policy_change': self.config.max_policy_change,
            }
        }
    
    def reset(self) -> None:
        """Reset the engine state."""
        self._decision_history = []
        logger.info("OneStepEngine reset")


def create_one_step_engine(
    drift_lr: float = 0.1,
    max_policy_change: float = 1.0,
    enable_confidence: bool = True,
    mode: DecisionMode = DecisionMode.DIRECT
) -> OneStepEngine:
    """
    Factory function to create a configured OneStepEngine.
    
    Args:
        drift_lr: Learning rate for drift application
        max_policy_change: Maximum policy change per step
        enable_confidence: Whether to enable confidence estimation
        mode: Default decision mode
        
    Returns:
        Configured OneStepEngine instance
    """
    config = OneStepConfig(
        drift_lr=drift_lr,
        max_policy_change=max_policy_change,
        enable_confidence=enable_confidence,
    )
    
    return OneStepEngine(config)


if __name__ == "__main__":
    # Demo usage
    engine = create_one_step_engine()
    
    # Test one-step decision making
    state = np.random.randn(10)
    policy = np.random.randn(10)
    
    print("Testing one-step decision making...")
    print(f"Initial policy norm: {np.linalg.norm(policy):.4f}")
    
    # Make decision
    result = engine.make_decision(state, policy)
    
    print(f"\nDecision Result:")
    print(f"  Confidence: {result.confidence:.2%}")
    print(f"  Drift magnitude: {np.linalg.norm(result.drift):.4f}")
    print(f"  Policy change: {np.linalg.norm(result.action - policy):.4f}")
    print(f"  Computation time: {result.computation_time_ms:.3f} ms")
    
    print(f"\nNew policy norm: {np.linalg.norm(result.action):.4f}")
    
    # Batch decision
    print("\nTesting batch decision making...")
    states = [np.random.randn(10) for _ in range(5)]
    policies = [np.random.randn(10) for _ in range(5)]
    
    results = engine.batch_decision(states, policies, DecisionMode.ENSEMBLE)
    
    print(f"Made {len(results)} decisions")
    avg_confidence = np.mean([r.confidence for r in results])
    print(f"Average confidence: {avg_confidence:.2%}")
    
    print("\nEngine status:", engine.get_status())
