"""
Evolution Experiments

Experimental validation of evolutionary mechanisms.
"""

import numpy as np
from typing import Dict, List, Tuple
from evolution.selection import (
    FitnessProportionalSelection, TournamentSelection,
    RankSelection, NoveltySelection
)
from evolution.mutation import (
    GaussianMutation, CauchyMutation, AdaptiveMutation
)
from evolution.adaptation import (
    EnvironmentalAdaptation, BehavioralAdaptation
)


class EvolutionExperiments:
    """
    Experiments for validating evolutionary mechanisms.
    """
    
    def __init__(self):
        self.results = {}
    
    def _create_individual(self, genome: np.ndarray):
        """Create individual with genome."""
        class Individual:
            def __init__(self, genome):
                self.genome = genome
                self.fitness = 0.0
                self.novelty = 0.0
                self.age = 0
            
            def clone(self):
                new = Individual(self.genome.copy())
                new.fitness = 0.0
                new.novelty = 0.0
                new.age = 0
                return new
        
        return Individual(genome)
    
    def selection_experiment(self,
                             population_size: int = 100,
                             generations: int = 50) -> Dict:
        """Compare selection mechanisms."""
        np.random.seed(42)
        
        # Fitness function (Sphere model)
        def sphere_fitness(genome):
            return -np.sum(genome ** 2)
        
        results = {}
        
        for name, SelectionClass in [
            ('fitness_proportional', FitnessProportionalSelection),
            ('tournament', TournamentSelection),
            ('rank', RankSelection)
        ]:
            # Initialize
            selection = SelectionClass()
            
            # Create population
            population = [
                self._create_individual(np.random.randn(10) * 5)
                for _ in range(population_size)
            ]
            
            best_fitness = []
            
            for gen in range(generations):
                # Evaluate
                for ind in population:
                    ind.fitness = sphere_fitness(ind.genome)
                
                # Record best
                best = max(population, key=lambda x: x.fitness)
                best_fitness.append(best.fitness)
                
                # Select
                selected = selection.select(population, population_size)
                
                # Create new population
                new_population = []
                for i, ind in enumerate(selected):
                    new_ind = ind.clone()
                    new_ind.genome += np.random.randn(10) * 0.1
                    new_population.append(new_ind)
                
                population = new_population
            
            results[name] = {
                'final_best_fitness': best_fitness[-1],
                'best_history': best_fitness,
                'convergence': best_fitness[-1] - best_fitness[0]
            }
        
        return results
    
    def mutation_experiment(self,
                           population_size: int = 50,
                           generations: int = 100) -> Dict:
        """Compare mutation operators."""
        np.random.seed(42)
        
        def rastrigin_fitness(genome):
            n = len(genome)
            return 10 * n + np.sum(genome ** 2 - 10 * np.cos(2 * np.pi * genome))
        
        results = {}
        
        for name, MutationClass in [
            ('gaussian', GaussianMutation),
            ('cauchy', CauchyMutation),
            ('adaptive', AdaptiveMutation)
        ]:
            mutation = MutationClass()
            
            population = [
                self._create_individual(np.random.randn(10) * 5)
                for _ in range(population_size)
            ]
            
            best_fitness = []
            
            for gen in range(generations):
                for ind in population:
                    ind.fitness = rastrigin_fitness(ind.genome)
                
                best = max(population, key=lambda x: -x.fitness)
                best_fitness.append(-best.fitness)
                
                # Mutate
                for ind in population:
                    mutated = mutation.mutate(ind)
                    ind.genome = mutated.genome
                
                # Update if adaptive
                if isinstance(mutation, AdaptiveMutation):
                    avg_fit = np.mean([x.fitness for x in population])
                    mutation.update(avg_fit)
            
            results[name] = {
                'final_fitness': best_fitness[-1],
                'history': best_fitness
            }
        
        return results
    
    def novelty_search_experiment(self,
                                   population_size: int = 50,
                                   generations: int = 100,
                                   archive_size: int = 1000) -> Dict:
        """Test novelty search vs fitness-based search."""
        np.random.seed(42)
        
        def rastrigin_fitness(genome):
            return -1 * (10 * len(genome) + np.sum(genome ** 2 - 10 * np.cos(2 * np.pi * genome)))
        
        # Novelty search
        novelty_selection = NoveltySelection(novelty_weight=0.7,
                                             archive_size=archive_size)
        
        novelty_population = [
            self._create_individual(np.random.randn(10))
            for _ in range(population_size)
        ]
        
        novelty_best = []
        
        for gen in range(generations):
            for ind in novelty_population:
                ind.fitness = rastrigin_fitness(ind.genome)
            
            best = max(novelty_population, key=lambda x: x.fitness)
            novelty_best.append(best.fitness)
            
            # Select and mutate
            selected = novelty_selection.select(novelty_population, population_size)
            
            new_population = []
            for ind in selected:
                new_ind = ind.clone()
                new_ind.genome += np.random.randn(10) * 0.5
                new_population.append(new_ind)
            
            novelty_population = new_population
        
        return {
            'novelty_search': {
                'final_fitness': novelty_best[-1],
                'history': novelty_best
            }
        }
    
    def adaptation_experiment(self,
                              n_episodes: int = 200) -> Dict:
        """Test adaptation mechanisms."""
        np.random.seed(42)
        
        results = {}
        
        # Environmental adaptation
        env_adaptation = EnvironmentalAdaptation(
            initial_parameters={'speed': 0.1, 'threshold': 0.5}
        )
        
        env_fitness = []
        
        for ep in range(n_episodes):
            # Simulate environment
            performance = 0.5 + 0.3 * np.sin(ep / 20) + np.random.randn() * 0.1
            
            # Adapt
            env_adaptation.adapt({'performance': performance})
            
            env_fitness.append(performance)
        
        results['environmental'] = {
            'final_performance': np.mean(env_fitness[-10:]),
            'adaptation_speed': np.mean(np.diff(env_fitness)[-20:])
        }
        
        # Behavioral adaptation
        beh_adaptation = BehavioralAdaptation(action_dim=3,
                                               learning_rate=0.1)
        
        beh_rewards = []
        
        for ep in range(n_episodes):
            action = np.random.randint(3)
            reward = 1.0 if action == 1 else 0.0  # Action 1 is best
            
            beh_adaptation.adapt({
                'reward': reward,
                'action': action,
                'next_reward': 0.5,
                'done': False
            })
            
            beh_rewards.append(reward)
        
        results['behavioral'] = {
            'final_reward_rate': np.mean(beh_rewards[-20:]),
            'policy': beh_adaptation.policy_weights.tolist()
        }
        
        return results
    
    def run_all_experiments(self) -> Dict:
        """Run all evolution experiments."""
        results = {}
        
        print("Running selection experiment...")
        results['selection'] = self.selection_experiment()
        
        print("Running mutation experiment...")
        results['mutation'] = self.mutation_experiment()
        
        print("Running novelty search experiment...")
        results['novelty'] = self.novelty_search_experiment()
        
        print("Running adaptation experiment...")
        results['adaptation'] = self.adaptation_experiment()
        
        self.results = results
        
        return results
    
    def generate_report(self) -> str:
        """Generate experimental report."""
        if not self.results:
            self.run_all_experiments()
        
        report = "# Evolution Experiments Report\n\n"
        
        for exp_name, exp_results in self.results.items():
            report += f"## {exp_name.upper()}\n\n"
            for key, value in exp_results.items():
                if isinstance(value, float):
                    report += f"- {key}: {value:.4f}\n"
                else:
                    report += f"- {key}: {value}\n"
            report += "\n"
        
        return report


if __name__ == "__main__":
    experiments = EvolutionExperiments()
    results = experiments.run_all_experiments()
    print(experiments.generate_report())
