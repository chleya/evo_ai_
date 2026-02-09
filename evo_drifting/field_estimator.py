"""
DriftingFieldEstimator - Core field estimation for drifting parameters.

Estimates and tracks the drift of fields/parameters in evolutionary systems.
"""

from typing import Optional, Dict, Any, List, Tuple
import numpy as np
from dataclasses import dataclass, field
import logging

logger = logging.getLogger(__name__)


@dataclass
class FieldState:
    """Represents the current state of a drifting field."""
    name: str
    current_value: float
    drift_rate: float = 0.0
    drift_direction: float = 0.0
    confidence: float = 1.0
    observations: int = 0
    last_updated: float = 0.0


@dataclass
class DriftEstimate:
    """Result of drift estimation for a field."""
    field_name: str
    drift_vector: np.ndarray
    drift_magnitude: float
    drift_direction: float
    uncertainty: float
    confidence: float
    is_significant: bool
    timestamp: float


class DriftingFieldEstimator:
    """
    Estimates and tracks parameter drift in evolutionary systems.
    
    Attributes:
        window_size: Number of observations to consider for drift estimation
        drift_threshold: Minimum drift magnitude to be considered significant
        decay_factor: Weight decay for older observations
        min_observations: Minimum observations before estimation begins
    """
    
    def __init__(
        self,
        window_size: int = 100,
        drift_threshold: float = 0.01,
        decay_factor: float = 0.95,
        min_observations: int = 5,
        max_dimensions: int = 10
    ) -> None:
        """
        Initialize the DriftingFieldEstimator.
        
        Args:
            window_size: Rolling window size for observations
            drift_threshold: Threshold for significant drift detection
            decay_factor: Exponential decay factor for historical weights
            min_observations: Minimum observations before estimation
            max_dimensions: Maximum dimensionality of field vectors
            
        Raises:
            ValueError: If parameters are invalid
        """
        if window_size <= 0:
            raise ValueError("window_size must be positive")
        if not 0 < decay_factor <= 1:
            raise ValueError("decay_factor must be in (0, 1]")
        if min_observations < 0:
            raise ValueError("min_observations cannot be negative")
        if max_dimensions <= 0:
            raise ValueError("max_dimensions must be positive")
            
        self.window_size = window_size
        self.drift_threshold = drift_threshold
        self.decay_factor = decay_factor
        self.min_observations = min_observations
        self.max_dimensions = max_dimensions
        
        self._fields: Dict[str, FieldState] = {}
        self._history: Dict[str, List[Tuple[float, np.ndarray]]] = {}
        self._initialized: bool = False
        
    def register_field(
        self,
        name: str,
        initial_value: float,
        dimension: int = 1
    ) -> FieldState:
        """
        Register a new field for drift tracking.
        
        Args:
            name: Unique identifier for the field
            initial_value: Starting value for the field
            dimension: Dimensionality of the field vector
            
        Returns:
            FieldState object for the registered field
            
        Raises:
            ValueError: If field already exists or dimension invalid
        """
        if name in self._fields:
            raise ValueError(f"Field '{name}' already registered")
        if dimension <= 0 or dimension > self.max_dimensions:
            raise ValueError(f"dimension must be in [1, {self.max_dimensions}]")
            
        initial_value_arr = np.asarray(initial_value)
        if initial_value_arr.size == 1:
            initial_value_arr = np.full(dimension, float(initial_value))
        elif len(initial_value_arr) != dimension:
            raise ValueError(f"initial_value size mismatch for dimension {dimension}")
            
        state = FieldState(
            name=name,
            current_value=float(np.mean(initial_value_arr)),
            drift_rate=0.0,
            drift_direction=0.0,
            confidence=1.0,
            observations=0,
            last_updated=0.0
        )
        
        self._fields[name] = state
        self._history[name] = [(0.0, initial_value_arr.copy())]
        self._initialized = True
        
        logger.info(f"Registered field '{name}' with dimension {dimension}")
        return state
        
    def update(
        self,
        name: str,
        value: float | np.ndarray,
        timestamp: Optional[float] = None
    ) -> FieldState:
        """
        Update a field with a new observation.
        
        Args:
            name: Field identifier
            value: New observation value
            timestamp: Optional timestamp for the observation
            
        Returns:
            Updated FieldState
            
        Raises:
            KeyError: If field not registered
            ValueError: If value dimension mismatch
        """
        if name not in self._fields:
            raise KeyError(f"Field '{name}' not registered")
            
        timestamp = timestamp or (self._fields[name].last_updated + 1e-6)
        value_arr = np.asarray(value)
        
        # Handle 0-dimensional arrays (scalars)
        if value_arr.ndim == 0:
            value_arr = np.array([float(value_arr)])
        
        if len(value_arr) != len(self._history[name][-1][1]):
            raise ValueError(
                f"Value dimension mismatch: expected {len(self._history[name][-1][1])}, "
                f"got {len(value_arr)}"
            )
            
        # Apply decay to history
        self._apply_decay(name)
        
        # Store observation
        self._history[name].append((timestamp, value_arr.copy()))
        
        # Trim history to window size
        if len(self._history[name]) > self.window_size + 1:
            self._history[name] = self._history[name][-self.window_size-1:]
            
        state = self._fields[name]
        state.current_value = float(np.mean(value_arr))
        state.observations = len(self._history[name]) - 1
        state.last_updated = timestamp
        
        return state
        
    def estimate_drift(self, name: str) -> DriftEstimate:
        """
        Estimate the drift for a specific field.
        
        Args:
            name: Field identifier
            
        Returns:
            DriftEstimate containing drift analysis
            
        Raises:
            KeyError: If field not registered
            RuntimeError: If insufficient observations
        """
        if name not in self._fields:
            raise KeyError(f"Field '{name}' not registered")
            
        state = self._fields[name]
        
        if len(self._history[name]) < self.min_observations + 1:
            raise RuntimeError(
                f"Insufficient observations: {len(self._history[name]) - 1}, "
                f"need {self.min_observations}"
            )
            
        self._apply_decay(name)
        
        # Get observations
        observations = [obs[1] for obs in self._history[name][1:]]
        timestamps = [obs[0] for obs in self._history[name][1:]]
        
        if len(observations) < 2:
            return DriftEstimate(
                field_name=name,
                drift_vector=np.zeros(len(observations[0])),
                drift_magnitude=0.0,
                drift_direction=0.0,
                uncertainty=1.0,
                confidence=0.0,
                is_significant=False,
                timestamp=state.last_updated
            )
            
        # Stack observations
        obs_matrix = np.vstack(observations)
        
        # Compute drift using linear regression over time
        if len(timestamps) > 1:
            time_array = np.array(timestamps)
            time_normalized = (time_array - time_array[0]) / (time_array[-1] - time_array[0] + 1e-10)
        else:
            time_normalized = np.ones(len(observations))
            
        # Compute drift vector using least squares
        drift_vector = np.zeros(obs_matrix.shape[1])
        try:
            for dim in range(obs_matrix.shape[1]):
                coeffs = np.polyfit(time_normalized, obs_matrix[:, dim], 1)
                drift_vector[dim] = coeffs[0]  # Slope is the drift rate
        except (np.LinAlgError, RuntimeWarning) as e:
            logger.warning(f"Drift estimation failed for {name}: {e}")
            drift_vector = np.zeros(obs_matrix.shape[1])
            
        # Compute statistics
        drift_magnitude = float(np.linalg.norm(drift_vector))
        
        if drift_magnitude > 0:
            drift_direction = float(np.arctan2(drift_vector[1], drift_vector[0])) if len(drift_vector) > 1 else 0.0
        else:
            drift_direction = 0.0
            
        # Uncertainty based on variance of residuals
        if len(observations) > 1:
            predicted = np.outer(time_normalized, drift_vector) + obs_matrix[0]
            residuals = obs_matrix - predicted
            uncertainty = float(np.std(residuals)) if np.std(residuals) > 0 else 1.0
        else:
            uncertainty = 1.0
            
        # Confidence based on observation count
        confidence = min(1.0, state.observations / (self.min_observations * 2))
        
        # Update field state
        state.drift_rate = drift_magnitude
        state.drift_direction = drift_direction
        state.confidence = confidence
        
        return DriftEstimate(
            field_name=name,
            drift_vector=drift_vector,
            drift_magnitude=drift_magnitude,
            drift_direction=drift_direction,
            uncertainty=uncertainty,
            confidence=confidence,
            is_significant=drift_magnitude > self.drift_threshold,
            timestamp=state.last_updated
        )
        
    def estimate_all(self) -> Dict[str, DriftEstimate]:
        """
        Estimate drift for all registered fields.
        
        Returns:
            Dictionary mapping field names to DriftEstimate results
        """
        results = {}
        for name in self._fields:
            try:
                results[name] = self.estimate_drift(name)
            except RuntimeError:
                # Skip fields with insufficient observations
                logger.debug(f"Skipping drift estimation for {name}: insufficient data")
                continue
        return results
        
    def _apply_decay(self, name: str) -> None:
        """Apply decay factor to historical observations."""
        if self.decay_factor >= 1.0:
            return
            
        self._history[name] = [
            (ts, obs * self.decay_factor) 
            for ts, obs in self._history[name]
        ]
        
    def reset_field(self, name: str) -> None:
        """
        Reset a field's history and state.
        
        Args:
            name: Field identifier
            
        Raises:
            KeyError: If field not registered
        """
        if name not in self._fields:
            raise KeyError(f"Field '{name}' not registered")
            
        initial_obs = self._history[name][0]
        self._history[name] = [initial_obs]
        self._fields[name] = FieldState(
            name=name,
            current_value=initial_obs[1].mean(),
            drift_rate=0.0,
            drift_direction=0.0,
            confidence=1.0,
            observations=0,
            last_updated=0.0
        )
        
    def get_state(self, name: str) -> Optional[FieldState]:
        """Get the current state of a field."""
        return self._fields.get(name)
        
    def get_all_states(self) -> Dict[str, FieldState]:
        """Get states of all registered fields."""
        return self._fields.copy()
        
    def unregister_field(self, name: str) -> bool:
        """
        Remove a field from tracking.
        
        Args:
            name: Field identifier
            
        Returns:
            True if field was removed, False if not found
        """
        if name not in self._fields:
            return False
            
        del self._fields[name]
        del self._history[name]
        
        if not self._fields:
            self._initialized = False
            
        logger.info(f"Unregistered field '{name}'")
        return True
