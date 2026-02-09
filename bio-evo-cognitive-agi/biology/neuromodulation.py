"""
Neuromodulation Module

Implements neuromodulatory systems including:
- Dopamine (reward prediction)
- Acetylcholine (attention/learning)
- Serotonin (mood/persistence)
- Norepinephrine (arousal/alertness)
"""

import numpy as np
from typing import List, Dict, Optional, Tuple
from dataclasses import dataclass
from abc import ABC, abstractmethod


@dataclass
class NeuromodulatorState:
    """Represents the state of a neuromodulator."""
    name: str
    concentration: float
    baseline: float
    release_rate: float
    decay_rate: float


class Neuromodulator(ABC):
    """Abstract base class for neuromodulators."""
    
    @abstractmethod
    def update(self, prediction_error: float,
               baseline: float) -> float:
        """Update concentration based on prediction error."""
        pass
    
    @abstractmethod
    def get_modulation_signal(self, target: str) -> float:
        """Get modulation signal for target system."""
        pass


class DopamineSystem(Neuromodulator):
    """
    Implements dopamine-based reward prediction and learning.
    
    Functions:
    - Reward prediction error computation
    - Reward-based learning modulation
    - Motivation and approach behavior
    """
    
    def __init__(self, baseline: float = 0.5,
                 learning_rate: float = 0.1,
                 decay_rate: float = 0.1):
        self.baseline = baseline
        self.concentration = baseline
        self.learning_rate = learning_rate
        self.decay_rate = decay_rate
        
        # Prediction error tracking
        self.prediction = 0.0
        self.temporal_difference = 0.0
    
    def compute_prediction_error(self,
                                  reward: float,
                                  predicted_reward: float) -> float:
        """
        Compute TD prediction error: δ = r - V(s)
        """
        td_error = reward - predicted_reward
        self.temporal_difference = td_error
        return td_error
    
    def update(self, prediction_error: float,
               baseline: float = None) -> float:
        """Update dopamine concentration based on prediction error."""
        if baseline is None:
            baseline =