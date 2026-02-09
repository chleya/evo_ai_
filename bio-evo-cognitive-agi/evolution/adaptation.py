"""
Adaptation Module

Implements adaptation mechanisms:
- Environmental adaptation
- Behavioral adaptation
- Parameter adaptation
- Meta-adaptation
"""

import numpy as np
from typing import List, Dict, Optional, Tuple
from dataclasses import dataclass
from abc import ABC, abstractmethod


@dataclass
class AdaptationState:
    """Represents the adaptation state."""
    current_parameters: Dict
    adaptation_rate: float
    target_parameters: Dict
    adaptation_progress: float


class AdaptationMechanism(ABC):
    """Abstract base class for adaptation mechanisms."""
    
    @abstractmethod
    def adapt(self, feedback: Dict) -> Dict:
        """Adapt based on feedback."""
        pass
    
    @abstractmethod
    def get_state(self) -> AdaptationState:
        """Get current adaptation state."""
        pass


class EnvironmentalAdaptation(AdaptationMechanism):
    """
    Implements adaptation to environmental changes.
    """
    
    def __init__(self, initial_parameters: Dict,
                 adaptation_speed: float = 0.1,
                 memory_size: int = 100):
        self.parameters = initial_parameters.copy()
        self.adaptation_speed = adaptation_speed
        self.memory_size = memory_size
        
        # Environmental memory
        self.parameter_history: List[Dict] = []
        self.performance_history: List[float] = []
    
    def detect_environmental_change(self,
                                    current_performance: float) -> bool:
        """Detect if environment has changed."""
        if len(self.performance_history) < 10:
            return False
        
        recent_perf = np.mean(self.performance_history[-10:])
        change = current_performance - recent_perf
        
        return change < -0.1  # Performance dropped significantly
    
    def adapt(self, feedback: Dict) -> Dict:
        """Adapt parameters based on feedback."""
        performance = feedback.get('performance', 0.0)
        
        # Store in history
        self.performance_history.append(performance)
        if len(self.performance_history) > self.memory_size:
            self.performance_history.pop(0)
        
        # Check for environmental change
        if self.detect_environmental_change(performance):
            # Increase adaptation speed
            self.adaptation_speed = min(0.5, self.adaptation_speed * 1.5)
        else:
            # Gradually decrease speed
            self.adaptation_speed = max(0.01, self.adaptation_speed * 0.99)
        
        # Adapt parameters based on feedback gradients
        gradients = feedback.get('gradients', {})
        
        for param, grad in gradients.items():
            if param in self.parameters:
                self.parameters[param] += self.adaptation_speed * grad
        
        return self.parameters
    
    def get_state(self) -> AdaptationState:
        """Get current adaptation state."""
        return AdaptationState(
            current_parameters=self.parameters.copy(),
            adaptation_rate=self.adaptation_speed,
            target_parameters=self.parameters.copy(),
            adaptation_progress=1.0
        )


class BehavioralAdaptation(AdaptationMechanism):
    """
    Implements behavioral adaptation - changing actions based on outcomes.
    """
    
    def __init__(self, action_dim: int,
                 learning_rate: float = 0.1,
                 discount_factor: float = 0.95):
        self.action_dim = action_dim
        self.learning_rate = learning_rate
        self.discount_factor = discount_factor
        
        # Policy parameters
        self.policy_weights = np.random.randn(action_dim) * 0.1
        self.baseline = 0.0
        
        # Value function
        self.value_estimates = []
    
    def adapt(self, feedback: Dict) -> Dict:
        """Adapt behavior based on feedback."""
        reward = feedback.get('reward', 0.0)
        action = feedback.get('action', 0)
        next_reward = feedback.get('next_reward', 0.0)
        done = feedback.get('done', False)
        
        # TD error
        td_target = reward + (0 if done else self.discount_factor * next_reward)
        td_error = td_target - self.baseline
        
        # Update baseline
        self.baseline += self.learning_rate * td_error * 0.1
        
        # Policy gradient update (simplified REINFORCE)
        advantage = td_target - self.baseline
        
        # Update action weights
        self.policy_weights[action] += self.learning_rate * advantage
        
        return {'policy_weights': self.policy_weights.tolist()}
    
    def get_state(self) -> AdaptationState:
        """Get current adaptation state."""
        return AdaptationState(
            current_parameters={'policy_weights': self.policy_weights.tolist()},
            adaptation_rate=self.learning_rate,
            target_parameters={},
            adaptation_progress=0.0
        )


class ParameterAdaptation(AdaptationMechanism):
    """
    Implements automatic parameter tuning.
    """
    
    def __init__(self, parameters: Dict,
                 parameter_ranges: Dict = None):
        self.parameters = parameters.copy()
        self.parameter_ranges = parameter_ranges or {}
        
        # Meta-learning rates
        self.meta_lr = 0.01
        
        # Performance tracking
        self.performance = []
        self.param_history = []
    
    def compute_parameter_gradients(self,
                                    performance_gradient: np.ndarray) -> Dict:
        """Compute gradients for parameters."""
        # Simplified gradient computation
        gradients = {}
        
        for i, (param, value) in enumerate(self.parameters.items()):
            if i < len(performance_gradient):
                gradients[param] = performance_gradient[i] * 0.1
        
        return gradients
    
    def adapt(self, feedback: Dict) -> Dict:
        """Adapt parameters based on meta-gradient."""
        performance = feedback.get('performance', 0.0)
        meta_gradient = feedback.get('meta_gradient', np.zeros(len(self.parameters)))
        
        self.performance.append(performance)
        
        # Meta-gradient descent on parameters
        gradients = self.compute_parameter_gradients(meta_gradient)
        
        for param, grad in gradients.items():
            if param in self.parameters:
                self.parameters[param] -= self.meta_lr * grad
                
                # Apply bounds
                if param in self.parameter_ranges:
                    low, high = self.parameter_ranges[param]
                    self.parameters[param] = np.clip(self.parameters[param], low, high)
        
        # Track history
        self.param_history.append(self.parameters.copy())
        if len(self.param_history) > 1000:
            self.param_history.pop(0)
        
        return self.parameters
    
    def get_state(self) -> AdaptationState:
        """Get current adaptation state."""
        return AdaptationState(
            current_parameters=self.parameters.copy(),
            adaptation_rate=self.meta_lr,
            target_parameters=self.parameters.copy(),
            adaptation_progress=np.mean(self.performance[-10:]) if self.performance else 0.0
        )


class MetaAdaptation(ABC):
    """
    Meta-cognitive adaptation - learning to adapt.
    """
    
    def __init__(self):
        self.adaptation_strategies = {}
        self.strategy_performance: Dict[str, List[float]] = {}
    
    def select_strategy(self, context: Dict) -> str:
        """Select best adaptation strategy for context."""
        context_key = str(context.get('type', 'default'))
        
        if context_key in self.adaptation_strategies:
            return self.adaptation_strategies[context_key]
        
        # Return default strategy
        return 'environmental'
    
    def update_strategy_performance(self,
                                     strategy: str,
                                     outcome: float) -> None:
        """Update strategy performance tracking."""
        if strategy not in self.strategy_performance:
            self.strategy_performance[strategy] = []
        
        self.strategy_performance[strategy].append(outcome)
    
    def learn_strategy_selection(self,
                                contexts: List[Dict],
                                outcomes: List[float],
                                strategies: List[str]) -> None:
        """Learn which strategies work best for which contexts."""
        for context, outcome, strategy in zip(contexts, outcomes, strategies):
            self.update_strategy_performance(strategy, outcome)
            
            if outcome > 0.5:
                context_key = str(context.get('type', 'default'))
                self.adaptation_strategies[context_key] = strategy
