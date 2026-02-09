"""
Population Manager - Manages population dynamics and diversity.

This module provides advanced population management including:
- Diversity maintenance
- Niching and speciation
- Population structuring
- Age and life-cycle management
"""

from typing import List, Dict, Any, Optional, Callable
from dataclasses import dataclass, field
from enum import Enum
import random
import numpy as np
from collections import defaultdict


class DiversityMethod(Enum):
    """Methods for maintaining population diversity."""
    NONE = "none"
    CROWDING = "crowding"
    FITNESS_SHARING = "fitness_sharing"
    SPECTRAL = "spectral"
    NOVELTY = "novelty"


@dataclass
class Species:
    """Represents a species in the population."""
    id: str
    representative: Any
    members: List[int] = field(default_factory=list)
    age: int = 0
    fitness: float = 0.0
    offspring_count: int = 0
    
    def __post_init__(self):
        if not self.id:
            self.id = f"species_{random.randint(0, 999999)}"


class PopulationManager:
    """
    Manages population dynamics and diversity.
    
    This class provides advanced population management capabilities:
    - Species formation and management
    - Diversity maintenance
    - Population structuring
    - Environmental changes adaptation
    """
    
    def __init__(
        self,
        genome_generator: Callable[[], Any],
        fitness_function: Callable[[Any], float],
        distance_function: Callable[[Any, Any], float],
        population_size: int = 100,
        diversity_method: DiversityMethod = DiversityMethod.FITNESS_SHARING,
        species_count: int = 5,
        niche_radius: float = 0.5,
        crowding_factor: float = 0.8,
        species_elitism: int = 2
    ):
        """
        Initialize the population manager.
        
        Args:
            genome_generator: Function to generate random genomes
            fitness_function: Function to evaluate fitness
            distance_function: Function to calculate distance between genomes
            population_size: Target population size
            diversity_method: Method for maintaining diversity
            species_count: Target number of species
            niche_radius: Radius for niching
            crowding_factor: Crowding factor for speciation
            species_elitism: Number of best species to preserve
        """
        self.genome_generator = genome_generator
        self.fitness_function = fitness_function
        self.distance_function = distance_function
        
        self.population_size = population_size
        self.diversity_method = diversity_method
        self.species_count = species_count
        self.niche_radius = niche_radius
        self.crowding_factor = crowding_factor
        self.species_elitism = species_elitism
        
        self.population: List[Dict[str, Any]] = []
        self.species: Dict[str, Species] = {}
        self.generation = 0
        
    def initialize_population(self, genomes: Optional[List[Any]] = None) -> None:
        """Initialize the population with random or provided genomes."""
        if genomes is None:
            genomes = [self.genome_generator() for _ in range(self.population_size)]
        
        self.population = [
            {
                "genome": genome,
                "fitness": self.fitness_function(genome),
                "species_id": "",
                "age": 0,
                "novelty_score": 0.0
            }
            for genome in genomes
        ]
        
        self.generation = 0
        self._form_species()
        
    def _form_species(self) -> None:
        """Form species based on genome similarity."""
        # Simple speciation based on clustering
        if not self.population:
            return
            
        # Sort by fitness
        sorted_pop = sorted(
            enumerate(self.population),
            key=lambda x: x[1]["fitness"],
            reverse=True
        )
        
        self.species.clear()
        
        # Create species based on distance
        for idx, individual in sorted_pop:
            genome = individual["genome"]
            assigned = False
            
            for species_id, species in self.species.items():
                rep_genome = species.representative
                distance = self.distance_function(genome, rep_genome)
                
                if distance < self.niche_radius:
                    species.members.append(idx)
                    individual["species_id"] = species_id
                    assigned = True
                    break
            
            if not assigned:
                # Create new species
                species_id = f"species_{len(self.species)}"
                new_species = Species(
                    id=species_id,
                    representative=genome,
                    members=[idx],
                    age=0,
                    fitness=individual["fitness"]
                )
                self.species[species_id] = new_species
                individual["species_id"] = species_id
        
        # Update species fitness
        for species in self.species.values():
            member_fitnesses = [self.population[idx]["fitness"] for idx in species.members]
            species.fitness = np.mean(member_fitnesses) if member_fitnesses else 0
            species.age += 1
    
    def calculate_novelty(self, k: int = 15) -> None:
        """Calculate novelty scores for each individual."""
        if not self.population:
            return
            
        for i, ind1 in enumerate(self.population):
            # Find k nearest neighbors
            distances = []
            for j, ind2 in enumerate(self.population):
                if i != j:
                    dist = self.distance_function(ind1["genome"], ind2["genome"])
                    distances.append((j, dist))
            
            distances.sort(key=lambda x: x[1])
            k_nearest = distances[:k]
            
            # Novelty is average distance to k nearest neighbors
            if k_nearest:
                novelty = np.mean([d[1] for d in k_nearest])
            else:
                novelty = 0.0
            
            ind1["novelty_score"] = novelty
    
    def fitness_sharing(self) -> None:
        """Apply fitness sharing to adjust fitness based on niche crowding."""
        if not self.population:
            return
            
        # Calculate niche count for each individual
        for i, ind1 in enumerate(self.population):
            niche_count = 0.0
            for j, ind2 in enumerate(self.population):
                if i != j:
                    distance = self.distance_function(ind1["genome"], ind2["genome"])
                    if distance < self.niche_radius:
                        sharing_function = 1 - (distance / self.niche_radius)
                        sharing_function = max(0, sharing_function)
                        niche_count += sharing_function
            
            # Adjust fitness
            if niche_count > 0:
                original_fitness = ind1["fitness"]
                ind1["shared_fitness"] = original_fitness / niche_count
            else:
                ind1["shared_fitness"] = ind1["fitness"]
    
    def select_for_reproduction(
        self,
        selection_size: int,
        method: str = "tournament"
    ) -> List[int]:
        """
        Select individuals for reproduction.
        
        Args:
            selection_size: Number of individuals to select
            method: Selection method (tournament, roulette, shared)
            
        Returns:
            List of selected individual indices
        """
        if not self.population:
            return []
        
        if method == "tournament":
            return self._tournament_selection(selection_size)
        elif method == "roulette":
            return self._roulette_selection(selection_size)
        elif method == "shared":
            return self._shared_selection(selection_size)
        else:
            return self._tournament_selection(selection_size)
    
    def _tournament_selection(self, selection_size: int) -> List[int]:
        """Tournament selection."""
        selected = []
        for _ in range(selection_size):
            tournament = random.sample(range(len(self.population)), 
                                       min(3, len(self.population)))
            winner = max(tournament, key=lambda x: self.population[x]["fitness"])
            selected.append(winner)
        return selected
    
    def _roulette_selection(self, selection_size: int) -> List[int]:
        """Roulette wheel selection."""
        fitness_values = [ind["fitness"] for ind in self.population]
        total_fitness = sum(fitness_values)
        
        if total_fitness == 0:
            return random.sample(range(len(self.population)), selection_size)
        
        selected = []
        for _ in range(selection_size):
            pick = random.uniform(0, total_fitness)
            current = 0
            for i, fitness in enumerate(fitness_values):
                current += fitness
                if current >= pick:
                    selected.append(i)
                    break
        return selected
    
    def _shared_selection(self, selection_size: int) -> List[int]:
        """Selection based on shared fitness."""
        if not self.population:
            return []
            
        # Ensure fitness sharing has been applied
        self.fitness_sharing()
        
        fitness_values = [ind.get("shared_fitness", ind["fitness"]) 
                         for ind in self.population]
        total_fitness = sum(fitness_values)
        
        if total_fitness == 0:
            return self._roulette_selection(selection_size)
        
        selected = []
        for _ in range(selection_size):
            pick = random.uniform(0, total_fitness)
            current = 0
            for i, fitness in enumerate(fitness_values):
                current += fitness
                if current >= pick:
                    selected.append(i)
                    break
        return selected
    
    def speciate(self, offspring_genomes: List[Any]) -> List[int]:
        """
        Assign offspring to existing species or create new ones.
        
        Args:
            offspring_genomes: List of offspring genomes
            
        Returns:
            List of species IDs for each offspring
        """
        species_ids = []
        for genome in offspring_genomes:
            assigned = False
            for species_id, species in sorted(
                self.species.items(),
                key=lambda x: x[1].fitness,
                reverse=True
            ):
                distance = self.distance_function(genome, species.representative)
                if distance < self.niche_radius:
                    species_ids.append(species_id)
                    assigned = True
                    break
            
            if not assigned:
                # Create new species
                species_id = f"species_{len(self.species)}"
                species_ids.append(species_id)
        
        return species_ids
    
    def update_population(
        self,
        offspring_genomes: List[Any],
        offspring_fitnesses: List[float],
        offspring_species: List[str]
    ) -> None:
        """
        Update the population with new offspring.
        
        Args:
            offspring_genomes: Genomes of offspring
            offspring_fitnesses: Fitness values of offspring
            offspring_species: Species IDs of offspring
        """
        # Age current population
        for individual in self.population:
            individual["age"] += 1
        
        # Create new population entries
        new_population = []
        for genome, fitness, species_id in zip(
            offspring_genomes, offspring_fitnesses, offspring_species
        ):
            new_population.append({
                "genome": genome,
                "fitness": fitness,
                "species_id": species_id,
                "age": 0,
                "novelty_score": 0.0
            })
        
        self.population = new_population
        self.generation += 1
        
        # Update species
        self._form_species()
    
    def get_statistics(self) -> Dict[str, Any]:
        """Get population statistics."""
        if not self.population:
            return {}
        
        fitness_values = [ind["fitness"] for ind in self.population]
        
        # Species statistics
        species_stats = {}
        for species_id, species in self.species.items():
            species_stats[species_id] = {
                "size": len(species.members),
                "age": species.age,
                "fitness": species.fitness
            }
        
        return {
            "generation": self.generation,
            "population_size": len(self.population),
            "species_count": len(self.species),
            "fitness": {
                "best": max(fitness_values),
                "worst": min(fitness_values),
                "mean": np.mean(fitness_values),
                "std": np.std(fitness_values)
            },
            "species": species_stats,
            "diversity": self._calculate_diversity()
        }
    
    def _calculate_diversity(self) -> float:
        """Calculate population diversity."""
        if not self.population or len(self.population) < 2:
            return 0.0
        
        # Calculate average pairwise distance
        total_distance = 0.0
        count = 0
        for i in range(len(self.population)):
            for j in range(i + 1, len(self.population)):
                dist = self.distance_function(
                    self.population[i]["genome"],
                    self.population[j]["genome"]
                )
                total_distance += dist
                count += 1
        
        return total_distance / count if count > 0 else 0.0
