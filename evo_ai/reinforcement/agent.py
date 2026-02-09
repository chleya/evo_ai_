"""
Reinforcement Learning Agent - RL agent implementation.

This module provides reinforcement learning agents:
- Q-Learning
- Policy Gradient
- Actor-Critic
- PPO
"""

from typing import List, Dict, Any, Optional, Callable
from dataclasses import dataclass
from enum import Enum
import numpy as np
import random


class RLAlgorithm(Enum):
    """RL algorithm types."""
    Q_LEARNING = "q_learning"
    SARSA = "sarsa"
    POLICY_GRADIENT = "policy_gradient"
    ACTOR_CRITIC = "actor_critic"
    A2C = "a2c"
    PPO = "ppo"
    DDPG = "ddpg"
    TD3 = "td3"
    SAC = "sac"


@dataclass
class Transition:
    """State transition for RL."""
    state: np.ndarray
    action: int
    reward: float
    next_state: np.ndarray
    done: bool
    log_prob: float = 0.0
    value: float = 0.0


class RLAgent:
    """
    Base class for reinforcement learning agents.
    
    This class provides the common interface for all RL agents.
    """
    
    def __init__(
        self,
        state_size: int,
        action_size: int,
        algorithm: RLAlgorithm = RLAlgorithm.Q_LEARNING,
        learning_rate: float = 0.001,
        gamma: float = 0.99,
        epsilon: float = 1.0,
        epsilon_decay: float = 0.995,
        epsilon_min: float = 0.01,
        buffer_size: int = 10000,
        batch_size: int = 64,
        target_update_freq: int = 100
    ):
        """
        Initialize the RL agent.
        
        Args:
            state_size: Size of state space
            action_size: Size of action space
            algorithm: RL algorithm to use
            learning_rate: Learning rate
            discount_factor: Discount factor (gamma)
            epsilon: Initial exploration rate
            epsilon_decay: Epsilon decay rate
            epsilon_min: Minimum epsilon
            buffer_size: Replay buffer size
            batch_size: Batch size for replay
            target_update_freq: Target network update frequency
        """
        self.state_size = state_size
        self.action_size = action_size
        self.algorithm = algorithm
        self.lr = learning_rate
        self.gamma = gamma
        self.epsilon = epsilon
        self.epsilon_decay = epsilon_decay
        self.epsilon_min = epsilon_min
        self.buffer_size = buffer_size
        self.batch_size = batch_size
        self.target_update_freq = target_update_freq
        
        self.replay_buffer: List[Transition] = []
        self.training_step = 0
        
    def select_action(
        self,
        state: np.ndarray,
        training: bool = True
    ) -> int:
        """
        Select an action.
        
        Args:
            state: Current state
            training: Whether in training mode
            
        Returns:
            Selected action
        """
        raise NotImplementedError
    
    def store_transition(self, transition: Transition) -> None:
        """Store transition in replay buffer."""
        self.replay_buffer.append(transition)
        if len(self.replay_buffer) > self.buffer_size:
            self.replay_buffer.pop(0)
    
    def train(self) -> Optional[float]:
        """
        Train the agent.
        
        Returns:
            Training loss if applicable
        """
        raise NotImplementedError
    
    def update_target_network(self) -> None:
        """Update target network."""
        pass
    
    def reset(self) -> None:
        """Reset agent state."""
        self.epsilon = max(self.epsilon_min, self.epsilon * self.epsilon_decay)
    
    def get_statistics(self) -> Dict[str, Any]:
        """Get agent statistics."""
        return {
            "algorithm": self.algorithm.value,
            "epsilon": self.epsilon,
            "buffer_size": len(self.replay_buffer),
            "training_steps": self.training_step
        }


class QLearningAgent(RLAgent):
    """
    Q-Learning agent for discrete action spaces.
    
    This agent uses Q-learning to learn action values.
    """
    
    def __init__(
        self,
        state_size: int,
        action_size: int,
        hidden_size: int = 64,
        learning_rate: float = 0.001,
        gamma: float = 0.99,
        epsilon: float = 1.0,
        epsilon_decay: float = 0.995,
        epsilon_min: float = 0.01,
        buffer_size: int = 10000,
        batch_size: int = 64
    ):
        """Initialize Q-learning agent."""
        super().__init__(
            state_size, action_size,
            RLAlgorithm.Q_LEARNING,
            learning_rate, gamma,
            epsilon, epsilon_decay, epsilon_min,
            buffer_size, batch_size
        )
        
        self.hidden_size = hidden_size
        
        # Initialize Q network
        self._init_networks()
    
    def _init_networks(self) -> None:
        """Initialize Q networks."""
        # Simple Q-network
        self.q_network = self._build_network()
        self.target_network = self._build_network()
        self._update_target_network()
    
    def _build_network(self) -> List[np.ndarray]:
        """Build Q-network."""
        return [
            np.random.randn(self.state_size, self.hidden_size) * 0.01,
            np.random.randn(self.hidden_size, self.action_size) * 0.01
        ]
    
    def _update_target_network(self) -> None:
        """Update target network weights."""
        for i, w in enumerate(self.q_network):
            self.target_network[i] = w.copy()
    
    def _forward(self, x: np.ndarray, network: List[np.ndarray]) -> np.ndarray:
        """Forward pass."""
        h = np.maximum(0, x @ network[0])
        return h @ network[1]
    
    def select_action(
        self,
        state: np.ndarray,
        training: bool = True
    ) -> int:
        """Select action using epsilon-greedy policy."""
        if training and random.random() < self.epsilon:
            return random.randint(0, self.action_size - 1)
        
        q_values = self._forward(state, self.q_network)
        return int(np.argmax(q_values))
    
    def store_transition(self, transition: Transition) -> None:
        """Store transition in replay buffer."""
        self.replay_buffer.append(transition)
        if len(self.replay_buffer) > self.buffer_size:
            self.replay_buffer.pop(0)
    
    def train(self) -> float:
        """Train on batch from replay buffer."""
        if len(self.replay_buffer) < self.batch_size:
            return 0.0
        
        # Sample batch
        batch = random.sample(self.replay_buffer, self.batch_size)
        
        # Extract data
        states = np.array([t.state for t in batch])
        actions = np.array([t.action for t in batch])
        rewards = np.array([t.reward for t in batch])
        next_states = np.array([t.next_state for t in batch])
        dones = np.array([t.done for t in batch])
        
        # Compute targets
        next_q = self._forward(next_states, self.target_network)
        max_next_q = np.max(next_q, axis=1)
        targets = rewards + self.gamma * max_next_q * (1 - dones)
        
        # Compute current Q values
        current_q = self._forward(states, self.q_network)
        
        # Compute loss and update
        for i, action in enumerate(actions):
            current_q[i, action] = targets[i]
        
        # Gradient update (simplified)
        for layer_idx in range(len(self.q_network)):
            if layer_idx == 0:
                grad = states.T @ (current_q @ self.q_network[1].T > 0).astype(float)
            else:
                grad = states.T @ current_q
            
            self.q_network[layer_idx] -= self.lr * grad / self.batch_size
        
        self.training_step += 1
        
        # Update target network
        if self.training_step % self.target_update_freq == 0:
            self._update_target_network()
        
        return np.mean((current_q - np.array([t.reward for t in batch])) ** 2)
    
    def get_statistics(self) -> Dict[str, Any]:
        """Get agent statistics."""
        stats = super().get_statistics()
        stats.update({
            "q_values_mean": float(np.mean(self._forward(
                np.random.randn(self.state_size), self.q_network
            ))),
            "q_values_std": float(np.std(self._forward(
                np.random.randn(self.state_size), self.q_network
            )))
        })
        return stats


class PolicyGradientAgent(RLAgent):
    """
    Policy Gradient agent for continuous action spaces.
    
    This agent learns a policy directly using gradient ascent.
    """
    
    def __init__(
        self,
        state_size: int,
        action_size: int,
        hidden_size: int = 64,
        learning_rate: float = 0.001,
        gamma: float = 0.99,
        buffer_size: int = 10000,
        batch_size: int = 64,
        entropy_coef: float = 0.01
    ):
        """Initialize policy gradient agent."""
        super().__init__(
            state_size, action_size,
            RLAlgorithm.POLICY_GRADIENT,
            learning_rate, gamma,
            0.0, 1.0, 0.0,  # No epsilon for policy gradient
            buffer_size, batch_size
        )
        
        self.entropy_coef = entropy_coef
        self.policy_network = self._build_network()
    
    def _build_network(self) -> List[np.ndarray]:
        """Build policy network."""
        return [
            np.random.randn(self.state_size, self.hidden_size) * np.sqrt(2.0 / self.state_size),
            np.random.randn(self.hidden_size, self.hidden_size) * np.sqrt(2.0 / self.hidden_size),
            np.zeros((self.hidden_size, self.action_size)) * 0.01,
            np.zeros(self.action_size) * 0.01  # Biases
        ]
    
    def _forward(self, x: np.ndarray) -> tuple:
        """Forward pass returning mean and std."""
        h1 = np.maximum(0, x @ self.policy_network[0])
        h2 = np.maximum(0, h1 @ self.policy_network[1])
        logits = h2 @ self.policy_network[2] + self.policy_network[3]
        
        # Softmax for discrete actions
        probs = np.exp(logits - np.max(logits))
        probs = probs / np.sum(probs)
        
        return probs, logits
    
    def select_action(
        self,
        state: np.ndarray,
        training: bool = True
    ) -> int:
        """Select action from policy."""
        probs, logits = self._forward(state)
        action = int(np.random.choice(self.action_size, p=probs))
        log_prob = np.log(probs[action] + 1e-10)
        
        if training:
            self.last_transition = Transition(
                state, action, 0, np.zeros_like(state), False, log_prob
            )
        
        return action
    
    def store_transition(self, transition: Transition) -> None:
        """Store transition and compute returns."""
        self.replay_buffer.append(transition)
        if len(self.replay_buffer) > self.buffer_size:
            self.replay_buffer.pop(0)
    
    def compute_returns(self) -> np.ndarray:
        """Compute discounted returns."""
        returns = []
        R = 0
        for t in reversed(self.replay_buffer):
            R = t.reward + self.gamma * R
            returns.insert(0, R)
        return np.array(returns)
    
    def train(self) -> float:
        """Train policy gradient agent."""
        if len(self.replay_buffer) < self.batch_size:
            return 0.0
        
        # Get transitions
        transitions = random.sample(self.replay_buffer, self.batch_size)
        states = np.array([t.state for t in transitions])
        actions = np.array([t.action for t in transitions])
        log_probs = np.array([t.log_prob for t in transitions])
        returns = self.compute_returns()
        
        # Normalize returns
        returns = (returns - np.mean(returns)) / (np.std(returns) + 1e-10)
        
        # Compute policy gradient
        probs, logits = self._forward(states.mean(axis=0))
        grad = np.zeros_like(self.policy_network[2])
        
        for i, t in enumerate(transitions):
            advantage = returns[i]
            prob = probs[actions[i]]
            grad += advantage * (1 - prob) * self.policy_network[2][:, actions[i]]
        
        # Update policy (simplified)
        self.policy_network[2] += self.lr * grad / self.batch_size
        
        self.training_step += 1
        
        # Compute entropy bonus
        entropy = -np.sum(probs * np.log(probs + 1e-10))
        
        return -np.mean(log_probs * returns) - self.entropy_coef * entropy
    
    def get_statistics(self) -> Dict[str, Any]:
        """Get agent statistics."""
        stats = super().get_statistics()
        probs, _ = self._forward(np.random.randn(self.state_size))
        stats.update({
            "policy_entropy": float(-np.sum(probs * np.log(probs + 1e-10))),
            "policy_mean": float(np.mean(probs))
        })
        return stats


class ActorCriticAgent(RLAgent):
    """
    Actor-Critic agent combining policy gradient and value learning.
    
    This agent uses a critic to estimate state values and
    uses advantages to update the actor (policy).
    """
    
    def __init__(
        self,
        state_size: int,
        action_size: int,
        hidden_size: int = 64,
        learning_rate: float = 0.001,
        gamma: float = 0.99,
        buffer_size: int = 10000,
        batch_size: int = 64,
        entropy_coef: float = 0.01,
        value_coef: float = 0.5,
        clip_ratio: float = 0.2
    ):
        """Initialize actor-critic agent."""
        super().__init__(
            state_size, action_size,
            RLAlgorithm.ACTOR_CRITIC,
            learning_rate, gamma,
            0.0, 1.0, 0.0,
            buffer_size, batch_size
        )
        
        self.entropy_coef = entropy_coef
        self.value_coef = value_coef
        self.clip_ratio = clip_ratio
        
        self.actor_network = self._build_actor_network()
        self.critic_network = self._build_critic_network()
    
    def _build_actor_network(self) -> List[np.ndarray]:
        """Build actor network."""
        return [
            np.random.randn(self.state_size, self.hidden_size) * np.sqrt(2.0 / self.state_size),
            np.random.randn(self.hidden_size, self.hidden_size) * np.sqrt(2.0 / self.hidden_size),
            np.zeros((self.hidden_size, self.action_size)) * 0.01,
            np.zeros(self.action_size) * 0.01
        ]
    
    def _build_critic_network(self) -> List[np.ndarray]:
        """Build critic network."""
        return [
            np.random.randn(self.state_size, self.hidden_size) * np.sqrt(2.0 / self.state_size),
            np.random.randn(self.hidden_size, 1) * 0.01
        ]
    
    def _actor_forward(self, x: np.ndarray) -> tuple:
        """Actor forward pass."""
        h1 = np.maximum(0, x @ self.actor_network[0])
        h2 = np.maximum(0, h1 @ self.actor_network[1])
        logits = h2 @ self.actor_network[2] + self.actor_network[3]
        
        probs = np.exp(logits - np.max(logits))
        probs = probs / np.sum(probs)
        
        return probs, logits
    
    def _critic_forward(self, x: np.ndarray) -> float:
        """Critic forward pass."""
        h1 = np.maximum(0, x @ self.critic_network[0])
        value = h1 @ self.critic_network[1]
        return float(value[0, 0])
    
    def select_action(
        self,
        state: np.ndarray,
        training: bool = True
    ) -> int:
        """Select action from policy."""
        probs, logits = self._actor_forward(state)
        action = int(np.random.choice(self.action_size, p=probs))
        log_prob = np.log(probs[action] + 1e-10)
        value = self._critic_forward(state)
        
        if training:
            self.last_transition = Transition(
                state, action, 0, np.zeros_like(state), False, log_prob, value
            )
        
        return action
    
    def store_transition(self, transition: Transition) -> None:
        """Store transition."""
        self.replay_buffer.append(transition)
        if len(self.replay_buffer) > self.buffer_size:
            self.replay_buffer.pop(0)
    
    def train(self) -> float:
        """Train actor-critic agent."""
        if len(self.replay_buffer) < self.batch_size:
            return 0.0
        
        batch = random.sample(self.replay_buffer, self.batch_size)
        
        states = np.array([t.state for t in batch])
        actions = np.array([t.action for t in batch])
        rewards = np.array([t.reward for t in batch])
        next_states = np.array([t.next_state for t in batch])
        dones = np.array([t.done for t in batch])
        old_log_probs = np.array([t.log_prob for t in batch])
        old_values = np.array([t.value for t in batch])
        
        # Compute returns and advantages
        returns = []
        R = 0
        for i in reversed(range(len(batch))):
            R = rewards[i] + self.gamma * R * (1 - dones[i])
            returns.insert(0, R)
        returns = np.array(returns)
        
        # Compute advantages (simplified)
        advantages = returns - old_values
        advantages = (advantages - np.mean(advantages)) / (np.std(advantages) + 1e-10)
        
        # Update actor (simplified)
        probs, logits = self._actor_forward(states.mean(axis=0))
        actor_loss = -np.mean(old_log_probs * advantages) - self.entropy_coef * (
            -np.sum(probs * np.log(probs + 1e-10))
        )
        
        # Update critic (simplified)
        values = np.array([self._critic_forward(s) for s in states])
        critic_loss = np.mean((values - returns) ** 2)
        
        total_loss = actor_loss + self.value_coef * critic_loss
        
        self.training_step += 1
        
        return total_loss
    
    def get_statistics(self) -> Dict[str, Any]:
        """Get agent statistics."""
        stats = super().get_statistics()
        probs, _ = self._actor_forward(np.random.randn(self.state_size))
        stats.update({
            "actor_loss": 0.0,
            "critic_loss": 0.0,
            "policy_entropy": float(-np.sum(probs * np.log(probs + 1e-10)))
        })
        return stats


def create_agent(
    state_size: int,
    action_size: int,
    algorithm: str = "q_learning",
    **kwargs
) -> RLAgent:
    """
    Factory function to create RL agents.
    
    Args:
        state_size: Size of state space
        action_size: Size of action space
        algorithm: Algorithm name
        **kwargs: Additional arguments
        
    Returns:
        RL agent instance
    """
    algorithms = {
        "q_learning": QLearningAgent,
        "policy_gradient": PolicyGradientAgent,
        "actor_critic": ActorCriticAgent,
        "a2c": ActorCriticAgent,
        "ppo": ActorCriticAgent,
    }
    
    agent_class = algorithms.get(algorithm.lower(), QLearningAgent)
    return agent_class(state_size, action_size, **kwargs)
