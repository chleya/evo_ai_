"""
Evolution Theory Module

Implements evolutionary principles for AI systems,
including natural selection, genetic variation, and fitness-driven adaptation.
"""

import numpy as np
from typing import List, Dict, Optional, Tuple
from dataclasses import dataclass
from abc import ABC, abstractmethod


@dataclass
class Individual:
    """Represents an individual in the evolutionary process."""
    genome: np.ndarray
    fitness: float = 0.0
    age: int = 0
    
    def mutate(self, mutation_rate: float, mutation_strength: float) -> None:
        """Apply mutations to the genome."""
        mask = np.random.random(self.genome.shape) < mutation_rate
        mutations = np.random.randn(*self.genome.shape) * mutation_strength
        self.genome = np.where(mask, self.genome + mutations, self.genome)
    
    def clone(self) -> 'Individual':
        """Create a copy of this individual."""
        return Individual(genome=self.genome.copy(), fitness=0.0, age=0)


class EvolutionTheory(ABC):
    """Abstract base class for evolution theories."""
    
    @abstractmethod
    def selection(self, population: List[Individual], 
                  selection_pressure: float) -> List[Individual]:
        """Select individuals based on fitness."""
        pass
    
    @abstractmethod
    def variation(self, population: List[Individual],
                   mutation_rate: float,
                   mutation_strength: float) -> List[Individual]:
        """Generate variation through mutation."""
        pass
    
    @abstractmethod
    def inheritance(self, parents: List[Individual],
                    offspring_count: int) -> List[Individual]:
        """Create offspring from parents."""
        pass


class NaturalSelection(EvolutionTheory):
    """Implements natural selection mechanism."""
    
    def __init__(self, elite_ratio: float = 0.1):
        self.elite_ratio = elite_ratio
    
    def selection(self, population: List[Individual],
                  selection_pressure: float) -> List[Individual]:
        """Select individuals using fitness-proportional selection."""
        if not population:
            return []
        
        # Sort by fitness
        sorted_pop = sorted(population, key=lambda x: x.fitness, reverse=True)
        
        # Elitism: keep top performers
        elite_count = int(len(sorted_pop) * self.elite_ratio)
        elite = sorted_pop[:elite_count]
        
        # Tournament selection for remaining slots
        remaining = []
        for _ in range(len(population) - elite_count):
            tournament = np.random.choice(sorted_pop, 
                                         size=min(3, len(sorted_pop)),
                                         replace=False)
            winner = max(tournament, key=lambda x: x.fitness)
            remaining.append(winner)
        
        return elite + remaining
    
    def variation(self, population: List[Individual],
                  mutation_rate: float,
                  mutation_strength: float) -> List[Individual]:
        """Apply mutations to create variation."""
        offspring = []
        for ind in population:
            child = ind.clone()
            child.mutate(mutation_rate, mutation_strength)
            offspring.append(child)
        return offspring
    
    def inheritance(self, parents: List[Individual],
                    offspring_count: int) -> List[Individual]:
        """Create offspring through cloning and mutation."""
        offspring = []
        for _ in range(offspring_count):
            parent = np.random.choice(parents)
            child = parent.clone()
            offspring.append(child)
        return offspring


class EvolutionaryDynamics:
    """Manages evolutionary dynamics and population dynamics."""
    
    def __init__(self, population_size: int = 100,
                 mutation_rate: float = 0.01,
                 mutation_strength: float = 0.1,
                 elite_ratio: float = 0.1):
        self.population_size = population_size
        self.mutation_rate = mutation_rate
        self.mutation_strength = mutation_strength
        self.elite_ratio = elite_ratio
        
        self.selector = NaturalSelection(elite_ratio)
        self.population: List[Individual] = []
        self.generation = 0
        self.best_fitness_history: List[float] = []
        self.avg_fitness_history: List[float] = []
    
    def initialize_population(self, genome_dim: int,
                               genome_range: Tuple[float, float] = (-1, 1)):
        """Initialize random population."""
        self.population = []
        for _ in range(self.population_size):
            genome = np.random.uniform(genome_range[0], genome_range[1],
                                       genome_dim)
            self.population.append(Individual(genome=genome))
    
    def evaluate_fitness(self, fitness_function):
        """Evaluate fitness for all individuals."""
        for ind in self.population:
            ind.fitness = fitness_function(ind.genome)
    
    def evolve_generation(self) -> Dict:
        """Execute one generation of evolution."""
        # Record statistics
        fitnesses = [ind.fitness for ind in self.population]
        self.best_fitness_history.append(max(fitnesses))
        self.avg_fitness_history.append(np.mean(fitnesses))
        
        # Selection
        selected = self.selector.selection(self.population, 
                                           selection_pressure=1.0)
        
        # Variation
        offspring = self.selector.variation(selected,
                                             self.mutation_rate,
                                             self.mutation_strength)
        
        # Inheritance
        new_population = self.selector.inheritance(selected,
                                                    self.population_size)
        
        self.population = new_population
        self.generation += 1
        
        return {
            'generation': self.generation,
            'best_fitness': max(fitnesses),
            'avg_fitness': np.mean(fitnesses),
            'diversity': np.std(fitnesses)
        }
    
    def run(self, fitness_function, generations: int) -> Dict:
        """Run evolutionary process for multiple generations."""
        self.evaluate_fitness(fitness_function)
        
        for _ in range(generations):
            stats = self.evolve_generation()
            self.evaluate_fitness(fitness_function)
        
        return {
            'final_generation': self.generation,
            'best_fitness': max([ind.fitness for ind in self.population]),
            'best_history': self.best_fitness_history,
            'avg_history': self.avg_fitness_history
        }
