"""
Neurogenesis Module

Implements neurogenesis - the birth of new neurons:
- Neural progenitor cells
- Neuronal differentiation
- Migration and integration
- Synaptogenesis
"""

import numpy as np
from typing import List, Dict, Optional, Tuple
from dataclasses import dataclass
from enum import Enum


class NeuronType(Enum):
    """Types of neurons in the system."""
    EXCITATORY = "excitatory"
    INHIBITORY = "inhibitory"
    MODULATORY = "modulatory"


@dataclass
class NewNeuron:
    """Represents a newly born neuron."""
    neuron_id: int
    neuron_type: NeuronType
    maturity: float  # 0.0 to 1.0
    birth_time: float
    connections: List[int]


class NeurogenesisMechanism:
    """
    Implements neurogenesis - the process of generating new neurons.
    
    In biological systems, neurogenesis occurs primarily in:
    - Hippocampus (learning and memory)
    - Olfactory bulb (smell processing)
    """
    
    def __init__(self, max_new_neurons: int = 10,
                 maturation_rate: float = 0.01,
                 neurogenesis_rate: float = 0.001,
                 neuron_type_probs: Tuple[float, float, float] = (0.7, 0.2, 0.1)):
        self.max_new_neurons = max_new_neurons
        self.maturation_rate = maturation_rate
        self.neurogenesis_rate = neurogenesis_rate
        
        # Neuron type probabilities
        self.probs = neuron_type_probs
        
        # New neurons pool
        self.new_neurons: List[NewNeuron] = []
        self.next_neuron_id = 0
    
    def should_generate(self, activity_level: float = 0.5) -> bool:
        """Determine if neurogenesis should occur."""
        # Higher activity may trigger neurogenesis
        trigger_prob = self.neurogenesis_rate * (1 + activity_level)
        return np.random.random() < trigger_prob
    
    def generate_neuron(self, activity_context: Dict = None) -> NewNeuron:
        """Generate a new neuron."""
        if len(self.new_neurons) >= self.max_new_neurons:
            return None
        
        # Determine neuron type
        neuron_type = np.random.choice(
            list(NeuronType),
            p=self.probs
        )
        
        new_neuron = NewNeuron(
            neuron_id=self.next_neuron_id,
            neuron_type=neuron_type,
            maturity=0.0,
            birth_time=0.0,
            connections=[]
        )
        
        self.next_neuron_id += 1
        self.new_neurons.append(new_neuron)
        
        return new_neuron
    
    def mature_neurons(self) -> List[NewNeuron]:
        """Advance neuron maturation."""
        mature_neurons = []
        
        for neuron in self.new_neurons:
            neuron.maturity += self.maturation_rate
            
            if neuron.maturity >= 1.0:
                mature_neurons.append(neuron)
        
        # Remove mature neurons (they're now part of main network)
        self.new_neurons = [n for n in self.new_neurons if n.maturity < 1.0]
        
        return mature_neurons
    
    def integrate_neuron(self, neuron: NewNeuron,
                         existing_network: np.ndarray) -> np.ndarray:
        """Integrate a mature neuron into the network."""
        # Create new column for this neuron
        new_col = np.zeros(len(existing_network))
        
        # Create new row
        new_row = np.zeros(len(existing_network) + 1)
        
        # Fill in new weights (random initially)
        for i in range(len(existing_network)):
            if neuron.neuron_type == NeuronType.EXCITATORY:
                new_row[i] = np.random.randn() * 0.1
            elif neuron.neuron_type == NeuronType.INHIBITORY:
                new_row[i] = -np.random.rand() * 0.1
            else:
                new_row[i] = np.random.randn() * 0.05
        
        return new_row
    
    def prune_neurons(self, activity_threshold: float = 0.01) -> List[int]:
        """Prune poorly integrated or inactive neurons."""
        inactive = []
        
        for neuron in self.new_neurons:
            # Check if neuron has connections
            if len(neuron.connections) == 0:
                inactive.append(neuron.neuron_id)
        
        # Remove inactive neurons
        self.new_neurons = [n for n in self.new_neurons 
                           if n.neuron_id not in inactive]
        
        return inactive
    
    def get_neurogenesis_report(self) -> Dict:
        """Get neurogenesis status report."""
        return {
            'new_neurons_count': len(self.new_neurons),
            'mature_neurons_count': self.next_neuron_id - len(self.new_neurons),
            'type_distribution': {
                nt.value: len([n for n in self.new_neurons if n.neuron_type == nt])
                for nt in NeuronType
            },
            'avg_maturity': np.mean([n.maturity for n in self.new_neurons]) if self.new_neurons else 0.0,
            'capacity_used': len(self.new_neurons) / self.max_new_neurons
        }


class StructuralPlasticity:
    """
    Implements structural plasticity - changes in network topology.
    """
    
    def __init__(self, connection_rate: float = 0.001,
                 pruning_rate: float = 0.0005,
                 weight_threshold: float = 0.01):
        self.connection_rate = connection_rate
        self.pruning_rate = pruning_rate
        self.weight_threshold = weight_threshold
        
        self.connection_history = []
    
    def add_connections(self, weights: np.ndarray,
                        activity: np.ndarray) -> np.ndarray:
        """Add new connections based on correlated activity."""
        # Compute activity correlations
        correlations = np.outer(activity, activity)
        
        # Find potential new connections
        potential = (np.abs(correlations) > self.weight_threshold) & (weights == 0)
        
        # Add connections probabilistically
        new_connections = potential & (np.random.random(weights.shape) < self.connection_rate)
        
        weights = np.where(new_connections, 
                          np.random.randn(*weights.shape) * 0.1,
                          weights)
        
        return weights
    
    def prune_connections(self, weights: np.ndarray,
                          activity: np.ndarray) -> np.ndarray:
        """Prune weak or unused connections."""
        # Prune based on activity
        activity_mask = np.abs(activity[:, np.newaxis]) < self.weight_threshold
        weight_mask = np.abs(weights) < self.weight_threshold
        
        # Combined pruning criteria
        prune = weight_mask & activity_mask
        
        # Apply pruning rate
        prune = prune & (np.random.random(weights.shape) < self.pruning_rate)
        
        weights = np.where(prune, 0.0, weights)
        
        # Record
        self.connection_history.append({
            'pruned': np.sum(prune),
            'remaining': np.count_nonzero(weights)
        })
        
        return weights
    
    def get_plasticity_report(self) -> Dict:
        """Get structural plasticity report."""
        if not self.connection_history:
            return {}
        
        return {
            'total_pruned': sum(h['pruned'] for h in self.connection_history),
            'avg_connections': np.mean([h['remaining'] for h in self.connection_history[-10:]]),
            'pruning_rate': self.pruning_rate,
            'connection_rate': self.connection_rate
        }
