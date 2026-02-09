"""
Meta-Learning Module

Implements meta-learning for rapid adaptation.
"""

import numpy as np
from typing import List, Dict, Optional, Tuple
from dataclasses import dataclass
from abc import ABC, abstractmethod


@dataclass
class MetaConfig:
    """Configuration for meta-learning."""
    meta_lr: float = 0.001
    task_lr: float = 0.01
    n_shots: int = 5
    n_queries: int = 10


class MAML:
    """
    Model-Agnostic Meta-Learning (MAML).
    
    Learns to learn by finding good initialization.
    """
    
    def __init__(self,
                 model_dim: int,
                 config: MetaConfig = None):
        self.model_dim = model_dim
        self.config = config or MetaConfig()
        
        self.meta_lr = self.config.meta_lr
        self.task_lr = self.config.task_lr
        
        # Meta-initialized parameters
        self.theta = np.random.randn(model_dim) * 0.01
    
    def inner_update(self,
                     theta: np.ndarray,
                     gradients: np.ndarray) -> np.ndarray:
        """Inner loop gradient update."""
        return theta - self.task_lr * gradients
    
    def compute_adaptation(self,
                          theta: np.ndarray,
                          support_set: List[Tuple[np.ndarray, np.ndarray]]
                          ) -> np.ndarray:
        """Adapt to a new task using support set."""
        adapted_theta = theta.copy()
        
        for x, y in support_set:
            # Forward pass
            predictions = np.tanh(np.dot(adapted_theta, x))
            
            # Compute loss
            loss = np.mean((predictions - y) ** 2)
            
            # Compute gradient
            grad = 2 * (predictions - y) * x / len(x)
            
            # Update
            adapted_theta = self.inner_update(adapted_theta, grad)
        
        return adapted_theta
    
    def meta_update(self,
                   theta: np.ndarray,
                   adapted_thetas: List[np.ndarray],
                   query_sets: List[List[Tuple[np.ndarray, np.ndarray]]]
                   ) -> np.ndarray:
        """Meta-update using query set performance."""
        meta_grad = np.zeros_like(theta)
        
        for i, adapted_theta in enumerate(adapted_thetas):
            query_set = query_sets[i]
            
            for x, y in query_set:
                predictions = np.tanh(np.dot(adapted_theta, x))
                loss = np.mean((predictions - y) ** 2)
                
                # Gradient w.r.t. initial theta
                grad = 2 * (predictions - y) * x / len(x)
                meta_grad += grad
        
        meta_grad /= len(adapted_thetas)
        
        # Meta-update
        new_theta = theta - self.meta_lr * meta_grad
        
        return new_theta
    
    def train(self,
             tasks: List,
             n_epochs: int = 100,
             batch_size: int = 5) -> Dict:
        """Train MAML on tasks."""
        history = {'meta_loss': []}
        
        for epoch in range(n_epochs):
            # Sample batch of tasks
            task_batch = np.random.choice(tasks, batch_size)
            
            # Adaptation
            adapted_thetas = []
            query_sets = []
            
            for task in task_batch:
                support, query = task.get_support_query(
                    n_support=self.config.n_shots,
                    n_query=self.config.n_queries
                )
                
                adapted = self.compute_adaptation(self.theta, support)
                adapted_thetas.append(adapted)
                query_sets.append(query)
            
            # Meta-update
            self.theta = self.meta_update(self.theta, adapted_thetas, query_sets)
            
            # Record
            history['meta_loss'].append(0.0)  # Simplified
        
        return history


class PrototypicalNetworks:
    """
    Prototypical Networks for few-shot learning.
    """
    
    def __init__(self,
                 embedding_dim: int,
                 config: MetaConfig = None):
        self.embedding_dim = embedding_dim
        self.config = config or MetaConfig()
        
        # Learnable embedding function (simplified)
        self.weights = np.random.randn(embedding_dim, 28 * 28) * 0.01
    
    def embed(self, x: np.ndarray) -> np.ndarray:
        """Embed input into representation space."""
        return np.tanh(np.dot(self.weights, x.flatten()))
    
    def compute_prototypes(self,
                          support_set: List[Tuple[np.ndarray, int]],
                          n_classes: int) -> np.ndarray:
        """Compute class prototypes from support set."""
        prototypes = np.zeros((n_classes, self.embedding_dim))
        counts = np.zeros(n_classes)
        
        for x, y in support_set:
            embedding = self.embed(x)
            prototypes[y] += embedding
            counts[y] += 1
        
        # Average
        for c in range(n_classes):
            if counts[c] > 0:
                prototypes[c] /= counts[c]
        
        return prototypes
    
    def classify(self,
                query: np.ndarray,
                prototypes: np.ndarray) -> int:
        """Classify query based on prototypes."""
        embedding = self.embed(query)
        
        # Compute distances
        distances = np.linalg.norm(prototypes - embedding, axis=1)
        
        # Nearest prototype
        return np.argmin(distances)
    
    def train(self,
             tasks: List,
             n_epochs: int = 100) -> Dict:
        """Train on few-shot tasks."""
        history = {'accuracy': []}
        
        for epoch in range(n_epochs):
            total_correct = 0
            total_samples = 0
            
            for task in tasks:
                support, query = task.get_support_query(
                    n_support=self.config.n_shots,
                    n_query=self.config.n_queries
                )
                
                n_classes = task.n_classes
                prototypes = self.compute_prototypes(support, n_classes)
                
                for x, y in query:
                    pred = self.classify(x, prototypes)
                    if pred == y:
                        total_correct += 1
                    total_samples += 1
            
            history['accuracy'].append(total_correct / total_samples)
        
        return history


class MetaLearning:
    """
    Meta-learning manager combining multiple methods.
    """
    
    def __init__(self, model_dim: int):
        self.model_dim = model_dim
        
        self.maml = MAML(model_dim)
        self.prototypical = PrototypicalNetworks(64)
    
    def meta_train(self,
                   tasks: List,
                   method: str = "maml",
                   n_epochs: int = 100) -> Dict:
        """Meta-train using specified method."""
        if method == "maml":
            return self.maml.train(tasks, n_epochs)
        elif method == "prototypical":
            return self.prototypical.train(tasks, n_epochs)
        else:
            return self.maml.train(tasks, n_epochs)
    
    def adapt_and_evaluate(self,
                          task,
                          n_adaptation_steps: int = 5) -> Dict:
        """Adapt to new task and evaluate."""
        # Get support and query
        support, query = task.get_support_query(
            n_support=self.config.n_shots if hasattr(self, 'config') else 5,
            n_query=10
        )
        
        # Adapt
        adapted_theta = self.maml.compute_adaptation(self.maml.theta, support)
        
        # Evaluate
        correct = 0
        for x, y in query:
            prediction = np.tanh(np.dot(adapted_theta, x.flatten())) > 0
            if prediction == (y > 0):
                correct += 1
        
        return {
            'accuracy': correct / len(query)
        }
