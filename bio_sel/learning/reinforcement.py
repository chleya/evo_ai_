"""
Reinforcement Learning Module

Implements reinforcement learning for Bio-SEL.
"""

import numpy as np
from typing import List, Dict, Optional, Tuple
from dataclasses import dataclass
from abc import ABC, abstractmethod


@dataclass
class RLConfig:
    """Configuration for reinforcement learning."""
    learning_rate: float = 0.1
    discount_factor: float = 0.95
    exploration_rate: float = 0.2


class QLearning:
    """
    Q-Learning algorithm.
    """
    
    def __init__(self, n_states: int,
                 n_actions: int,
                 config: RLConfig = None):
        self.n_states = n_states
        self.n_actions = n_actions
        self.config = config or RLConfig()
        
        self.learning_rate = self.config.learning_rate
        self.discount_factor = self.config.discount_factor
        self.exploration_rate = self.config.exploration_rate
        
        # Q-table
        self.q_table = np.zeros((n_states, n_actions))
    
    def select_action(self,
                      state: int,
                      mode: str = "epsilon_greedy") -> int:
        """Select action using specified policy."""
        if mode == "epsilon_greedy":
            if np.random.random() < self.exploration_rate:
                return np.random.randint(self.n_actions)
            else:
                return np.argmax(self.q_table[state])
        elif mode == "greedy":
            return np.argmax(self.q_table[state])
        elif mode == "softmax":
            probs = self.softmax(self.q_table[state])
            return np.random.choice(self.n_actions, p=probs)
        else:
            return np.argmax(self.q_table[state])
    
    def softmax(self, values: np.ndarray) -> np.ndarray:
        """Compute softmax probabilities."""
        exp_values = np.exp(values - np.max(values))
        return exp_values / np.sum(exp_values)
    
    def update(self,
              state: int,
              action: int,
              reward: float,
              next_state: int,
              done: bool = False) -> float:
        """Update Q-value."""
        # TD target
        if done:
            target = reward
        else:
            target = reward + self.discount_factor * np.max(self.q_table[next_state])
        
        # TD error
        td_error = target - self.q_table[state, action]
        
        # Update Q-value
        self.q_table[state, action] += self.learning_rate * td_error
        
        return td_error
    
    def train(self,
             env,
             n_episodes: int = 1000,
             max_steps: int = 100) -> Dict:
        """Train agent on environment."""
        episode_rewards = []
        episode_lengths = []
        
        for episode in range(n_episodes):
            state = env.reset()
            total_reward = 0
            
            for step in range(max_steps):
                # Select action
                action = self.select_action(state)
                
                # Take action
                next_state, reward, done, _ = env.step(action)
                
                # Update
                self.update(state, action, reward, next_state, done)
                
                total_reward += reward
                state = next_state
                
                if done:
                    break
            
            episode_rewards.append(total_reward)
            episode_lengths.append(step + 1)
        
        return {
            'avg_reward': np.mean(episode_rewards[-100:]),
            'avg_length': np.mean(episode_lengths[-100:]),
            'final_q_table': self.q_table.copy()
        }


class SARSALearning:
    """
    SARSA (State-Action-Reward-State-Action) algorithm.
    """
    
    def __init__(self, n_states: int,
                 n_actions: int,
                 config: RLConfig = None):
        self.n_states = n_states
        self.n_actions = n_actions
        self.config = config or RLConfig()
        
        self.learning_rate = self.config.learning_rate
        self.discount_factor = self.config.discount_factor
        self.exploration_rate = self.config.exploration_rate
        
        self.q_table = np.zeros((n_states, n_actions))
    
    def select_action(self, state: int) -> int:
        """Select action using epsilon-greedy policy."""
        if np.random.random() < self.exploration_rate:
            return np.random.randint(self.n_actions)
        else:
            return np.argmax(self.q_table[state])
    
    def update(self,
              state: int,
              action: int,
              reward: float,
              next_state: int,
              next_action: int,
              done: bool = False) -> float:
        """Update Q-value using SARSA."""
        if done:
            target = reward
        else:
            target = reward + self.discount_factor * self.q_table[next_state, next_action]
        
        td_error = target - self.q_table[state, action]
        self.q_table[state, action] += self.learning_rate * td_error
        
        return td_error
    
    def train(self,
             env,
             n_episodes: int = 1000,
             max_steps: int = 100) -> Dict:
        """Train agent on environment."""
        episode_rewards = []
        
        for episode in range(n_episodes):
            state = env.reset()
            action = self.select_action(state)
            total_reward = 0
            
            for step in range(max_steps):
                # Take action
                next_state, reward, done, _ = env.step(action)
                
                # Select next action
                if done:
                    next_action = 0
                else:
                    next_action = self.select_action(next_state)
                
                # Update
                self.update(state, action, reward, next_state, next_action, done)
                
                total_reward += reward
                state, action = next_state, next_action
                
                if done:
                    break
            
            episode_rewards.append(total_reward)
        
        return {
            'avg_reward': np.mean(episode_rewards[-100:])
        }


class ActorCritic:
    """
    Actor-Critic architecture for policy gradient methods.
    """
    
    def __init__(self, n_states: int,
                 n_actions: int,
                 actor_lr: float = 0.01,
                 critic_lr: float = 0.1,
                 gamma: float = 0.95):
        self.n_states = n_states
        self.n_actions = n_actions
        
        # Actor (policy)
        self.actor_weights = np.random.randn(n_states, n_actions) * 0.1
        
        # Critic (value function)
        self.critic_weights = np.zeros(n_states)
        
        self.actor_lr = actor_lr
        self.critic_lr = critic_lr
        self.gamma = gamma
    
    def get_policy(self, state: int) -> np.ndarray:
        """Get action probabilities."""
        logits = self.actor_weights[state]
        exp_logits = np.exp(logits - np.max(logits))
        return exp_logits / np.sum(exp_logits)
    
    def get_value(self, state: int) -> float:
        """Get state value estimate."""
        return self.critic_weights[state]
    
    def select_action(self, state: int) -> int:
        """Select action from policy."""
        probs = self.get_policy(state)
        return np.random.choice(self.n_actions, p=probs)
    
    def update(self,
              state: int,
              action: int,
              reward: float,
              next_state: int,
              done: bool = False) -> None:
        """Update actor and critic."""
        # TD target
        if done:
            target = reward
        else:
            target = reward + self.gamma * self.get_value(next_state)
        
        # TD error
        td_error = target - self.get_value(state)
        
        # Update critic
        self.critic_weights[state] += self.critic_lr * td_error
        
        # Update actor
        probs = self.get_policy(state)
        advantage = td_error
        
        for a in range(self.n_actions):
            if a == action:
                gradient = 1 - probs[a]
            else:
                gradient = -probs[a]
            
            self.actor_weights[state, a] += self.actor_lr * advantage * gradient
    
    def train(self,
             env,
             n_episodes: int = 1000,
             max_steps: int = 100) -> Dict:
        """Train agent on environment."""
        episode_rewards = []
        
        for episode in range(n_episodes):
            state = env.reset()
            action = self.select_action(state)
            total_reward = 0
            
            for step in range(max_steps):
                next_state, reward, done, _ = env.step(action)
                
                self.update(state, action, reward, next_state, done)
                
                total_reward += reward
                state = self.get_value(state)  # Simplified
                action = self.select_action(state)
                
                if done:
                    break
            
            episode_rewards.append(total_reward)
        
        return {
            'avg_reward': np.mean(episode_rewards[-100:])
        }
