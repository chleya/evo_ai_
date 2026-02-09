"""
Evolutionary Dynamics Module

Implements advanced evolutionary dynamics.
"""

import numpy as np
from typing import List, Dict, Optional, Tuple
from dataclasses import dataclass


@dataclass
class Individual:
    """Represents an individual."""
    genome: np.ndarray
    fitness: float = 0.0


class EvolutionaryDynamics:
    """Implements evolutionary dynamics with niching."""
    
    def __init__(self, population_size: int = 100,
                 niche_radius: float = 0.5):
        self.population_size = population_size
        self.niche_radius = niche_radius
        self.niches: Dict[int, List[int]] = {}
    
    def speciation(self, genomes: List[np.ndarray]) -> Dict[int, List[int]]:
        """Assign genomes to niches."""
        niches = {}
        niche_id = 0
        
        for i, genome in enumerate(genomes):
            assigned = False
            
            for nid, members in niches.items():
                representative = genomes[members[0]]
                if np.linalg.norm(genome - representative) < self.niche_radius:
                    niches[nid].append(i)
                    assigned = True
                    break
            
            if not assigned:
                niches[niche_id] = [i]
                niche_id += 1
        
        self.niches = niches
        return niches
    
    def niched_evolution(self, fitness_function,
                        generations: int = 100) -> Dict:
        """Run evolution with niching."""
        # Initialize
        population = [
            Individual(genome=np.random.randn(100) * 0.1)
            for _ in range(self.population_size)
        ]
        
        history = {'best_fitness': [], 'niches': []}
        
        for gen in range(generations):
            # Evaluate
            for ind in population:
                ind.fitness = fitness_function(ind.genome)
            
            # Speciate
            genomes = [ind.genome for ind in population]
            self.speciation(genomes)
            
            # Niched selection
            selected = []
            for niche_members in self.niches.values():
                if not niche_members:
                    continue
                best_idx = max(niche_members, key=lambda m: population[m].fitness)
                selected.append(population[best_idx])
            
            # Reproduce within niches
            offspring = []
            for niche_members in self.niches.values():
                if len(niche_members) < 2:
                    continue
                parents = [population[m] for m in niche_members[:2]]
                
                mask = np.random.random(parents[0].genome.shape) < 0.5
                child_genes = np.where(mask, parents[0].genome, parents[1].genome)
                offspring.append(Individual(genome=child_genes))
            
            # Update population
            population = selected + offspring[:self.population_size - len(selected)]
            
            # Record
            fitnesses = [ind.fitness for ind in population]
            history['best_fitness'].append(max(fitnesses))
            history['niches'].append(len(self.niches))
        
        return history
    
    def fitness_shaping(self, raw_fitness: np.ndarray,
                        method: str = "rank") -> np.ndarray:
        """Apply fitness shaping."""
        if method == "rank":
            ranks = np.argsort(np.argsort(raw_fitness)[::-1]) + 1
            return ranks / np.sum(ranks)
        elif method == "sigma":
            std = np.std(raw_fitness) + 1e-8
            return (raw_fitness - np.mean(raw_fitness)) / std
        else:
            return raw_fitness
