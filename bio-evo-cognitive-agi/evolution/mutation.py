"""
Mutation Module

Implements mutation operators for genetic variation:
- Gaussian mutation
- Cauchy mutation
- Power mutation
- Adaptive mutation
"""

import numpy as np
from typing import List, Dict, Optional, Tuple
from dataclasses import dataclass
from abc import ABC, abstractmethod


@dataclass
class Individual:
    """Represents an individual for mutation."""
    genome: np.ndarray
    fitness: float = 0.0
    age: int = 0


class MutationOperator(ABC):
    """Abstract base class for mutation operators."""
    
    @abstractmethod
    def mutate(self, individual: Individual) -> Individual:
        """Apply mutation to individual."""
        pass
    
    @abstractmethod
    def get_mutation_strength(self,
                               generation: int,
                               max_generations: int) -> float:
        """Get current mutation strength."""
        pass


class GaussianMutation(MutationOperator):
    """
    Implements Gaussian (normal) mutation.
    """
    
    def __init__(self, initial_strength: float = 0.1,
                 decay_rate: float = 0.001):
        self.initial_strength = initial_strength
        self.decay_rate = decay_rate
    
    def mutate(self, individual: Individual) -> Individual:
        """Apply Gaussian mutation."""
        strength = self.initial_strength
        
        mutation = np.random.randn(*individual.genome.shape) * strength
        
        mutated = individual.genome + mutation
        
        return Individual(
            genome=mutated,
            fitness=0.0,
            age=individual.age
        )
    
    def get_mutation_strength(self,
                               generation: int,
                               max_generations: int = None) -> float:
        """Get decayed mutation strength."""
        if max_generations is None:
            return self.initial_strength
        
        decay = np.exp(-self.decay_rate * generation)
        return self.initial_strength * decay


class CauchyMutation(MutationOperator):
    """
    Implements Cauchy mutation (heavier tails).
    """
    
    def __init__(self, scale: float = 0.1):
        self.scale = scale
    
    def mutate(self, individual: Individual) -> Individual:
        """Apply Cauchy mutation."""
        # Generate Cauchy distributed random numbers
        cauchy = np.random.standard_cauchy(individual.genome.shape) * self.scale
        
        # Clip to prevent extreme values
        cauchy = np.clip(cauchy, -10, 10)
        
        mutated = individual.genome + cauchy
        
        return Individual(
            genome=mutated,
            fitness=0.0,
            age=individual.age
        )
    
    def get_mutation_strength(self,
                               generation: int,
                               max_generations: int = None) -> float:
        """Get mutation scale."""
        return self.scale


class PowerMutation(MutationOperator):
    """
    Implements power mutation for bounded domains.
    """
    
    def __init__(self, lower_bound: float = -1,
                 upper_bound: float = 1,
                 eta: float = 20):
        self.lower_bound = lower_bound
        self.upper_bound = upper_bound
        self.eta = eta
    
    def mutate(self, individual: Individual) -> Individual:
        """Apply power mutation."""
        mutated = individual.genome.copy()
        
        for i in range(len(mutated)):
            if np.random.random() < 0.1:  # 10% mutation rate per gene
                u = np.random.random()
                
                if u < 0.5:
                    # Move towards lower bound
                    delta = (mutated[i] - self.lower_bound) / \
                            (self.upper_bound - self.lower_bound)
                    delta = (2 * u + (1 - 2 * u) * \
                             (1 - delta) ** (self.eta + 1)) ** (1 / (self.eta + 1)) - 1
                    mutated[i] = mutated[i] + delta * (self.upper_bound -                else:
                    self.lower_bound)
 # Move towards upper bound
                    delta = (self.upper_bound - mutated[i]) / \
                            (self.upper_bound - self.lower_bound)
                    delta = 1 - (2 * (1 - u) + 2 * (u - 0.5) * \
                                 (1 - delta) ** (self.eta + 1)) ** (1 / (self.eta + 1))
                    mutated[i] = mutated[i] + delta * (self.upper_bound - self.lower_bound)
        
        mutated = np.clip(mutated, self.lower_bound, self.upper_bound)
        
        return Individual(
            genome=mutated,
            fitness=0.0,
            age=individual.age
        )


class AdaptiveMutation(MutationOperator):
    """
    Implements adaptive mutation - strength based on fitness.
    """
    
    def __init__(self, initial_strength: float = 0.2,
                 min_strength: float = 0.01,
                 adaptation_rate: float = 0.1):
        self.initial_strength = initial_strength
        self.min_strength = min_strength
        self.adaptation_rate = adaptation_rate
        
        self.current_strength = initial_strength
        self.avg_fitness_history = []
    
    def mutate(self, individual: Individual) -> Individual:
        """Apply adaptive mutation."""
        strength = self.current_strength
        
        # Individual-specific mutation
        if individual.fitness > np.mean(self.avg_fitness_history[-10:]) if self.avg_fitness_history else 0:
            # Good individual: small mutation
            strength *= 0.5
        else:
            # Poor individual: large mutation
            strength *= 1.5
        
        strength = np.clip(strength, self.min_strength, self.initial_strength)
        
        mutation = np.random.randn(*individual.genome.shape) * strength
        mutated = individual.genome + mutation
        
        return Individual(
            genome=mutated,
            fitness=0.0,
            age=individual.age
        )
    
    def update(self, avg_fitness: float) -> None:
        """Update mutation strength based on fitness progress."""
        self.avg_fitness_history.append(avg_fitness)
        
        if len(self.avg_fitness_history) >= 10:
            recent = self.avg_fitness_history[-10:]
            progress = recent[-1] - recent[0]
            
            if progress > 0:
                # Fitness improving: reduce mutation
                self.current_strength *= (1 - self.adaptation_rate)
            else:
                # Fitness stagnating: increase mutation
                self.current_strength *= (1 + self.adaptation_rate)
        
        self.current_strength = np.clip(self.current_strength,
                                        self.min_strength,
                                        self.initial_strength)


class CombinedMutation(MutationOperator):
    """
    Combines multiple mutation operators.
    """
    
    def __init__(self, operators: List[MutationOperator],
                 weights: List[float] = None):
        self.operators = operators
        self.weights = weights or [1.0 / len(operators)] * len(operators)
    
    def mutate(self, individual: Individual) -> Individual:
        """Apply combined mutation."""
        total_weight = sum(self.weights)
        normalized_weights = [w / total_weight for w in self.weights]
        
        # Choose operator based on weights
        op_idx = np.random.choice(len(self.operators), p=normalized_weights)
        
        return self.operators[op_idx].mutate(individual)
    
    def get_mutation_strength(self,
                               generation: int,
                               max_generations: int = None) -> float:
        """Get combined mutation strength."""
        strengths = []
        for op in self.operators:
            strength = op.get_mutation_strength(generation, max_generations)
            strengths.append(strength)
        
        return np.mean(strengths)
