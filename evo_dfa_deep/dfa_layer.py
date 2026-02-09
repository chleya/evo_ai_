"""
DeepDFALayer - Deep Direct Feedback Alignment Layer

Implements feedback alignment for deep neural networks.
"""

import torch
import torch.nn as nn
import torch.nn.functional as F
from torch import Tensor
from typing import Optional, Dict, Any


class DeepDFALayer(nn.Module):
    """
    A PyTorch layer using Direct Feedback Alignment.
    
    Uses random feedback weights for error signal propagation,
    enabling biologically plausible deep learning.
    
    Args:
        in_features: Number of input features
        out_features: Number of output features
        feedback_size: Size of feedback signal (smaller = more compression)
        dropout: Dropout probability (default: 0.0)
        batch_norm: Use batch normalization (default: False)
    """
    
    def __init__(
        self,
        in_features: int,
        out_features: int,
        feedback_size: int = 16,
        dropout: float = 0.0,
        batch_norm: bool = False
    ):
        super().__init__()
        
        self.in_features = in_features
        self.out_features = out_features
        self.feedback_size = feedback_size
        
        # Main forward weights
        self.main_weight = nn.Parameter(torch.randn(out_features, in_features) * 0.1)
        self.bias = nn.Parameter(torch.zeros(out_features))
        
        # Feedback weights (fixed random, not learned)
        if feedback_size > 0:
            self.feedback_weight = nn.Parameter(
                torch.randn(feedback_size, out_features) * 0.1,
                requires_grad=False
            )
        else:
            self.register_buffer('feedback_weight', None)
        
        # Optional batch norm
        self.batch_norm = nn.BatchNorm1d(out_features) if batch_norm else None
        self.dropout = nn.Dropout(dropout) if dropout > 0 else None
        
        # Sparsity mask for masked forward pass
        self.register_buffer('mask', None)
        
        self._init_mask()
    
    def _init_mask(self):
        """Initialize sparsity mask"""
        if self.mask is None or self.mask.shape != self.main_weight.shape:
            self.mask = torch.ones_like(self.main_weight)
    
    def forward(
        self,
        x: Tensor,
        error_signal: Optional[Tensor] = None,
        mask: bool = False
    ) -> Dict[str, Tensor]:
        """
        Forward pass with optional DFA error propagation.
        
        Args:
            x: Input tensor (batch, in_features)
            error_signal: Error from output layer (for DFA)
            mask: Use sparsity mask
            
        Returns:
            Dict with 'output' and optionally 'error'
        """
        result = {}
        
        # Store input for backward
        self.last_input = x.detach()
        self.last_input.requires_grad_(True)
        
        # Apply mask if requested
        weight = self.main_weight
        if mask and self.mask is not None:
            weight = weight * self.mask
        
        # Linear transformation
        out = F.linear(x, weight, self.bias)
        
        # Apply batch norm
        if self.batch_norm is not None:
            out = self.batch_norm(out)
        
        # Apply activation (placeholder - no activation here, let user add)
        # This allows flexibility for different activations
        
        # Apply dropout
        if self.dropout is not None:
            out = self.dropout(out)
        
        result['output'] = out
        
        # Compute error signal for DFA if provided
        if error_signal is not None:
            if self.feedback_size > 0:
                # Project error to feedback space
                projected_error = F.linear(
                    error_signal,
                    self.feedback_weight.t()  # Transpose for proper projection
                )
                result['error'] = projected_error
            else:
                result['error'] = error_signal
        
        return result
    
    def backward(
        self,
        loss: Tensor,
        error_signal: Optional[Tensor] = None
    ) -> Optional[Tensor]:
        """
        Backward pass using feedback alignment.
        
        For DFA, we use the error signal directly instead of
        propagating gradients through the network.
        
        Args:
            loss: Scalar loss tensor (used for standard autograd)
            error_signal: External error signal from output layer (for DFA)
            
        Returns:
            Error signal for previous layer
        """
        if error_signal is not None:
            # DFA: Use the provided error signal directly
            # This bypasses gradient computation through the network
            grad_output = error_signal
        else:
            # Fallback: use autograd
            grad_output = torch.autograd.grad(
                loss,
                self.last_input,
                create_graph=True,
                retain_graph=True,
                allow_unused=True
            )[0]
        
        # Compute gradient w.r.t. weights using the error signal
        if self.last_input is not None and grad_output is not None:
            self.main_weight.grad = torch.mm(
                grad_output.t(),
                self.last_input.detach()
            ) / max(grad_output.size(0), 1)
        
        if self.bias is not None:
            self.bias.grad = grad_output.sum(dim=0) if grad_output is not None else None
        
        # Compute error for previous layer using feedback weights
        if self.feedback_size > 0 and grad_output is not None and grad_output.numel() > 0:
            error = F.linear(
                grad_output,
                self.feedback_weight
            )
        else:
            error = grad_output
        
        return error
    
    def get_config(self) -> Dict[str, Any]:
        """Get layer configuration"""
        return {
            'in_features': self.in_features,
            'out_features': self.out_features,
            'feedback_size': self.feedback_size,
            'dropout': self.dropout.p if self.dropout else 0.0,
            'batch_norm': self.batch_norm is not None,
            'weight_shape': self.main_weight.shape,
            'num_parameters': self.main_weight.numel() + (self.bias.numel() if self.bias else 0)
        }
    
    def extra_repr(self) -> str:
        return f"in_features={self.in_features}, out_features={self.out_features}, feedback_size={self.feedback_size}"
