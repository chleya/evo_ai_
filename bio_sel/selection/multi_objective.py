"""
Multi-Objective Selection Module

Implements multi-objective optimization selection.
"""

import numpy as np
from typing import List, Dict, Optional, Tuple
from dataclasses import dataclass


@dataclass
class Individual:
    """Represents an individual."""
    genome: np.ndarray
    objectives: List[float] = None


class MultiObjectiveSelection:
    """Implements multi-objective selection methods."""
    
    def pareto_dominance(self,
                         ind1: Individual,
                         ind2: Individual) -> Tuple[bool, bool]:
        """Check if ind1 dominates ind2."""
        if ind1.objectives is None or ind2.objectives is None:
            return False, False
        
        obj1 = np.array(ind1.objectives)
        obj2 = np.array(ind2.objectives)
        
        ind1_better = np.all(obj1 >= obj2)
        ind1_strict = np.any(obj1 > obj2)
        dominates = ind1_better and ind1_strict
        
        ind2_better = np.all(obj2 >= obj1)
        ind2_strict = np.any(obj2 > obj1)
        is_dominated = ind2_better and ind2_strict
        
        return dominates, is_dominated
    
    def compute_pareto_front(self,
                            population: List[Individual]) -> List[Individual]:
        """Extract Pareto front."""
        pareto_front = []
        
        for i, ind in enumerate(population):
            dominated = False
            for j, other in enumerate(population):
                if i != j:
                    _, is_dominated = self.pareto_dominance(other, ind)
                    if is_dominated:
                        dominated = True
                        break
            
            if not dominated:
                pareto_front.append(ind)
        
        return pareto_front
    
    def crowding_distance(self,
                          population: List[Individual]) -> Dict[int, float]:
        """Compute crowding distance for each individual."""
        n = len(population)
        distances = {i: 0.0 for i in range(n)}
        
        if n == 0:
            return distances
        
        for m in range(len(population[0].objectives)):
            # Sort by objective m
            sorted_pop = sorted(range(n),
                              key=lambda i: population[i].objectives[m])
            
            # Assign distances
            distances[sorted_pop[0]] = float('inf')
            distances[sorted_pop[-1]] = float('inf')
            
            obj_range = (population[sorted_pop[-1]].objectives[m] -
                        population[sorted_pop[0]].objectives[m])
            
            if obj_range > 0:
                for i in range(1, n - 1):
                    distances[sorted_pop[i]] += (
                        population[sorted_pop[i + 1]].objectives[m] -
                        population[sorted_pop[i - 1]].objectives[m]
                    ) / obj_range
        
        return distances
    
    def nsga2_select(self,
                     population: List[Individual],
                     selection_size: int) -> List[Individual]:
        """NSGA-II selection."""
        # Compute Pareto fronts
        pareto_fronts = []
        remaining = population[:]
        
        while remaining and len(pareto_fronts) < len(population):
            front = self.compute_pareto_front(remaining)
            pareto_fronts.append(front)
            
            for ind in front:
                remaining.remove(ind)
        
        # Select from fronts
        selected = []
        for front in pareto_fronts:
            if len(selected) + len(front) <= selection_size:
                selected.extend(front)
            else:
                # Crowding distance selection
                remaining_slots = selection_size - len(selected)
                distances = self.crowding_distance(front)
                
                sorted_front = sorted(front,
                                     key=lambda x: distances.get(population.index(x), 0),
                                     reverse=True)
                
                selected.extend(sorted_front[:remaining_slots])
                break
        
        return selected[:selection_size]
