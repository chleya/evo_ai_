"""
Fitness Selection Module

Implements fitness-based selection mechanisms.
"""

import numpy as np
from typing import List, Dict, Optional, Tuple
from dataclasses import dataclass


@dataclass
class Individual:
    """Represents an individual."""
    genome: np.ndarray
    fitness: float = 0.0


class FitnessSelection:
    """Implements fitness-based selection."""
    
    def proportional_selection(self,
                               population: List[Individual],
                               selection_size: int) -> List[Individual]:
        """Roulette wheel selection."""
        fitnesses = np.array([ind.fitness for ind in population])
        fitnesses = np.maximum(fitnesses, 0)
        
        if np.sum(fitnesses) == 0:
            indices = np.random.choice(len(population),
                                      size=selection_size,
                                      replace=True)
            return [population[i] for i in indices]
        
        probs = fitnesses / np.sum(fitnesses)
        indices = np.random.choice(len(population),
                                  size=selection_size,
                                  replace=True,
                                  p=probs)
        
        return [population[i] for i in indices]
    
    def tournament_selection(self,
                            population: List[Individual],
                            selection_size: int,
                            tournament_size: int = 3) -> List[Individual]:
        """Tournament selection."""
        selected = []
        
        for _ in range(selection_size):
            tournament = np.random.choice(population,
                                         size=min(tournament_size, len(population)),
                                         replace=False)
            winner = max(tournament, key=lambda x: x.fitness)
            selected.append(winner)
        
        return selected
    
    def select(self,
              population: List[Individual],
              selection_size: int,
              method: str = "tournament") -> List[Individual]:
        """Unified selection interface."""
        if method == "proportional":
            return self.proportional_selection(population, selection_size)
        elif method == "tournament":
            return self.tournament_selection(population, selection_size)
        else:
            return self.tournament_selection(population, selection_size)
