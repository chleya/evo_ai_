"""
Evolution Engine - Core evolution computation engine for Evo-AI system.

This module implements the main evolutionary computation engine that manages
population evolution through selection, crossover, and mutation operations.
"""

from typing import List, Dict, Any, Optional, Callable
from dataclasses import dataclass
from enum import Enum
import random
import numpy as np


class SelectionMethod(Enum):
    """Selection methods for evolution."""
    TOURNAMENT = "tournament"
    ROULETTE = "roulette"
    RANK = "rank"
    CROWDING = "crowding"


@dataclass
class Individual:
    """Represents an individual in the population."""
    genome: Any
    fitness: float = 0.0
    age: int = 0
    id: str = ""
    
    def __post_init__(self):
        if not self.id:
            self.id = f"ind_{random.randint(0, 999999)}"


class EvolutionEngine:
    """
    Core evolution engine that manages population evolution.
    
    This engine implements the fundamental evolutionary operations:
    - Population management
    - Selection
    - Crossover
    - Mutation
    - Fitness evaluation
    """
    
    def __init__(
        self,
        genome_generator: Callable[[], Any],
        fitness_function: Callable[[Any], float],
        population_size: int = 100,
        selection_method: SelectionMethod = SelectionMethod.TOURNAMENT,
        crossover_rate: float = 0.8,
        mutation_rate: float = 0.1,
        elitism_count: int = 2,
        tournament_size: int = 3
    ):
        """
        Initialize the evolution engine.
        
        Args:
            genome_generator: Function to generate random genomes
            fitness_function: Function to evaluate fitness
            population_size: Size of population
            selection_method: Method for selecting parents
            crossover_rate: Probability of crossover
            mutation_rate: Probability of mutation
            elitism_count: Number of best individuals to keep
            tournament_size: Size of tournament for tournament selection
        """
        self.genome_generator = genome_generator
        self.fitness_function = fitness_function
        self.population_size = population_size
        self.selection_method = selection_method
        self.crossover_rate = crossover_rate
        self.mutation_rate = mutation_rate
        self.elitism_count = elitism_count
        self.tournament_size = tournament_size
        
        self.population: List[Individual] = []
        self.generation = 0
        self.best_individual: Optional[Individual] = None
        
    def initialize_population(self) -> None:
        """Initialize a random population."""
        self.population = [
            Individual(genome=self.genome_generator())
            for _ in range(self.population_size)
        ]
        self.generation = 0
        self._evaluate_population()
        
    def _evaluate_population(self) -> None:
        """Evaluate fitness for all individuals in the population."""
        for individual in self.population:
            individual.fitness = self.fitness_function(individual.genome)
        self._update_best_individual()
        
    def _update_best_individual(self) -> None:
        """Update the best individual found so far."""
        if not self.population:
            return
            
        current_best = max(self.population, key=lambda x: x.fitness)
        if self.best_individual is None or current_best.fitness > self.best_individual.fitness:
            self.best_individual = current_best
            
    def select_parent(self) -> Individual:
        """Select a parent for reproduction using the configured method."""
        if self.selection_method == SelectionMethod.TOURNAMENT:
            return self._tournament_selection()
        elif self.selection_method == SelectionMethod.ROULETTE:
            return self._roulette_selection()
        elif self.selection_method == SelectionMethod.RANK:
            return self._rank_selection()
        else:
            return self._tournament_selection()
            
    def _tournament_selection(self) -> Individual:
        """Tournament selection: select the best from k random individuals."""
        tournament = random.sample(self.population, min(self.tournament_size, len(self.population)))
        return max(tournament, key=lambda x: x.fitness)
    
    def _roulette_selection(self) -> Individual:
        """Roulette wheel selection based on fitness proportions."""
        total_fitness = sum(ind.fitness for ind in self.population)
        if total_fitness == 0:
            return random.choice(self.population)
            
        pick = random.uniform(0, total_fitness)
        current = 0
        for individual in self.population:
            current += individual.fitness
            if current >= pick:
                return individual
        return self.population[-1]
    
    def _rank_selection(self) -> Individual:
        """Rank-based selection: select based on fitness rank."""
        sorted_pop = sorted(self.population, key=lambda x: x.fitness)
        ranks = list(range(1, len(sorted_pop) + 1))
        total_rank = sum(ranks)
        pick = random.uniform(0, total_rank)
        current = 0
        for individual, rank in zip(sorted_pop, ranks):
            current += rank
            if current >= pick:
                return individual
        return sorted_pop[-1]
    
    def crossover(self, parent1: Individual, parent2: Individual) -> tuple:
        """
        Perform crossover between two parents.
        
        Returns:
            Tuple of two offspring genomes
        """
        if random.random() > self.crossover_rate:
            return parent1.genome, parent2.genome
            
        # Basic crossover - to be specialized for specific genome types
        if isinstance(parent1.genome, list) and isinstance(parent2.genome, list):
            return self._list_crossover(parent1.genome, parent2.genome)
        elif isinstance(parent1.genome, np.ndarray) and isinstance(parent2.genome, np.ndarray):
            return self._numpy_crossover(parent1.genome, parent2.genome)
        else:
            return parent1.genome, parent2.genome
            
    def _list_crossover(self, genome1: list, genome2: list) -> tuple:
        """Crossover for list-based genomes."""
        point = random.randint(0, min(len(genome1), len(genome2)) - 1)
        return genome1[:point] + genome2[point:], genome2[:point] + genome1[point:]
    
    def _numpy_crossover(self, genome1: np.ndarray, genome2: np.ndarray) -> tuple:
        """Crossover for numpy array genomes."""
        mask = np.random.random(genome1.shape) < 0.5
        offspring1 = np.where(mask, genome1, genome2)
        offspring2 = np.where(mask, genome2, genome1)
        return offspring1, offspring2
    
    def mutate(self, genome: Any) -> Any:
        """
        Apply mutation to a genome.
        
        Returns:
            Mutated genome
        """
        if random.random() > self.mutation_rate:
            return genome
            
        if isinstance(genome, list):
            return self._list_mutation(genome)
        elif isinstance(genome, np.ndarray):
            return self._numpy_mutation(genome)
        else:
            return genome
            
    def _list_mutation(self, genome: list) -> list:
        """Mutation for list-based genomes."""
        mutated = genome.copy()
        for i in range(len(mutated)):
            if random.random() < self.mutation_rate:
                mutated[i] = self._mutate_value(mutated[i])
        return mutated
    
    def _numpy_mutation(self, genome: np.ndarray) -> np.ndarray:
        """Mutation for numpy array genomes."""
        mutated = genome.copy()
        for i in range(mutated.size):
            if random.random() < self.mutation_rate:
                mutated.flat[i] = self._mutate_value(mutated.flat[i])
        return mutated
    
    def _mutate_value(self, value: Any) -> Any:
        """Mutate a single value based on its type."""
        if isinstance(value, (int, np.integer)):
            return int(value + random.randint(-1, 1))
        elif isinstance(value, (float, np.floating)):
            return float(value + random.gauss(0, 0.1))
        elif isinstance(value, bool):
            return not value
        else:
            return value
    
    def evolve(self) -> List[Individual]:
        """
        Perform one generation of evolution.
        
        Returns:
            New population after evolution
        """
        if not self.population:
            self.initialize_population()
            return self.population
            
        # Elitism: keep the best individuals
        sorted_pop = sorted(self.population, key=lambda x: x.fitness, reverse=True)
        new_population = sorted_pop[:self.elitism_count].copy()
        
        # Fill the rest with offspring
        while len(new_population) < self.population_size:
            parent1 = self.select_parent()
            parent2 = self.select_parent()
            
            offspring_genome1, offspring_genome2 = self.crossover(parent1, parent2)
            
            offspring1 = Individual(
                genome=self.mutate(offspring_genome1),
                age=0
            )
            offspring2 = Individual(
                genome=self.mutate(offspring_genome2),
                age=0
            )
            
            new_population.extend([offspring1, offspring2])
        
        # Trim to population size
        new_population = new_population[:self.population_size]
        
        # Evaluate new population
        self.population = new_population
        self.generation += 1
        self._evaluate_population()
        
        return self.population
    
    def run(
        self,
        max_generations: int = 100,
        target_fitness: Optional[float] = None,
        convergence_threshold: float = 0.001,
        patience: int = 10
    ) -> Dict[str, Any]:
        """
        Run the evolution process.
        
        Args:
            max_generations: Maximum number of generations
            target_fitness: Target fitness to stop at
            convergence_threshold: Threshold for considering convergence
            patience: Generations to wait for improvement before stopping
            
        Returns:
            Evolution results dictionary
        """
        self.initialize_population()
        
        best_fitness_history = []
        no_improvement_count = 0
        initial_fitness = self.best_individual.fitness if self.best_individual else 0
        
        for generation in range(max_generations):
            self.evolve()
            
            current_best = self.best_individual.fitness if self.best_individual else 0
            best_fitness_history.append(current_best)
            
            # Check for improvement
            if len(best_fitness_history) > 1:
                if best_fitness_history[-1] > best_fitness_history[-2]:
                    no_improvement_count = 0
                else:
                    no_improvement_count += 1
            
            # Check termination conditions
            if target_fitness and current_best >= target_fitness:
                break
                
            if no_improvement_count >= patience:
                break
                
        return {
            "generations": self.generation,
            "best_fitness": self.best_individual.fitness if self.best_individual else 0,
            "best_genome": self.best_individual.genome if self.best_individual else None,
            "fitness_history": best_fitness_history,
            "initial_fitness": initial_fitness,
            "improvement": (self.best_individual.fitness - initial_fitness) if self.best_individual else 0
        }
    
    def get_statistics(self) -> Dict[str, Any]:
        """Get current population statistics."""
        if not self.population:
            return {}
            
        fitness_values = [ind.fitness for ind in self.population]
        return {
            "generation": self.generation,
            "population_size": len(self.population),
            "best_fitness": max(fitness_values),
            "worst_fitness": min(fitness_values),
            "mean_fitness": np.mean(fitness_values),
            "std_fitness": np.std(fitness_values),
            "diversity": np.std(fitness_values) / (max(fitness_values) - min(fitness_values) + 1e-8)
        }
