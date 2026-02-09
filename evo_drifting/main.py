#!/usr/bin/env python3
"""
Evo-Drifting Production System

Main entry point for the Evo-Drifting system integration:
- Unified controller (EvoDriftingController)
- Auto-equilibrium system (AutoEquilibriumSystem)
- One-step decision engine (OneStepEngine)
- Production-ready monitoring and logging

Usage:
    python main.py [--config CONFIG] [--mode MODE] [--iterations N]
    
    --config: Path to configuration file (optional)
    --mode: Running mode (demo|benchmark|production)
    --iterations: Number of iterations to run

Author: Evo-AI System
Version: 1.0.0
"""

import argparse
import json
import logging
import sys
import time
from pathlib import Path
from typing import Dict, List, Optional, Any
from dataclasses import dataclass, asdict

import numpy as np

# Import Evo-Drifting components
from evo_drifting.controller import EvoDriftingController, DriftConfig, DriftMetrics
from evo_drifting.auto_stop import AutoEquilibriumSystem, StopConfig, StopReport
from evo_drifting.one_step_engine import OneStepEngine, OneStepConfig, DecisionMode

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


@dataclass
class EvoDriftingConfig:
    """Main configuration for Evo-Drifting system."""
    # Controller settings
    drift_lr: float = 0.1
    evolution_rate: float = 0.01
    equilibrium_threshold: float = 1e-5
    
    # Auto-stop settings
    max_iterations: int = 1000
    max_time_seconds: float = 300.0
    enable_graceful_degradation: bool = True
    
    # One-step engine settings
    enable_one_step: bool = True
    one_step_mode: str = "direct"
    max_policy_change: float = 1.0
    
    # Runtime settings
    log_interval: int = 10
    save_history: bool = True
    verbose: bool = True


class EvoDriftingSystem:
    """
    Production-ready Evo-Drifting system.
    
    This class integrates all components:
    - EvoDriftingController for drift computation
    - AutoEquilibriumSystem for autonomous stopping
    - OneStepEngine for O(1) decision making
    
    Features:
    - Unified API
    - Comprehensive monitoring
    - Production-ready error handling
    - Result export
    """
    
    def __init__(self, config: Optional[EvoDriftingConfig] = None):
        """
        Initialize the Evo-Drifting system.
        
        Args:
            config: Optional system configuration
        """
        self.config = config or EvoDriftingConfig()
        
        # Initialize components
        self._init_controller()
        self._init_auto_stop()
        self._init_one_step_engine()
        
        # State tracking
        self._is_running = False
        self._iteration_count: int = 0
        self._start_time: float = 0.0
        self._history: List[Dict] = []
        self._final_report: Optional[Dict] = None
        
        logger.info("Evo-Drifting System initialized")
    
    def _init_controller(self) -> None:
        """Initialize the EvoDriftingController."""
        controller_config = DriftConfig(
            drift_lr=self.config.drift_lr,
            evolution_rate=self.config.evolution_rate,
            equilibrium_threshold=self.config.equilibrium_threshold,
            enable_one_step=self.config.enable_one_step,
            log_interval=self.config.log_interval,
        )
        self.controller = EvoDriftingController(controller_config)
        logger.info("EvoDriftingController initialized")
    
    def _init_auto_stop(self) -> None:
        """Initialize the AutoEquilibriumSystem."""
        stop_config = StopConfig(
            equilibrium_threshold=self.config.equilibrium_threshold,
            max_iterations=self.config.max_iterations,
            max_time_seconds=self.config.max_time_seconds,
            enable_graceful_degradation=self.config.enable_graceful_degradation,
        )
        self.auto_stop = AutoEquilibriumSystem(stop_config)
        logger.info("AutoEquilibriumSystem initialized")
    
    def _init_one_step_engine(self) -> None:
        """Initialize the OneStepEngine."""
        engine_config = OneStepConfig(
            drift_lr=self.config.drift_lr,
            max_policy_change=self.config.max_policy_change,
            enable_confidence=True,
        )
        self.one_step_engine = OneStepEngine(engine_config)
        logger.info("OneStepEngine initialized")
    
    def run(
        self,
        initial_state: np.ndarray,
        initial_policy: np.ndarray,
        target_policy: Optional[np.ndarray] = None,
        callback: Optional[callable] = None
    ) -> Dict[str, Any]:
        """
        Run the Evo-Drifting evolution process.
        
        Args:
            initial_state: Starting system state
            initial_policy: Starting policy parameters
            target_policy: Target policy (optional)
            callback: Optional callback function for each iteration
            
        Returns:
            Dictionary containing final results and metrics
        """
        logger.info("Starting Evo-Drifting evolution...")
        
        # Initialize
        self._is_running = True
        self._iteration_count = 0
        self._start_time = time.time()
        self._history = []
        
        policy = initial_policy.copy()
        previous_policy = None
        
        # Start monitoring
        self.auto_stop.start()
        
        try:
            while self._is_running and self.auto_stop.should_continue():
                self._iteration_count += 1
                
                # Compute drift and evolve
                drift = self.controller.compute_drift(policy, target_policy)
                
                # Step the controller
                step_result = self.controller.step(
                    gen_output=policy,
                    target_output=target_policy,
                    state=initial_state,
                    policy=policy
                )
                
                # Get evolved policy
                evolved_policy = step_result.get('evolved_policy', policy)
                if evolved_policy is None:
                    evolved_policy = policy
                
                # One-step decision (if enabled)
                decision_result = None
                if self.config.enable_one_step:
                    mode = DecisionMode(self.config.one_step_mode)
                    decision_result = self.one_step_engine.make_decision(
                        state=initial_state,
                        policy=evolved_policy,
                        mode=mode
                    )
                    evolved_policy = decision_result.action
                
                # Update auto-stop
                drift_magnitude = np.linalg.norm(drift)
                report = self.auto_stop.update(
                    drift_magnitude=drift_magnitude,
                    policy=evolved_policy,
                    previous_policy=previous_policy,
                    performance=1.0 - min(drift_magnitude, 1.0)
                )
                
                if report and report.should_stop:
                    logger.info(f"Auto-stop triggered: {report.stop_reason.value}")
                    self._final_report = report.to_dict()
                    break
                
                # Log progress
                if self._iteration_count % self.config.log_interval == 0:
                    self._log_progress(drift_magnitude, evolved_policy)
                
                # Store history
                if self.config.save_history:
                    self._history.append({
                        'iteration': self._iteration_count,
                        'drift_magnitude': drift_magnitude,
                        'policy_norm': float(np.linalg.norm(evolved_policy)),
                        'time_elapsed': time.time() - self._start_time,
                        'confidence': decision_result.confidence if decision_result else 0.0,
                    })
                
                # Call callback
                if callback:
                    callback({
                        'iteration': self._iteration_count,
                        'drift': drift,
                        'policy': evolved_policy,
                        'confidence': decision_result.confidence if decision_result else None,
                    })
                
                # Update policy for next iteration
                previous_policy = policy.copy()
                policy = evolved_policy.copy()
                
        except KeyboardInterrupt:
            logger.info("Interrupted by user")
            self._final_report = {
                'should_stop': True,
                'stop_reason': 'manual_stop',
                'iterations': self._iteration_count,
            }
        except Exception as e:
            logger.error(f"Error during evolution: {e}")
            self._final_report = {
                'should_stop': True,
                'stop_reason': 'error',
                'error': str(e),
                'iterations': self._iteration_count,
            }
            raise
        finally:
            self._is_running = False
            # Generate final report
            if self._final_report is None:
                self._final_report = self.auto_stop.stop().to_dict()
        
        return self._generate_final_result(policy)
    
    def _log_progress(self, drift_magnitude: float, policy: np.ndarray) -> None:
        """Log progress information."""
        elapsed = time.time() - self._start_time
        
        status = self.controller.get_status()
        metrics = status['metrics']
        
        logger.info(
            f"Iteration {self._iteration_count}: "
            f"drift={drift_magnitude:.6f}, "
            f"policy_norm={np.linalg.norm(policy):.4f}, "
            f"time={elapsed:.2f}s, "
            f"state={metrics.get('state', 'unknown')}"
        )
    
    def _generate_final_result(self, final_policy: np.ndarray) -> Dict[str, Any]:
        """Generate the final result dictionary."""
        elapsed = time.time() - self._start_time
        
        # Get final metrics from components
        controller_status = self.controller.get_status()
        auto_stop_status = self.auto_stop.get_status()
        engine_status = self.one_step_engine.get_status()
        
        result = {
            'success': self._final_report.get('stop_reason') == 'equilibrium_reached',
            'stop_reason': self._final_report.get('stop_reason', 'unknown'),
            'iterations': self._iteration_count,
            'time_elapsed_seconds': elapsed,
            
            # Policy
            'final_policy_norm': float(np.linalg.norm(final_policy)),
            'initial_policy_norm': float(np.linalg.norm(self._history[0]['policy_norm'])) if self._history else 0.0,
            
            # Drift metrics
            'final_drift_magnitude': self._final_report.get('final_drift_magnitude', 0.0),
            'convergence_rate': self._final_report.get('convergence_rate', 0.0),
            
            # Confidence (from one-step engine)
            'avg_confidence': engine_status['confidence_stats']['mean'] if engine_status['decision_count'] > 0 else 0.0,
            
            # Component status
            'controller': controller_status['metrics'],
            'auto_stop': auto_stop_status,
            'engine': engine_status,
            
            # History
            'history_length': len(self._history),
            
            # Full report
            'report': self._final_report,
        }
        
        return result
    
    def get_status(self) -> Dict[str, Any]:
        """Get the current system status."""
        return {
            'is_running': self._is_running,
            'iteration_count': self._iteration_count,
            'time_elapsed': time.time() - self._start_time if self._is_running else 0.0,
            'controller_status': self.controller.get_status(),
            'auto_stop_status': self.auto_stop.get_status(),
            'engine_status': self.one_step_engine.get_status(),
        }
    
    def export_results(self, filepath: str, format: str = 'json') -> None:
        """
        Export results to file.
        
        Args:
            filepath: Output file path
            format: Output format (json|npz)
        """
        if format == 'json':
            with open(filepath, 'w') as f:
                json.dump(self._history, f, indent=2, default=str)
            logger.info(f"Results exported to {filepath}")
        elif format == 'npz':
            history_data = {
                'iterations': [h['iteration'] for h in self._history],
                'drift_magnitudes': [h['drift_magnitude'] for h in self._history],
                'policy_norms': [h['policy_norm'] for h in self._history],
                'times': [h['time_elapsed'] for h in self._history],
                'confidences': [h['confidence'] for h in self._history],
            }
            np.savez(filepath, **history_data)
            logger.info(f"Results exported to {filepath}")
        else:
            raise ValueError(f"Unknown format: {format}")


def run_demo() -> None:
    """Run a demo of the Evo-Drifting system."""
    print("=" * 60)
    print("Evo-Drifting System Demo")
    print("=" * 60)
    
    config = EvoDriftingConfig(
        drift_lr=0.1,
        evolution_rate=0.01,
        equilibrium_threshold=0.001,
        max_iterations=100,
        log_interval=10,
    )
    
    system = EvoDriftingSystem(config)
    
    # Create initial state and policy
    initial_state = np.random.randn(10)
    initial_policy = np.random.randn(10) * 0.1
    
    # Target policy (represents equilibrium)
    target_policy = np.zeros(10)
    
    print(f"\nInitial state shape: {initial_state.shape}")
    print(f"Initial policy norm: {np.linalg.norm(initial_policy):.4f}")
    print(f"Target policy norm: {np.linalg.norm(target_policy):.4f}")
    
    # Run evolution
    print("\nStarting evolution...")
    result = system.run(initial_state, initial_policy, target_policy)
    
    # Display results
    print("\n" + "=" * 60)
    print("RESULTS")
    print("=" * 60)
    print(f"Success: {result['success']}")
    print(f"Stop Reason: {result['stop_reason']}")
    print(f"Iterations: {result['iterations']}")
    print(f"Time Elapsed: {result['time_elapsed_seconds']:.3f}s")
    print(f"Final Drift: {result['final_drift_magnitude']:.6f}")
    print(f"Final Policy Norm: {result['final_policy_norm']:.6f}")
    print(f"Average Confidence: {result['avg_confidence']:.2%}")
    
    # Export results
    system.export_results('evo_drifting_results.json')
    print("\nResults saved to evo_drifting_results.json")


def run_benchmark() -> None:
    """Run a benchmark comparing one-step vs iterative methods."""
    print("=" * 60)
    print("Evo-Drifting Benchmark")
    print("=" * 60)
    
    from evo_drifting.one_step_engine import DecisionMode
    
    # Test different modes
    modes = [DecisionMode.DIRECT, DecisionMode.ADAPTIVE, DecisionMode.PROJECTED, DecisionMode.ENSEMBLE]
    
    results = {}
    
    for mode in modes:
        print(f"\nTesting mode: {mode.value}")
        
        config = EvoDriftingConfig(
            drift_lr=0.1,
            equilibrium_threshold=0.0001,
            max_iterations=50,
            one_step_mode=mode.value,
            log_interval=100,
        )
        
        system = EvoDriftingSystem(config)
        
        initial_state = np.random.randn(10)
        initial_policy = np.random.randn(10) * 0.1
        target_policy = np.zeros(10)
        
        start = time.time()
        result = system.run(initial_state, initial_policy, target_policy)
        elapsed = time.time() - start
        
        results[mode.value] = {
            'iterations': result['iterations'],
            'time': elapsed,
            'final_drift': result['final_drift_magnitude'],
            'confidence': result['avg_confidence'],
            'success': result['success'],
        }
        
        print(f"  Iterations: {result['iterations']}")
        print(f"  Time: {elapsed:.4f}s")
        print(f"  Final Drift: {result['final_drift_magnitude']:.6f}")
        print(f"  Confidence: {result['avg_confidence']:.2%}")
    
    # Summary
    print("\n" + "=" * 60)
    print("BENCHMARK SUMMARY")
    print("=" * 60)
    
    for mode, res in results.items():
        status = "✓" if res['success'] else "✗"
        print(f"{mode:12} {status} | iter={res['iterations']:3} | "
              f"time={res['time']:.4f}s | drift={res['final_drift']:.6f}")


def run_production(config_path: Optional[str] = None) -> Dict:
    """Run in production mode with configuration from file."""
    print("=" * 60)
    print("Evo-Drifting Production Mode")
    print("=" * 60)
    
    # Load configuration
    if config_path:
        with open(config_path, 'r') as f:
            config_dict = json.load(f)
        config = EvoDriftingConfig(**config_dict)
    else:
        config = EvoDriftingConfig()
    
    system = EvoDriftingSystem(config)
    
    # In production, you'd load state/policy from file or database
    # For demo, use random
    initial_state = np.random.randn(100)  # Larger state space
    initial_policy = np.random.randn(100) * 0.1
    
    print(f"\nProduction run with state dim={initial_state.shape}")
    print(f"Max iterations: {config.max_iterations}")
    print(f"Max time: {config.max_time_seconds}s")
    
    # Run with logging callback
    def log_callback(data):
        if data['iteration'] % 100 == 0:
            logger.info(f"Iteration {data['iteration']}: "
                       f"drift={np.linalg.norm(data['drift']):.6f}")
    
    result = system.run(initial_state, initial_policy, callback=log_callback)
    
    print("\nProduction run completed")
    print(f"Success: {result['success']}")
    print(f"Final metrics: drift={result['final_drift_magnitude']:.6f}")
    
    return result


def main() -> None:
    """Main entry point."""
    parser = argparse.ArgumentParser(
        description='Evo-Drifting Production System',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
    python main.py --mode demo
    python main.py --mode benchmark
    python main.py --mode production --config config.json
        """
    )
    
    parser.add_argument(
        '--mode', 
        type=str, 
        default='demo',
        choices=['demo', 'benchmark', 'production'],
        help='Running mode'
    )
    parser.add_argument(
        '--config',
        type=str,
        default=None,
        help='Path to configuration file'
    )
    parser.add_argument(
        '--iterations',
        type=int,
        default=None,
        help='Override max iterations'
    )
    parser.add_argument(
        '--output',
        type=str,
        default='results',
        help='Output directory'
    )
    parser.add_argument(
        '--verbose',
        action='store_true',
        help='Enable verbose logging'
    )
    
    args = parser.parse_args()
    
    # Set logging level
    if args.verbose:
        logging.getLogger().setLevel(logging.DEBUG)
    
    # Create output directory
    Path(args.output).mkdir(parents=True, exist_ok=True)
    
    # Run based on mode
    if args.mode == 'demo':
        run_demo()
    elif args.mode == 'benchmark':
        run_benchmark()
    elif args.mode == 'production':
        result = run_production(args.config)
        # Save final result
        result_path = Path(args.output) / 'production_result.json'
        with open(result_path, 'w') as f:
            json.dump(result, f, indent=2, default=str)
        print(f"\nResult saved to {result_path}")


if __name__ == "__main__":
    main()
