"""
Novelty Selection Module

Implements novelty-based selection for exploration.
"""

import numpy as np
from typing import List, Dict, Optional, Tuple
from dataclasses import dataclass


@dataclass
class Individual:
    """Represents an individual."""
    genome: np.ndarray
    fitness: float = 0.0
    behavior: np.ndarray = None


class NoveltySelection:
    """Implements novelty-based selection."""
    
    def __init__(self, archive_size: int = 1000,
                 novelty_k: int = 15,
                 novelty_weight: float = 0.5):
        self.archive_size = archive_size
        self.novelty_k = novelty_k
        self.novelty_weight = novelty_weight
        self.archive: List[np.ndarray] = []
    
    def compute_behavior(self, genome: np.ndarray) -> np.ndarray:
        """Extract behavior descriptor."""
        return genome.copy()
    
    def compute_novelty(self,
                       behavior: np.ndarray,
                       archive: List[np.ndarray]) -> float:
        """Compute novelty as mean distance to k nearest neighbors."""
        if len(archive) < self.novelty_k:
            return 0.0
        
        distances = [np.linalg.norm(behavior - b) for b in archive]
        distances.sort()
        return np.mean(distances[:self.novelty_k])
    
    def update_archive(self, behaviors: List[np.ndarray]) -> None:
        """Update behavior archive."""
        self.archive.extend(behaviors)
        
        if len(self.archive) > self.archive_size:
            indices = np.random.choice(len(self.archive),
                                      self.archive_size,
                                      replace=False)
            self.archive = [self.archive[i] for i in indices]
    
    def select(self,
              population: List[Individual],
              selection_size: int) -> List[Individual]:
        """Select based on novelty."""
        behaviors = []
        novelties = []
        
        for ind in population:
            if ind.behavior is None:
                ind.behavior = self.compute_behavior(ind.genome)
            
            behaviors.append(ind.behavior)
            novelty = self.compute_novelty(ind.behavior, self.archive)
            novelties.append(novelty)
        
        novelties = np.array(novelties)
        self.update_archive(behaviors)
        
        fitnesses = np.array([ind.fitness for ind in population])
        fitnesses = np.maximum(fitnesses, 0)
        
        combined = (1 - self.novelty_weight) * fitnesses + \
                   self.novelty_weight * novelties
        
        sorted_indices = np.argsort(combined)[::-1]
        return [population[i] for i in sorted_indices[:selection_size]]
