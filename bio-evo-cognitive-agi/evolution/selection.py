"""
Selection Module

Implements selection mechanisms for evolution:
- Fitness proportional selection
- Tournament selection
- Rank selection
- Novelty selection
"""

import numpy as np
from typing import List, Dict, Optional, Tuple
from dataclasses import dataclass
from abc import ABC, abstractmethod


@dataclass
class Individual:
    """Represents an individual for selection."""
    genome: np.ndarray
    fitness: float = 0.0
    novelty: float = 0.0
    age: int = 0


class SelectionMechanism(ABC):
    """Abstract base class for selection mechanisms."""
    
    @abstractmethod
    def select(self, population: List[Individual],
               selection_size: int) -> List[Individual]:
        """Select individuals for reproduction."""
        pass
    
    @abstractmethod
    def compute_selection_probabilities(self,
                                          population: List[Individual]) -> np.ndarray:
        """Compute selection probabilities."""
        pass


class FitnessProportionalSelection(SelectionMechanism):
    """
    Implements fitness-proportional selection (roulette wheel).
    """
    
    def __init__(self, fitness_shift: float = 0.0):
        self.fitness_shift = fitness_shift
    
    def compute_selection_probabilities(self,
                                         population: List[Individual]) -> np.ndarray:
        """Compute fitness-proportional probabilities."""
        if not population:
            return np.array([])
        
        fitnesses = np.array([ind.fitness + self.fitness_shift for ind in population])
        
        # Ensure positive
        fitnesses = np.maximum(fitnesses, 1e-8)
        
        # Normalize
        probs = fitnesses / np.sum(fitnesses)
        
        return probs
    
    def select(self, population: List[Individual],
               selection_size: int) -> List[Individual]:
        """Select individuals using fitness-proportional selection."""
        probs = self.compute_selection_probabilities(population)
        
        if len(population) == 0:
            return []
        
        # Sample with replacement
        indices = np.random.choice(len(population),
                                   size=selection_size,
                                   replace=True,
                                   p=probs)
        
        return [population[i].clone() for i in indices]


class TournamentSelection(SelectionMechanism):
    """
    Implements tournament selection.
    """
    
    def __init__(self, tournament_size: int = 3,
                 selection_pressure: float = 0.9):
        self.tournament_size = tournament_size
        self.selection_pressure = selection_pressure
    
    def select(self, population: List[Individual],
               selection_size: int) -> List[Individual]:
        """Select individuals using tournament selection."""
        selected = []
        
        for _ in range(selection_size):
            # Random tournament
            tournament_indices = np.random.choice(len(population),
                                                   size=min(self.tournament_size, len(population)),
                                                   replace=False)
            
            tournament = [population[i] for i in tournament_indices]
            
            # Probabilistic selection within tournament
            fitnesses = np.array([ind.fitness for ind in tournament])
            fitnesses = np.maximum(fitnesses, 1e-8)
            
            probs = fitnesses ** (-np.log(self.selection_pressure)) / \
                    np.sum(fitnesses ** (-np.log(self.selection_pressure)))
            
            winner_idx = np.random.choice(len(tournament), p=probs)
            selected.append(tournament[winner_idx].clone())
        
        return selected


class RankSelection(SelectionMechanism):
    """
    Implements rank-based selection.
    """
    
    def __init__(self, rank_exponent: float = 2.0):
        self.rank_exponent = rank_exponent
    
    def compute_selection_probabilities(self,
                                         population: List[Individual]) -> np.ndarray:
        """Compute rank-based probabilities."""
        if not population:
            return np.array([])
        
        # Sort by fitness
        sorted_pop = sorted(population, key=lambda x: x.fitness, reverse=True)
        
        # Assign ranks (1 to n)
        ranks = np.arange(1, len(sorted_pop) + 1)
        
        # Compute probabilities based on rank
        rank_weights = ranks ** self.rank_exponent
        probs = rank_weights / np.sum(rank_weights)
        
        return probs
    
    def select(self, population: List[Individual],
               selection_size: int) -> List[Individual]:
        """Select individuals using rank-based selection."""
        probs = self.compute_selection_probabilities(population)
        
        if len(population) == 0:
            return []
        
        indices = np.random.choice(len(population),
                                   size=selection_size,
                                   replace=True,
                                   p=probs)
        
        return [population[i].clone() for i in indices]


class NoveltySelection(SelectionMechanism):
    """
    Implements novelty-based selection.
    """
    
    def __init__(self, novelty_weight: float = 0.5,
                 archive_size: int = 1000):
        self.novelty_weight = novelty_weight
        self.archive_size = archive_size
        
        # Behavior archive
        self.archive: List[np.ndarray] = []
    
    def compute_novelty(self, individual: Individual,
                        k: int = 10) -> float:
        """Compute novelty of an individual."""
        if len(self.archive) < k:
            return 0.0
        
        # Compute distances to k nearest neighbors in archive
        distances = []
        for behavior in self.archive:
            dist = np.linalg.norm(individual.genome - behavior)
            distances.append(dist)
        
        distances.sort()
        novelty = np.mean(distances[:k])
        
        return novelty
    
    def update_archive(self, individuals: List[Individual]) -> None:
        """Update behavior archive."""
        for ind in individuals:
            self.archive.append(ind.genome.copy())
        
        # Maintain archive size
        if len(self.archive) > self.archive_size:
            # Keep random subset
            keep_indices = np.random.choice(len(self.archive),
                                           size=self.archive_size,
                                           replace=False)
            self.archive = [self.archive[i] for i in keep_indices]
    
    def compute_selection_probabilities(self,
                                         population: List[Individual]) -> np.ndarray:
        """Compute novelty-weighted probabilities."""
        # Compute novelty for each individual
        for ind in population:
            ind.novelty = self.compute_novelty(ind)
        
        # Combine fitness and novelty
        combined_scores = []
        for ind in population:
            score = (1 - self.novelty_weight) * ind.fitness + \
                    self.novelty_weight * ind.novelty
            combined_scores.append(score)
        
        combined_scores = np.maximum(combined_scores, 1e-8)
        probs = combined_scores / np.sum(combined_scores)
        
        return probs
    
    def select(self, population: List[Individual],
               selection_size: int) -> List[Individual]:
        """Select individuals using novelty-based selection."""
        # Update novelty scores
        self.update_archive(population)
        
        probs = self.compute_selection_probabilities(population)
        
        if len(population) == 0:
            return []
        
        indices = np.random.choice(len(population),
                                   size=selection_size,
                                   replace=True,
                                   p=probs)
        
        return [population[i].clone() for i in indices]
