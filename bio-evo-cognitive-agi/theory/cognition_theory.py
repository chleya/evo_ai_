"""
Cognition Theory Module

Implements cognitive mechanisms including perception,
attention, memory, and decision-making.
"""

import numpy as np
from typing import List, Dict, Optional, Tuple
from dataclasses import dataclass
from abc import ABC, abstractmethod
import random


@dataclass
class Percept:
    """Represents a perceptual input."""
    features: np.ndarray
    confidence: float = 1.0
    timestamp: float = 0.0


@dataclass
class Attention:
    """Represents attention allocation."""
    focus: np.ndarray
    intensity: float = 1.0
    duration: float = 0.0


@dataclass
class MemoryItem:
    """Represents a memory item."""
    content: np.ndarray
    strength: float = 1.0
    timestamp: float = 0.0
    access_count: int = 0


class CognitiveArchitecture(ABC):
    """Abstract base class for cognitive architectures."""
    
    @abstractmethod
    def perceive(self, sensory_input: np.ndarray) -> Percept:
        """Process sensory input into perceptual representation."""
        pass
    
    @abstractmethod
    def attend(self, percept: Percept, goals: List) -> Attention:
        """Allocate attention based on percept and goals."""
        pass
    
    @abstractmethod
    def remember(self, item: MemoryItem) -> None:
        """Store item in memory."""
        pass
    
    @abstractmethod
    def recall(self, cue: np.ndarray) -> Optional[MemoryItem]:
        """Retrieve memory item based on cue."""
        pass
    
    @abstractmethod
    def decide(self, options: List, context: Dict) -> int:
        """Select an option based on context."""
        pass


class Perception:
    """Perceptual processing module."""
    
    def __init__(self, feature_dim: int = 128):
        self.feature_dim = feature_dim
        self.feature_extractors = []
        self.normalization_stats = {'mean': 0, 'std': 1}
    
    def extract_features(self, sensory_input: np.ndarray) -> np.ndarray:
        """Extract features from sensory input."""
        # Simple feature extraction: normalize and project
        normalized = (sensory_input - self.normalization_stats['mean']) / \
                     (self.normalization_stats['std'] + 1e-8)
        
        # Add some feature detectors
        features = np.concatenate([
            normalized,
            np.abs(np.fft.fft(normalized)).real[:self.feature_dim // 2]
        ])
        
        # Pad or truncate to feature_dim
        if len(features) < self.feature_dim:
            features = np.pad(features, (0, self.feature_dim - len(features)))
        else:
            features = features[:self.feature_dim]
        
        return features
    
    def process(self, sensory_input: np.ndarray) -> Percept:
        """Complete perceptual processing pipeline."""
        features = self.extract_features(sensory_input)
        
        # Estimate confidence based on signal strength
        signal_strength = np.mean(np.abs(sensory_input))
        confidence = min(1.0, signal_strength / (np.std(sensory_input) + 1e-8))
        
        return Percept(
            features=features,
            confidence=confidence,
            timestamp=0.0
        )


class Attention:
    """Attention mechanism for cognitive processing."""
    
    def __init__(self, feature_dim: int = 128):
        self.feature_dim = feature_dim
        self.focus_weights = np.ones(feature_dim) / feature_dim
        self.attention_capacity = 1.0
        self.inhibition_factor = 0.1
    
    def compute_attention_weights(self, features: np.ndarray,
                                   salience_map: np.ndarray = None) -> np.ndarray:
        """Compute attention weights based on features and salience."""
        if salience_map is None:
            salience_map = np.ones_like(features)
        
        # Combine feature-driven and salience-driven attention
        combined = np.abs(features) * salience_map
        
        # Softmax normalization
        exp_weights = np.exp(combined - np.max(combined))
        weights = exp_weights / (np.sum(exp_weights) + 1e-8)
        
        return weights
    
    def attend(self, features: np.ndarray,
               attention_weights: np.ndarray = None) -> np.ndarray:
        """Apply attention to features."""
        if attention_weights is None:
            attention_weights = self.compute_attention_weights(features)
        
        attended = features * attention_weights * self.attention_capacity
        
        # Lateral inhibition for spotlight attention
        attended = attended * (1 - self.inhibition_factor) + \
                   np.mean(attended) * self.inhibition_factor
        
        return attended
    
    def shift_attention(self, current_focus: np.ndarray,
                        new_location: np.ndarray,
                        shift_cost: float = 0.1) -> np.ndarray:
        """Shift attention to a new location."""
        # Attention decays when shifting
        decayed_focus = current_focus * (1 - shift_cost)
        
        # New attention at target location
        new_attention = new_location * shift_cost
        
        return decayed_focus + new_attention


class CognitiveMemory:
    """Cognitive memory system with encoding, storage, and retrieval."""
    
    def __init__(self, capacity: int = 1000, decay_rate: float = 0.01):
        self.capacity = capacity
        self.decay_rate = decay_rate
        self.items: List[MemoryItem] = []
        self.associations: Dict[int, List[int]] = {}  # index -> associated indices
    
    def encode(self, content: np.ndarray,
               strength: float = 1.0) -> MemoryItem:
        """Encode new content into memory."""
        item = MemoryItem(
            content=content,
            strength=strength,
            timestamp=0.0,
            access_count=0
        )
        
        # Check capacity
        if len(self.items) >= self.capacity:
            # Remove weakest memory
            weakest_idx = np.argmin([i.strength for i in self.items])
            self.items.pop(weakest_idx)
        
        self.items.append(item)
        return item
    
    def retrieve(self, cue: np.ndarray,
                 threshold: float = 0.5) -> Optional[MemoryItem]:
        """Retrieve memory based on cue."""
        if not self.items:
            return None
        
        # Compute similarities
        similarities = []
        for i, item in enumerate(self.items):
            similarity = self._compute_similarity(cue, item.content)
            similarities.append((i, similarity))
        
        # Find best match
        similarities.sort(key=lambda x: x[1], reverse=True)
        
        if similarities[0][1] > threshold:
            idx = similarities[0][0]
            self.items[idx].access_count += 1
            self.items[idx].strength = min(1.0, self.items[idx].strength + 0.01)
            return self.items[idx]
        
        return None
    
    def consolidate(self):
        """Apply memory consolidation (decay weaker memories)."""
        for item in self.items:
            item.strength *= (1 - self.decay_rate)
        
        # Remove items below threshold
        self.items = [i for i in self.items if i.strength > 0.1]
    
    def _compute_similarity(self, a: np.ndarray,
                            b: np.ndarray) -> float:
        """Compute similarity between two vectors."""
        dot_product = np.dot(a, b)
        norm_a = np.linalg.norm(a) + 1e-8
        norm_b = np.linalg.norm(b) + 1e-8
        return dot_product / (norm_a * norm_b)


class DecisionMaking:
    """Decision-making module with multiple strategies."""
    
    def __init__(self, exploration_rate: float = 0.2):
        self.exploration_rate = exploration_rate
        self.learning_rate = 0.1
        self.value_estimates: Dict[int, float] = {}
    
    def softmax_choice(self, values: np.ndarray,
                       temperature: float = 1.0) -> int:
        """Choose action using softmax over values."""
        # Add exploration
        noise = np.random.gumbel(0, 0.1, len(values))
        noisy_values = values + noise * (1 - temperature)
        
        # Temperature scaling
        exp_values = np.exp(noisy_values / (temperature + 1e-8))
        probs = exp_values / np.sum(exp_values)
        
        # Sample
        return np.random.choice(len(values), p=probs)
    
    def epsilon_greedy(self, values: np.ndarray,
                       epsilon: float = None) -> int:
        """Choose using epsilon-greedy strategy."""
        if epsilon is None:
            epsilon = self.exploration_rate
        
        if np.random.random() < epsilon:
            # Explore
            return np.random.randint(len(values))
        else:
            # Exploit
            return np.argmax(values)
    
    def multi_attribute_decision(self, options: List[np.ndarray],
                                  weights: np.ndarray) -> int:
        """Make decision based on multiple attributes."""
        scores = []
        for option in options:
            score = np.dot(option, weights)
            scores.append(score)
        
        return self.softmax_choice(np.array(scores))
    
    def update_value(self, option_idx: int,
                      reward: float) -> None:
        """Update value estimate for an option."""
        if option_idx not in self.value_estimates:
            self.value_estimates[option_idx] = 0.0
        
        # Simple reinforcement learning update
        self.value_estimates[option_idx] += self.learning_rate * \
                                            (reward - self.value_estimates[option_idx])
