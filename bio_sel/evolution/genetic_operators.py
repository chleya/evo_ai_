"""
Genetic Operators Module

Implements genetic operators for evolution:
- Mutation
- Crossover
- Selection
"""

import numpy as np
from typing import List, Dict, Optional, Tuple
from dataclasses import dataclass
from abc import ABC, abstractmethod


@dataclass
class Genome:
    """Represents a genome for evolution."""
    genes: np.ndarray
    fitness: float = 0.0


class GeneticOperators:
    """
    Implements genetic operators.
    """
    
    def __init__(self, mutation_rate: float = 0.1,
                 mutation_strength: float = 0.1):
        self.mutation_rate = mutation_rate
        self.mutation_strength = mutation_strength
    
    def mutate(self, genome: Genome) -> Genome:
        """Apply Gaussian mutation."""
        if np.random.random() < self.mutation_rate:
            mutation = np.random.randn(*genome.genes.shape) * self.mutation_strength
            genome.genes = genome.genes + mutation
        return genome
    
    def crossover(self, parent1: Genome,
                  parent2: Genome) -> Tuple[Genome, Genome]:
        """Apply uniform crossover."""
        mask = np.random.random(parent1.genes.shape) < 0.5
        
        child1_genes = np.where(mask, parent1.genes, parent2.genes)
        child2_genes = np.where(mask, parent2.genes, parent1.genes)
        
        child1 = Genome(genes=child1_genes, fitness=0.0)
        child2 = Genome(genes=child2_genes, fitness=0.0)
        
        return child1, child2
    
    def evaluate(self, genome: Genome) -> float:
        """Evaluate fitness."""
        return -np.sum(genome.genes ** 2)
