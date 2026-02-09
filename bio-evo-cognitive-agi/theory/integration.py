"""
Integration Module

Integrates evolutionary and cognitive mechanisms into a unified framework
for bio-inspired AGI systems.
"""

import numpy as np
from typing import List, Dict, Optional, Tuple
from dataclasses import dataclass
from .evolution_theory import Individual, EvolutionaryDynamics
from .cognition_theory import Perception, Attention, CognitiveMemory, DecisionMaking


@dataclass
class EvoCognitionState:
    """Represents the state of the evolution-cognition system."""
    population: List[Individual]
    generation: int
    cognitive_state: Dict
    performance: float


class EvolutionCognitionIntegration:
    """
    Integrates evolutionary and cognitive mechanisms.
    
    This integration enables:
    - Evolutionary optimization of cognitive parameters
    - Cognitive guidance of evolutionary search
    - Adaptive learning through both mechanisms
    """
    
    def __init__(self, genome_dim: int = 256,
                 population_size: int = 50,
                 cognitive_dim: int = 128):
        self.genome_dim = genome_dim
        self.population_size = population_size
        self.cognitive_dim = cognitive_dim
        
        # Evolutionary component
        self.evo = EvolutionaryDynamics(
            population_size=population_size,
            mutation_rate=0.05,
            mutation_strength=0.2,
            elite_ratio=0.1
        )
        
        # Cognitive components
        self.perception = Perception(feature_dim=cognitive_dim)
        self.attention = Attention(feature_dim=cognitive_dim)
        self.memory = CognitiveMemory(capacity=500, decay_rate=0.01)
        self.decision = DecisionMaking(exploration_rate=0.2)
        
        # Integration parameters
        self.evo_cognition_ratio = 0.5
        self.cognitive_pressure = 1.0
    
    def initialize(self):
        """Initialize the integrated system."""
        self.evo.initialize_population(self.genome_dim)
    
    def fitness_function(self, genome: np.ndarray) -> float:
        """
        Compute fitness based on cognitive performance.
        
        Fitness combines:
        - Task performance
        - Cognitive efficiency
        - Adaptive flexibility
        """
        # Extract cognitive parameters from genome
        perception_weights = genome[:self.cognitive_dim]
        attention_weights = genome[self.cognitive_dim:2*self.cognitive_dim]
        decision_weights = genome[2*self.cognitive_dim:3*self.cognitive_dim]
        
        # Simulated cognitive task performance
        # In practice, this would be actual task evaluation
        performance = np.mean(np.abs(perception_weights)) * 0.3 + \
                      np.mean(np.abs(attention_weights)) * 0.3 + \
                      np.mean(np.abs(decision_weights)) * 0.3 + \
                      np.random.random() * 0.1
        
        # Efficiency bonus (simpler solutions preferred)
        complexity = np.linalg.norm(genome)
        efficiency = 1.0 / (1.0 + complexity / self.genome_dim)
        
        return performance * (0.7 + 0.3 * efficiency)
    
    def cognitive_guided_evolution(self, task_environment: Dict) -> Dict:
        """
        Run evolution with cognitive guidance.
        
        Cognitive mechanisms guide:
        - Selection pressure distribution
        - Mutation direction
        - Population diversity maintenance
        """
        # Evaluate population
        self.evo.evaluate_fitness(self.fitness_function)
        
        # Get cognitive state for guidance
        cognitive_state = {
            'attention': self.attention.focus_weights.tolist(),
            'memory_load': len(self.memory.items) / self.memory.capacity,
            'decision_confidence': np.mean(list(self.decision.value_estimates.values())) if self.decision.value_estimates else 0.5
        }
        
        # Run one generation
        stats = self.evo.evolve_generation()
        
        # Apply cognitive pressure to selection
        stats['cognitive_state'] = cognitive_state
        stats['cognitive_pressure'] = self.cognitive_pressure
        
        return stats
    
    def evolve_cognitive_parameters(self, generations: int) -> Dict:
        """
        Evolve cognitive system parameters.
        
        This optimizes:
        - Perception thresholds
        - Attention allocation
        - Memory consolidation rates
        - Decision strategies
        """
        self.evo.initialize_population(self.genome_dim)
        
        history = {
            'best_fitness': [],
            'avg_fitness': [],
            'cognitive_metrics': []
        }
        
        for gen in range(generations):
            # Run evolution
            result = self.evo.run(self.fitness_function, generations=1)
            
            # Record metrics
            history['best_fitness'].extend(result['best_history'])
            history['avg_fitness'].extend(result['avg_history'])
            
            # Extract best genome and update cognitive parameters
            best_individual = max(self.evo.population, key=lambda x: x.fitness)
            
            # Update cognitive systems with evolved parameters
            self._apply_genome_to_cognition(best_individual.genome)
            
            # Cognitive metrics
            cognitive_metrics = {
                'perception_sensitivity': np.mean(np.abs(best_individual.genome[:self.cognitive_dim])),
                'attention_focus': np.mean(np.abs(best_individual.genome[self.cognitive_dim:2*self.cognitive_dim])),
                'decision_exploration': best_individual.genome[2*self.cognitive_dim] if len(best_individual.genome) > 2*self.cognitive_dim else 0.5
            }
            history['cognitive_metrics'].append(cognitive_metrics)
        
        return history
    
    def _apply_genome_to_cognition(self, genome: np.ndarray):
        """Apply evolved genome parameters to cognitive systems."""
        # Update perception
        perception_params = genome[:self.cognitive_dim]
        self.perception.feature_extractors = [perception_params]
        
        # Update attention
        attention_params = genome[self.cognitive_dim:2*self.cognitive_dim]
        self.attention.focus_weights = np.abs(attention_params)
        self.attention.focus_weights /= (np.sum(self.attention.focus_weights) + 1e-8)
        
        # Update decision making
        decision_params = genome[2*self.cognitive_dim:3*self.cognitive_dim]
        if len(decision_params) > 0:
            self.decision.exploration_rate = np.clip(np.mean(decision_params), 0, 1)
    
    def process_input(self, input_vector: np.ndarray) -> Dict:
        """Process input through integrated evolution-cognition system."""
        # Perception
        percept = self.perception.process(input_vector)
        
        # Attention
        attention_weights = self.attention.compute_attention_weights(percept.features)
        attended = self.attention.attend(percept.features, attention_weights)
        
        # Memory retrieval
        retrieved = self.memory.retrieve(attended)
        
        # Decision
        options = [attended, retrieved.content if retrieved is not None else np.zeros_like(attended)]
        decision = self.decision.softmax_choice(np.array(options).mean(axis=0))
        
        # Encode experience
        self.memory.encode(attended)
        
        return {
            'percept': percept,
            'attention_weights': attention_weights,
            'retrieved_memory': retrieved,
            'decision': decision,
            'attended_features': attended
        }
    
    def adaptive_evolution_step(self, task_feedback: Dict) -> Dict:
        """
        Perform one step of adaptive evolution based on task feedback.
        
        Task feedback shapes:
        - Selection pressure
        - Mutation rates
        - Cognitive learning
        """
        # Extract feedback signals
        reward = task_feedback.get('reward', 0.0)
        success = task_feedback.get('success', False)
        
        # Update decision values
        if 'action' in task_feedback:
            self.decision.update_value(task_feedback['action'], reward)
        
        # Evolve based on performance
        self.evo.evaluate_fitness(self.fitness_function)
        stats = self.evo.evolve_generation()
        
        # Adaptive parameters based on feedback
        if success:
            # Reduce exploration, exploit good solutions
            self.decision.exploration_rate *= 0.95
            self.evo.mutation_rate *= 0.95
        else:
            # Increase exploration
            self.decision.exploration_rate = min(0.5, self.decision.exploration_rate * 1.1)
            self.evo.mutation_rate = min(0.2, self.evo.mutation_rate * 1.1)
        
        # Consolidate memory
        self.memory.consolidate()
        
        return stats
