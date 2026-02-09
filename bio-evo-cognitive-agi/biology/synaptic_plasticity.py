"""
Synaptic Plasticity Module

Implements biological synapse models including:
- Hebbian learning
- Spike-Timing-Dependent Plasticity (STDP)
- Synaptic weight dynamics
"""

import numpy as np
from typing import List, Dict, Optional, Tuple
from dataclasses import dataclass
from abc import ABC, abstractmethod


@dataclass
class Synapse:
    """Represents a single synapse."""
    weight: float
    pre_neuron: int
    post_neuron: int
    trace: float = 0.0  # Eligibility trace
    last_activity: float = 0.0


@dataclass
class NeuronActivity:
    """Represents neuron activity state."""
    neuron_id: int
    activity: float
    pre_synaptic: np.ndarray
    post_synaptic: np.ndarray


class SynapticPlasticity(ABC):
    """Abstract base class for synaptic plasticity models."""
    
    @abstractmethod
    def update_weights(self, pre_activity: np.ndarray,
                       post_activity: np.ndarray,
                       eligibility: np.ndarray) -> np.ndarray:
        """Update synaptic weights based on activity."""
        pass
    
    @abstractmethod
    def compute_eligibility(self, pre_activity: np.ndarray,
                             post_activity: np.ndarray) -> np.ndarray:
        """Compute eligibility traces for STDP."""
        pass


class HebbianPlasticity(SynapticPlasticity):
    """
    Implements Hebbian learning: "Cells that fire together, wire together."
    
    Weight update: Δw = η × pre × post
    """
    
    def __init__(self, learning_rate: float = 0.01,
                 weight_bound: float = 1.0):
        self.learning_rate = learning_rate
        self.weight_bound = weight_bound
    
    def compute_eligibility(self, pre_activity: np.ndarray,
                             post_activity: np.ndarray) -> np.ndarray:
        """Compute Hebbian eligibility traces."""
        # Outer product for all pairwise connections
        eligibility = np.outer(pre_activity, post_activity)
        return eligibility
    
    def update_weights(self, pre_activity: np.ndarray,
                       post_activity: np.ndarray,
                       eligibility: np.ndarray = None) -> np.ndarray:
        """Update weights using Hebbian rule."""
        if eligibility is None:
            eligibility = self.compute_eligibility(pre_activity, post_activity)
        
        # Weight update
        weight_change = self.learning_rate * eligibility
        
        # Normalize to prevent unbounded growth
        weight_change = weight_change / (np.linalg.norm(weight_change) + 1e-8)
        
        return weight_change


class STDPlasticity(SynapticPlasticity):
    """
    Implements Spike-Timing-Dependent Plasticity (STDP).
    
    - Pre-before-post: LTP (strengthening)
    - Post-before-pre: LTD (weakening)
    
    Timing window: Δt = t_post - t_pre
    """
    
    def __init__(self, tau_plus: float = 20.0,
                 tau_minus: float = 20.0,
                 a_plus: float = 0.01,
                 a_minus: float = 0.01,
                 weight_bound: float = 1.0):
        self.tau_plus = tau_plus
        self.tau_minus = tau_minus
        self.a_plus = a_plus
        self.a_minus = a_minus
        self.weight_bound = weight_bound
        
        # Trace time constants
        self.pre_trace = 0.0
        self.post_trace = 0.0
    
    def compute_eligibility(self, pre_activity: np.ndarray,
                             post_activity: np.ndarray) -> np.ndarray:
        """Compute STDP eligibility based on spike timing."""
        # Simplified STDP: correlate pre and post activity
        eligibility = np.outer(pre_activity, post_activity)
        
        # Add timing component (simplified)
        timing_window = 1.0 / (1.0 + np.abs(np.subtract.outer(pre_activity, post_activity)) * 10)
        
        return eligibility * timing_window
    
    def update_weights(self, pre_activity: np.ndarray,
                       post_activity: np.ndarray,
                       eligibility: np.ndarray = None) -> np.ndarray:
        """Update weights using STDP rule."""
        if eligibility is None:
            eligibility = self.compute_eligibility(pre_activity, post_activity)
        
        # STDP update
        # Positive update for pre-before-post (simplified)
        # Negative update for post-before-pre
        
        # Simplified: use correlation with anti-symmetric weighting
        ltp = np.outer(pre_activity, post_activity)  # Strengthening
        ltd = np.outer(post_activity, pre_activity)   # Weakening
        
        weight_change = self.a_plus * ltp - self.a_minus * ltd
        weight_change *= np.exp(-np.abs(weight_change) / self.tau_plus)
        
        return weight_change


class BCMPlasticity(SynapticPlasticity):
    """
    Implements Bienenstock-Cooper-Munro (BCM) theory.
    
    Sliding threshold for synaptic modification:
    - If post activity > θ: LTP
    - If post activity < θ: LTD
    """
    
    def __init__(self, learning_rate: float = 0.01,
                 theta_ini: float = 0.5,
                 phi: float = 0.1,
                 weight_bound: float = 1.0):
        self.learning_rate = learning_rate
        self.theta = theta_ini  # Sliding threshold
        self.phi = phi  # Threshold decay rate
        self.weight_bound = weight_bound
    
    def compute_eligibility(self, pre_activity: np.ndarray,
                             post_activity: np.ndarray) -> np.ndarray:
        """Compute BCM eligibility traces."""
        # Eligibility depends on whether post activity crosses threshold
        above_threshold = post_activity > self.theta
        below_threshold = post_activity <= self.theta
        
        eligibility = np.outer(pre_activity, post_activity)
        
        # Modulate by threshold crossing
        eligibility *= (above_threshold - below_threshold)
        
        return eligibility
    
    def update_weights(self, pre_activity: np.ndarray,
                       post_activity: np.ndarray,
                       eligibility: np.ndarray = None) -> np.ndarray:
        """Update weights using BCM rule."""
        if eligibility is None:
            eligibility = self.compute_eligibility(pre_activity, post_activity)
        
        # BCM weight update
        mean_post = np.mean(post_activity)
        weight_change = self.learning_rate * eligibility * (post_activity - self.theta)
        
        # Update sliding threshold
        self.theta += self.phi * (mean_post - self.theta)
        self.theta = np.clip(self.theta, 0.1, 2.0)
        
        return weight_change


class SynapseNetwork:
    """
    Network of synapses connecting neurons.
    """
    
    def __init__(self, n_neurons: int,
                 plasticity_model: SynapticPlasticity,
                 connectivity: float = 0.1):
        self.n_neurons = n_neurons
        self.plasticity_model = plasticity_model
        self.connectivity = connectivity
        
        # Initialize weights
        self.weights = self._initialize_weights()
        self.synapses: List[Synapse] = self._initialize_synapses()
    
    def _initialize_weights(self) -> np.ndarray:
        """Initialize weight matrix."""
        weights = np.random.randn(self.n_neurons, self.n_neurons)
        
        # Sparse connectivity
        mask = np.random.random((self.n_neurons, self.n_neurons)) > self.connectivity
        weights = weights * (~mask)
        
        # Center weights around 0
        weights = weights * 0.1
        
        return weights
    
    def _initialize_synapses(self) -> List[Synapse]:
        """Initialize synapse objects."""
        synapses = []
        for i in range(self.n_neurons):
            for j in range(self.n_neurons):
                if np.abs(self.weights[i, j]) > 0.01:
                    synapses.append(Synapse(
                        weight=self.weights[i, j],
                        pre_neuron=i,
                        post_neuron=j
                    ))
        return synapses
    
    def forward(self, input_activity: np.ndarray) -> np.ndarray:
        """Compute neural activity."""
        return np.dot(self.weights, input_activity)
    
    def update(self, pre_activity: np.ndarray,
               post_activity: np.ndarray,
               reward: float = 1.0) -> None:
        """Update synaptic weights based on activity."""
        eligibility = self.plasticity_model.compute_eligibility(
            pre_activity, post_activity
        )
        
        weight_change = self.plasticity_model.update_weights(
            pre_activity, post_activity, eligibility
        )
        
        # Apply reward modulation
        weight_change *= reward
        
        # Update weights
        self.weights += weight_change
        
        # Normalize weights
        self.weights = np.clip(self.weights, -self.plasticity_model.weight_bound,
                               self.plasticity_model.weight_bound)
    
    def normalize_weights(self) -> None:
        """Normalize weight matrix to prevent runaway dynamics."""
        row_sums = np.sum(np.abs(self.weights), axis=1, keepdims=True)
        row_sums[row_sums == 0] = 1
        self.weights = self.weights / row_sums * np.sqrt(self.n_neurons)
    
    def get_connectivity_stats(self) -> Dict:
        """Get network connectivity statistics."""
        non_zero = np.count_nonzero(self.weights)
        total = self.n_neurons * self.n_neurons
        
        return {
            'density': non_zero / total,
            'mean_weight': np.mean(self.weights),
            'std_weight': np.std(self.weights),
            'max_weight': np.max(np.abs(self.weights)),
            'n_synapses': len(self.synapses)
        }
