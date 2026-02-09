"""
Homeostasis Module

Implements homeostatic mechanisms for maintaining neural stability:
- Intrinsic plasticity
- Activity regulation
- Synaptic scaling
- Energy homeostasis
"""

import numpy as np
from typing import List, Dict, Optional, Tuple
from dataclasses import dataclass


@dataclass
class HomeostaticState:
    """Represents the homeostatic state of a neuron."""
    target_activity: float
    current_activity: float
    adaptation_level: float
    threshold: float


class HomeostaticMechanism(ABC):
    """Abstract base class for homeostatic mechanisms."""
    
    @abstractmethod
    def regulate(self, activity: np.ndarray) -> np.ndarray:
        """Regulate activity to maintain homeostasis."""
        pass
    
    @abstractmethod
    def get_state(self) -> Dict:
        """Get current homeostatic state."""
        pass


class IntrinsicPlasticity(HomeostaticMechanism):
    """
    Implements intrinsic plasticity - neurons adjust their excitability
    to maintain stable firing rates.
    """
    
    def __init__(self, target_rate: float = 0.5,
                 adaptation_rate: float = 0.01,
                 activity_threshold: float = 0.1):
        self.target_rate = target_rate
        self.adaptation_rate = adaptation_rate
        self.activity_threshold = activity_threshold
        
        # Adaptation parameters
        self.gain = 1.0
        self.bias = 0.0
        self.state = None
    
    def regulate(self, activity: np.ndarray) -> np.ndarray:
        """Regulate neural activity through intrinsic plasticity."""
        mean_activity = np.mean(activity)
        
        # Compute adaptation signal
        error = self.target_rate - mean_activity
        
        # Update gain and bias
        self.gain += self.adaptation_rate * error
        self.gain = np.clip(self.gain, 0.1, 10.0)
        
        self.bias += self.adaptation_rate * error * 0.1
        self.bias = np.clip(self.bias, -5.0, 5.0)
        
        # Apply regulation
        regulated = self.gain * activity + self.bias
        
        # Soft thresholding
        regulated = np.tanh(regulated)
        
        return regulated
    
    def get_state(self) -> Dict:
        """Get current homeostatic state."""
        return {
            'gain': self.gain,
            'bias': self.bias,
            'target_rate': self.target_rate,
            'mean_activity': 1.0 / (1.0 + np.exp(-self.gain)) if self.gain > 0 else 0.5
        }


class SynapticScaling(HomeostaticMechanism):
    """
    Implements synaptic scaling - global adjustment of synaptic strengths
    to maintain stable network activity.
    """
    
    def __init__(self, target_firing_rate: float = 0.5,
                 scaling_rate: float = 0.01,
                 weight_bound: float = 2.0):
        self.target_firing_rate = target_firing_rate
        self.scaling_rate = scaling_rate
        self.weight_bound = weight_bound
        
        self.scaling_factor = 1.0
        self.activity_history = []
    
    def regulate(self, activity: np.ndarray) -> np.ndarray:
        """Apply synaptic scaling to weights."""
        mean_activity = np.mean(np.abs(activity))
        
        # Update scaling factor
        activity_ratio = self.target_firing_rate / (mean_activity + 1e-8)
        log_ratio = np.log(activity_ratio + 1e-8)
        
        self.scaling_factor += self.scaling_rate * log_ratio
        self.scaling_factor = np.clip(self.scaling_factor, 0.1, 10.0)
        
        return activity * self.scaling_factor
    
    def compute_weight_adjustment(self, weights: np.ndarray) -> np.ndarray:
        """Compute weight scaling adjustment."""
        return weights * (self.scaling_factor - 1.0)
    
    def get_state(self) -> Dict:
        """Get current homeostatic state."""
        return {
            'scaling_factor': self.scaling_factor,
            'target_rate': self.target_firing_rate,
            'activity_ratio': self.scaling_factor
        }


class ActivityRegulation(HomeostaticMechanism):
    """
    Implements activity regulation to prevent runaway excitation
    or depression.
    """
    
    def __init__(self, target_activity: float = 0.5,
                 inhibition_strength: float = 0.1,
                 excitation_bound: float = 1.0):
        self.target_activity = target_activity
        self.inhibition_strength = inhibition_strength
        self.excitation_bound = excitation_bound
        
        self.adaptation_signal = 0.0
    
    def regulate(self, activity: np.ndarray) -> np.ndarray:
        """Regulate activity through inhibitory adaptation."""
        mean_activity = np.mean(activity)
        
        # Compute deviation from target
        deviation = mean_activity - self.target_activity
        
        # Update adaptation signal
        self.adaptation_signal += self.inhibition_strength * deviation
        self.adaptation_signal = np.clip(self.adaptation_signal, -1.0, 1.0)
        
        # Apply regulation
        regulated = activity - self.adaptation_signal * np.abs(activity)
        
        # Bounds
        regulated = np.clip(regulated, -self.excitation_bound, self.excitation_bound)
        
        return regulated
    
    def get_state(self) -> Dict:
        """Get current homeostatic state."""
        return {
            'adaptation_signal': self.adaptation_signal,
            'target_activity': self.target_activity,
            'deviation': self.adaptation_signal
        }


class HomeostaticSystem:
    """
    Central homeostatic controller integrating multiple mechanisms.
    """
    
    def __init__(self, n_neurons: int):
        self.n_neurons = n_neurons
        
        # Initialize homeostatic mechanisms
        self.intrinsic_plasticity = IntrinsicPlasticity()
        self.synaptic_scaling = SynapticScaling()
        self.activity_regulation = ActivityRegulation()
        
        self.state_history = []
    
    def regulate(self, activity: np.ndarray,
                weights: np.ndarray = None) -> Tuple[np.ndarray, Dict]:
        """Apply all homeostatic regulations."""
        # Intrinsic plasticity
        regulated = self.intrinsic_plasticity.regulate(activity)
        
        # Activity regulation
        regulated = self.activity_regulation.regulate(regulated)
        
        # Record state
        state = {
            'intrinsic': self.intrinsic_plasticity.get_state(),
            'scaling': self.synaptic_scaling.get_state(),
            'regulation': self.activity_regulation.get_state(),
            'mean_activity': float(np.mean(np.abs(regulated)))
        }
        self.state_history.append(state)
        
        return regulated, state
    
    def apply_weight_scaling(self, weights: np.ndarray) -> np.ndarray:
        """Apply synaptic scaling to weights."""
        adjustment = self.synaptic_scaling.compute_weight_adjustment(weights)
        scaled = weights + adjustment
        return np.clip(scaled, -self.synaptic_scaling.weight_bound,
                       self.synaptic_scaling.weight_bound)
    
    def get_homeostasis_report(self) -> Dict:
        """Generate comprehensive homeostasis report."""
        if not self.state_history:
            return {}
        
        recent_states = self.state_history[-100:]
        
        return {
            'intrinsic_plasticity': {
                'final_gain': self.intrinsic_plasticity.gain,
                'final_bias': self.intrinsic_plasticity.bias
            },
            'synaptic_scaling': {
                'scaling_factor': self.synaptic_scaling.scaling_factor
            },
            'activity_regulation': {
                'adaptation_signal': self.activity_regulation.adaptation_signal
            },
            'stability': {
                'activity_std': np.std([s['mean_activity'] for s in recent_states]),
                'activity_trend': np.mean([s['mean_activity'] for s in recent_states[-10:]]) - \
                                   np.mean([s['mean_activity'] for s in recent_states[:10]])
            }
        }
