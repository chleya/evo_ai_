"""
Cognitive Experiments

Experimental validation of cognitive mechanisms.
"""

import numpy as np
from typing import Dict, List, Tuple
from cognition.perception import PerceptionModule, SensoryIntegration
from cognition.attention import AttentionMechanism, SelectiveAttention
from cognition.memory import CognitiveMemory
from cognition.decision import DecisionMaking


class CognitiveExperiments:
    """
    Experiments for validating cognitive mechanisms.
    """
    
    def __init__(self):
        self.results = {}
    
    def perception_experiment(self,
                              n_samples: int = 1000) -> Dict:
        """Test perceptual processing."""
        perception = PerceptionModule(feature_dim=128, n_categories=10)
        
        # Generate synthetic data
        np.random.seed(42)
        categories = []
        accuracies = []
        
        for i in range(n_samples):
            # Random category
            category = i % 10
            
            # Generate sample around category prototype
            prototype = perception.category_prototypes[category]
            sample = prototype + np.random.randn(128) * 0.2
            sample = sample / (np.linalg.norm(sample) + 1e-8)
            
            # Process
            result = perception.process(sample)
            
            categories.append(result['category'])
            accuracies.append(result['category'] == category)
        
        return {
            'accuracy': np.mean(accuracies),
            'avg_confidence': np.mean([r['confidence'] for r in 
                                      [{'confidence': c} for c in categories]]),
            'category_agreement': np.mean(np.array(categories) == np.arange(n_samples) % 10)
        }
    
    def attention_experiment(self,
                             n_trials: int = 500) -> Dict:
        """Test attention mechanism."""
        attention = AttentionMechanism(feature_dim=256, capacity=1.0)
        
        distraction_levels = []
        focus_efficiency = []
        
        for _ in range(n_trials):
            # Random features
            features = np.random.randn(256)
            
            # Random salience
            salience = np.random.random(256)
            
            # Allocate attention
            attention_map, state = attention.allocate_attention(features, salience)
            
            distraction_levels.append(state.distraction_level)
            focus_efficiency.append(state.focus_intensity)
        
        return {
            'avg_distraction': np.mean(distraction_levels),
            'avg_focus_efficiency': np.mean(focus_efficiency),
            'attention_variance': np.std([np.sum(a) for a in [attention_map]])
        }
    
    def memory_experiment(self,
                          n_items: int = 100) -> Dict:
        """Test memory encoding and retrieval."""
        memory = CognitiveMemory(short_term_capacity=7,
                                 long_term_capacity=10000,
                                 working_capacity=4)
        
        # Encode items
        np.random.seed(42)
        items = [np.random.randn(128) for _ in range(n_items)]
        
        for i, item in enumerate(items):
            context = {'trial': i}
            memory.encode_short_term(item, context)
            
            # Consolidate some items
            if i % 10 == 0:
                item_id = list(memory.short_term.keys())[0]
                memory.consolidate_to_long_term(item_id)
        
        # Test recall
        recalls = []
        for item in items[:20]:  # Test first 20
            retrieved = memory.recall(item)
            if retrieved is not None:
                similarity = np.dot(item, retrieved.content) / \
                            (np.linalg.norm(item) * np.linalg.norm(retrieved.content) + 1e-8)
                recalls.append(similarity)
        
        return {
            'recall_accuracy': len(recalls) / 20,
            'avg_similarity': np.mean(recalls) if recalls else 0.0,
            'short_term_size': len(memory.short_term),
            'long_term_size': len(memory.long_term)
        }
    
    def decision_experiment(self,
                            n_decisions: int = 1000) -> Dict:
        """Test decision-making."""
        decision = DecisionMaking(exploration_rate=0.2,
                                  learning_rate=0.1)
        
        total_rewards = []
        exploration_count = 0
        
        for _ in range(n_decisions):
            # Create options
            options = [
                {'id': 0, 'initial_value': 0.8},
                {'id': 1, 'initial_value': 0.6},
                {'id': 2, 'initial_value': 0.4}
            ]
            
            # Make decision
            choice, confidence = decision.make_decision(options)
            
            # Simulated reward
            true_values = [0.8, 0.6, 0.4]
            reward = np.random.random() < true_values[choice]
            
            # Update values
            decision.update_values(choice, 1.0 if reward else 0.0)
            
            total_rewards.append(reward)
            
            if np.random.random() < decision.exploration_rate:
                exploration_count += 1
        
        return {
            'avg_reward': np.mean(total_rewards),
            'exploration_rate': exploration_count / n_decisions,
            'final_estimates': list(decision.value_estimates.values()),
            'convergence': np.std(list(decision.value_estimates.values())) if decision.value_estimates else 0
        }
    
    def integrated_cognition_experiment(self,
                                         n_trials: int = 100) -> Dict:
        """Test integrated cognitive system."""
        # Components
        perception = PerceptionModule(feature_dim=128)
        attention = AttentionMechanism(feature_dim=128)
        memory = CognitiveMemory()
        decision = DecisionMaking(exploration_rate=0.2)
        
        trial_rewards = []
        
        for trial in range(n_trials):
            # Generate input
            input_vec = np.random.randn(128)
            
            # Perception
            perc_result = perception.process(input_vec)
            
            # Attention
            attention_map, _ = attention.allocate_attention(perc_result['features'])
            attended = perc_result['features'] * attention_map
            
            # Memory
            memory.encode_short_term(attended, {'trial': trial})
            
            # Decision
            options = [
                {'id': 0, 'initial_value': np.mean(attended)},
                {'id': 1, 'initial_value': 0.5}
            ]
            choice, confidence = decision.make_decision(options)
            
            # Reward based on attention
            reward = np.sum(attention_map * attended) > 0.5
            
            decision.update_values(choice, 1.0 if reward else 0.0)
            
            trial_rewards.append(reward)
        
        return {
            'total_reward': np.sum(trial_rewards),
            'reward_rate': np.mean(trial_rewards),
            'final_confidence': confidence,
            'memory_items': len(memory.short_term)
        }
    
    def run_all_experiments(self) -> Dict:
        """Run all cognitive experiments."""
        results = {}
        
        print("Running perception experiment...")
        results['perception'] = self.perception_experiment()
        
        print("Running attention experiment...")
        results['attention'] = self.attention_experiment()
        
        print("Running memory experiment...")
        results['memory'] = self.memory_experiment()
        
        print("Running decision experiment...")
        results['decision'] = self.decision_experiment()
        
        print("Running integrated cognition experiment...")
        results['integrated'] = self.integrated_cognition_experiment()
        
        self.results = results
        
        return results
    
    def generate_report(self) -> str:
        """Generate experimental report."""
        if not self.results:
            self.run_all_experiments()
        
        report = "# Cognitive Experiments Report\n\n"
        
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
    experiments = CognitiveExperiments()
    results = experiments.run_all_experiments()
    print(experiments.generate_report())
