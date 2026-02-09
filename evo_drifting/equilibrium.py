"""
EquilibriumDetector - Detects when drifting systems reach equilibrium.

Identifies stable states and equilibrium points in drifting parameter spaces.
"""

from typing import Optional, Dict, Any, List, Tuple, Callable
import numpy as np
from dataclasses import dataclass, field
from enum import Enum
import logging
from collections import deque

logger = logging.getLogger(__name__)


class EquilibriumState(Enum):
    """Possible states of a drifting system."""
    UNSTABLE = "unstable"           # System is actively drifting
    TRANSITIONAL = "transitional"    # System in transition between states
    APPROACHING = "approaching"      # System approaching equilibrium
    EQUILIBRIUM = "equilibrium"      # System at equilibrium
    OSCILLATING = "oscillating"      # System oscillating around equilibrium


@dataclass
class EquilibriumMetrics:
    """Metrics computed during equilibrium detection."""
    state: EquilibriumState
    drift_velocity: float
    drift_acceleration: float
    stability_score: float
    oscillation_amplitude: float
    oscillation_frequency: float
    time_in_state: float
    equilibrium_confidence: float
    is_stable: bool
    
    
@dataclass
class EquilibriumConfig:
    """Configuration for equilibrium detection."""
    velocity_threshold: float = 0.001
    acceleration_threshold: float = 0.0001
    stability_threshold: float = 0.95
    oscillation_threshold: float = 0.01
    min_samples: int = 10
    window_size: int = 50
    warmup_samples: int = 5
    oscillation_window: int = 20
    use_adaptive_thresholds: bool = True


class EquilibriumDetector:
    """
    Detects and monitors equilibrium states in drifting systems.
    
    Uses multiple heuristics to determine when a system has reached
    a stable equilibrium point.
    
    Attributes:
        config: Equilibrium detection configuration
        history: Rolling window of recent observations
        velocities: Recent velocity estimates
        accelerations: Recent acceleration estimates
    """
    
    def __init__(
        self,
        config: Optional[EquilibriumConfig] = None,
        state_callback: Optional[Callable[[EquilibriumState, EquilibriumMetrics], None]] = None
    ) -> None:
        """
        Initialize the EquilibriumDetector.
        
        Args:
            config: Optional configuration for detection parameters
            state_callback: Optional callback for state change notifications
        """
        self.config = config or EquilibriumConfig()
        self.state_callback = state_callback
        self._current_state: EquilibriumState = EquilibriumState.UNSTABLE
        self._history: deque = deque(maxlen=self.config.window_size)
        self._timestamps: deque = deque(maxlen=self.config.window_size)
        self._velocities: deque = deque(maxlen=self.config.oscillation_window)
        self._accelerations: deque = deque(maxlen=self.config.oscillation_window)
        self._state_times: Dict[EquilibriumState, float] = {
            s: 0.0 for s in EquilibriumState
        }
        self._last_state_change: float = 0.0
        self._state_transitions: List[Tuple[EquilibriumState, EquilibriumState, float]] = []
        self._equilibrium_start: Optional[float] = None
        
    def update(
        self,
        value: float | np.ndarray,
        timestamp: Optional[float] = None
    ) -> EquilibriumMetrics:
        """
        Update the detector with a new observation.
        
        Args:
            value: New observation value
            timestamp: Optional timestamp for the observation
            
        Returns:
            EquilibriumMetrics with current state assessment
        """
        timestamp = timestamp or (self._timestamps[-1] + 1.0 if self._timestamps else 0.0)
        value_arr = np.asarray(value)
        
        # Handle multi-dimensional values
        if value_arr.ndim > 0:
            scalar_value = float(np.mean(value_arr))
            component_values = value_arr
        else:
            scalar_value = float(value_arr)
            component_values = np.array([value_arr])
            
        self._history.append(scalar_value)
        self._timestamps.append(timestamp)
        
        # Initialize if empty
        if len(self._history) == 1:
            self._velocities.append(0.0)
            self._accelerations.append(0.0)
            return self._compute_metrics(0.0, 0.0, timestamp)
            
        # Compute velocity (rate of change)
        if len(self._history) >= 2:
            dt = timestamp - self._timestamps[-2]
            if dt > 0:
                velocity = (scalar_value - self._history[-2]) / dt
            else:
                velocity = self._velocities[-1] if self._velocities else 0.0
        else:
            velocity = 0.0
            
        self._velocities.append(velocity)
        
        # Compute acceleration (rate of change of velocity)
        if len(self._velocities) >= 2 and len(self._timestamps) >= 3:
            dt2 = timestamp - self._timestamps[-3]
            if dt2 > 0:
                acceleration = (velocity - self._velocities[-2]) / dt2
            else:
                acceleration = self._accelerations[-1] if self._accelerations else 0.0
        else:
            acceleration = 0.0
            
        self._accelerations.append(acceleration)
        
        # Update state and compute metrics
        return self._compute_metrics(velocity, acceleration, timestamp)
        
    def _compute_metrics(
        self,
        velocity: float,
        acceleration: float,
        timestamp: float
    ) -> EquilibriumMetrics:
        """Compute equilibrium metrics and update state."""
        
        # Update time in current state
        if self._last_state_change > 0:
            time_in_state = timestamp - self._last_state_change
        else:
            time_in_state = 0.0
        self._state_times[self._current_state] = time_in_state
        
        # Compute oscillation metrics
        oscillation_amplitude, oscillation_frequency = self._compute_oscillation()
        
        # Compute stability score
        stability_score = self._compute_stability()
        
        # Determine new state
        new_state = self._determine_state(
            velocity, acceleration, stability_score, oscillation_amplitude
        )
        
        # Check for state change
        if new_state != self._current_state:
            old_state = self._current_state
            self._current_state = new_state
            self._last_state_change = timestamp
            self._state_transitions.append((old_state, new_state, timestamp))
            
            if new_state == EquilibriumState.EQUILIBRIUM:
                self._equilibrium_start = timestamp
                
            logger.info(f"State transition: {old_state.value} -> {new_state.value}")
            
            if self.state_callback:
                metrics = EquilibriumMetrics(
                    state=new_state,
                    drift_velocity=abs(velocity),
                    drift_acceleration=abs(acceleration),
                    stability_score=stability_score,
                    oscillation_amplitude=oscillation_amplitude,
                    oscillation_frequency=oscillation_frequency,
                    time_in_state=0.0,
                    equilibrium_confidence=self._compute_equilibrium_confidence(),
                    is_stable=new_state == EquilibriumState.EQUILIBRIUM
                )
                self.state_callback(new_state, metrics)
                
        # Compute equilibrium confidence
        eq_confidence = self._compute_equilibrium_confidence()
        
        # Determine if system is stable
        is_stable = (
            new_state == EquilibriumState.EQUILIBRIUM or
            (new_state == EquilibriumState.APPROACHING and eq_confidence > self.config.stability_threshold)
        )
        
        return EquilibriumMetrics(
            state=self._current_state,
            drift_velocity=abs(velocity),
            drift_acceleration=abs(acceleration),
            stability_score=stability_score,
            oscillation_amplitude=oscillation_amplitude,
            oscillation_frequency=oscillation_frequency,
            time_in_state=time_in_state,
            equilibrium_confidence=eq_confidence,
            is_stable=is_stable
        )
        
    def _compute_oscillation(self) -> Tuple[float, float]:
        """Compute oscillation amplitude and frequency from history."""
        if len(self._velocities) < 3:
            return 0.0, 0.0
            
        # Use recent velocities to detect oscillation
        recent_velocities = list(self._velocities)[-self.config.oscillation_window:]
        
        if len(recent_velocities) < 3:
            return 0.0, 0.0
            
        # Zero-crossing rate (proxy for frequency)
        sign_changes = sum(
            1 for i in range(1, len(recent_velocities))
            if recent_velocities[i] * recent_velocities[i-1] < 0
        )
        
        # Amplitude based on variance
        amplitude = float(np.std(recent_velocities))
        
        # Frequency estimate (sign changes per sample)
        frequency = sign_changes / max(1, len(recent_velocities) - 1)
        
        return amplitude, frequency
        
    def _compute_stability(self) -> float:
        """Compute a stability score from 0 to 1."""
        if len(self._history) < self.config.min_samples:
            return 0.0
            
        recent_values = list(self._history)[-self.config.min_samples:]
        
        # Stability based on:
        # 1. Low variance in recent values
        # 2. Consistent direction (velocity near constant)
        # 3. Low acceleration (velocity not changing much)
        
        value_variance = np.var(recent_values)
        
        # Normalize by range if available
        if len(recent_values) > 1:
            value_range = max(recent_values) - min(recent_values)
            if value_range > 0:
                normalized_variance = value_variance / (value_range ** 2 + 1e-10)
            else:
                normalized_variance = 0.0
        else:
            normalized_variance = 0.0
            
        # Velocity consistency
        if len(self._velocities) >= 5:
            recent_velocities = list(self._velocities)[-5:]
            velocity_variance = np.var(recent_velocities)
            velocity_mean = abs(np.mean(recent_velocities))
            velocity_consistency = 1.0 / (1.0 + velocity_variance + 1e-10)
        else:
            velocity_consistency = 0.5
            
        # Acceleration penalty
        if len(self._accelerations) >= 3:
            recent_accel = list(self._accelerations)[-3:]
            acceleration_penalty = min(1.0, np.mean(np.abs(recent_accel)) * 100)
        else:
            acceleration_penalty = 0.0
            
        # Combined stability score
        stability = (
            (1.0 - normalized_variance) * 0.4 +
            velocity_consistency * 0.4 +
            (1.0 - acceleration_penalty) * 0.2
        )
        
        return float(np.clip(stability, 0.0, 1.0))
        
    def _determine_state(
        self,
        velocity: float,
        acceleration: float,
        stability: float,
        oscillation: float
    ) -> EquilibriumState:
        """Determine the current state based on metrics."""
        
        # Use adaptive thresholds if enabled
        if self.config.use_adaptive_thresholds:
            velocity_thresh = self._adaptive_threshold(
                self.config.velocity_threshold, "velocity"
            )
            accel_thresh = self._adaptive_threshold(
                self.config.acceleration_threshold, "acceleration"
            )
            stab_thresh = self.config.stability_threshold
            osc_thresh = self.config.oscillation_threshold
        else:
            velocity_thresh = self.config.velocity_threshold
            accel_thresh = self.config.acceleration_threshold
            stab_thresh = self.config.stability_threshold
            osc_thresh = self.config.oscillation_threshold
            
        abs_velocity = abs(velocity)
        abs_acceleration = abs(acceleration)
        
        # Check for oscillation
        if oscillation > osc_thresh and abs_velocity > velocity_thresh:
            return EquilibriumState.OSCILLATING
            
        # Check for equilibrium
        if (
            abs_velocity < velocity_thresh and
            abs_acceleration < accel_thresh and
            stability > stab_thresh
        ):
            return EquilibriumState.EQUILIBRIUM
            
        # Check for approaching equilibrium
        if (
            abs_velocity < velocity_thresh * 2 and
            abs_acceleration < accel_thresh * 2 and
            stability > stab_thresh * 0.8
        ):
            return EquilibriumState.APPROACHING
            
        # Check for transitional (high acceleration)
        if abs_acceleration > accel_thresh * 5:
            return EquilibriumState.TRANSITIONAL
            
        # Default to unstable
        return EquilibriumState.UNSTABLE
        
    def _adaptive_threshold(
        self,
        base_threshold: float,
        metric_type: str
    ) -> float:
        """Compute adaptive threshold based on historical data."""
        if metric_type == "velocity" and len(self._velocities) >= 10:
            return float(np.percentile(np.abs(list(self._velocities)[-20:]), 75))
        elif metric_type == "acceleration" and len(self._accelerations) >= 10:
            return float(np.percentile(np.abs(list(self._accelerations)[-20:]), 75))
        return base_threshold
        
    def _compute_equilibrium_confidence(self) -> float:
        """Compute confidence that system is at equilibrium."""
        if len(self._history) < self.config.warmup_samples:
            return 0.0
            
        # Confidence based on:
        # 1. Duration in current state
        # 2. Recent stability score
        # 3. Consistency of equilibrium indicators
        
        time_factor = min(1.0, self._state_times[EquilibriumState.EQUILIBRIUM] / 10.0)
        
        recent_stability = self._compute_stability()
        stability_factor = recent_stability
        
        # Check recent values for consistency
        if len(self._history) >= 10:
            recent = list(self._history)[-10:]
            drift_direction = [
                recent[i] - recent[i-1] for i in range(1, len(recent))
            ]
            direction_consistency = 1.0 - (
                len([d for d in drift_direction if d * sum(drift_direction) < 0]) / 
                max(1, len(drift_direction))
            )
        else:
            direction_consistency = 0.5
            
        confidence = (
            time_factor * 0.3 +
            stability_factor * 0.4 +
            direction_consistency * 0.3
        )
        
        return float(np.clip(confidence, 0.0, 1.0))
        
    def reset(self) -> None:
        """Reset the detector to initial state."""
        self._history.clear()
        self._timestamps.clear()
        self._velocities.clear()
        self._accelerations.clear()
        self._current_state = EquilibriumState.UNSTABLE
        self._last_state_change = 0.0
        self._equilibrium_start = None
        self._state_times = {s: 0.0 for s in EquilibriumState}
        self._state_transitions.clear()
        
    def get_state(self) -> EquilibriumState:
        """Get the current equilibrium state."""
        return self._current_state
        
    def is_in_equilibrium(self) -> bool:
        """Check if the system is currently at equilibrium."""
        return self._current_state == EquilibriumState.EQUILIBRIUM
        
    def get_state_history(self) -> List[Tuple[EquilibriumState, EquilibriumState, float]]:
        """Get the history of state transitions."""
        return self._state_transitions.copy()
        
    def get_metrics_history(self) -> List[Dict[str, Any]]:
        """Get historical metrics (if tracked externally)."""
        # This would require additional tracking implementation
        return []
        
    def configure(self, **kwargs) -> None:
        """
        Update configuration parameters.
        
        Args:
            **kwargs: Configuration parameters to update
        """
        valid_params = {
            "velocity_threshold", "acceleration_threshold",
            "stability_threshold", "oscillation_threshold",
            "min_samples", "window_size", "warmup_samples",
            "oscillation_window", "use_adaptive_thresholds"
        }
        
        for key, value in kwargs.items():
            if key in valid_params:
                setattr(self.config, key, value)
                logger.info(f"Updated config.{key} = {value}")
            else:
                logger.warning(f"Ignored unknown config parameter: {key}")
