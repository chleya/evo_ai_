"""
Neural Network - Basic neural network implementation.

This module provides a flexible neural network framework with:
- Multiple layer types
- Various activation functions
- Forward and backward propagation
- Optimizer integration
"""

from typing import List, Dict, Any, Optional, Callable
from dataclasses import dataclass
from enum import Enum
import numpy as np


class ActivationType(Enum):
    """Activation function types."""
    RELU = "relu"
    LEAKY_RELU = "leaky_relu"
    SIGMOID = "sigmoid"
    TANH = "tanh"
    SOFTMAX = "softmax"
    LINEAR = "linear"
    ELU = "elu"
    SWISH = "swish"


class LayerType(Enum):
    """Layer types."""
    DENSE = "dense"
    CONV1D = "conv1d"
    CONV2D = "conv2d"
    LSTM = "lstm"
    GRU = "gru"
    ATTENTION = "attention"
    POOLING = "pooling"
    BATCH_NORM = "batch_norm"
    DROPOUT = "dropout"
    RESIDUAL = "residual"


@dataclass
class Layer:
    """Represents a neural network layer."""
    name: str
    layer_type: LayerType
    input_size: int
    output_size: int
    params: Dict[str, Any] = None
    
    def __post_init__(self):
        if self.params is None:
            self.params = {}


class NeuralNetwork:
    """
    Flexible neural network implementation.
    
    This class provides a complete neural network framework:
    - Dense, convolutional, recurrent layers
    - Various activation functions
    - Forward and backward propagation
    - Gradient computation
    """
    
    def __init__(
        self,
        input_size: int,
        loss_function: str = "mse",
        optimizer: str = "adam",
        learning_rate: float = 0.001
    ):
        """
        Initialize the neural network.
        
        Args:
            input_size: Size of input layer
            loss_function: Loss function (mse, cross_entropy, etc.)
            optimizer: Optimizer (adam, sgd, rmsprop, etc.)
            learning_rate: Learning rate
        """
        self.input_size = input_size
        self.loss_function = loss_function
        self.optimizer_name = optimizer
        self.learning_rate = learning_rate
        
        self.layers: List[Dict[str, Any]] = []
        self.weights: List[np.ndarray] = []
        self.biases: List[np.ndarray] = []
        self.activations: List[str] = []
        
        self.optimizer_states: List[Dict[str, np.ndarray]] = []
        
        self.is_compiled = False
        
    def add_dense_layer(
        self,
        units: int,
        activation: str = "relu",
        use_bias: bool = True,
        kernel_initializer: str = "glorot_uniform"
    ) -> None:
        """
        Add a dense (fully connected) layer.
        
        Args:
            units: Number of output units
            activation: Activation function
            use_bias: Whether to include bias terms
            kernel_initializer: Weight initialization method
        """
        input_size = self.input_size if not self.weights else self.weights[-1].shape[1]
        
        # Initialize weights
        if kernel_initializer == "glorot_uniform":
            limit = np.sqrt(6 / (input_size + units))
            weights = np.random.uniform(-limit, limit, (input_size, units))
        elif kernel_initializer == "he_normal":
            weights = np.random.randn(input_size, units) * np.sqrt(2.0 / input_size)
        else:
            weights = np.random.randn(input_size, units) * 0.01
        
        biases = np.zeros(units) if use_bias else None
        
        self.weights.append(weights)
        self.biases.append(biases)
        self.activations.append(activation)
        
        self.layers.append({
            "type": "dense",
            "input_size": input_size,
            "output_size": units,
            "activation": activation,
            "use_bias": use_bias
        })
    
    def add_conv1d_layer(
        self,
        filters: int,
        kernel_size: int,
        strides: int = 1,
        activation: str = "relu",
        padding: str = "valid"
    ) -> None:
        """Add a 1D convolutional layer."""
        self.layers.append({
            "type": "conv1d",
            "filters": filters,
            "kernel_size": kernel_size,
            "strides": strides,
            "activation": activation,
            "padding": padding
        })
    
    def add_lstm_layer(
        self,
        units: int,
        return_sequences: bool = False,
        activation: str = "tanh"
    ) -> None:
        """Add an LSTM layer."""
        input_size = self.input_size if not self.weights else self.weights[-1].shape[1]
        
        # Initialize LSTM weights
        W = np.random.randn(4 * units, input_size + units) * 0.01
        U = np.random.randn(4 * units, units) * 0.01
        b = np.zeros(4 * units)
        
        self.weights.append(W)
        self.biases.append(b)
        self.activations.append(activation)
        
        self.layers.append({
            "type": "lstm",
            "units": units,
            "return_sequences": return_sequences,
            "activation": activation,
            "input_size": input_size
        })
    
    def add_dropout_layer(self, rate: float) -> None:
        """Add a dropout layer."""
        self.layers.append({
            "type": "dropout",
            "rate": rate
        })
    
    def add_batch_norm_layer(self) -> None:
        """Add a batch normalization layer."""
        self.layers.append({
            "type": "batch_norm",
            "epsilon": 1e-5
        })
    
    def compile(self) -> None:
        """Compile the network for training."""
        # Initialize optimizer states
        self.optimizer_states = []
        for i, w in enumerate(self.weights):
            self.optimizer_states.append({
                "m": np.zeros_like(w),
                "v": np.zeros_like(w),
                "t": 0
            })
        
        self.is_compiled = True
    
    def forward(self, x: np.ndarray, training: bool = False) -> np.ndarray:
        """
        Forward pass through the network.
        
        Args:
            x: Input data
            training: Whether in training mode
            
        Returns:
            Network output
        """
        self.activations_cache = []
        self.input_cache = x.copy()
        
        current = x
        
        for i, layer in enumerate(self.layers):
            layer_type = layer["type"]
            
            if layer_type == "dense":
                current = self._dense_forward(current, i, training)
            elif layer_type == "dropout":
                if training:
                    current = self._dropout_forward(current, layer["rate"])
            elif layer_type == "batch_norm":
                current = self._batch_norm_forward(current, training)
            elif layer_type == "lstm":
                current = self._lstm_forward(current, i, training)
        
        return current
    
    def _dense_forward(
        self,
        x: np.ndarray,
        layer_idx: int,
        training: bool
    ) -> np.ndarray:
        """Forward pass for dense layer."""
        z = np.dot(x, self.weights[layer_idx])
        if self.biases[layer_idx] is not None:
            z += self.biases[layer_idx]
        
        activation = self.activations[layer_idx]
        a = self._apply_activation(z, activation)
        
        self.activations_cache.append((z, a))
        return a
    
    def _apply_activation(
        self,
        z: np.ndarray,
        activation: str
    ) -> np.ndarray:
        """Apply activation function."""
        if activation == "relu":
            return np.maximum(0, z)
        elif activation == "leaky_relu":
            return np.where(z > 0, z, 0.01 * z)
        elif activation == "sigmoid":
            return 1 / (1 + np.exp(-np.clip(z, -500, 500)))
        elif activation == "tanh":
            return np.tanh(z)
        elif activation == "softmax":
            exp_z = np.exp(z - np.max(z, axis=-1, keepdims=True))
            return exp_z / np.sum(exp_z, axis=-1, keepdims=True)
        elif activation == "elu":
            return np.where(z >= 0, z, np.exp(z) - 1)
        elif activation == "swish":
            return z / (1 + np.exp(-z))
        else:
            return z
    
    def _dropout_forward(self, x: np.ndarray, rate: float) -> np.ndarray:
        """Forward pass for dropout layer."""
        mask = np.random.random(x.shape) > rate
        return mask * x / (1 - rate)
    
    def _batch_norm_forward(
        self,
        x: np.ndarray,
        training: bool
    ) -> np.ndarray:
        """Forward pass for batch normalization."""
        if not hasattr(self, "_bn_params"):
            self._bn_params = {
                "gamma": np.ones(x.shape[-1]),
                "beta": np.zeros(x.shape[-1]),
                "running_mean": np.zeros(x.shape[-1]),
                "running_var": np.ones(x.shape[-1]),
                "epsilon": 1e-5
            }
        
        gamma = self._bn_params["gamma"]
        beta = self._bn_params["beta"]
        
        if training:
            mean = np.mean(x, axis=0)
            variance = np.var(x, axis=0)
            
            # Update running statistics
            self._bn_params["running_mean"] = 0.9 * self._bn_params["running_mean"] + 0.1 * mean
            self._bn_params["running_var"] = 0.9 * self._bn_params["running_var"] + 0.1 * variance
            
            x_norm = (x - mean) / np.sqrt(variance + self._bn_params["epsilon"])
        else:
            x_norm = (x - self._bn_params["running_mean"]) / np.sqrt(
                self._bn_params["running_var"] + self._bn_params["epsilon"]
            )
        
        return gamma * x_norm + beta
    
    def _lstm_forward(
        self,
        x: np.ndarray,
        layer_idx: int,
        training: bool
    ) -> np.ndarray:
        """Forward pass for LSTM layer."""
        # Simplified LSTM implementation
        units = self.weights[layer_idx].shape[1] // 4
        
        h_prev = np.zeros((x.shape[0], units))
        c_prev = np.zeros((x.shape[0], units))
        
        outputs = []
        
        for t in range(x.shape[1]):
            x_t = x[:, t, :]
            
            # Combine inputs
            combined = np.hstack([h_prev, x_t])
            
            # LSTM gates
            W = self.weights[layer_idx]
            b = self.biases[layer_idx] if self.biases[layer_idx] is not None else np.zeros(4 * units)
            
            gates = np.dot(combined, W.T) + b
            i = self._sigmoid(gates[:, :units])
            f = self._sigmoid(gates[:, units:2*units])
            o = self._sigmoid(gates[:, 2*units:3*units])
            g = np.tanh(gates[:, 3*units:])
            
            # Cell state
            c = f * c_prev + i * g
            
            # Hidden state
            h = o * np.tanh(c)
            
            outputs.append(h)
            h_prev, c_prev = h, c
        
        return np.stack(outputs, axis=1)
    
    def _sigmoid(self, x: np.ndarray) -> np.ndarray:
        """Sigmoid activation."""
        return 1 / (1 + np.exp(-np.clip(x, -500, 500)))
    
    def backward(self, grad_output: np.ndarray) -> np.ndarray:
        """
        Backward pass through the network.
        
        Args:
            grad_output: Gradient of loss with respect to output
            
        Returns:
            Gradient with respect to input
        """
        grad = grad_output
        
        for i in reversed(range(len(self.layers))):
            layer = self.layers[i]
            layer_type = layer["type"]
            
            if layer_type == "dense":
                grad = self._dense_backward(grad, i)
            elif layer_type == "dropout":
                grad = self._dropout_backward(grad)
            elif layer_type == "batch_norm":
                grad = self._batch_norm_backward(grad)
            elif layer_type == "lstm":
                grad = self._lstm_backward(grad, i)
        
        return grad
    
    def _dense_backward(self, grad: np.ndarray, layer_idx: int) -> np.ndarray:
        """Backward pass for dense layer."""
        z, a = self.activations_cache[layer_idx]
        
        # Gradient of activation
        if self.activations[layer_idx] == "relu":
            grad_activation = np.where(z > 0, 1, 0)
        elif self.activations[layer_idx] == "sigmoid":
            grad_activation = a * (1 - a)
        elif self.activations[layer_idx] == "tanh":
            grad_activation = 1 - a ** 2
        else:
            grad_activation = np.ones_like(z)
        
        grad_z = grad * grad_activation
        
        # Gradients
        grad_weights = np.dot(self.activations_cache[layer_idx - 1][1].T if layer_idx > 0 
                             else self.input_cache.T, grad_z)
        grad_biases = np.sum(grad_z, axis=0) if self.biases[layer_idx] is not None else None
        grad_input = np.dot(grad_z, self.weights[layer_idx].T)
        
        # Update weights
        self._update_weights(layer_idx, grad_weights, grad_biases)
        
        return grad_input
    
    def _update_weights(
        self,
        layer_idx: int,
        grad_weights: np.ndarray,
        grad_biases: np.ndarray
    ) -> None:
        """Update weights using the configured optimizer."""
        if self.optimizer_name == "sgd":
            self.weights[layer_idx] -= self.learning_rate * grad_weights
            if self.biases[layer_idx] is not None:
                self.biases[layer_idx] -= self.learning_rate * grad_biases
        
        elif self.optimizer_name == "adam":
            self._adam_update(layer_idx, grad_weights, grad_biases)
        
        elif self.optimizer_name == "rmsprop":
            self._rmsprop_update(layer_idx, grad_weights, grad_biases)
    
    def _adam_update(
        self,
        layer_idx: int,
        grad_weights: np.ndarray,
        grad_biases: np.ndarray,
        beta1: float = 0.9,
        beta2: float = 0.999,
        epsilon: float = 1e-8
    ) -> None:
        """Adam weight update."""
        state = self.optimizer_states[layer_idx]
        state["t"] += 1
        
        # Update momentum
        state["m"] = beta1 * state["m"] + (1 - beta1) * grad_weights
        state["v"] = beta2 * state["v"] + (1 - beta2) * (grad_weights ** 2)
        
        # Bias correction
        m_hat = state["m"] / (1 - beta1 ** state["t"])
        v_hat = state["v"] / (1 - beta2 ** state["t"])
        
        # Update weights
        self.weights[layer_idx] -= self.learning_rate * m_hat / (np.sqrt(v_hat) + epsilon)
        
        if self.biases[layer_idx] is not None:
            state["m_b"] = beta1 * state.get("m_b", np.zeros_like(grad_biases)) + (1 - beta1) * grad_biases
            state["v_b"] = beta2 * state.get("v_b", np.zeros_like(grad_biases)) + (1 - beta2) * (grad_biases ** 2)
            
            m_b_hat = state["m_b"] / (1 - beta1 ** state["t"])
            v_b_hat = state["v_b"] / (1 - beta2 ** state["t"])
            
            self.biases[layer_idx] -= self.learning_rate * m_b_hat / (np.sqrt(v_b_hat) + epsilon)
    
    def _rmsprop_update(
        self,
        layer_idx: int,
        grad_weights: np.ndarray,
        grad_biases: np.ndarray,
        decay: float = 0.99,
        epsilon: float = 1e-8
    ) -> None:
        """RMSprop weight update."""
        state = self.optimizer_states[layer_idx]
        
        state["v"] = decay * state.get("v", np.zeros_like(grad_weights)) + (1 - decay) * (grad_weights ** 2)
        self.weights[layer_idx] -= self.learning_rate * grad_weights / (np.sqrt(state["v"]) + epsilon)
        
        if self.biases[layer_idx] is not None:
            state["v_b"] = decay * state.get("v_b", np.zeros_like(grad_biases)) + (1 - decay) * (grad_biases ** 2)
            self.biases[layer_idx] -= self.learning_rate * grad_biases / (np.sqrt(state["v_b"]) + epsilon)
    
    def _dropout_backward(self, grad: np.ndarray) -> np.ndarray:
        """Backward pass for dropout layer."""
        return grad  # Simplified
    
    def _batch_norm_backward(self, grad: np.ndarray) -> np.ndarray:
        """Backward pass for batch normalization."""
        return grad  # Simplified
    
    def _lstm_backward(self, grad: np.ndarray, layer_idx: int) -> np.ndarray:
        """Backward pass for LSTM layer."""
        return grad  # Simplified
    
    def compute_loss(self, y_pred: np.ndarray, y_true: np.ndarray) -> float:
        """
        Compute loss between predictions and targets.
        
        Args:
            y_pred: Predictions
            y_true: True values
            
        Returns:
            Loss value
        """
        if self.loss_function == "mse":
            return np.mean((y_pred - y_true) ** 2)
        elif self.loss_function == "cross_entropy":
            # Clip for numerical stability
            y_pred = np.clip(y_pred, 1e-10, 1 - 1e-10)
            return -np.mean(y_true * np.log(y_pred) + (1 - y_true) * np.log(1 - y_pred))
        elif self.loss_function == "categorical_cross_entropy":
            y_pred = np.clip(y_pred, 1e-10, 1)
            return -np.mean(y_true * np.log(y_pred))
        else:
            return np.mean((y_pred - y_true) ** 2)
    
    def compute_loss_gradient(
        self,
        y_pred: np.ndarray,
        y_true: np.ndarray
    ) -> np.ndarray:
        """
        Compute gradient of loss with respect to predictions.
        
        Args:
            y_pred: Predictions
            y_true: True values
            
        Returns:
            Gradient array
        """
        if self.loss_function == "mse":
            return 2 * (y_pred - y_true) / y_true.size
        elif self.loss_function == "cross_entropy":
            y_pred = np.clip(y_pred, 1e-10, 1 - 1e-10)
            return (y_pred - y_true) / y_true.size
        else:
            return 2 * (y_pred - y_true) / y_true.size
    
    def train_step(self, X: np.ndarray, y: np.ndarray) -> float:
        """
        Perform one training step.
        
        Args:
            X: Input data
            y: Target values
            
        Returns:
            Loss value
        """
        if not self.is_compiled:
            self.compile()
        
        # Forward pass
        y_pred = self.forward(X, training=True)
        
        # Compute loss
        loss = self.compute_loss(y_pred, y)
        
        # Backward pass
        grad = self.compute_loss_gradient(y_pred, y)
        self.backward(grad)
        
        return loss
    
    def fit(
        self,
        X: np.ndarray,
        y: np.ndarray,
        epochs: int = 100,
        batch_size: int = 32,
        validation_data: Optional[tuple] = None,
        verbose: int = 1
    ) -> Dict[str, List[float]]:
        """
        Train the network.
        
        Args:
            X: Training data
            y: Training labels
            epochs: Number of epochs
            batch_size: Batch size
            validation_data: Validation data tuple
            verbose: Verbosity level
            
        Returns:
            Training history
        """
        history = {
            "loss": [],
            "val_loss": [] if validation_data else None
        }
        
        n_samples = X.shape[0]
        n_batches = (n_samples + batch_size - 1) // batch_size
        
        for epoch in range(epochs):
            epoch_loss = 0.0
            
            # Shuffle data
            indices = np.random.permutation(n_samples)
            X_shuffled = X[indices]
            y_shuffled = y[indices]
            
            for batch in range(n_batches):
                start = batch * batch_size
                end = min(start + batch_size, n_samples)
                
                X_batch = X_shuffled[start:end]
                y_batch = y_shuffled[start:end]
                
                loss = self.train_step(X_batch, y_batch)
                epoch_loss += loss
            
            epoch_loss /= n_batches
            history["loss"].append(epoch_loss)
            
            if validation_data:
                val_pred = self.predict(validation_data[0])
                val_loss = self.compute_loss(val_pred, validation_data[1])
                history["val_loss"].append(val_loss)
            
            if verbose and (epoch + 1) % 10 == 0:
                msg = f"Epoch {epoch + 1}/{epochs}, Loss: {epoch_loss:.4f}"
                if validation_data:
                    msg += f", Val Loss: {history['val_loss'][-1]:.4f}"
                print(msg)
        
        return history
    
    def predict(self, X: np.ndarray) -> np.ndarray:
        """
        Make predictions.
        
        Args:
            X: Input data
            
        Returns:
            Predictions
        """
        return self.forward(X, training=False)
    
    def get_weights(self) -> List[np.ndarray]:
        """Get all weights."""
        return self.weights
    
    def set_weights(self, weights: List[np.ndarray]) -> None:
        """Set weights."""
        self.weights = weights
    
    def summary(self) -> str:
        """Get network summary."""
        summary = f"Neural Network (Input: {self.input_size})\n"
        summary += "-" * 40 + "\n"
        
        total_params = 0
        for i, layer in enumerate(self.layers):
            layer_type = layer["type"]
            if layer_type == "dense":
                params = layer["input_size"] * layer["output_size"]
                if layer.get("use_bias", True):
                    params += layer["output_size"]
                total_params += params
                summary += f"Dense {i+1}: {layer['input_size']} -> {layer['output_size']} ({params:,} params)\n"
        
        summary += "-" * 40 + "\n"
        summary += f"Total parameters: {total_params:,}\n"
        
        return summary
