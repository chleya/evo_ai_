"""
Genetic Operators - Crossover, mutation, and other genetic operations.

This module provides standard genetic operators for evolutionary computation:
- Crossover (single-point, multi-point, uniform, arithmetic)
- Mutation (bit-flip, gaussian, swap, inversion)
- Selection operators
- Specialized operators for different genome types
"""

from typing import Any, List, Tuple, Callable, Optional
from dataclasses import dataclass
from enum import Enum
import random
import numpy as np


class CrossoverType(Enum):
    """Types of crossover operators."""
    SINGLE_POINT = "single_point"
    TWO_POINT = "two_point"
    UNIFORM = "uniform"
    ARITHMETIC = "arithmetic"
    BLEND = "blend"
    ORDERED = "ordered"


class MutationType(Enum):
    """Types of mutation operators."""
    BIT_FLIP = "bit_flip"
    GAUSSIAN = "gaussian"
    UNIFORM = "uniform"
    SWAP = "swap"
    INVERSION = "inversion"
    SCRAMBLE = "scramble"
    ADAPTIVE = "adaptive"


@dataclass
class GeneticOperatorResult:
    """Result of applying a genetic operator."""
    offspring: List[Any]
    success: bool
    operator_applied: str
    details: dict


class GeneticOperators:
    """
    Collection of genetic operators for evolutionary computation.
    
    This class implements standard and specialized genetic operators:
    - Various crossover methods
    - Various mutation methods
    - Adaptive operator selection
    - Niching and speciation support
    """
    
    def __init__(
        self,
        genome_type: str = "mixed",
        crossover_rate: float = 0.8,
        mutation_rate: float = 0.1,
        alpha: float = 0.5  # For blend crossover
    ):
        """
        Initialize genetic operators.
        
        Args:
            genome_type: Type of genomes (real, binary, permutation, mixed)
            crossover_rate: Base crossover probability
            mutation_rate: Base mutation probability
            alpha: Blend parameter for BLX-alpha crossover
        """
        self.genome_type = genome_type
        self.crossover_rate = crossover_rate
        self.mutation_rate = mutation_rate
        self.alpha = alpha
        
        # Statistics
        self.crossover_count = 0
        self.mutation_count = 0
        self.operator_effectiveness: dict = {}
        
    def crossover(
        self,
        parent1: Any,
        parent2: Any,
        crossover_type: CrossoverType = CrossoverType.UNIFORM
    ) -> Tuple[Any, Any]:
        """
        Apply crossover to produce offspring.
        
        Args:
            parent1: First parent genome
            parent2: Second parent genome
            crossover_type: Type of crossover to apply
            
        Returns:
            Tuple of two offspring genomes
        """
        if random.random() > self.crossover_rate:
            return parent1, parent2
            
        if crossover_type == CrossoverType.SINGLE_POINT:
            return self._single_point_crossover(parent1, parent2)
        elif crossover_type == CrossoverType.TWO_POINT:
            return self._two_point_crossover(parent1, parent2)
        elif crossover_type == CrossoverType.UNIFORM:
            return self._uniform_crossover(parent1, parent2)
        elif crossover_type == CrossoverType.ARITHMETIC:
            return self._arithmetic_crossover(parent1, parent2)
        elif crossover_type == CrossoverType.BLEND:
            return self._blend_crossover(parent1, parent2)
        elif crossover_type == CrossoverType.ORDERED:
            return self._ordered_crossover(parent1, parent2)
        else:
            return self._uniform_crossover(parent1, parent2)
    
    def mutate(
        self,
        genome: Any,
        mutation_type: MutationType = MutationType.GAUSSIAN,
        mutation_strength: float = 0.1
    ) -> Any:
        """
        Apply mutation to a genome.
        
        Args:
            genome: Genome to mutate
            mutation_type: Type of mutation
            mutation_strength: Strength of mutation
            
        Returns:
            Mutated genome
        """
        if random.random() > self.mutation_rate:
            return genome
            
        if self.genome_type == "binary":
            return self._binary_mutation(genome, mutation_type)
        elif self.genome_type == "real":
            return self._real_mutation(genome, mutation_type, mutation_strength)
        elif self.genome_type == "permutation":
            return self._permutation_mutation(genome, mutation_type)
        else:
            return self._mixed_mutation(genome, mutation_type, mutation_strength)
    
    # Crossover methods
    def _single_point_crossover(self, parent1: Any, parent2: Any) -> Tuple[Any, Any]:
        """Single-point crossover."""
        if len(parent1) < 2 or len(parent2) < 2:
            return parent1, parent2
            
        point = random.randint(1, min(len(parent1), len(parent2)) - 1)
        offspring1 = parent1[:point] + parent2[point:]
        offspring2 = parent2[:point] + parent1[point:]
        
        return offspring1, offspring2
    
    def _two_point_crossover(self, parent1: Any, parent2: Any) -> Tuple[Any, Any]:
        """Two-point crossover."""
        if len(parent1) < 3 or len(parent2) < 3:
            return self._single_point_crossover(parent1, parent2)
            
        points = sorted(random.sample(range(1, min(len(parent1), len(parent2)) - 1), 2))
        
        offspring1 = (parent1[:points[0]] + 
                     parent2[points[0]:points[1]] + 
                     parent1[points[1]:])
        offspring2 = (parent2[:points[0]] + 
                     parent1[points[0]:points[1]] + 
                     parent2[points[1]:])
        
        return offspring1, offspring2
    
    def _uniform_crossover(self, parent1: Any, parent2: Any) -> Tuple[Any, Any]:
        """Uniform crossover - each gene chosen independently."""
        if isinstance(parent1, np.ndarray):
            mask = np.random.random(parent1.shape) < 0.5
            offspring1 = np.where(mask, parent1, parent2)
            offspring2 = np.where(mask, parent2, parent1)
            return offspring1, offspring2
        else:
            offspring1 = []
            offspring2 = []
            for g1, g2 in zip(parent1, parent2):
                if random.random() < 0.5:
                    offspring1.append(g1)
                    offspring2.append(g2)
                else:
                    offspring1.append(g2)
                    offspring2.append(g1)
            
            type_ = type(parent1)
            if type_ == list:
                return offspring1, offspring2
            else:
                return type_(offspring1), type_(offspring2)
    
    def _arithmetic_crossover(self, parent1: Any, parent2: Any) -> Tuple[Any, Any]:
        """Arithmetic crossover for real-valued genomes."""
        if isinstance(parent1, (int, float)):
            offspring1 = 0.5 * parent1 + 0.5 * parent2
            offspring2 = 0.5 * parent1 + 0.5 * parent2
            return offspring1, offspring2
            
        if isinstance(parent1, np.ndarray):
            offspring1 = self.alpha * parent1 + (1 - self.alpha) * parent2
            offspring2 = (1 - self.alpha) * parent1 + self.alpha * parent2
            return offspring1, offspring2
        
        offspring1 = [
            self.alpha * g1 + (1 - self.alpha) * g2
            for g1, g2 in zip(parent1, parent2)
        ]
        offspring2 = [
            (1 - self.alpha) * g1 + self.alpha * g2
            for g1, g2 in zip(parent1, parent2)
        ]
        
        return offspring1, offspring2
    
    def _blend_crossover(self, parent1: Any, parent2: Any) -> Tuple[Any, Any]:
        """BLX-alpha blend crossover."""
        if isinstance(parent1, (int, float)):
            min_val = min(parent1, parent2)
            max_val = max(parent1, parent2)
            range_ = max_val - min_val
            extension = self.alpha * range_
            
            offspring1 = random.uniform(min_val - extension, max_val + extension)
            offspring2 = random.uniform(min_val - extension, max_val + extension)
            return offspring1, offspring2
            
        if isinstance(parent1, np.ndarray):
            min_vals = np.minimum(parent1, parent2)
            max_vals = np.maximum(parent1, parent2)
            ranges = max_vals - min_vals
            extensions = self.alpha * ranges
            
            lower = min_vals - extensions
            upper = max_vals + extensions
            
            offspring1 = lower + np.random.random(parent1.shape) * (upper - lower)
            offspring2 = lower + np.random.random(parent2.shape) * (upper - lower)
            return offspring1, offspring2
        
        offspring1 = []
        offspring2 = []
        for g1, g2 in zip(parent1, parent2):
            min_val = min(g1, g2)
            max_val = max(g1, g2)
            range_ = max_val - min_val
            extension = self.alpha * range_
            
            offspring1.append(random.uniform(min_val - extension, max_val + extension))
            offspring2.append(random.uniform(min_val - extension, max_val + extension))
        
        return offspring1, offspring2
    
    def _ordered_crossover(self, parent1: Any, parent2: Any) -> Tuple[Any, Any]:
        """Ordered crossover for permutation representations."""
        if not isinstance(parent1, (list, tuple)):
            return parent1, parent2
            
        size = len(parent1)
        
        # Select a random subsequence
        start, end = sorted(random.sample(range(size), 2))
        
        # Create offspring with the subsequence from parent1
        offspring1 = [None] * size
        offspring1[start:end] = parent1[start:end]
        
        # Fill remaining positions with genes from parent2 in order
        remaining = [g for g in parent2 if g not in offspring1]
        idx = 0
        for i in range(size):
            if offspring1[i] is None:
                offspring1[i] = remaining[idx]
                idx += 1
        
        # Create second offspring
        offspring2 = [None] * size
        offspring2[start:end] = parent2[start:end]
        remaining = [g for g in parent1 if g not in offspring2]
        idx = 0
        for i in range(size):
            if offspring2[i] is None:
                offspring2[i] = remaining[idx]
                idx += 1
        
        return offspring1, offspring2
    
    # Mutation methods
    def _binary_mutation(self, genome: Any, mutation_type: MutationType) -> Any:
        """Mutation for binary genomes."""
        if mutation_type == MutationType.BIT_FLIP:
            if isinstance(genome, np.ndarray):
                mask = np.random.random(genome.shape) < self.mutation_rate
                return np.logical_xor(genome, mask).astype(int)
            else:
                return [1 - g if random.random() < self.mutation_rate else g 
                       for g in genome]
        return genome
    
    def _real_mutation(
        self,
        genome: Any,
        mutation_type: MutationType,
        strength: float
    ) -> Any:
        """Mutation for real-valued genomes."""
        if mutation_type == MutationType.GAUSSIAN:
            if isinstance(genome, np.ndarray):
                noise = np.random.normal(0, strength, genome.shape)
                return np.clip(genome + noise, -1000, 1000)
            else:
                return [g + random.gauss(0, strength) 
                       for g in genome]
                
        elif mutation_type == MutationType.UNIFORM:
            if isinstance(genome, np.ndarray):
                noise = np.random.uniform(-strength, strength, genome.shape)
                return np.clip(genome + noise, -1000, 1000)
            else:
                return [g + random.uniform(-strength, strength) 
                       for g in genome]
        
        return genome
    
    def _permutation_mutation(self, genome: Any, mutation_type: MutationType) -> Any:
        """Mutation for permutation genomes."""
        if not isinstance(genome, (list, tuple)):
            return genome
            
        size = len(genome)
        mutated = list(genome)
        
        if mutation_type == MutationType.SWAP:
            # Swap two random positions
            if size > 1:
                i, j = random.sample(range(size), 2)
                mutated[i], mutated[j] = mutated[j], mutated[i]
                
        elif mutation_type == MutationType.INVERSION:
            # Invert a random subsequence
            if size > 2:
                start, end = sorted(random.sample(range(size), 2))
                mutated[start:end] = reversed(mutated[start:end])
                
        elif mutation_type == MutationType.SCRAMBLE:
            # Scramble a random subsequence
            if size > 1:
                start, end = sorted(random.sample(range(size), 2))
                subsequence = mutated[start:end]
                random.shuffle(subsequence)
                mutated[start:end] = subsequence
        
        return mutated
    
    def _mixed_mutation(
        self,
        genome: Any,
        mutation_type: MutationType,
        strength: float
    ) -> Any:
        """Mutation for mixed genome types."""
        if isinstance(genome, np.ndarray):
            return self._real_mutation(genome, mutation_type, strength)
        elif isinstance(genome, (list, tuple)):
            # Check if it's a permutation or real-valued list
            if all(isinstance(g, int) for g in genome):
                return self._permutation_mutation(genome, mutation_type)
            else:
                return self._real_mutation(genome, mutation_type, strength)
        elif isinstance(genome, dict):
            # Mutate dictionary values
            mutated = genome.copy()
            for key in mutated:
                if random.random() < self.mutation_rate:
                    mutated[key] = self._real_mutation(
                        mutated[key], mutation_type, strength
                    )
            return mutated
        else:
            return genome
    
    # Specialized operators
    def adaptive_mutation(
        self,
        genome: Any,
        generation: int,
        max_generations: int,
        initial_rate: float = 0.1,
        final_rate: float = 0.01
    ) -> Any:
        """
        Apply adaptive mutation that decreases over generations.
        
        Args:
            genome: Genome to mutate
            generation: Current generation
            max_generations: Maximum generations
            initial_rate: Initial mutation rate
            final_rate: Final mutation rate
            
        Returns:
            Mutated genome
        """
        progress = generation / max(max_generations, 1)
        current_rate = initial_rate * (1 - progress) + final_rate * progress
        
        self.mutation_rate = current_rate
        return self.mutate(genome, MutationType.GAUSSIAN, current_rate)
    
    def polynomial_mutation(
        self,
        genome: Any,
        eta: float = 20.0,
        probability: float = None
    ) -> Any:
        """
        Polynomial mutation for real-valued genomes.
        
        This is a common operator in evolutionary strategies.
        
        Args:
            genome: Genome to mutate
            eta: Distribution index (higher = smaller changes)
            probability: Probability of mutation per gene
            
        Returns:
            Mutated genome
        """
        if probability is None:
            probability = self.mutation_rate
            
        if isinstance(genome, np.ndarray):
            mutated = genome.copy()
            for i in range(mutated.size):
                if random.random() < probability:
                    x = mutated.flat[i]
                    delta1 = 1 - (x + 1) / 2  # Assuming bounds [-1, 1]
                    delta2 = (x + 1) / 2
                    
                    u = random.random()
                    if u < 0.5:
                        delta_q = (2 * u + (1 - 2 * u) * 
                                  (1 - delta1) ** (eta + 1)) ** (1 / (eta + 1)) - 1
                    else:
                        delta_q = (1 - (2 * (1 - u) + 2 * (u - 0.5) * 
                                  (1 - delta2) ** (eta + 1))) ** (1 / (eta + 1))
                    
                    mutated.flat[i] = np.clip(x + delta_q, -1, 1)
            return mutated
        
        return genome
    
    def simplex_crossover(self, parents: List[Any]) -> Tuple[Any, Any]:
        """
        Simplex crossover (SPX) for real-valued genomes.
        
        Args:
            parents: List of parent genomes (n+1 parents for n dimensions)
            
        Returns:
            Two offspring genomes
        """
        if len(parents) < 2:
            return parents[0], parents[1] if len(parents) > 1 else parents[0]
        
        n = len(parents)
        eta = 0.5  # Expansion parameter
        
        # Calculate centroid
        centroid = np.mean(parents, axis=0)
        
        # Generate offspring
        offspring = []
        for _ in range(2):
            # Generate random simplex
            random_weights = np.random.random(n)
            random_weights /= np.sum(random_weights)
            
            # Calculate offspring
            new_offspring = centroid + eta * np.sum(
                [w * (p - centroid) for w, p in zip(random_weights, parents)],
                axis=0
            )
            offspring.append(new_offspring)
        
        return offspring[0], offspring[1]
    
    def get_statistics(self) -> dict:
        """Get operator statistics."""
        return {
            "crossover_count": self.crossover_count,
            "mutation_count": self.mutation_count,
            "crossover_rate": self.crossover_rate,
            "mutation_rate": self.mutation_rate,
            "operator_effectiveness": self.operator_effectiveness
        }
