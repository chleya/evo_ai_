"""
Population Module

Manages evolutionary populations.
"""

import numpy as np
from typing import List, Dict, Optional, Tuple
from dataclasses import dataclass


@dataclass
class Individual:
    """Represents an individual."""
    genome: np.ndarray
    fitness: float = 0.0
    age: int = 0


class Population:
    """Manages a population of individuals."""
    
    def __init__(self, population_size: int = 100,
                 genome_dim: int = 100):
        self.population_size = population_size
        self.genome_dim = genome_dim
        self.individuals: List[Individual] = []
    
    def initialize(self) -> None:
        """Initialize random population."""
        self.individuals = [
            Individual(genome=np.random.randn(self.genome_dim) * 0.1)
            for _ in range(self.population_size)
        ]
    
    def evaluate_all(self, fitness_function) -> None:
        """Evaluate fitness for all."""
        for ind in self.individuals:
            ind.fitness = fitness_function(ind.genome)
    
    def select(self, selection_size: int,
               method: str = "tournament") -> List[Individual]:
        """Select individuals for reproduction."""
        if method == "tournament":
            return self.tournament_selection(selection_size)
        elif method == "proportional":
            return self.proportional_selection(selection_size)
        else:
            return self.tournament_selection(selection_size)
    
    def tournament_selection(self, selection_size: int,
                            tournament_size: int = 3) -> List[Individual]:
        """Tournament selection."""
        selected = []
        
        for _ in range(selection_size):
            tournament = np.random.choice(self.individuals,
                                         size=min(tournament_size, len(self.individuals)),
                                         replace=False)
            winner = max(tournament, key=lambda x: x.fitness)
            selected.append(winner)
        
        return selected
    
    def proportional_selection(self, selection_size: int) -> List[Individual]:
        """Fitness-proportional selection."""
        fitnesses = np.array([ind.fitness for ind in self.individuals])
        fitnesses = np.maximum(fitnesses, 0)
        
        if np.sum(fitnesses) == 0:
            indices = np.random.choice(len(self.individuals),
                                      size=selection_size,
                                      replace=True)
            return [self.individuals[i] for i in indices]
        
        probs = fitnesses / np.sum(fitnesses)
        indices = np.random.choice(len(self.individuals),
                                  size=selection_size,
                                  replace=True,
                                  p=probs)
        
        return [self.individuals[i] for i in indices]
    
    def reproduce(self, selected: List[Individual],
                  mutation_rate: float = 0.1) -> List[Individual]:
        """Create offspring from selected individuals."""
        offspring = []
        
        while len(offspring) < self.population_size:
            parent1, parent2 = np.random.choice(selected, size=2, replace=False)
            
            # Uniform crossover
            mask = np.random.random(parent1.genome.shape) < 0.5
            child1_genes = np.where(mask, parent1.genome, parent2.genome)
            child2_genes = np.where(mask, parent2.genome, parent1.genome)
            
            # Mutation
            if np.random.random() < mutation_rate:
                child1_genes += np.random.randn(*child1_genes.shape) * 0.1
            
            if np.random.random() < mutation_rate:
                child2_genes += np.random.randn(*child2_genes.shape) * 0.1
            
            offspring.append(Individual(genome=child1_genes))
            if len(offspring) < self.population_size:
                offspring.append(Individual(genome=child2_genes))
        
        return offspring[:self.population_size]
    
    def evolve(self, fitness_function,
               generations: int = 100,
               mutation_rate: float = 0.1) -> Dict:
        """Run evolutionary process."""
        self.initialize()
        self.evaluate_all(fitness_function)
        
        history = {
            'best_fitness': [],
            'avg_fitness': [],
            'diversity': []
        }
        
        for gen in range(generations):
            # Select
            selected = self.select(self.population_size // 2)
            
            # Reproduce
            self.individuals = self.reproduce(selected, mutation_rate)
            
            # Evaluate
            self.evaluate_all(fitness_function)
            
            # Record
            fitnesses = [ind.fitness for ind in self.individuals]
            history['best_fitness'].append(max(fitnesses))
            history['avg_fitness'].append(np.mean(fitnesses))
            
            # Diversity
            genomes = np.array([ind.genome for ind in self.individuals])
            history['diversity'].append(np.std(genomes))
        
        return history
