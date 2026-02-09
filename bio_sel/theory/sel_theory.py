"""
SEL Theory Module

Implements the Self-Evolving Learning (SEL) theory:
- Selection mechanisms
- Evolutionary dynamics
- Learning integration
"""

import numpy as np
from typing import List, Dict, Optional, Tuple
from dataclasses import dataclass
from abc import ABC, abstractmethod


@dataclass
class SELState:
    """Represents the current state of SEL system."""
    population: List
    fitness: np.ndarray
    novelty: np.ndarray
    generation: int
    best_individual: Optional


class SELTheory(ABC):
    """
    Abstract base class for SEL theory.
    
    SEL (Self-Evolving Learning) combines:
    - S: Selection - choosing best performers
    - E: Evolution - optimizing populations
    - L: Learning - adapting through experience
    """
    
    @abstractmethod
    def select(self, population: List,
               fitness: np.ndarray) -> List:
        """Select individuals based on fitness."""
        pass
    
    @abstractmethod
    def evolve(self, selected: List) -> List:
        """Evolve selected individuals."""
        pass
    
    @abstractmethod
    def learn(self, individual: Dict) -> Dict:
        """Learn from experience."""
        pass


class BasicSEL(SELTheory):
    """
    Basic SEL implementation combining selection, evolution, and learning.
    """
    
    def __init__(self, population_size: int = 100,
                 mutation_rate: float = 0.1,
                 learning_rate: float = 0.01):
        self.population_size = population_size
        self.mutation_rate = mutation_rate
        self.learning_rate = learning_rate
        
        self.population: List[np.ndarray] = []
        self.fitness_history: List[float] = []
        self.generation = 0
    
    def initialize(self, genome_dim: int) -> None:
        """Initialize random population."""
        self.population = [
            np.random.randn(genome_dim) * 0.1
            for _ in range(self.population_size)
        ]
    
    def select(self, population: List,
               fitness: np.ndarray) -> List:
        """Select top performers (elitism)."""
        sorted_indices = np.argsort(fitness)[::-1]
        selected = [population[i] for i in sorted_indices[:self.population_size // 2]]
        return selected
    
    def evolve(self, selected: List) -> List:
        """Create offspring from selected individuals."""
        offspring = []
        
        for _ in range(self.population_size):
            # Clone random parent
            parent = np.random.choice(selected)
            child = parent.copy()
            
            # Mutate
            if np.random.random() < self.mutation_rate:
                mutation = np.random.randn(len(child)) * 0.1
                child += mutation
            
            offspring.append(child)
        
        return offspring
    
    def learn(self, individual: Dict) -> Dict:
        """Apply learning to individual."""
        # Simple gradient-based learning
        if 'gradient' in individual:
            individual['genome'] += self.learning_rate * individual['gradient']
        
        return individual
    
    def step(self, fitness_function) -> Dict:
        """Execute one SEL step."""
        # Evaluate
        fitness = np.array([fitness_function(ind) for ind in self.population])
        
        # Record
        best_idx = np.argmax(fitness)
        self.fitness_history.append(fitness[best_idx])
        
        # Select
        selected = self.select(self.population, fitness)
        
        # Evolve
        self.population = self.evolve(selected)
        
        self.generation += 1
        
        return {
            'generation': self.generation,
            'best_fitness': fitness[best_idx],
            'avg_fitness': np.mean(fitness),
            'std_fitness': np.std(fitness)
        }


class AdvancedSEL(SELTheory):
    """
    Advanced SEL with novelty search and quality diversity.
    """
    
    def __init__(self, population_size: int = 100,
                 novelty_k: int = 10,
                 quality_weight: float = 0.5):
        self.population_size = population_size
        self.novelty_k = novelty_k
        self.quality_weight = quality_weight
        
        # Behavior archive
        self.archive: List[np.ndarray] = []
        self.archive_size = 1000
        
        # State
        self.population: List[np.ndarray] = []
        self.fitness: np.ndarray = np.zeros(population_size)
        self.novelty: np.ndarray = np.zeros(population_size)
        self.generation = 0
    
    def initialize(self, genome_dim: int) -> None:
        """Initialize population."""
        self.population = [
            np.random.randn(genome_dim) * 0.1
            for _ in range(self.population_size)
        ]
    
    def compute_novelty(self, behavior: np.ndarray) -> float:
        """Compute novelty of a behavior."""
        if len(self.archive) < self.novelty_k:
            return 0.0
        
        # Distances to k nearest neighbors
        distances = [np.linalg.norm(behavior - b) for b in self.archive]
        distances.sort()
        
        return np.mean(distances[:self.novelty_k])
    
    def update_archive(self, behaviors: List[np.ndarray]) -> None:
        """Update behavior archive."""
        self.archive.extend(behaviors)
        
        if len(self.archive) > self.archive_size:
            # Keep random subset
            indices = np.random.choice(len(self.archive),
                                      self.archive_size,
                                      replace=False)
            self.archive = [self.archive[i] for i in indices]
    
    def select(self, population: List,
               fitness: np.ndarray) -> List:
        """Select based on quality-diversity."""
        # Compute novelty
        behaviors = population
        self.novelty = np.array([self.compute_novelty(b) for b in behaviors])
        
        # Combined score
        combined = (1 - self.quality_weight) * fitness + \
                  self.quality_weight * self.novelty
        
        # Select top
        sorted_indices = np.argsort(combined)[::-1]
        selected = [population[i] for i in sorted_indices[:self.population_size // 2]]
        
        return selected
    
    def evolve(self, selected: List) -> List:
        """Create offspring with mutation and crossover."""
        offspring = []
        
        for _ in range(self.population_size):
            # Tournament selection
            candidates = np.random.choice(selected, size=3, replace=False)
            parent = max(candidates, key=lambda x: np.random.random())
            
            # Clone and mutate
            child = parent.copy()
            child += np.random.randn(len(child)) * 0.1
            
            offspring.append(child)
        
        return offspring
    
    def learn(self, individual: Dict) -> Dict:
        """Apply learning with experience replay."""
        if 'experience' in individual:
            experiences = individual['experience']
            
            # Sample batch
            batch = np.random.choice(experiences, size=min(10, len(experiences)))
            
            # Apply learning
            for exp in batch:
                if 'gradient' in exp:
                    individual['genome'] += 0.01 * exp['gradient']
        
        return individual
    
    def step(self, fitness_function) -> Dict:
        """Execute one SEL step."""
        # Evaluate
        self.fitness = np.array([fitness_function(ind) for ind in self.population])
        
        # Update archive
        self.update_archive(self.population)
        
        # Select
        selected = self.select(self.population, self.fitness)
        
        # Evolve
        self.population = self.evolve(selected)
        
        self.generation += 1
        
        best_idx = np.argmax(self.fitness)
        
        return {
            'generation': self.generation,
            'best_fitness': self.fitness[best_idx],
            'avg_fitness': np.mean(self.fitness),
            'avg_novelty': np.mean(self.novelty),
            'archive_size': len(self.archive)
        }


class SELDynamics:
    """
    Manages SEL system dynamics and statistics.
    """
    
    def __init__(self, sel_theory: SELTheory):
        self.sel = sel_theory
        self.history = []
    
    def run(self, fitness_function,
            generations: int,
            verbose: bool = True) -> Dict:
        """Run SEL for multiple generations."""
        if not self.sel.population:
            self.sel.initialize(100)  # Default genome dim
        
        for gen in range(generations):
            stats = self.sel.step(fitness_function)
            self.history.append(stats)
            
            if verbose and gen % 10 == 0:
                print(f"Gen {gen}: Fitness = {stats['best_fitness']:.4f}")
        
        return {
            'final_stats': self.history[-1] if self.history else None,
            'history': self.history,
            'best_fitness': max(h['best_fitness'] for h in self.history),
            'convergence': np.std([h['best_fitness'] for h in self.history[-10:]])
        }
