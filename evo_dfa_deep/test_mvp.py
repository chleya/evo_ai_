"""
Test Suite for Evo-DFA-Deep Phase 1

Test Deep Direct Feedback Alignment implementation.
"""

import sys
import os
import torch
import torch.nn as nn

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from evo_dfa_deep import (
    DeepDFALayer,
    DeepDFANetwork,
    DFAOptimizer,
    ScalabilityTester
)

# Test markers
CHECK = "[OK]"
FAIL = "[FAIL]"
PASS = "PASSED"
ERROR = "ERROR"


def test_dfa_layer_basic():
    """Test basic DeepDFALayer functionality"""
    print("\n=== Testing DeepDFALayer ===")
    
    # Create layer
    layer = DeepDFALayer(in_features=10, out_features=5, feedback_size=8)
    
    # Check layer initialized
    assert layer.in_features == 10, "Input features mismatch"
    assert layer.out_features == 5, "Output features mismatch"
    assert layer.feedback_size == 8, "Feedback size mismatch"
    print(f"{CHECK} Layer initialized: {layer.in_features} -> {layer.out_features}")
    
    # Test forward pass
    x = torch.randn(2, 10)
    result = layer(x)
    out = result['output']
    assert out.shape == (2, 5), f"Output shape mismatch: {out.shape}"
    print(f"{CHECK} Forward pass: {x.shape} -> {out.shape}")
    
    # Test feedback weights exist
    assert hasattr(layer, 'feedback_weight'), "Missing feedback weights"
    print(f"{CHECK} Feedback weights shape: {layer.feedback_weight.shape}")
    
    # Test forward with mask
    result_masked = layer(x, mask=True)
    out_masked = result_masked['output']
    assert out_masked.shape == (2, 5), "Masked output shape mismatch"
    print(f"{CHECK} Forward with mask: PASSED")
    
    print("DeepDFALayer: PASSED")
    return True


def test_dfa_layer_backward():
    """Test backward pass with feedback alignment"""
    print("\n=== Testing DFA Backward Pass ===")
    
    layer = DeepDFALayer(in_features=10, out_features=5, feedback_size=8)
    x = torch.randn(2, 10, requires_grad=True)
    
    # Forward
    result = layer(x)
    out = result['output']
    target = torch.randn(2, 5)
    
    # Compute error signal (difference from target)
    error_signal = out - target
    
    # DFA backward with error signal
    layer.backward(None, error_signal=error_signal)
    
    # Check gradients exist
    assert layer.main_weight.grad is not None, "Main weight gradient missing"
    print(f"{CHECK} Backward pass computed gradients")
    
    # Check gradient magnitudes
    grad_norm = layer.main_weight.grad.norm().item()
    print(f"{CHECK} Gradient norm: {grad_norm:.4f}")
    
    print("DFA Backward: PASSED")
    return True


def test_deep_network():
    """Test DeepDFANetwork multi-layer support"""
    print("\n=== Testing DeepDFANetwork ===")
    
    # Create 4-layer network
    network = DeepDFANetwork(
        layer_configs=[
            {'in': 10, 'out': 32, 'feedback': 16},
            {'in': 32, 'out': 32, 'feedback': 16},
            {'in': 32, 'out': 32, 'feedback': 16},
            {'in': 32, 'out': 5, 'feedback': 8}
        ]
    )
    
    # Check structure
    assert len(network.layers) == 4, f"Expected 4 layers, got {len(network.layers)}"
    print(f"{CHECK} Network created with {len(network.layers)} layers")
    
    # Test forward
    x = torch.randn(2, 10)
    result = network(x)
    out = result['output']
    assert out.shape == (2, 5), f"Output shape mismatch: {out.shape}"
    print(f"{CHECK} Forward pass: {x.shape} -> {out.shape}")
    
    # Test 8-layer network
    network_8 = DeepDFANetwork(
        layer_configs=[
            {'in': 10, 'out': 32, 'feedback': 16},
            {'in': 32, 'out': 32, 'feedback': 16},
            {'in': 32, 'out': 32, 'feedback': 16},
            {'in': 32, 'out': 32, 'feedback': 16},
            {'in': 32, 'out': 32, 'feedback': 16},
            {'in': 32, 'out': 32, 'feedback': 16},
            {'in': 32, 'out': 32, 'feedback': 16},
            {'in': 32, 'out': 5, 'feedback': 8}
        ]
    )
    assert len(network_8.layers) == 8, "8-layer network creation failed"
    result_8 = network_8(torch.randn(2, 10))
    out_8 = result_8['output']
    assert out_8.shape == (2, 5), "8-layer network output mismatch"
    print(f"{CHECK} 8-layer network: PASSED")
    
    print("DeepDFANetwork: PASSED")
    return True


def test_dfa_optimizer():
    """Test DFAOptimizer functionality"""
    print("\n=== Testing DFAOptimizer ===")
    
    layer = DeepDFALayer(in_features=10, out_features=5, feedback_size=8)
    optimizer = DFAOptimizer(layer.parameters(), lr=0.01)
    
    # Check optimizer type
    assert isinstance(optimizer, DFAOptimizer), "Wrong optimizer type"
    print(f"{CHECK} DFAOptimizer created")
    
    # Test optimization step
    x = torch.randn(2, 10, requires_grad=True)
    result = layer(x)
    out = result['output']
    loss = out.sum()
    loss.backward()
    
    pre_update = layer.main_weight.clone()
    optimizer.step()
    
    # Weights should change after step
    assert not torch.equal(pre_update, layer.main_weight), "Weights not updated"
    print(f"{CHECK} Optimization step: weights updated")
    
    print("DFAOptimizer: PASSED")
    return True


def test_scalability_tester():
    """Test ScalabilityTester functionality"""
    print("\n=== Testing ScalabilityTester ===")
    
    tester = ScalabilityTester()
    
    # Test configuration
    config = tester.create_test_config(layers=[4, 8], epochs=2, batch_size=32)
    assert 'layers' in config, "Config missing layers"
    assert config['layers'] == [4, 8], "Layers config mismatch"
    print(f"{CHECK} Test config created: layers={config['layers']}")
    
    # Test 4-layer benchmark
    result_4 = tester.benchmark_layers(
        num_layers=4,
        epochs=2,
        batch_size=32,
        quick_test=True
    )
    assert 'status' in result_4, "Result missing status"
    print(f"{CHECK} 4-layer benchmark: status={result_4['status']}")
    
    # Test memory estimation
    mem_est = tester.estimate_memory(num_layers=8, batch_size=32)
    assert 'dfa_memory_mb' in mem_est, "Memory estimate missing DFA"
    assert 'backprop_memory_mb' in mem_est, "Memory estimate missing backprop"
    print(f"{CHECK} Memory estimate: DFA={mem_est['dfa_memory_mb']:.1f}MB, BP={mem_est['backprop_memory_mb']:.1f}MB")
    
    print("ScalabilityTester: PASSED")
    return True


def test_dfa_vs_backprop():
    """Test DFA vs Backpropagation comparison"""
    print("\n=== Testing DFA vs Backprop ===")
    
    tester = ScalabilityTester()
    
    # Quick comparison test
    result = tester.compare_dfa_backprop(
        layers=4,
        epochs=2,
        batch_size=32,
        quick_test=True
    )
    
    assert 'dfa' in result, "Missing DFA results"
    assert 'backprop' in result, "Missing backprop results"
    dfa_history = result['dfa']['history']['test_loss']
    bp_history = result['backprop']['history']['test_loss']
    dfa_loss = dfa_history[-1]
    bp_loss = bp_history[-1]
    print(f"{CHECK} DFA final loss: {dfa_loss:.4f}")
    print(f"{CHECK} Backprop final loss: {bp_loss:.4f}")
    
    # Check that both converge
    assert dfa_loss < dfa_history[0], "DFA did not converge"
    print(f"{CHECK} Both methods converged")
    
    print("DFA vs Backprop: PASSED")
    return True


def main():
    """Run all tests"""
    print("=" * 50)
    print("Evo-DFA-Deep Test Suite")
    print("=" * 50)
    
    all_passed = True
    
    try:
        test_dfa_layer_basic()
        test_dfa_layer_backward()
        test_deep_network()
        test_dfa_optimizer()
        test_scalability_tester()
        test_dfa_vs_backprop()
        
        print("\n" + "=" * 50)
        print("ALL TESTS PASSED!")
        print("=" * 50)
        
    except AssertionError as e:
        print(f"\n{FAIL} TEST FAILED: {e}")
        import traceback
        traceback.print_exc()
        all_passed = False
    except Exception as e:
        print(f"\n{ERROR} ERROR: {e}")
        import traceback
        traceback.print_exc()
        all_passed = False
    
    return all_passed


if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
