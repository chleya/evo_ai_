"""
Evo-Selection Base Module

This module defines the base class for all selection strategies.
"""

from abc import ABC, abstractmethod
from typing import List, Any, Optional
import numpy as np


class SelectionStrategy(ABC):
    """
    Abstract base class for selection strategies.
    
    Selection strategies determine which individuals from a population
    should be chosen for reproduction based on their fitness scores.
    """
    
    def __init__(self, name: str = "BaseSelection"):
        self.name = name
        self.selection_count = 0
        self.total_fitness = 0.0
        
    @abstractmethod
    def select(
        self,
        population: List[Any],
        fitness_scores: List[float],
        num_selected: Optional[int] = None
    ) -> List[Any]:
        """
        Select individuals based on the selection strategy.
        
        Args:
            population: List of individuals in the population
            fitness_scores: Corresponding fitness scores for each individual
            num_selected: Number of individuals to select (default: same as input)
            
        Returns:
            List of selected individuals
        """
        pass
    
    @abstractmethod
    def get_selection_probability(
        self,
        fitness_scores: List[float]
    ) -> List[float]:
        """
        Calculate selection probabilities for each individual.
        
        Args:
            fitness_scores: Fitness scores for each individual
            
        Returns:
            Selection probabilities
        """
        pass
    
    def update_stats(self, fitness_scores: List[float]):
        """Update selection statistics."""
        self.selection_count += len(fitness_scores)
        self.total_fitness += sum(fitness_scores)
    
    def get_average_fitness(self) -> float:
        """Get average fitness of selected individuals."""
        if self.selection_count == 0:
            return 0.0
        return self.total_fitness / self.selection_count
    
    def reset(self):
        """Reset selection statistics."""
        self.selection_count = 0
        self.total_fitness = 0.0


class MultiObjectiveSelector(SelectionStrategy):
    """
    Base class for multi-objective selection strategies.
    
    Handles selection when individuals have multiple objectives
    that may conflict with each other.
    """
    
    def __init__(self, name: str = "MultiObjectiveSelector"):
        super().__init__(name)
        self.dominance_counts = []
        
    @abstractmethod    def get_dominance_rank(
        self,
        population: List[Any],
        objectives: List[List[float]]
    ) -> List[int]:
        """
        Calculate dominance rank for each individual.
        
        Args:
            population: List of individuals
            objectives: List of objective values for each individual
            
        Returns:
            Dominance rank for each individual
        """
        pass
