"""
ScalabilityTester - Benchmark DFA vs Backpropagation

Tests deep network scalability and memory efficiency.
"""

import torch
import torch.nn as nn
import torch.optim as optim
import time
import json
import os
from typing import Dict, Any, List, Optional, Tuple
from datetime import datetime
import sys

from .dfa_layer import DeepDFALayer
from .dfa_network import DeepDFANetwork
from .dfa_optimizer import DFAOptimizer, create_optimizer


class ScalabilityTester:
    """
    Benchmark Deep Direct Feedback Alignment networks.
    
    Compares DFA against standard backpropagation for:
    - Training convergence
    - Memory usage
    - Scalability across depths (4, 8, 20 layers)
    """
    
    def __init__(self, results_dir: str = None):
        self.results_dir = results_dir or './results/scalability'
        os.makedirs(self.results_dir, exist_ok=True)
        
        # Default test configuration
        self.default_config = {
            'input_size': 10,
            'hidden_size': 32,
            'output_size': 2,
            'feedback_size': 8,
            'epochs': 10,
            'batch_size': 32,
            'lr': 0.01,
            'quick_test': False
        }
    
    def create_test_config(
        self,
        layers: List[int] = None,
        epochs: int = None,
        batch_size: int = None,
        **kwargs
    ) -> Dict[str, Any]:
        """Create test configuration"""
        config = self.default_config.copy()
        config.update(kwargs)
        
        if layers:
            config['layers'] = layers
        if epochs:
            config['epochs'] = epochs
        if batch_size:
            config['batch_size'] = batch_size
        
        return config
    
    def create_network(
        self,
        num_layers: int,
        input_size: int,
        hidden_size: int,
        output_size: int,
        feedback_size: int = 16
    ) -> Tuple[DeepDFANetwork, nn.Module]:
        """
        Create matched DFA and backprop networks.
        
        Returns:
            Tuple of (DFA_network, BP_network)
        """
        # Build layer configs for DFA
        layer_configs = []
        for i in range(num_layers - 1):
            layer_configs.append({
                'in': input_size if i == 0 else hidden_size,
                'out': hidden_size,
                'feedback': feedback_size
            })
        
        # Add output layer
        layer_configs.append({
            'in': hidden_size,
            'out': output_size,
            'feedback': output_size
        })
        
        # DFA Network
        dfa_network = DeepDFANetwork(
            layer_configs=layer_configs,
            activation='relu',
            dropout=0.0
        )
        
        # Equivalent Backprop Network (standard nn.Linear layers)
        bp_layers = []
        for i in range(num_layers - 1):
            bp_layers.append(
                ('linear_' + str(i), 
                 nn.Linear(
                     input_size if i == 0 else hidden_size,
                     hidden_size
                 ))
            )
            bp_layers.append(('relu_' + str(i), nn.ReLU()))
        
        # Output layer
        bp_layers.append(('output', nn.Linear(hidden_size, output_size)))
        
        bp_network = nn.Sequential(
            nn.ModuleDict([('layers', nn.ModuleDict(bp_layers))])
        )
        
        # Wrap for consistent interface
        class BPWrapper(nn.Module):
            def __init__(self, layers):
                super().__init__()
                self.net = nn.Sequential(
                    *([l[1] for l in layers])
                )
            
            def forward(self, x):
                return self.net(x)
            
            def parameters(self):
                return self.net.parameters()
        
        bp_network = BPWrapper(bp_layers)
        
        return dfa_network, bp_network
    
    def create_dataloader(
        self,
        input_size: int,
        output_size: int,
        num_samples: int = 1000,
        batch_size: int = 32,
        task: str = 'regression'
    ) -> Tuple[torch.utils.data.DataLoader, torch.utils.data.DataLoader]:
        """Create train and test dataloaders"""
        torch.manual_seed(42)
        
        # Generate synthetic data
        X = torch.randn(num_samples, input_size)
        
        if task == 'regression':
            # Simple regression task
            true_w = torch.randn(input_size, output_size) * 0.5
            y = X @ true_w + torch.randn(num_samples, output_size) * 0.1
        else:
            # Classification task
            y = torch.randint(0, output_size, (num_samples,))
        
        # Split
        split = int(0.8 * num_samples)
        X_train, X_test = X[:split], X[split:]
        y_train, y_test = y[:split], y[split:]
        
        # Create datasets
        train_dataset = torch.utils.data.TensorDataset(X_train, y_train)
        test_dataset = torch.utils.data.TensorDataset(X_test, y_test)
        
        train_loader = torch.utils.data.DataLoader(
            train_dataset, batch_size=batch_size, shuffle=True
        )
        test_loader = torch.utils.data.DataLoader(
            test_dataset, batch_size=batch_size
        )
        
        return train_loader, test_loader
    
    def benchmark_dfa(
        self,
        network: DeepDFANetwork,
        train_loader: torch.utils.data.DataLoader,
        test_loader: torch.utils.data.DataLoader,
        epochs: int = 10,
        lr: float = 0.01,
        verbose: bool = True
    ) -> Dict[str, Any]:
        """Train and benchmark DFA network"""
        optimizer = DFAOptimizer(network.parameters(), lr=lr)
        loss_fn = nn.MSELoss() if train_loader.dataset.tensors[1].dim() == 2 else nn.CrossEntropyLoss()
        
        history = {
            'train_loss': [],
            'test_loss': [],
            'epoch_times': []
        }
        
        start_time = time.time()
        
        for epoch in range(epochs):
            epoch_start = time.time()
            network.train()
            
            train_loss = 0.0
            for X_batch, y_batch in train_loader:
                X_batch.requires_grad_(True)
                
                # Forward
                output = network(X_batch)['output']
                
                # Compute loss
                loss = loss_fn(output, y_batch)
                
                # Backward
                optimizer.zero_grad()
                loss.backward()
                optimizer.step()
                
                train_loss += loss.item()
            
            train_loss /= len(train_loader)
            history['train_loss'].append(train_loss)
            
            # Test
            network.eval()
            test_loss = 0.0
            with torch.no_grad():
                for X_batch, y_batch in test_loader:
                    output = network(X_batch)['output']
                    loss = loss_fn(output, y_batch)
                    test_loss += loss.item()
            
            test_loss /= len(test_loader)
            history['test_loss'].append(test_loss)
            
            epoch_time = time.time() - epoch_start
            history['epoch_times'].append(epoch_time)
            
            if verbose and (epoch + 1) % 2 == 0:
                print(f"  DFA Epoch {epoch+1}/{epochs}: "
                      f"train={train_loss:.4f}, test={test_loss:.4f}, "
                      f"time={epoch_time:.2f}s")
        
        total_time = time.time() - start_time
        
        return {
            'final_train_loss': history['train_loss'][-1],
            'final_test_loss': history['test_loss'][-1],
            'converged': history['test_loss'][-1] < history['test_loss'][0] * 0.5,
            'total_time': total_time,
            'avg_epoch_time': sum(history['epoch_times']) / len(history['epoch_times']),
            'history': history
        }
    
    def benchmark_backprop(
        self,
        network: nn.Module,
        train_loader: torch.utils.data.DataLoader,
        test_loader: torch.utils.data.DataLoader,
        epochs: int = 10,
        lr: float = 0.01,
        verbose: bool = True
    ) -> Dict[str, Any]:
        """Train and benchmark backprop network"""
        optimizer = optim.Adam(network.parameters(), lr=lr)
        loss_fn = nn.MSELoss() if train_loader.dataset.tensors[1].dim() == 2 else nn.CrossEntropyLoss()
        
        history = {
            'train_loss': [],
            'test_loss': [],
            'epoch_times': []
        }
        
        start_time = time.time()
        
        for epoch in range(epochs):
            epoch_start = time.time()
            network.train()
            
            train_loss = 0.0
            for X_batch, y_batch in train_loader:
                # Forward
                output = network(X_batch)
                
                # Compute loss
                loss = loss_fn(output, y_batch)
                
                # Backward
                optimizer.zero_grad()
                loss.backward()
                optimizer.step()
                
                train_loss += loss.item()
            
            train_loss /= len(train_loader)
            history['train_loss'].append(train_loss)
            
            # Test
            network.eval()
            test_loss = 0.0
            with torch.no_grad():
                for X_batch, y_batch in test_loader:
                    output = network(X_batch)
                    loss = loss_fn(output, y_batch)
                    test_loss += loss.item()
            
            test_loss /= len(test_loader)
            history['test_loss'].append(test_loss)
            
            epoch_time = time.time() - epoch_start
            history['epoch_times'].append(epoch_time)
            
            if verbose and (epoch + 1) % 2 == 0:
                print(f"  BP Epoch {epoch+1}/{epochs}: "
                      f"train={train_loss:.4f}, test={test_loss:.4f}, "
                      f"time={epoch_time:.2f}s")
        
        total_time = time.time() - start_time
        
        return {
            'final_train_loss': history['train_loss'][-1],
            'final_test_loss': history['test_loss'][-1],
            'converged': history['test_loss'][-1] < history['test_loss'][0] * 0.5,
            'total_time': total_time,
            'avg_epoch_time': sum(history['epoch_times']) / len(history['epoch_times']),
            'history': history
        }
    
    def benchmark_layers(
        self,
        num_layers: int,
        epochs: int = 10,
        batch_size: int = 32,
        quick_test: bool = False,
        verbose: bool = True
    ) -> Dict[str, Any]:
        """
        Benchmark DFA at specific layer depth.
        
        Args:
            num_layers: Number of layers
            epochs: Training epochs
            batch_size: Batch size
            quick_test: Reduced epochs for quick testing
            verbose: Print progress
            
        Returns:
            Benchmark results dict
        """
        if quick_test:
            epochs = min(epochs, 3)
        
        config = {
            'num_layers': num_layers,
            'epochs': epochs,
            'batch_size': batch_size,
            'input_size': self.default_config['input_size'],
            'hidden_size': self.default_config['hidden_size'],
            'output_size': self.default_config['output_size'],
            'feedback_size': self.default_config['feedback_size']
        }
        
        if verbose:
            print(f"\n{'='*50}")
            print(f"Benchmarking {num_layers}-layer DFA Network")
            print(f"{'='*50}")
        
        # Create networks
        dfa_network, bp_network = self.create_network(
            num_layers=num_layers,
            input_size=config['input_size'],
            hidden_size=config['hidden_size'],
            output_size=config['output_size'],
            feedback_size=config['feedback_size']
        )
        
        # Create data
        train_loader, test_loader = self.create_dataloader(
            input_size=config['input_size'],
            output_size=config['output_size'],
            num_samples=500 if quick_test else 1000,
            batch_size=batch_size
        )
        
        # Benchmark
        dfa_result = self.benchmark_dfa(
            dfa_network, train_loader, test_loader,
            epochs=epochs, lr=0.01, verbose=verbose
        )
        
        # Reset networks for fair comparison
        dfa_network, bp_network = self.create_network(
            num_layers=num_layers,
            input_size=config['input_size'],
            hidden_size=config['hidden_size'],
            output_size=config['output_size'],
            feedback_size=config['feedback_size']
        )
        
        bp_result = self.benchmark_backprop(
            bp_network, train_loader, test_loader,
            epochs=epochs, lr=0.01, verbose=verbose
        )
        
        # Calculate metrics
        performance_ratio = (
            dfa_result['final_test_loss'] / 
            max(bp_result['final_test_loss'], 1e-6)
        )
        
        result = {
            'status': 'success',
            'num_layers': num_layers,
            'config': config,
            'dfa': dfa_result,
            'backprop': bp_result,
            'performance_ratio': performance_ratio,
            'relative_performance': min(1.0, 1.0 / performance_ratio) if performance_ratio > 0 else 0,
            'timestamp': datetime.now().isoformat()
        }
        
        if verbose:
            print(f"\nResults for {num_layers} layers:")
            print(f"  DFA:    loss={dfa_result['final_test_loss']:.4f}, "
                  f"time={dfa_result['total_time']:.2f}s")
            print(f"  Backprop: loss={bp_result['final_test_loss']:.4f}, "
                  f"time={bp_result['total_time']:.2f}s")
            print(f"  Relative performance: {result['relative_performance']:.1%}")
        
        return result
    
    def compare_dfa_backprop(
        self,
        layers: int = 4,
        epochs: int = 10,
        batch_size: int = 32,
        quick_test: bool = False,
        verbose: bool = True
    ) -> Dict[str, Any]:
        """Compare DFA and backprop on the same task"""
        return self.benchmark_layers(
            num_layers=layers,
            epochs=epochs,
            batch_size=batch_size,
            quick_test=quick_test,
            verbose=verbose
        )
    
    def estimate_memory(
        self,
        num_layers: int,
        batch_size: int = 32,
        input_size: int = 10,
        hidden_size: int = 32,
        output_size: int = 2
    ) -> Dict[str, float]:
        """
        Estimate memory usage for DFA vs backprop.
        
        Returns:
            Dict with memory estimates in MB
        """
        # Parameters
        dfa_params = (
            (input_size * hidden_size + hidden_size) * (num_layers - 1) +
            (hidden_size * output_size + output_size)
        )
        
        bp_params = dfa_params  # Same forward weights
        
        # Feedback weights (DFA only)
        dfa_feedback = hidden_size * num_layers  # Approximate
        
        # Activations storage (per batch)
        def calc_activations(batch, layers, inp, hid, out):
            # Input + all hidden + output
            return batch * (inp + hid * (layers - 1) + out)
        
        # Backprop needs to store activations for backward
        # DFA needs less (just input to each layer)
        bp_activations_mb = (batch_size * input_size * 4 * 1024 * 1024) / 1e6
        bp_gradients_mb = bp_params * 4 * 1024 * 1024 / 1e6
        
        # DFA: feedback weights + less activation storage
        dfa_activations_mb = bp_activations_mb * 0.5  # DFA stores less
        dfa_gradients_mb = (dfa_params + dfa_feedback) * 4 * 1024 * 1024 / 1e6
        
        # Optimizer states
        bp_optimizer_mb = bp_params * 2 * 4 * 1024 * 1024 / 1e6  # Adam state
        dfa_optimizer_mb = bp_optimizer_mb * 0.8  # DFA uses slightly less
        
        return {
            'dfa_memory_mb': dfa_activations_mb + dfa_gradients_mb + dfa_optimizer_mb,
            'backprop_memory_mb': bp_activations_mb + bp_gradients_mb + bp_optimizer_mb,
            'dfa_params': dfa_params + dfa_feedback,
            'backprop_params': bp_params,
            'memory_savings_percent': (
                1 - (dfa_activations_mb + dfa_gradients_mb) / 
                max(bp_activations_mb + bp_gradients_mb, 1)
            ) * 100
        }
    
    def run_full_scalability_test(
        self,
        layer_configs: List[int] = [4, 8, 20],
        epochs: int = 10,
        quick_test: bool = False,
        verbose: bool = True
    ) -> Dict[str, Any]:
        """
        Run full scalability test across multiple layer depths.
        
        Args:
            layer_configs: List of layer counts to test
            epochs: Training epochs per test
            quick_test: Reduced epochs
            verbose: Print progress
            
        Returns:
            Complete results dict
        """
        if quick_test:
            epochs = min(epochs, 3)
        
        results = {
            'test_info': {
                'layer_configs': layer_configs,
                'epochs': epochs,
                'quick_test': quick_test,
                'timestamp': datetime.now().isoformat()
            },
            'per_layer': {},
            'summary': {}
        }
        
        for num_layers in layer_configs:
            result = self.benchmark_layers(
                num_layers=num_layers,
                epochs=epochs,
                quick_test=quick_test,
                verbose=verbose
            )
            results['per_layer'][num_layers] = result
        
        # Calculate summary statistics
        converged_count = sum(
            1 for r in results['per_layer'].values() 
            if r['dfa']['converged'] and r['backprop']['converged']
        )
        
        avg_performance = sum(
            r['relative_performance'] for r in results['per_layer'].values()
        ) / len(results['per_layer'])
        
        results['summary'] = {
            'all_converged': converged_count == len(layer_configs),
            'converged_count': converged_count,
            'total_layers': len(layer_configs),
            'average_relative_performance': avg_performance,
            'scalability_grade': self._get_scalability_grade(avg_performance, converged_count)
        }
        
        # Save results
        if self.results_dir:
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            save_path = os.path.join(self.results_dir, f'scalability_{timestamp}.json')
            with open(save_path, 'w') as f:
                json.dump(results, f, indent=2, default=str)
        
        if verbose:
            print(f"\n{'='*50}")
            print("SCALABILITY TEST SUMMARY")
            print(f"{'='*50}")
            print(f"  Layers tested: {layer_configs}")
            print(f"  Converged: {converged_count}/{len(layer_configs)}")
            print(f"  Avg relative performance: {avg_performance:.1%}")
            print(f"  Grade: {results['summary']['scalability_grade']}")
        
        return results
    
    def _get_scalability_grade(
        self,
        avg_performance: float,
        converged_count: int
    ) -> str:
        """Get letter grade for scalability results"""
        if converged_count == 0:
            return "F"
        elif avg_performance >= 0.9 and converged_count >= 2:
            return "A"
        elif avg_performance >= 0.8 and converged_count >= 2:
            return "B"
        elif avg_performance >= 0.7:
            return "C"
        elif avg_performance >= 0.5:
            return "D"
        else:
            return "F"


def run_quick_test():
    """Run a quick 4-layer test for validation"""
    tester = ScalabilityTester()
    
    print("Running Quick Validation Test (4 layers)")
    print("-" * 40)
    
    result = tester.compare_dfa_backprop(
        layers=4,
        epochs=3,
        batch_size=32,
        quick_test=True,
        verbose=True
    )
    
    print(f"\nQuick test result: {result['status']}")
    print(f"Relative performance: {result['relative_performance']:.1%}")
    
    return result


if __name__ == "__main__":
    run_quick_test()
