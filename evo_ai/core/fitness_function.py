"""
Fitness Function - Evaluates and scores individuals.

This module provides flexible fitness evaluation with:
- Multi-objective optimization support
- Adaptive fitness scaling
- Constraint handling
- Performance optimization
"""

from typing import List, Dict, Any, Optional, Callable, Union
from dataclasses import dataclass
from enum import Enum
import numpy as np


class FitnessType(Enum):
    """Types of fitness evaluation."""
    SINGLE_OBJECTIVE = "single"
    MULTI_OBJECTIVE = "multi"
    MULTI_OBJECTIVE_NSGA2 = "nsga2"
    CONSTRAINED = "constrained"


@dataclass
class FitnessResult:
    """Result of fitness evaluation."""
    primary: float
    secondary: Optional[List[float]] = None
    constraints: Optional[List[float]] = None
    feasible: bool = True
    raw_values: Optional[Dict[str, float]] = None
    
    def __post_init__(self):
        if self.secondary is None:
            self.secondary = []
        if self.constraints is None:
            self.constraints = []
        if self.raw_values is None:
            self.raw_values = {}


class FitnessFunction:
    """
    Flexible fitness evaluation system.
    
    This class provides comprehensive fitness evaluation:
    - Single and multi-objective optimization
    - Constraint handling
    - Fitness scaling and normalization
    - Adaptive weight adjustment
    """
    
    def __init__(
        self,
        objective_functions: Union[
            Callable[[Any], float],
            List[Callable[[Any], float]]
        ],
        fitness_type: FitnessType = FitnessType.SINGLE_OBJECTIVE,
        constraint_functions: Optional[List[Callable[[Any], float]]] = None,
        maximize: bool = True,
        weights: Optional[List[float]] = None,
        normalization_window: int = 100,
        epsilon: float = 1e-8
    ):
        """
        Initialize the fitness function.
        
        Args:
            objective_functions: Single or list of objective functions
            fitness_type: Type of fitness evaluation
            constraint_functions: List of constraint functions
            maximize: Whether to maximize (True) or minimize (False)
            weights: Weights for multi-objective optimization
            normalization_window: Window size for normalization
            epsilon: Small value to avoid division by zero
        """
        if callable(objective_functions):
            self.objective_functions = [objective_functions]
        else:
            self.objective_functions = objective_functions
            
        self.fitness_type = fitness_type
        self.constraint_functions = constraint_functions or []
        self.maximize = maximize
        self.weights = weights or [1.0] * len(self.objective_functions)
        self.normalization_window = normalization_window
        self.epsilon = epsilon
        
        # Statistics for normalization
        self.fitness_history: List[FitnessResult] = []
        self.objective_stats: List[Dict[str, float]] = [
            {"min": float('inf'), "max": float('-inf'), "mean": 0.0, "std": 0.0}
            for _ in range(len(self.objective_functions))
        ]
        
    def __call__(self, genome: Any) -> FitnessResult:
        """Evaluate fitness of a genome."""
        return self.evaluate(genome)
    
    def evaluate(self, genome: Any) -> FitnessResult:
        """
        Evaluate fitness of a genome.
        
        Args:
            genome: The genome to evaluate
            
        Returns:
            FitnessResult containing evaluation details
        """
        # Calculate objective values
        raw_values = {}
        objective_values = []
        
        for i, obj_func in enumerate(self.objective_functions):
            value = obj_func(genome)
            raw_values[f"objective_{i}"] = value
            objective_values.append(value)
        
        # Calculate constraints
        constraint_values = []
        for const_func in self.constraint_functions:
            constraint_values.append(const_func(genome))
        
        feasible = all(cv >= 0 for cv in constraint_values)
        
        # Create result
        result = FitnessResult(
            primary=objective_values[0] if objective_values else 0.0,
            secondary=objective_values[1:] if len(objective_values) > 1 else [],
            constraints=constraint_values,
            feasible=feasible,
            raw_values=raw_values
        )
        
        # Store for normalization
        self.fitness_history.append(result)
        if len(self.fitness_history) > self.normalization_window:
            self.fitness_history.pop(0)
        
        # Update statistics
        self._update_statistics()
        
        return result
    
    def _update_statistics(self) -> None:
        """Update normalization statistics."""
        if not self.fitness_history:
            return
            
        for i, stats in enumerate(self.objective_stats):
            values = [r.raw_values.get(f"objective_{i}", 0) 
                     for r in self.fitness_history]
            
            stats["min"] = min(values)
            stats["max"] = max(values)
            stats["mean"] = np.mean(values)
            stats["std"] = np.std(values) + self.epsilon
    
    def normalize_objective(self, value: float, objective_index: int) -> float:
        """Normalize an objective value to [0, 1] range."""
        if objective_index >= len(self.objective_stats):
            return value
            
        stats = self.objective_stats[objective_index]
        value_range = stats["max"] - stats["min"] + self.epsilon
        
        if self.maximize:
            normalized = (value - stats["min"]) / value_range
        else:
            normalized = (stats["max"] - value) / value_range
            
        return max(0, min(1, normalized))
    
    def calculate_scalar_fitness(self, result: FitnessResult) -> float:
        """
        Calculate a scalar fitness value from multi-objective result.
        
        Args:
            result: FitnessResult from evaluation
            
        Returns:
            Scalar fitness value
        """
        if self.fitness_type == FitnessType.SINGLE_OBJECTIVE:
            return result.primary
            
        elif self.fitness_type == FitnessType.MULTI_OBJECTIVE:
            # Weighted sum of normalized objectives
            normalized_values = [
                self.normalize_objective(
                    result.raw_values.get(f"objective_{i}", 0),
                    i
                )
                for i in range(len(self.objective_functions))
            ]
            
            weighted_sum = sum(
                w * v for w, v in zip(self.weights, normalized_values)
            )
            
            return weighted_sum
            
        elif self.fitness_type == FitnessType.CONSTRAINED:
            # Apply penalty for constraint violations
            penalty = sum(max(0, cv) for cv in result.constraints)
            
            if self.maximize:
                return max(0, result.primary - penalty)
            else:
                return min(1, result.primary + penalty)
                
        elif self.fitness_type == FitnessType.MULTI_OBJECTIVE_NSGA2:
            # For NSGA2, return Pareto rank and crowding distance
            # This is handled by NSGA2 selector
            return result.primary
            
        return result.primary
    
    def get_pareto_front(self, results: List[FitnessResult]) -> List[int]:
        """
        Get indices of non-dominated solutions.
        
        Args:
            results: List of fitness results
            
        Returns:
            Indices of Pareto-optimal solutions
        """
        pareto_indices = []
        
        for i, res_i in enumerate(results):
            is_dominated = False
            for j, res_j in enumerate(results):
                if i != j:
                    if self._dominates(res_j, res_i):
                        is_dominated = True
                        break
            
            if not is_dominated:
                pareto_indices.append(i)
        
        return pareto_indices
    
    def _dominates(self, res1: FitnessResult, res2: FitnessResult) -> bool:
        """Check if res1 dominates res2 (for minimization)."""
        # res1 dominates res2 if it's better in at least one objective
        # and not worse in any objective
        obj1 = [res1.raw_values.get(f"objective_{i}", 0) 
               for i in range(len(self.objective_functions))]
        obj2 = [res2.raw_values.get(f"objective_{i}", 0) 
               for i in range(len(self.objective_functions))]
        
        better_in_at_least_one = False
        for o1, o2 in zip(obj1, obj2):
            if self.maximize:
                if o1 > o2 + self.epsilon:
                    better_in_at_least_one = True
                if o1 < o2 - self.epsilon:
                    return False
            else:
                if o1 < o2 - self.epsilon:
                    better_in_at_least_one = True
                if o1 > o2 + self.epsilon:
                    return False
        
        return better_in_at_least_one
    
    def calculate_crowding_distance(
        self,
        results: List[FitnessResult],
        indices: List[int]
    ) -> Dict[int, float]:
        """
        Calculate crowding distance for NSGA2.
        
        Args:
            results: List of fitness results
            indices: Indices to calculate crowding for
            
        Returns:
            Dictionary mapping index to crowding distance
        """
        crowding = {i: 0.0 for i in indices}
        
        if len(indices) <= 2:
            return {i: float('inf') for i in indices}
        
        # Get objective values
        objective_count = len(self.objective_functions)
        
        for obj_idx in range(objective_count):
            # Sort by this objective
            sorted_indices = sorted(
                indices,
                key=lambda i: results[i].raw_values.get(f"objective_{obj_idx}", 0)
            )
            
            # Get min and max
            min_val = results[sorted_indices[0]].raw_values.get(f"objective_{obj_idx}", 0)
            max_val = results[sorted_indices[-1]].raw_values.get(f"objective_{obj_idx}", 0)
            value_range = max_val - min_val + self.epsilon
            
            # Calculate crowding
            crowding[sorted_indices[0]] = float('inf')
            crowding[sorted_indices[-1]] = float('inf')
            
            for k in range(1, len(sorted_indices) - 1):
                prev_idx = sorted_indices[k - 1]
                curr_idx = sorted_indices[k]
                next_idx = sorted_indices[k + 1]
                
                prev_val = results[prev_idx].raw_values.get(f"objective_{obj_idx}", 0)
                curr_val = results[curr_idx].raw_values.get(f"objective_{obj_idx}", 0)
                next_val = results[next_idx].raw_values.get(f"objective_{obj_idx}", 0)
                
                crowding[curr_idx] += (next_val - prev_val) / value_range
        
        return crowding


class AdaptiveFitnessFunction(FitnessFunction):
    """
    Fitness function with adaptive weight adjustment.
    
    This class extends FitnessFunction with:
    - Adaptive weight learning
    - Performance-based scaling
    - Objective prioritization
    """
    
    def __init__(
        self,
        objective_functions: List[Callable[[Any], float]],
        fitness_type: FitnessType = FitnessType.MULTI_OBJECTIVE,
        constraint_functions: Optional[List[Callable[[Any], float]]] = None,
        maximize: bool = True,
        adaptation_rate: float = 0.1,
        target_improvement: float = 0.01
    ):
        """Initialize adaptive fitness function."""
        super().__init__(
            objective_functions,
            fitness_type,
            constraint_functions,
            maximize,
            weights=[1.0] * len(objective_functions)
        )
        
        self.adaptation_rate = adaptation_rate
        self.target_improvement = target_improvement
        
        self.performance_history: List[float] = []
        self.weight_adjustments: List[float] = [0.0] * len(objective_functions)
    
    def adapt_weights(
        self,
        current_fitness: float,
        best_fitness: float
    ) -> None:
        """
        Adapt weights based on performance.
        
        Args:
            current_fitness: Current best fitness
            best_fitness: Historical best fitness
        """
        improvement = (current_fitness - best_fitness) / (abs(best_fitness) + self.epsilon)
        
        for i in range(len(self.weights)):
            # Adjust weight based on performance trend
            if improvement < self.target_improvement:
                # Need more focus on this objective
                self.weights[i] *= (1 + self.adaptation_rate)
            else:
                # Can reduce focus
                self.weights