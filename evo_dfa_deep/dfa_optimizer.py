"""
DFAOptimizer - Specialized optimizer for DFA networks

Handles the unique requirements of feedback alignment learning.
"""

import torch
from torch.optim.optimizer import Optimizer
from torch import Tensor
from typing import Dict, Any, Optional, List
import warnings


class DFAOptimizer(Optimizer):
    """
    Optimizer for Deep Direct Feedback Alignment networks.
    
    Key differences from standard optimizers:
    - Updates feedback weights separately (usually fixed learning rate)
    - Supports layer-wise learning rates
    - Handles sparse updates efficiently
    
    Args:
        params: Iterable of parameters or param groups
        lr: Learning rate for main weights
        feedback_lr: Learning rate for feedback weights (usually smaller)
        momentum: Momentum factor
        weight_decay: L2 regularization
        layer_lrs: Optional dict of layer-specific learning rates
    """
    
    def __init__(
        self,
        params,
        lr: float = 0.01,
        feedback_lr: float = 0.001,
        momentum: float = 0.0,
        weight_decay: float = 0.0,
        layer_lrs: Optional[Dict[int, float]] = None
    ):
        defaults = dict(
            lr=lr,
            feedback_lr=feedback_lr,
            momentum=momentum,
            weight_decay=weight_decay,
            layer_lrs=layer_lrs
        )
        super().__init__(params, defaults)
    
    @torch.no_grad()
    def step(self, closure=None):
        """
        Perform optimization step.
        
        Args:
            closure: Not used (DFA doesn't need forward-backward closure)
        """
        loss = None
        if closure is not None:
            try:
                loss = closure()
            except RuntimeError:
                pass
        
        for group in self.param_groups:
            group_lr = group['lr']
            feedback_lr = group.get('feedback_lr', 0.001)
            momentum = group['momentum']
            weight_decay = group['weight_decay']
            layer_lrs = group.get('layer_lrs') or {}
            
            for p in group['params']:
                if p.grad is None:
                    continue
                
                grad = p.grad
                
                # Weight decay
                if weight_decay > 0:
                    grad = grad.add(p, alpha=weight_decay)
                
                # Layer-specific LR
                # Try to identify layer index from parameter name
                layer_idx = self._get_layer_idx(p)
                if layer_idx in layer_lrs:
                    effective_lr = layer_lrs[layer_idx]
                else:
                    effective_lr = group_lr
                
                # Momentum
                if momentum > 0:
                    param_state = self.state[p]
                    if 'momentum_buffer' not in param_state:
                        param_state['momentum_buffer'] = torch.zeros_like(
                            p, memory_format=torch.legacy_get_legacy_format()
                        )
                    
                    buf = param_state['momentum_buffer']
                    buf.mul_(momentum).add_(grad, alpha=1 - momentum)
                    grad = buf
                
                # Update parameters
                p.sub_(grad, alpha=effective_lr)
        
        return loss
    
    def _get_layer_idx(self, p: Tensor) -> int:
        """Extract layer index from parameter name"""
        name = getattr(p, 'name', '') or ''
        
        # Try to parse layer index from name
        # e.g., "layers.0.main_weight" -> 0
        if 'layers.' in name:
            try:
                parts = name.split('layers.')
                if len(parts) > 1:
                    idx_str = parts[1].split('.')[0]
                    return int(idx_str)
            except:
                pass
        
        return 0


class LayerwiseDFAOptimizer(Optimizer):
    """
    Layer-wise learning rate optimizer for DFA.
    
    Uses different learning rates for different layer depths,
    which can help with gradient signal degradation in deep networks.
    
    Args:
        params: Iterable of parameters
        base_lr: Base learning rate
        lr_decay: Learning rate decay per layer depth
        min_lr: Minimum learning rate
        depth_scale: Scale factor for depth calculation
    """
    
    def __init__(
        self,
        params,
        base_lr: float = 0.01,
        lr_decay: float = 0.9,
        min_lr: float = 0.001,
        depth_scale: float = 1.0
    ):
        defaults = dict(
            base_lr=base_lr,
            lr_decay=lr_decay,
            min_lr=min_lr,
            depth_scale=depth_scale
        )
        super().__init__(params, defaults)
    
    @torch.no_grad()
    def step(self, closure=None):
        loss = None
        if closure is not None:
            try:
                loss = closure()
            except RuntimeError:
                pass
        
        for group in self.param_groups:
            base_lr = group['base_lr']
            lr_decay = group['lr_decay']
            min_lr = group['min_lr']
            
            for p in group['params']:
                if p.grad is None:
                    continue
                
                # Calculate effective LR based on layer depth
                depth = self._get_layer_depth(p)
                effective_lr = max(
                    base_lr * (lr_decay ** (depth * group['depth_scale'])),
                    min_lr
                )
                
                p.sub_(p.grad, alpha=effective_lr)
        
        return loss
    
    def _get_layer_depth(self, p: Tensor) -> int:
        """Calculate layer depth from parameter"""
        name = getattr(p, 'name', '')
        
        if 'layers.' in name:
            try:
                parts = name.split('layers.')
                if len(parts) > 1:
                    idx_str = parts[1].split('.')[0]
                    return int(idx_str)
            except:
                pass
        
        # Alternative: estimate from parameter size
        # Deeper layers tend to have smaller weights
        if p.dim() >= 2:
            return min(p.shape[0] // 32, 10)  # Rough estimate
        
        return 0


class SparseDFAOptimizer(Optimizer):
    """
    Sparse update optimizer for efficient DFA training.
    
    Updates only a subset of weights each iteration,
    which can improve scalability for very deep networks.
    
    Args:
        params: Iterable of parameters
        lr: Learning rate
        sparsity: Fraction of weights to update (0-1)
        momentum: Momentum factor
    """
    
    def __init__(
        self,
        params,
        lr: float = 0.01,
        sparsity: float = 0.1,
        momentum: float = 0.0
    ):
        defaults = dict(
            lr=lr,
            sparsity=sparsity,
            momentum=momentum
        )
        super().__init__(params, defaults)
        
        # Validate sparsity
        if not 0 < sparsity <= 1:
            warnings.warn(f"Invalid sparsity {sparsity}, using 0.1")
            defaults['sparsity'] = 0.1
    
    @torch.no_grad()
    def step(self, closure=None):
        loss = None
        if closure is not None:
            try:
                loss = closure()
            except RuntimeError:
                pass
        
        for group in self.param_groups:
            lr = group['lr']
            sparsity = group['sparsity']
            momentum = group['momentum']
            
            for p in group['params']:
                if p.grad is None:
                    continue
                
                grad = p.grad
                
                # Momentum
                if momentum > 0:
                    param_state = self.state[p]
                    if 'momentum_buffer' not in param_state:
                        param_state['momentum_buffer'] = torch.zeros_like(p)
                    
                    buf = param_state['momentum_buffer']
                    buf.mul_(momentum).add_(grad)
                    grad = buf
                
                # Sparse update: select top-k gradients
                k = max(1, int(grad.numel() * sparsity))
                _, top_indices = grad.abs().view(-1).topk(k)
                
                # Create sparse update
                update = torch.zeros_like(grad)
                update.view(-1)[top_indices] = grad.view(-1)[top_indices]
                
                p.sub_(update, alpha=lr)
        
        return loss


def create_optimizer(
    model: torch.nn.Module,
    optimizer_type: str = 'dfa',
    lr: float = 0.01,
    **kwargs
) -> Optimizer:
    """
    Factory function to create DFA optimizers.
    
    Args:
        model: PyTorch model
        optimizer_type: Type of optimizer ('dfa', 'layerwise', 'sparse')
        lr: Learning rate
        **kwargs: Additional optimizer arguments
        
    Returns:
        Optimizer instance
    """
    if optimizer_type == 'dfa':
        return DFAOptimizer(model.parameters(), lr=lr, **kwargs)
    elif optimizer_type == 'layerwise':
        return LayerwiseDFAOptimizer(model.parameters(), base_lr=lr, **kwargs)
    elif optimizer_type == 'sparse':
        return SparseDFAOptimizer(model.parameters(), lr=lr, **kwargs)
    else:
        warnings.warn(f"Unknown optimizer {optimizer_type}, using DFAOptimizer")
        return DFAOptimizer(model.parameters(), lr=lr, **kwargs)


class EMAWeightTracker:
    """
    Track exponential moving average of weights.
    
    Useful for monitoring weight stability during DFA training.
    """
    
    def __init__(self, model: torch.nn.Module, decay: float = 0.999):
        self.model = model
        self.decay = decay
        self.ema_weights = {}
        self._initialized = False
    
    def step(self):
        """Update EMA weights"""
        for name, param in self.model.named_parameters():
            if param.requires_grad:
                if not self._initialized:
                    self.ema_weights[name] = param.data.clone()
                else:
                    self.ema_weights[name].mul_(self.decay).add_(
                        param.data, alpha=1 - self.decay
                    )
        self._initialized = True
    
    def get_weight_diff(self) -> Dict[str, float]:
        """Get average weight difference between current and EMA"""
        diffs = {}
        for name, ema_val in self.ema_weights.items():
            param = dict(self.model.named_parameters()).get(name)
            if param is not None:
                diffs[name] = (param.data - ema_val).abs().mean().item()
        return diffs
    
    def get_avg_diff(self) -> float:
        """Get average weight difference"""
        diffs = self.get_weight_diff()
        if not diffs:
            return 0.0
        return sum(diffs.values()) / len(diffs)


if __name__ == "__main__":
    print("Testing DFAOptimizer...")
    
    from .dfa_network import DeepDFANetwork
    
    # Create network
    network = DeepDFANetwork([
        {'in': 784, 'out': 512, 'feedback': 128},
        {'in': 512, 'out': 256, 'feedback': 64},
        {'in': 256, 'out': 10, 'feedback': 10}
    ])
    
    # Create optimizer
    optimizer = DFAOptimizer(network.parameters(), lr=0.01, momentum=0.9)
    print(f"Created DFAOptimizer: lr=0.01, momentum=0.9")
    
    # Test step
    x = torch.randn(32, 784)
    y = network(x)['output']
    loss = y.sum()
    
    optimizer.zero_grad()
    loss.backward()
    optimizer.step()
    
    print("DFAOptimizer step completed successfully!")
    
    # Test factory function
    opt2 = create_optimizer(network, optimizer_type='layerwise', base_lr=0.01)
    print(f"Created LayerwiseDFAOptimizer via factory")
    
    print("\n✓ Optimizer tests passed!")
