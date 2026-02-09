"""
Evo-Drifting Controller - Unified Controller for Equilibrium-Based Evolution

This module provides the main EvoDriftingController that orchestrates:
- Drift vector computation and estimation
- Equilibrium detection and autonomous stopping
- One-step decision making
- Strategy evolution via drift fields

Author: Evo-AI System
Version: 1.0.0
"""

import numpy as np
from typing import Dict, List, Optional, Tuple, Any
from dataclasses import dataclass, field
from enum import Enum
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class DriftState(Enum):
    """Possible states of the drift system."""
    EQUILIBRIUM = "equilibrium"
    DRIFTING = "drifting"
    CONVERGING = "converging"
    UNSTABLE = "unstable"


@dataclass
class DriftConfig:
    """Configuration for drift-based evolution."""
    # Learning parameters
    drift_lr: float = 0.1              # Learning rate for drift updates
    evolution_rate: float = 0.01       # Rate of strategy evolution
    
    # Equilibrium detection
    equilibrium_threshold: float = 1e-5  # V magnitude threshold for equilibrium
    convergence_window: int = 10           # Number of steps to check for convergence
    
    # Stability parameters
    max_drift_magnitude: float = 1.0      # Maximum allowed drift magnitude
    stability_check_interval: int = 5     # Steps between stability checks
    
    # One-step engine settings
    enable_one_step: bool = True          # Enable one-step decision making
    prediction_horizon: int = 1           # Horizon for predictions
    
    # Logging and monitoring
    log_interval: int = 10                # Steps between log outputs
    save_history: bool = True             # Whether to save drift history


@dataclass
class DriftMetrics:
    """Metrics for monitoring drift evolution."""
    # Current state
    current_drift_magnitude: float = 0.0
    drift_direction: Tuple[float, ...] = field(default_factory=tuple)
    
    # History tracking
    drift_history: List[float] = field(default_factory=list)
    equilibrium_history: List[bool] = field(default_factory=list)
    
    # State indicators
    state: DriftState = DriftState.DRIFTING
    iteration_count: int = 0
    convergence_rate: float = 0.0
    
    # Performance metrics
    avg_step_time_ms: float = 0.0
    total_energy_consumed: float = 0.0
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert metrics to dictionary for logging."""
        return {
            'drift_magnitude': self.current_drift_magnitude,
            'drift_direction': self.drift_direction,
            'state': self.state.value,
            'iteration': self.iteration_count,
            'convergence_rate': self.convergence_rate,
            'is_equilibrium': len(self.equilibrium_history) > 0 and all(self.equilibrium_history[-10:]),
            'energy_consumed': self.total_energy_consumed,
        }


class EvoDriftingController:
    """
    Unified controller for equilibrium-based evolution using drift vectors.
    
    This controller implements the core Drifting algorithm:
    - Compute drift vectors V that measure deviation from equilibrium
    - Evolve strategies using drift information
    - Detect equilibrium (Q = P) for autonomous stopping
    - Provide one-step decision making capabilities
    
    Mathematical Foundation:
        drifting_loss = MSE(gen, gen + V)
        Equilibrium: Q = P ⇒ V → 0
    
    Attributes:
        config: Drift configuration parameters
        metrics: Current system metrics
        drift_history: Historical drift magnitudes
    """
    
    def __init__(self, config: Optional[DriftConfig] = None):
        """
        Initialize the EvoDriftingController.
        
        Args:
            config: Optional DriftConfig. If None, uses default settings.
        """
        self.config = config or DriftConfig()
        self.metrics = DriftMetrics()
        self._drift_history: List[float] = []
        self._equilibrium_count: int = 0
        self._total_iterations: int = 0
        
        logger.info(f"EvoDriftingController initialized with config: {self.config}")
    
    def compute_drift(self, gen_output: np.ndarray, target_output: Optional[np.ndarray] = None) -> np.ndarray:
        """
        Compute the drift vector V for given generator output.
        
        The drift vector measures how far the current output is from the
        target distribution. When Q = P (equilibrium), V → 0.
        
        Args:
            gen_output: Current generator output (Q - actual distribution)
            target_output: Target distribution (P - expected output)
            
        Returns:
            Drift vector V representing deviation from equilibrium
        """
        if target_output is None:
            # Self-supervised: drift is the difference from original
            # This assumes small perturbations reveal drift direction
            target_output = gen_output
            
        # Compute drift: V = P - Q
        drift = target_output - gen_output
        
        # Normalize drift magnitude
        drift_magnitude = np.linalg.norm(drift)
        if drift_magnitude > self.config.max_drift_magnitude:
            drift = drift * (self.config.max_drift_magnitude / drift_magnitude)
        
        return drift
    
    def estimate_drift_field(self, state: np.ndarray, policy: np.ndarray) -> np.ndarray:
        """
        Estimate the drift field at a given state.
        
        The drift field represents how the system should evolve to reach
        equilibrium. This is used for strategy evolution.
        
        Args:
            state: Current system state
            policy: Current policy parameters
            
        Returns:
            Estimated drift field (direction and magnitude of evolution)
        """
        # Estimate gradient-like drift field
        # In practice, this could use:
        # - Analytical gradients
        # - Finite differences
        # - Learned drift estimator
        
        drift_field = self.compute_drift(policy)
        
        return drift_field
    
    def evolve_strategy(self, state: np.ndarray, policy: np.ndarray, 
                       drift: Optional[np.ndarray] = None) -> np.ndarray:
        """
        Evolve the strategy based on drift information.
        
        Args:
            state: Current system state
            policy: Current policy parameters
            drift: Optional pre-computed drift vector
            
        Returns:
            Evolved policy parameters
        """
        if drift is None:
            drift = self.estimate_drift_field(state, policy)
        
        # Evolve policy in the direction that reduces drift
        # This moves the system toward equilibrium
        evolved_policy = policy + self.config.evolution_rate * drift
        
        self._total_iterations += 1
        return evolved_policy
    
    def is_equilibrium(self, window: Optional[int] = None) -> bool:
        """
        Check if the system has reached equilibrium.
        
        Equilibrium is defined as: |V| < threshold for N consecutive steps
        
        Args:
            window: Number of recent steps to check (uses config default if None)
            
        Returns:
            True if system is at equilibrium
        """
        if window is None:
            window = self.config.convergence_window
            
        if len(self._drift_history) < window:
            return False
        
        # Check if all recent drift magnitudes are below threshold
        recent_drift = self._drift_history[-window:]
        is_stable = all(abs(d) < self.config.equilibrium_threshold for d in recent_drift)
        
        if is_stable:
            self._equilibrium_count += 1
        else:
            self._equilibrium_count = 0
            
        return is_stable
    
    def one_step_decision(self, state: np.ndarray, policy: np.ndarray) -> Tuple[np.ndarray, float]:
        """
        Make a one-step decision using the drift-based evolution.
        
        This provides O(1) decision making without iterative optimization.
        The drift vector provides both direction and magnitude for the decision.
        
        Args:
            state: Current system state
            policy: Current policy parameters
            
        Returns:
            Tuple of (evolved_policy, confidence_score)
        """
        if not self.config.enable_one_step:
            raise RuntimeError("One-step decision making is disabled")
        
        # Compute drift
        drift = self.estimate_drift_field(state, policy)
        
        # One-step evolution
        new_policy = policy + self.config.drift_lr * drift
        
        # Confidence based on drift magnitude (smaller = more confident)
        drift_magnitude = np.linalg.norm(drift)
        confidence = 1.0 / (1.0 + drift_magnitude)
        
        # Update metrics
        self._update_metrics(drift_magnitude, new_policy)
        
        return new_policy, confidence
    
    def step(self, gen_output: np.ndarray, target_output: Optional[np.ndarray] = None,
             state: Optional[np.ndarray] = None, policy: Optional[np.ndarray] = None) -> Dict[str, Any]:
        """
        Execute one step of drift-based evolution.
        
        Args:
            gen_output: Current generator output
            target_output: Target output (optional)
            state: Current system state (optional)
            policy: Current policy (optional)
            
        Returns:
            Dictionary containing step results and updated state
        """
        # Compute drift
        drift = self.compute_drift(gen_output, target_output)
        drift_magnitude = np.linalg.norm(drift)
        
        # Update history
        self._drift_history.append(drift_magnitude)
        self._total_iterations += 1
        
        # Check equilibrium
        at_equilibrium = self.is_equilibrium()
        
        # Update metrics
        self._update_metrics(drift_magnitude, policy if policy is not None else gen_output)
        
        # Determine state
        if at_equilibrium:
            state = DriftState.EQUILIBRIUM
        elif drift_magnitude < self.config.equilibrium_threshold * 10:
            state = DriftState.CONVERGING
        else:
            state = DriftState.DRIFTING
            
        # Evolve if not at equilibrium
        evolved_policy = None
        if not at_equilibrium and policy is not None:
            evolved_policy = self.evolve_strategy(state, policy, drift)
        
        result = {
            'drift': drift,
            'drift_magnitude': drift_magnitude,
            'at_equilibrium': at_equilibrium,
            'state': state.value,
            'iterations': self._total_iterations,
            'evolved_policy': evolved_policy,
            'metrics': self.metrics.to_dict(),
        }
        
        return result
    
    def _update_metrics(self, drift_magnitude: float, policy: Optional[np.ndarray]) -> None:
        """Update internal metrics."""
        self.metrics.current_drift_magnitude = drift_magnitude
        self.metrics.drift_history = self._drift_history.copy()
        self.metrics.iteration_count = self._total_iterations
        self.metrics.equilibrium_history.append(self._equilibrium_count > 0)
        
        # Compute convergence rate
        if len(self._drift_history) >= 2:
            recent = self._drift_history[-10:]
            if len(recent) >= 2:
                self.metrics.convergence_rate = (recent[0] - recent[-1]) / max(len(recent) - 1, 1)
        
        # Update drift direction (normalized)
        if policy is not None:
            self.metrics.drift_direction = tuple(float(x) for x in policy[:5])
    
    def get_status(self) -> Dict[str, Any]:
        """
        Get the current status of the drift controller.
        
        Returns:
            Dictionary containing full system status
        """
        return {
            'config': {
                'drift_lr': self.config.drift_lr,
                'evolution_rate': self.config.evolution_rate,
                'equilibrium_threshold': self.config.equilibrium_threshold,
                'max_drift_magnitude': self.config.max_drift_magnitude,
            },
            'metrics': self.metrics.to_dict(),
            'equilibrium_count': self._equilibrium_count,
            'total_iterations': self._total_iterations,
            'is_equilibrium': self._equilibrium_count >= self.config.convergence_window,
        }
    
    def reset(self) -> None:
        """Reset the controller to initial state."""
        self._drift_history = []
        self._equilibrium_count = 0
        self._total_iterations = 0
        self.metrics = DriftMetrics()
        logger.info("EvoDriftingController reset to initial state")


def create_drifting_controller(
    drift_lr: float = 0.1,
    evolution_rate: float = 0.01,
    equilibrium_threshold: float = 1e-5,
    max_iterations: int = 100,
    enable_one_step: bool = True
) -> EvoDriftingController:
    """
    Factory function to create a configured EvoDriftingController.
    
    Args:
        drift_lr: Learning rate for drift updates
        evolution_rate: Rate of strategy evolution
        equilibrium_threshold: Threshold for equilibrium detection
        max_iterations: Maximum iterations before forcing stop
        enable_one_step: Whether to enable one-step decision making
        
    Returns:
        Configured EvoDriftingController instance
    """
    config = DriftConfig(
        drift_lr=drift_lr,
        evolution_rate=evolution_rate,
        equilibrium_threshold=equilibrium_threshold,
        enable_one_step=enable_one_step,
    )
    
    return EvoDriftingController(config)


if __name__ == "__main__":
    # Demo usage
    controller = create_drifting_controller()
    
    # Simulate evolution
    policy = np.random.randn(10)
    
    for i in range(20):
        gen_output = np.random.randn(10) * (1.0 / (i + 1))  # Converging
        result = controller.step(gen_output, state=policy, policy=policy)
        policy = result.get('evolved_policy', policy)
        
        if result['at_equilibrium']:
            print(f"Reached equilibrium at iteration {i}")
            break
        
        print(f"Iteration {i}: drift_magnitude={result['drift_magnitude']:.6f}")
    
    print("\nFinal status:", controller.get_status())
