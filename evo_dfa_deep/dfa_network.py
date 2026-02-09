"""
DeepDFANetwork - Multi-layer Direct Feedback Alignment Network

Supports configurable depth (4-20+ layers).
"""

import torch
import torch.nn as nn
import torch.nn.functional as F
from torch import Tensor
from typing import List, Dict, Any, Optional
from collections import OrderedDict

from .dfa_layer import DeepDFALayer


class DeepDFANetwork(nn.Module):
    """
    Multi-layer Deep Direct Feedback Alignment Network.
    
    Args:
        layer_configs: List of dicts with 'in', 'out', 'feedback' keys
        activation: Activation function name ('relu', 'tanh', 'sigmoid', 'leaky_relu')
        use_batch_norm: Use batch normalization in each layer
        dropout: Dropout probability
        output_activation: Activation for output layer ('none', 'softmax', 'sigmoid')
    """
    
    ACTIVATIONS = {
        'relu': nn.ReLU,
        'tanh': nn.Tanh,
        'sigmoid': nn.Sigmoid,
        'leaky_relu': nn.LeakyReLU,
        'elu': nn.ELU,
        'none': None
    }
    
    def __init__(
        self,
        layer_configs: List[Dict[str, int]],
        activation: str = 'relu',
        use_batch_norm: bool = False,
        dropout: float = 0.0,
        output_activation: str = 'none'
    ):
        super().__init__()
        
        self.layer_configs = layer_configs
        self.num_layers = len(layer_configs)
        
        # Validate configurations
        assert self.num_layers >= 2, "Need at least 2 layers"
        
        # Create activation function
        self.activation_fn = self.ACTIVATIONS.get(activation.lower(), nn.ReLU)()
        
        # Build layers
        self.layers = nn.ModuleList()
        self.activations = nn.ModuleList()
        
        for i, config in enumerate(layer_configs):
            is_last = (i == len(layer_configs) - 1)
            
            # DFA layer
            layer = DeepDFALayer(
                in_features=config['in'],
                out_features=config['out'],
                feedback_size=config.get('feedback', 16),
                dropout=dropout if not is_last else 0.0,
                batch_norm=use_batch_norm
            )
            self.layers.append(layer)
            
            # Activation (not on output layer unless specified)
            if not is_last or output_activation != 'none':
                if is_last and output_activation == 'softmax':
                    self.activations.append(nn.Softmax(dim=1))
                elif is_last and output_activation == 'sigmoid':
                    self.activations.append(nn.Sigmoid())
                else:
                    self.activations.append(self.activation_fn)
            else:
                self.activations.append(nn.Identity())
        
        # Store network info
        self.input_size = layer_configs[0]['in']
        self.output_size = layer_configs[-1]['out']
        self.total_params = sum(
            layer.main_weight.numel() + 
            (layer.bias.numel() if layer.bias is not None else 0)
            for layer in self.layers
        )
    
    def forward(
        self,
        x: Tensor,
        error_signal: Optional[Tensor] = None
    ) -> Dict[str, Tensor]:
        """
        Forward pass through the network.
        
        Args:
            x: Input tensor (batch, input_size)
            error_signal: Error signal for DFA (for output layer)
            
        Returns:
            Dict with 'output' and optionally 'error'
        """
        result = {}
        current_error = error_signal
        
        for i, (layer, activation) in enumerate(zip(self.layers, self.activations)):
            is_last = (i == len(self.layers) - 1)
            
            # Forward pass
            layer_result = layer(
                x,
                error_signal=current_error if not is_last else error_signal
            )
            x = layer_result['output']
            
            # Apply activation
            x = activation(x)
            
            # Get error for next iteration (from current layer's DFA)
            if 'error' in layer_result:
                current_error = layer_result['error']
        
        result['output'] = x
        
        # Return final error if needed
        if error_signal is not None:
            # Propagate error back through all layers
            result['error'] = current_error
        
        return result
    
    def get_layer_output(
        self,
        x: Tensor,
        layer_idx: int
    ) -> Tensor:
        """Get output of a specific layer"""
        assert 0 <= layer_idx < self.num_layers
        
        for i, (layer, activation) in enumerate(zip(self.layers, self.activations)):
            x = layer(x)['output']
            if i == layer_idx:
                return x
            x = activation(x)
        return x
    
    def compute_loss_and_backward(
        self,
        x: Tensor,
        target: Tensor,
        loss_fn: nn.Module = None
    ) -> Dict[str, Any]:
        """
        Compute loss and perform DFA backward pass.
        
        Args:
            x: Input tensor
            target: Target tensor
            loss_fn: Loss function (default: MSELoss)
            
        Returns:
            Dict with loss info
        """
        if loss_fn is None:
            loss_fn = nn.MSELoss()
        
        # Forward pass
        output = self(x)['output']
        
        # Compute loss
        loss = loss_fn(output, target)
        
        # DFA backward pass
        error_signal = None
        for i in range(self.num_layers - 1, -1, -1):
            layer = self.layers[i]
            
            # Get loss gradient w.r.t. layer output
            if i == self.num_layers - 1:
                # Output layer: gradient from loss
                grad = torch.autograd.grad(
                    loss,
                    layer.last_input,
                    create_graph=True,
                    retain_graph=True
                )[0]
            else:
                # Hidden layers: use DFA error from layer above
                grad = error_signal
            
            # Apply DFA backward
            error_signal = layer.backward(loss, error_signal=grad)
        
        return {
            'loss': loss.item(),
            'output': output,
            'target': target
        }
    
    def get_config(self) -> Dict[str, Any]:
        """Get network configuration"""
        return {
            'num_layers': self.num_layers,
            'input_size': self.input_size,
            'output_size': self.output_size,
            'total_parameters': self.total_params,
            'layer_configs': self.layer_configs,
            'architecture': 'DeepDFANetwork'
        }
    
    def summary(self) -> str:
        """Print network summary"""
        lines = [f"DeepDFANetwork ({self.num_layers} layers)"]
        lines.append(f"  Input: {self.input_size}, Output: {self.output_size}")
        lines.append(f"  Total parameters: {self.total_params:,}")
        lines.append("  Layers:")
        
        for i, (config, layer) in enumerate(zip(self.layer_configs, self.layers)):
            params = layer.main_weight.numel()
            lines.append(f"    {i}: {config['in']} -> {config['out']} [{params:,} params]")
        
        return '\n'.join(lines)


class DFAClassifier(DeepDFANetwork):
    """
    Classification-specific DFA network.
    
    Adds proper output layer and loss function.
    """
    
    def __init__(
        self,
        layer_configs: List[Dict[str, int]],
        num_classes: int,
        activation: str = 'relu',
        use_batch_norm: bool = False,
        dropout: float = 0.1
    ):
        # Add output layer to configs
        final_config = layer_configs.copy()
        final_config.append({
            'in': layer_configs[-1]['out'],
            'out': num_classes,
            'feedback': num_classes  # Feedback size = num_classes
        })
        
        super().__init__(
            layer_configs=final_config,
            activation=activation,
            use_batch_norm=use_batch_norm,
            dropout=dropout,
            output_activation='none'  # We use cross_entropy which includes softmax
        )
        
        self.num_classes = num_classes
    
    def training_step(
        self,
        x: Tensor,
        target: Tensor
    ) -> Dict[str, Any]:
        """
        Single training step for classification.
        
        Args:
            x: Input features
            target: Class labels
            
        Returns:
            Dict with loss and predictions
        """
        # Forward pass
        output = self(x)['output']
        
        # Compute cross-entropy loss
        loss = F.cross_entropy(output, target)
        
        # DFA backward
        self._dfa_backward(loss)
        
        # Get predictions
        predictions = output.argmax(dim=1)
        
        return {
            'loss': loss.item(),
            'predictions': predictions,
            'correct': (predictions == target).sum().item(),
            'total': target.size(0)
        }
    
    def _dfa_backward(self, loss: Tensor):
        """Custom DFA backward for classification"""
        error_signal = None
        num_layers = len(self.layers)
        
        for i in range(num_layers - 1, -1, -1):
            layer = self.layers[i]
            
            if i == num_layers - 1:
                # Output layer: use autograd
                grad = torch.autograd.grad(
                    loss,
                    layer.last_input,
                    create_graph=True,
                    retain_graph=True
                )[0]
            else:
                grad = error_signal
            
            error_signal = layer.backward(loss, error_signal=grad)
    
    def predict(self, x: Tensor) -> Tensor:
        """Get class predictions"""
        with torch.no_grad():
            output = self(x)['output']
            return output.argmax(dim=1)
    
    def predict_proba(self, x: Tensor) -> Tensor:
        """Get class probabilities"""
        with torch.no_grad():
            output = self(x)['output']
            return F.softmax(output, dim=1)
