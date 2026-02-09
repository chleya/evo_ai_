"""
evo_drifting - Drifting Field Estimation Module for Evo-AI

Production-ready implementation of the Drifting algorithm for autonomous 
evolution with equilibrium detection and one-step decision making.

Phase 3 Components:
- EvoDriftingController: Unified controller for drift-based evolution
- AutoEquilibriumSystem: Autonomous stopping mechanism  
- OneStepEngine: O(1) decision making for real-time applications

Original Components (preserved):
- DriftingFieldEstimator: Core drift field estimation
- drifting_loss: Drift loss function
- EquilibriumDetector: Equilibrium detection

Mathematical Foundation:
    drifting_loss = MSE(gen, gen + V)
    Equilibrium: Q = P ⇒ V → 0

Author: Evo-AI System
Version: 1.1.0 (Phase 3)
"""

# Phase 3 - Unified Controller, Auto-Equilibrium, One-Step Engine
from evo_drifting.controller import (
    EvoDriftingController,
    DriftConfig,
    DriftMetrics,
    DriftState,
    create_drifting_controller,
)

from evo_drifting.auto_stop import (
    AutoEquilibriumSystem,
    StopConfig,
    StopReport,
    StopReason,
    create_auto_equilibrium_system,
)

from evo_drifting.one_step_engine import (
    OneStepEngine,
    OneStepConfig,
    DecisionResult,
    DecisionMode,
    create_one_step_engine,
)

from evo_drifting.main import (
    EvoDriftingSystem,
    EvoDriftingConfig,
)

# Phase 1/2 - Original components (preserved)
from evo_drifting.field_estimator import DriftingFieldEstimator
from evo_drifting.loss import drifting_loss
from evo_drifting.equilibrium import EquilibriumDetector

__version__ = "1.1.0"
__all__ = [
    # Phase 3 - New unified components
    "EvoDriftingController",
    "DriftConfig",
    "DriftMetrics",
    "DriftState",
    "create_drifting_controller",
    "AutoEquilibriumSystem",
    "StopConfig",
    "StopReport",
    "StopReason",
    "create_auto_equilibrium_system",
    "OneStepEngine",
    "OneStepConfig",
    "DecisionResult",
    "DecisionMode",
    "create_one_step_engine",
    "EvoDriftingSystem",
    "EvoDriftingConfig",
    "create_system",
    # Phase 1/2 - Original components
    "DriftingFieldEstimator",
    "drifting_loss",
    "EquilibriumDetector",
]


def create_system(
    drift_lr: float = 0.1,
    evolution_rate: float = 0.01,
    equilibrium_threshold: float = 1e-5,
    max_iterations: int = 1000,
    enable_one_step: bool = True,
) -> EvoDriftingSystem:
    """
    Factory function to create a fully configured Evo-Drifting system.
    
    Args:
        drift_lr: Learning rate for drift updates
        evolution_rate: Rate of strategy evolution
        equilibrium_threshold: Threshold for equilibrium detection
        max_iterations: Maximum iterations before forcing stop
        enable_one_step: Whether to enable one-step decision making
        
    Returns:
        Configured EvoDriftingSystem instance
    """
    config = EvoDriftingConfig(
        drift_lr=drift_lr,
        evolution_rate=evolution_rate,
        equilibrium_threshold=equilibrium_threshold,
        max_iterations=max_iterations,
        enable_one_step=enable_one_step,
    )
    
    return EvoDriftingSystem(config)
