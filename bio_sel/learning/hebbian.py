"""
Hebbian Learning Module

Implements Hebbian learning rules.
"""

import numpy as np
from typing import List, Dict, Optional, Tuple
from dataclasses import dataclass


@dataclass
class HebbianConfig:
    """Configuration for Hebbian learning."""
    learning_rate: float = 0.01
    weight_bound: float = 1.0
    decay_rate: float = 0.001


class HebbianLearning:
    """
    Implements Hebbian learning: "Cells that fire together, wire together."
    """
    
    def __init__(self, config: HebbianConfig = None):
        self.config = config or HebbianConfig()
        self.learning_rate = self.config.learning_rate
        self.weight_bound = self.config.weight_bound
        self.decay_rate = self.config.decay_rate
    
    def compute_weight_change(self,
                              pre_activity: np.ndarray,
                              post_activity: np.ndarray) -> np.ndarray:
        """Compute Hebbian weight change: Δw = η × pre × post"""
        return self.learning_rate * np.outer(pre_activity, post_activity)
    
    def update_weights(self,
                      weights: np.ndarray,
                      pre_activity: np.ndarray,
                      post_activity: np.ndarray) -> np.ndarray:
        """Update weights using Hebbian rule."""
        weight_change = self.compute_weight_change(pre_activity, post_activity)
        
        # Apply update
        new_weights = weights + weight_change
        
        # Normalize
        row_norms = np.linalg.norm(new_weights, axis=1, keepdims=True)
        row_norms[row_norms == 0] = 1
        new_weights = new_weights / row_norms * np.sqrt(weights.shape[0])
        
        return np.clip(new_weights, -self.weight_bound, self.weight_bound)
    
    def hebbian_epoch(self,
                     weights: np.ndarray,
                     patterns: List[np.ndarray],
                     n_epochs: int = 10) -> np.ndarray:
        """Train weights on patterns using Hebbian learning."""
        current_weights = weights.copy()
        
        for epoch in range(n_epochs):
            for pattern in patterns:
                # Binary activation
                activation = (pattern > 0).astype(float)
                
                # Update
                current_weights = self.update_weights(
                    current_weights, activation, activation
                )
        
        return current_weights
    
    def Oja_rule(self,
                weights: np.ndarray,
                pre_activity: np.ndarray,
                post_activity: np.ndarray) -> np.ndarray:
        """
        Oja's rule: Hebbian learning with normalization.
        
        Δw = η × (pre × post - post² × w)
        """
        delta = self.learning_rate * (
            np.outer(pre_activity, post_activity) -
            np.outer(post_activity * post_activity, weights)
        )
        
        return weights + delta
    
    def sovina_rule(self,
                    weights: np.ndarray,
                    pre_activity: np.ndarray,
                    post_activity: np.ndarray,
                    target_activity: float = 0.5) -> np.ndarray:
        """
        Sovina's rule: Hebbian learning with target activity.
        
        Δw = η × (pre × post - target × w)
        """
        delta = self.learning_rate * (
            np.outer(pre_activity, post_activity) -
            target_activity * weights
        )
        
        return weights + delta
    
    def compute_correlation(self,
                           patterns: List[np.ndarray]) -> np.ndarray:
        """Compute correlation matrix from patterns."""
        n_patterns = len(patterns)
        pattern_dim = len(patterns[0])
        
        correlation = np.zeros((pattern_dim, pattern_dim))
        
        for pattern in patterns:
            correlation += np.outer(pattern, pattern)
        
        return correlation / n_patterns


class HebbianNetwork:
    """
    Network implementing Hebbian learning.
    """
    
    def __init__(self, n_inputs: int,
                 n_outputs: int,
                 config: HebbianConfig = None):
        self.n_inputs = n_inputs
        self.n_outputs = n_outputs
        
        self.hebbian = HebbianLearning(config)
        
        # Initialize weights
        self.weights = np.random.randn(n_outputs, n_inputs) * 0.1
    
    def forward(self, inputs: np.ndarray) -> np.ndarray:
        """Forward pass."""
        return np.dot(self.weights, inputs)
    
    def train(self,
             inputs: np.ndarray,
             targets: np.ndarray = None,
             n_epochs: int = 10) -> None:
        """Train network using Hebbian learning."""
        for epoch in range(n_epochs):
            for i in range(len(inputs)):
                input_vec = inputs[i]
                
                if targets is not None:
                    # Supervised Hebbian
                    target = targets[i]
                    weight_change = self.hebbian.learning_rate * \
                                    np.outer(target, input_vec)
                    self.weights += weight_change
                else:
                    # Unsupervised Hebbian
                    output = self.forward(input_vec)
                    self.weights = self.hebbian.update_weights(
                        self.weights, input_vec, output
                    )
    
    def compute_accuracy(self,
                        inputs: np.ndarray,
                        targets: np.ndarray) -> float:
        """Compute classification accuracy."""
        correct = 0
        
        for i in range(len(inputs)):
            output = self.forward(inputs[i])
            predicted = np.argmax(output)
            actual = np.argmax(targets[i]) if len(targets[i].shape) > 1 else targets[i]
            
            if predicted == actual:
                correct += 1
        
        return correct / len(inputs)


class HebbianExperiment:
    """
    Experiments for validating Hebbian learning.
    """
    
    def __init__(self):
        self.results = {}
    
    def simple_pattern_experiment(self):
        """Test Hebbian learning on simple patterns."""
        # Create simple patterns
        patterns = [
            np.array([1, 1, 0, 0]),
            np.array([0, 0, 1, 1]),
        ]
        
        # Initialize network
        network = HebbianNetwork(n_inputs=4, n_outputs=4)
        
        # Train
        network.train(patterns, n_epochs=100)
        
        # Test
        for pattern in patterns:
            output = network.forward(pattern)
            print(f"Pattern {pattern}: Output = {output}")
        
        return {'weights': network.weights}
    
    def convergence_experiment(self):
        """Test convergence of Hebbian learning."""
        # Generate random patterns
        np.random.seed(42)
        patterns = [np.random.randn(10) for _ in range(20)]
        
        # Initialize
        weights = np.random.randn(10, 10) * 0.1
        
        # Track convergence
        weight_changes = []
        
        for epoch in range(100):
            old_weights = weights.copy()
            
            for pattern in patterns:
                weights = HebbianLearning().update_weights(
                    weights, pattern, pattern
                )
            
            change = np.linalg.norm(weights - old_weights)
            weight_changes.append(change)
        
        return {
            'initial_change': weight_changes[0],
            'final_change': weight_changes[-1],
            'converged': weight_changes[-1] < 0.01
        }


if __name__ == "__main__":
    experiment = HebbianExperiment()
    results = experiment.simple_pattern_experiment()
    print("Results:", results)
