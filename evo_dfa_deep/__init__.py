"""
Evo-DFA-Deep - Deep Direct Feedback Alignment

Phase 1 implementation of deep networks using feedback alignment.

## Components

- `DeepDFALayer`: Custom PyTorch layer with feedback alignment
- `DeepDFANetwork`: Multi-layer network (4-20 layers) support
- `DFAOptimizer`: Specialized optimizer for DFA networks
- `ScalabilityTester`: Benchmark deep DFA vs backprop

## Usage

```python
from evo_dfa_deep import DeepDFALayer, DeepDFANetwork, DFAOptimizer

# Create a 4-layer DFA network
network = DeepDFANetwork(
    layer_configs=[
        {'in': 10, 'out': 32, 'feedback': 16},
        {'in': 32, 'out': 32, 'feedback': 16},
        {'in': 32, 'out': 32, 'feedback': 16},
        {'in': 32, 'out': 5, 'feedback': 8}
    ]
)

# Train with DFA optimizer
optimizer = DFAOptimizer(network.parameters(), lr=0.01)
```

## Success Metrics

- 4-layer DFA: >90% of backprop performance
- 8-layer DFA: >80% of backprop performance
- 20-layer DFA: Converges (any accuracy)
- Memory usage 50% less than backprop
"""

__version__ = "1.0.0"
__author__ = "Evo-AI Team"

from .dfa_layer import DeepDFALayer
from .dfa_network import DeepDFANetwork, DFAClassifier
from .dfa_optimizer import (
    DFAOptimizer,
    LayerwiseDFAOptimizer,
    SparseDFAOptimizer,
    create_optimizer,
    EMAWeightTracker
)
from .scalability_tester import ScalabilityTester

__all__ = [
    # Layers
    'DeepDFALayer',
    
    # Networks
    'DeepDFANetwork',
    'DFAClassifier',
    
    # Optimizers
    'DFAOptimizer',
    'LayerwiseDFAOptimizer',
    'SparseDFAOptimizer',
    'create_optimizer',
    'EMAWeightTracker',
    
    # Testing
    'ScalabilityTester'
]


def create_dfa_network(
    layer_sizes,
    activation='relu',
    dropout=0.0,
    batch_norm=True
):
    """
    Factory function to create a DFA network.
    
    Args:
        layer_sizes: List of layer dimensions [input, hidden1, hidden2, ..., output]
        activation: Activation function ('relu', 'tanh', 'sigmoid')
        dropout: Dropout rate
        batch_norm: Use batch normalization
    
    Returns:
        DeepDFANetwork instance
    """
    # Convert layer_sizes to layer_configs format
    layer_configs = []
    for i in range(len(layer_sizes) - 2):
        layer_configs.append({
            'in': layer_sizes[i],
            'out': layer_sizes[i + 1],
            'feedback': layer_sizes[i + 1] // 2  # feedback = half hidden size
        })
    # Output layer
    layer_configs.append({
        'in': layer_sizes[-2],
        'out': layer_sizes[-1],
        'feedback': layer_sizes[-1]
    })
    
    return DeepDFANetwork(
        layer_configs=layer_configs,
        activation=activation,
        dropout=dropout,
        use_batch_norm=batch_norm
    )


if __name__ == "__main__":
    print(f"Evo-DFA-Deep v{__version__}")
    print("\nQuick Example:")
    print("-" * 40)
    
    import torch
    
    # Create network using factory
    net = create_dfa_network([784, 512, 256, 10])
    print(f"Network: {[784, 512, 256, 10]}")
    print(f"Parameters: {sum(p.numel() for p in net.parameters()):,}")
    
    # Forward pass
    x = torch.randn(8, 784)
    output = net(x)['output']
    print(f"Input: {x.shape} -> Output: {output.shape}")
    
    print("\n✅ Evo-DFA-Deep ready!")
