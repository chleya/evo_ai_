"""
Synaptic Experiments

Experimental validation of synaptic plasticity mechanisms.
"""

import numpy as np
from typing import Dict, List, Tuple
from biology.synaptic_plasticity import (
    HebbianPlasticity, STDPlasticity, BCMPlasticity, SynapseNetwork
)


class SynapticExperiments:
    """
    Experiments for validating synaptic plasticity models.
    """
    
    def __init__(self):
        self.results = {}
    
    def hebbian_learning_experiment(self,
                                     n_patterns: int = 10,
                                     pattern_size: int = 100,
                                     n_epochs: int = 100) -> Dict:
        """Test Hebbian learning on pattern storage."""
        # Initialize
        plasticity = HebbianPlasticity(learning_rate=0.001)
        network = SynapseNetwork(n_neurons=pattern_size,
                                 plasticity_model=plasticity,
                                 connectivity=0.1)
        
        # Generate patterns
        np.random.seed(42)
        patterns = [np.random.randn(pattern_size) for _ in range(n_patterns)]
        
        # Normalize patterns
        patterns = [p / (np.linalg.norm(p) + 1e-8) for p in patterns]
        
        # Store patterns
        for epoch in range(n_epochs):
            for pattern in patterns:
                # Random activity
                activity = pattern * (0.8 + 0.4 * np.random.random())
                
                # Update weights
                network.update(activity, activity, reward=1.0)
        
        # Test recall
        recalls = []
        for pattern in patterns:
            # Partial pattern
            partial = pattern.copy()
            mask = np.random.random(pattern_size) > 0.3
            partial[~mask] = 0
            
            # Recall through network
            recall = network.forward(partial)
            
            # Compute similarity
            similarity = np.dot(pattern, recall) / \
                        (np.linalg.norm(pattern) * np.linalg.norm(recall) + 1e-8)
            recalls.append(similarity)
        
        return {
            'avg_recall_similarity': np.mean(recalls),
            'std_recall_similarity': np.std(recalls),
            'network_stats': network.get_connectivity_stats()
        }
    
    def stdp_experiment(self,
                        n_pairs: int = 1000,
                        tau: float = 20.0) -> Dict:
        """Test STDP learning on spike timing."""
        plasticity = STDPlasticity(tau_plus=tau, tau_minus=tau)
        
        # Test pre-post pairs (LTP)
        pre_post_delta = []
        for _ in range(n_pairs):
            t_pre = np.random.random() * 50
            t_post = t_pre + np.random.random() * 20
            delta = t_post - t_pre
            pre_post_delta.append(delta)
        
        # Test post-pre pairs (LTD)
        post_pre_delta = []
        for _ in range(n_pairs):
            t_post = np.random.random() * 50
            t_pre = t_post + np.random.random() * 20
            delta = t_pre - t_post
            post_pre_delta.append(delta)
        
        # Compute weight changes
        pre_post_changes = []
        for delta in pre_post_delta:
            change = plasticity.a_plus * np.exp(-delta / tau) if delta > 0 else 0
            pre_post_changes.append(change)
        
        post_pre_changes = []
        for delta in post_pre_delta:
            change = -plasticity.a_minus * np.exp(-delta / tau) if delta > 0 else 0
            post_pre_changes.append(change)
        
        return {
            'avg_pre_post_change': np.mean(pre_post_changes),
            'avg_post_pre_change': np.mean(post_pre_changes),
            'ltp_pre_post': np.sum(np.array(pre_post_changes) > 0) / n_pairs,
            'ltd_post_pre': np.sum(np.array(post_pre_changes) < 0) / n_pairs
        }
    
    def bcm_threshold_experiment(self,
                                 n_trials: int = 1000) -> Dict:
        """Test BCM sliding threshold."""
        plasticity = BCMPlasticity(learning_rate=0.01)
        
        thresholds = []
        activities = []
        
        for _ in range(n_trials):
            # Random activity pattern
            activity = np.random.randn(100)
            activity = (activity - np.mean(activity)) / (np.std(activity) + 1e-8)
            
            # Update
            eligibility = plasticity.compute_eligibility(activity, activity)
            plasticity.update_weights(activity, activity, eligibility)
            
            thresholds.append(plasticity.theta)
            activities.append(np.mean(np.abs(activity)))
        
        return {
            'final_threshold': plasticity.theta,
            'threshold_range': max(thresholds) - min(thresholds),
            'activity_correlation': np.corrcoef(activities, thresholds)[0, 1]
        }
    
    def run_all_experiments(self) -> Dict:
        """Run all synaptic plasticity experiments."""
        results = {}
        
        print("Running Hebbian learning experiment...")
        results['hebbian'] = self.hebbian_learning_experiment()
        
        print("Running STDP experiment...")
        results['stdp'] = self.stdp_experiment()
        
        print("Running BCM threshold experiment...")
        results['bcm'] = self.bcm_threshold_experiment()
        
        self.results = results
        
        return results
    
    def generate_report(self) -> str:
        """Generate experimental report."""
        if not self.results:
            self.run_all_experiments()
        
        report = "# Synaptic Plasticity Experiments Report\n\n"
        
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
    experiments = SynapticExperiments()
    results = experiments.run_all_experiments()
    print(experiments.generate_report())
