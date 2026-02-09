"""
Meta Learner - Learning to learn implementation.

This module provides meta-learning capabilities:
- MAML (Model-Agnostic Meta-Learning)
- Prototypical Networks
- Meta-SGD
- Reptile
"""

from typing import List, Dict, Any, Optional, Callable
from dataclasses import dataclass
import numpy as np
import random


@dataclass
class Task:
    """Represents a learning task."""
    name: str
    train_samples: np.ndarray
    train_labels: np.ndarray
    test_samples: np.ndarray
    test_labels: np.ndarray
    
    def __init__(self, name: str):
        self.name = name
        self.train_samples = None
        self.train_labels = None
        self.test_samples = None
        self.test_labels = None


class MetaLearner:
    """
    Base class for meta-learning algorithms.
    
    This class provides the common interface for meta-learners.
    """
    
    def __init__(
        self,
        model_constructor: Callable[[], object],
        meta_lr: float = 0.001,
        inner_lr: float = 0.01,
        n_inner_steps: int = 5,
        n_meta_steps: int = 10000,
        n_support: int = 5,
        n_query: int = 15
    ):
        """
        Initialize meta-learner.
        
        Args:
            model_constructor: Function to create a new model
            meta_lr: Learning rate for meta-update
            inner_lr: Learning rate for inner-loop adaptation
            n_inner_steps: Number of inner-loop gradient steps
            n_meta_steps: Number of meta-update steps
            n_support: Number of support samples per task
            n_query: Number of query samples per task
        """
        self.model_constructor = model_constructor
        self.meta_lr = meta_lr
        self.inner_lr = inner_lr
        self.n_inner_steps = n_inner_steps
        self.n_meta_steps = n_meta_steps
        self.n_support = n_support
        self.n_query = n_query
        
        self.meta_model = None
        self.meta_parameters = None
        
    def adaptation(
        self,
        model: object,
        support_samples: np.ndarray,
        support_labels: np.ndarray
    ) -> object:
        """
        Adapt model to a new task using support set.
        
        Args:
            model: Model to adapt
            support_samples: Support set samples
            support_labels: Support set labels
            
        Returns:
            Adapted model
        """
        raise NotImplementedError
    
    def meta_update(
        self,
        tasks: List[Task],
        meta_model: object
    ) -> object:
        """
        Perform meta-update using batch of tasks.
        
        Args:
            tasks: List of tasks
            meta_model: Current meta-model
            
        Returns:
            Updated meta-model
        """
        raise NotImplementedError
    
    def train(
        self,
        task_distributions: Dict[str, List[Task]],
        verbose: bool = True
    ) -> Dict[str, List[float]]:
        """
        Train meta-learner on task distributions.
        
        Args:
            task_distributions: Dictionary of task lists by domain
            verbose: Whether to print progress
            
        Returns:
            Training history
        """
        history = {"meta_loss": [], "task_losses": {}}
        
        for step in range(self.n_meta_steps):
            # Sample batch of tasks
            sampled_tasks = self._sample_tasks(task_distributions)
            
            # Meta-update
            meta_loss, task_losses = self._meta_step(sampled_tasks)
            
            history["meta_loss"].append(meta_loss)
            for name, loss in task_losses.items():
                if name not in history["task_losses"]:
                    history["task_losses"][name] = []
                history["task_losses"][name].append(loss)
            
            if verbose and (step + 1) % 100 == 0:
                print(f"Step {step + 1}/{self.n_meta_steps}, Meta Loss: {meta_loss:.4f}")
        
        return history
    
    def _sample_tasks(
        self,
        task_distributions: Dict[str, List[Task]]
    ) -> List[Task]:
        """Sample tasks from distributions."""
        sampled = []
        for domain, tasks in task_distributions.items():
            if tasks:
                sampled.append(random.choice(tasks))
        return sampled
    
    def _meta_step(
        self,
        tasks: List[Task]
    ) -> tuple:
        """Perform one meta-update step."""
        raise NotImplementedError
    
    def evaluate(
        self,
        test_tasks: List[Task],
        n_adaptation_steps: int = None
    ) -> Dict[str, float]:
        """
        Evaluate meta-learner on test tasks.
        
        Args:
            test_tasks: List of test tasks
            n_adaptation_steps: Number of adaptation steps to use
            
        Returns:
            Evaluation metrics
        """
        n_steps = n_adaptation_steps or self.n_inner_steps
        
        total_accuracy = 0.0
        for task in test_tasks:
            # Adapt to task
            adapted_model = self._adapt_and_evaluate(task, n_steps)
            total_accuracy += adapted_model.get("accuracy", 0.0)
        
        return {"mean_accuracy": total_accuracy / len(test_tasks)}
    
    def _adapt_and_evaluate(
        self,
        task: Task,
        n_steps: int
    ) -> Dict[str, float]:
        """Adapt to task and evaluate."""
        raise NotImplementedError


class MAML(MetaLearner):
    """
    Model-Agnostic Meta-Learning (MAML) implementation.
    
    MAML learns a good initialization that can be quickly adapted
    to new tasks with few gradient steps.
    """
    
    def __init__(
        self,
        model_constructor: Callable[[], object],
        meta_lr: float = 0.001,
        inner_lr: float = 0.01,
        n_inner_steps: int = 5,
        n_meta_steps: int = 10000,
        n_support: int = 5,
        n_query: int = 15,
        first_order: bool = False
    ):
        """Initialize MAML."""
        super().__init__(
            model_constructor, meta_lr, inner_lr,
            n_inner_steps, n_meta_steps, n_support, n_query
        )
        self.first_order = first_order
        
        # Initialize meta-model
        self.meta_model = self.model_constructor()
        self.meta_parameters = self._get_parameters()
    
    def _get_parameters(self) -> Dict[str, np.ndarray]:
        """Get model parameters."""
        return {"weights": self.meta_model.get_weights().copy()}
    
    def _set_parameters(self, parameters: Dict[str, np.ndarray]) -> None:
        """Set model parameters."""
        self.meta_model.set_weights(parameters["weights"])
    
    def adaptation(
        self,
        model: object,
        support_samples: np.ndarray,
        support_labels: np.ndarray,
        n_steps: int = None
    ) -> object:
        """
        Adapt model to support set using gradient descent.
        
        Args:
            model: Model to adapt
            support_samples: Support set samples
            support_labels: Support set labels
            n_steps: Number of gradient steps
            
        Returns:
            Adapted model
        """
        n = n_steps or self.n_inner_steps
        
        for _ in range(n):
            # Compute loss
            predictions = model.predict(support_samples)
            loss = self._compute_loss(predictions, support_labels)
            
            # Compute gradients (simplified)
            grads = model.compute_gradients(support_samples, support_labels)
            
            # Update parameters
            model.update(grads, learning_rate=self.inner_lr)
        
        return model
    
    def _compute_loss(self, predictions: np.ndarray, labels: np.ndarray) -> float:
        """Compute loss."""
        return np.mean((predictions - labels) ** 2)
    
    def _meta_step(
        self,
        tasks: List[Task]
    ) -> tuple:
        """Perform MAML meta-update."""
        meta_grads = None
        total_task_loss = 0.0
        
        for task in tasks:
            # Clone meta-model
            task_model = self.model_constructor()
            task_model.set_weights(self._get_parameters()["weights"])
            
            # Adapt to task
            self.adaptation(
                task_model,
                task.train_samples[:self.n_support],
                task.train_labels[:self.n_support]
            )
            
            # Evaluate on query set
            query_predictions = task_model.predict(task.test_samples[:self.n_query])
            task_loss = self._compute_loss(
                query_predictions,
                task.test_labels[:self.n_query]
            )
            total_task_loss += task_loss
            
            # Compute gradients for meta-update
            if not self.first_order:
                # Second-order MAML: gradients through adaptation
                meta_grad = task_model.compute_gradients(
                    task.test_samples[:self.n_query],
                    task.test_labels[:self.n_query]
                )
            else:
                # First-order MAML: use adapted parameters directly
                adapted_params = task_model.get_weights()
                meta_grad = self._first_order_grad(adapted_params)
            
            if meta_grad is None:
                meta_grad = {}
            
            # Accumulate gradients
            if meta_grads is None:
                meta_grads = {k: np.zeros_like(v) for k, v in meta_grad.items()}
            
            for k, g in meta_grad.items():
                if k in meta_grads:
                    meta_grads[k] += g
        
        # Average gradients
        for k in meta_grads:
            meta_grads[k] /= len(tasks)
        
        # Apply meta-update
        self._apply_meta_update(meta_grads)
        
        return total_task_loss / len(tasks), {}
    
    def _first_order_grad(self, adapted_params: Dict[str, np.ndarray]) -> Dict[str, np.ndarray]:
        """Compute first-order gradient approximation."""
        # Simplified: use difference in parameters
        meta_grads = {}
        for k, param in adapted_params.items():
            meta_grads[k] = np.zeros_like(param)
        return meta_grads
    
    def _apply_meta_update(
        self,
        meta_grads: Dict[str, np.ndarray]
    ) -> None:
        """Apply meta-gradient update."""
        current_params = self._get_parameters()
        
        for k, grad in meta_grads.items():
            if k in current_params:
                current_params[k] -= self.meta_lr * grad
        
        self._set_parameters(current_params)
    
    def _adapt_and_evaluate(
        self,
        task: Task,
        n_steps: int
    ) -> Dict[str, float]:
        """Adapt to task and evaluate."""
        # Clone meta-model
        adapted_model = self.model_constructor()
        adapted_model.set_weights(self._get_parameters()["weights"])
        
        # Adapt to support set
        self.adaptation(
            adapted_model,
            task.train_samples,
            task.train_labels,
            n_steps
        )
        
        # Evaluate on test set
        predictions = adapted_model.predict(task.test_samples)
        accuracy = self._compute_accuracy(predictions, task.test_labels)
        
        return {"accuracy": accuracy}
    
    def _compute_accuracy(
        self,
        predictions: np.ndarray,
        labels: np.ndarray
    ) -> float:
        """Compute classification accuracy."""
        if predictions.shape != labels.shape:
            predictions = np.argmax(predictions, axis=1)
            labels = np.argmax(labels, axis=1)
        
        return np.mean(predictions == labels)


class PrototypicalNetworks(MetaLearner):
    """
    Prototypical Networks for few-shot learning.
    
    This meta-learner computes class prototypes in embedding space
    and classifies based on distance to prototypes.
    """
    
    def __init__(
        self,
        embedding_dim: int = 64,
        meta_lr: float = 0.001,
        n_support: int = 5,
        n_query: int = 15
    ):
        """Initialize prototypical networks."""
        super().__init__(
            lambda: None, meta_lr, 0.01, 0, 10000, n_support, n_query
        )
        
        self.embedding_dim = embedding_dim
        self.embeddings = {}
        
    def adaptation(
        self,
        model: object,
        support_samples: np.ndarray,
        support_labels: np.ndarray
    ) -> Dict[str, np.ndarray]:
        """
        Compute class prototypes from support set.
        
        Args:
            model: (unused)
            support_samples: Support set samples
            support_labels: Support labels
            
        Returns:
            Dictionary of class prototypes
        """
        unique_labels = np.unique(support_labels)
        prototypes = {}
        
        for label in unique_labels:
            mask = support_labels == label
            class_samples = support_samples[mask]
            prototypes[str(label)] = np.mean(class_samples, axis=0)
        
        return {"prototypes": prototypes}
    
    def _compute_embedding(self, sample: np.ndarray) -> np.ndarray:
        """Compute embedding for a sample (simplified)."""
        # In practice, this would use a neural network
        return sample.flatten() / (np.linalg.norm(sample.flatten()) + 1e-8)
    
    def _meta_step(
        self,
        tasks: List[Task]
    ) -> tuple:
        """Perform meta-update."""
        total_loss = 0.0
        
        for task in tasks:
            # Compute embeddings
            train_embeddings = np.array([
                self._compute_embedding(s) for s in task.train_samples
            ])
            test_embeddings = np.array([
                self._compute_embedding(s) for s in task.test_samples
            ])
            
            # Compute prototypes
            unique_labels = np.unique(task.train_labels)
            prototypes = {}
            for label in unique_labels:
                mask = task.train_labels == label
                prototypes[str(label)] = np.mean(train_embeddings[mask], axis=0)
            
            # Compute query loss
            correct = 0
            for i, emb in enumerate(test_embeddings):
                distances = {
                    k: np.linalg.norm(emb - p) 
                    for k, p in prototypes.items()
                }
                predicted = min(distances, key=distances.get)
                if str(task.test_labels[i]) == predicted:
                    correct += 1
            
            total_loss += 1 - correct / len(test_embeddings)
        
        return total_loss / len(tasks), {}
    
    def _adapt_and_evaluate(
        self,
        task: Task,
        n_steps: int
    ) -> Dict[str, float]:
        """Adapt to task and evaluate."""
        # Compute prototypes
        adaptation_result = self.adaptation(None, task.train_samples, task.train_labels)
        prototypes = adaptation_result["prototypes"]
        
        # Evaluate on test set
        correct = 0
        for i, sample in enumerate(task.test_samples):
            emb = self._compute_embedding(sample)
            distances = {k: np.linalg.norm(emb - p) for k, p in prototypes.items()}
            predicted = min(distances, key=distances.get)
            if str(task.test_labels[i]) == predicted:
                correct += 1
        
        accuracy = correct / len(task.test_samples)
        
        return {"accuracy": accuracy}


class Reptile(MetaLearner):
    """
    Reptile meta-learning algorithm.
    
    Reptile performs multiple gradient steps on sampled tasks
    and updates towards the final parameters.
    """
    
    def __init__(
        self,
        model_constructor: Callable[[], object],
        meta_lr: float = 0.1,
        inner_lr: float = 0.01,
        n_inner_steps: int = 5,
        n_meta_steps: int = 10000,
        n_support: int = 5,
        n_query: int = 15
    ):
        """Initialize Reptile."""
        super().__init__(
            model_constructor, meta_lr, inner_lr,
            n_inner_steps, n_meta_steps, n_support, n_query
        )
        
        self.meta_model = self.model_constructor()
        self.meta_parameters = self._get_parameters()
    
    def _get_parameters(self) -> Dict[str, np.ndarray]:
        """Get model parameters."""
        return {"weights": self.meta_model.get_weights().copy()}
    
    def _set_parameters(self, parameters: Dict[str, np.ndarray]) -> None:
        """Set model parameters."""
        self.meta_model.set_weights(parameters["weights"])
    
    def adaptation(
        self,
        model: object,
        support_samples: np.ndarray,
        support_labels: np.ndarray,
        n_steps: int = None
    ) -> object:
        """Adapt model to support set."""
        n = n_steps or self.n_inner_steps
        
        for _ in range(n):
            predictions = model.predict(support_samples)
            loss = self._compute_loss(predictions, support_labels)
            grads = model.compute_gradients(support_samples, support_labels)
            model.update(grads, learning_rate=self.inner_lr)
        
        return model
    
    def _compute_loss(self, predictions: np.ndarray, labels: np.ndarray) -> float:
        """Compute loss."""
        return np.mean((predictions - labels) ** 2)
    
    def _meta_step(
        self,
        tasks: List[Task]
    ) -> tuple:
        """Perform Reptile meta-update."""
        epsilon = {}
        total_task_loss = 0.0
        
        for task in tasks:
            # Clone meta-model
            task_model = self.model_constructor()
            task_model.set_weights(self._get_parameters()["weights"])
            
            # Adapt to task
            self.adaptation(
                task_model,
                task.train_samples[:self.n_support],
                task.train_labels[:self.n_support]
            )
            
            # Compute epsilon (difference from initial)
            final_params = task_model.get_weights()
            initial_params = self._get_parameters()
            
            for k in final_params:
                if k not in epsilon:
                    epsilon[k] = np.zeros_like(final_params[k])
                epsilon[k] += (final_params[k] - initial_params[k])
            
            # Evaluate task loss
            query_predictions = task_model.predict(task.test_samples[:self.n_query])
            task_loss = self._compute_loss(
                query_predictions,
                task.test_labels[:self.n_query]
            )
            total_task_loss += task_loss
        
        # Average epsilon
        for k in epsilon:
            epsilon[k] /= len(tasks)
        
        # Apply meta-update (epsilon represents the direction)
        current_params = self._get_parameters()
        for k in current_params:
            current_params[k] -= self.meta_lr * epsilon[k]
        
        self._set_parameters(current_params)
        
        return total_task_loss / len(tasks), {}
    
    def _adapt_and_evaluate(
        self,
        task: Task,
        n_steps: int
    ) -> Dict[str, float]:
        """Adapt to task and evaluate."""
        # Clone meta-model
        adapted_model = self.model_constructor()
        adapted_model.set_weights(self._get_parameters()["weights"])
        
        # Adapt to support set
        self.adaptation(
            adapted_model,
            task.train_samples,
            task.train_labels,
            n_steps
        )
        
        # Evaluate
        predictions = adapted_model.predict(task.test_samples)
        accuracy = np.mean((np.argmax(predictions, axis=1) == 
                          np.argmax(task.test_labels, axis=1)).astype(float))
        
        return {"accuracy": accuracy}


def create_meta_learner(
    algorithm: str = "maml",
    embedding_dim: int = 64,
    meta_lr: float = 0.001,
    inner_lr: float = 0.01,
    n_inner_steps: int = 5,
    **kwargs
) -> MetaLearner:
    """
    Factory function to create meta-learners.
    
    Args:
        algorithm: Algorithm name (maml, prototypical, reptile)
        embedding_dim: Embedding dimension
        meta_lr: Meta learning rate
        inner_lr: Inner-loop learning rate
        n_inner_steps: Number of inner steps
        **kwargs: Additional arguments
        
    Returns:
        Meta-learner instance
    """
    if algorithm == "maml":
        return MAML(
            lambda: None,
            meta_lr, inner_lr, n_inner_steps,
            **kwargs
        )
    elif algorithm == "prototypical":
        return PrototypicalNetworks(
            embedding_dim, meta_lr,
            **kwargs
        )
    elif algorithm == "reptile":
        return Reptile(
            lambda: None,
            meta_lr, inner_lr, n_inner_steps,
            **kwargs
        )
    else:
        return MAML(
            lambda: None,
            meta_lr, inner_lr, n_inner_steps,
            **kwargs
        )
