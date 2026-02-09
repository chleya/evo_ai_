"""
Decision Making Module

Implements decision-making processes:
- Value-based decisions
- Multi-attribute decisions
- Sequential decisions
- Meta-cognitive decisions
"""

import numpy as np
from typing import List, Dict, Optional, Tuple
from dataclasses import dataclass
from enum import Enum


class DecisionStrategy(Enum):
    """Decision-making strategies."""
    GREEDY = "greedy"
    SOFTMAX = "softmax"
    EPSILON_GREEDY = "epsilon_greedy"
    UCB = "upper_confidence_bound"
    THOMPSON = "thompson_sampling"


@dataclass
class DecisionOption:
    """Represents a decision option."""
    id: int
    value: float
    uncertainty: float
    attributes: Dict


@dataclass
class DecisionState:
    """Represents the current decision state."""
    options: List[DecisionOption]
    chosen_option: int
    confidence: float
    decision_time: float


class DecisionMaking:
    """
    Implements decision-making capabilities.
    """
    
    def __init__(self, exploration_rate: float = 0.2,
                 learning_rate: float = 0.1,
                 discount_factor: float = 0.95):
        self.exploration_rate = exploration_rate
        self.learning_rate = learning_rate
        self.discount_factor = discount_factor
        
        # Value estimates
        self.value_estimates: Dict[int, float] = {}
        self.uncertainty_estimates: Dict[int, float] = {}
        self.action_counts: Dict[int, int] = {}
        
        # Decision history
        self.decision_history: List[DecisionState] = []
    
    def compute_option_values(self, options: List[Dict]) -> np.ndarray:
        """Compute values for all options."""
        values = []
        
        for option in options:
            opt_id = option.get('id', len(values))
            
            if opt_id in self.value_estimates:
                value = self.value_estimates[opt_id]
            else:
                value = option.get('initial_value', 0.0)
            
            values.append(value)
        
        return np.array(values)
    
    def greedy_choice(self, values: np.ndarray) -> int:
        """Choose the option with highest value."""
        return np.argmax(values)
    
    def epsilon_greedy_choice(self, values: np.ndarray,
                             epsilon: float = None) -> int:
        """Choose using epsilon-greedy strategy."""
        if epsilon is None:
            epsilon = self.exploration_rate
        
        if np.random.random() < epsilon:
            return np.random.randint(len(values))
        else:
            return np.argmax(values)
    
    def softmax_choice(self, values: np.ndarray,
                       temperature: float = 1.0) -> int:
        """Choose using softmax over values."""
        # Add temperature noise
        noise = np.random.gumbel(0, 0.1, len(values))
        noisy_values = values + noise * (1 - temperature)
        
        # Temperature scaling
        exp_values = np.exp(noisy_values / (temperature + 1e-8))
        probs = exp_values / np.sum(exp_values)
        
        # Sample
        return np.random.choice(len(values), p=probs)
    
    def ucb_choice(self, values: np.ndarray,
                   exploration_weight: float = 2.0) -> int:
        """Choose using Upper Confidence Bound."""
        n = len(values)
        total_counts = sum(self.action_counts.values()) + 1
        
        ucb_values = []
        for i in range(n):
            exploitation = values[i]
            exploration = exploration_weight * np.sqrt(
                np.log(total_counts) / (self.action_counts.get(i, 1) + 1)
            )
            ucb_values.append(exploitation + exploration)
        
        return np.argmax(ucb_values)
    
    def make_decision(self, options: List[Dict],
                      strategy: DecisionStrategy = DecisionStrategy.EPSILON_GREEDY,
                      context: Dict = None) -> Tuple[int, float]:
        """Make a decision using specified strategy."""
        values = self.compute_option_values(options)
        
        # Apply strategy
        if strategy == DecisionStrategy.GREEDY:
            choice = self.greedy_choice(values)
        elif strategy == DecisionStrategy.SOFTMAX:
            temp = context.get('temperature', 1.0) if context else 1.0
            choice = self.softmax_choice(values, temp)
        elif strategy == DecisionStrategy.EPSILON_GREEDY:
            eps = context.get('epsilon', self.exploration_rate) if context else None
            choice = self.epsilon_greedy_choice(values, eps)
        elif strategy == DecisionStrategy.UCB:
            choice = self.ucb_choice(values)
        else:
            choice = self.greedy_choice(values)
        
        # Confidence based on value gap
        sorted_values = sorted(values, reverse=True)
        if len(sorted_values) > 1:
            confidence = (sorted_values[0] - sorted_values[1]) / \
                         (np.std(values) + 1e-8)
        else:
            confidence = 1.0
        
        # Record
        self.action_counts[choice] = self.action_counts.get(choice, 0) + 1
        
        return choice, confidence
    
    def update_values(self, choice: int,
                      reward: float,
                      next_values: np.ndarray = None) -> None:
        """Update value estimates based on reward."""
        if choice not in self.value_estimates:
            self.value_estimates[choice] = 0.0
        
        # TD update
        if next_values is not None:
            td_target = reward + self.discount_factor * np.max(next_values)
        else:
            td_target = reward
        
        # Update estimate
        self.value_estimates[choice] += self.learning_rate * \
                                         (td_target - self.value_estimates[choice])
    
    def multi_attribute_decision(self, options: List[Dict],
                                  attribute_weights: Dict[str, float]) -> int:
        """Make multi-attribute decision."""
        scores = []
        
        for option in options:
            score = 0.0
            for attr, weight in attribute_weights.items():
                attr_value = option.get(attr, 0)
                score += attr_value * weight
            scores.append(score)
        
        return np.argmax(scores)
    
    def sequential_decision(self, state: np.ndarray,
                           policy: np.ndarray) -> int:
        """Make sequential decision using policy."""
        return int(np.argmax(np.dot(policy, state)))


class MetaDecision:
    """
    Meta-cognitive decision making - deciding how to decide.
    """
    
    def __init__(self):
        self.strategy_performance: Dict[str, List[float]] = {}
        self.context_strategies: Dict[str, str] = {}
    
    def evaluate_strategy(self, strategy: str,
                          outcome: float) -> None:
        """Record strategy performance."""
        if strategy not in self.strategy_performance:
            self.strategy_performance[strategy] = []
        
        self.strategy_performance[strategy].append(outcome)
    
    def select_strategy(self, context: Dict) -> DecisionStrategy:
        """Select best strategy for current context."""
        context_key = str(context.get('type', 'default'))
        
        if context_key in self.context_strategies:
            return DecisionStrategy(self.context_strategies[context_key])
        
        # Choose strategy with best average performance
        best_strategy = DecisionStrategy.EPSILON_GREEDY
        best_avg = -float('inf')
        
        for strategy, outcomes in self.strategy_performance.items():
            if outcomes:
                avg = np.mean(outcomes[-10:])  # Recent performance
                if avg > best_avg:
                    best_avg = avg
                    best_strategy = DecisionStrategy(strategy)
        
        return best_strategy
    
    def learn_context_strategy(self, context: Dict,
                               strategy: DecisionStrategy,
                               outcome: float) -> None:
        """Learn which strategies work best in which contexts."""
        context_key = str(context.get('type', 'default'))
        
        # Update performance
        self.evaluate_strategy(strategy.value, outcome)
        
        # Update mapping
        if outcome > 0.5:
            self.context_strategies[context_key] = strategy.value
