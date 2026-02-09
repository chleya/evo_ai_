"""
Attention Module

Implements attention mechanisms:
- Selective attention
- Divided attention
- Sustained attention
- Attention switching
"""

import numpy as np
from typing import List, Dict, Optional, Tuple
from dataclasses import dataclass
from enum import Enum


class AttentionType(Enum):
    """Types of attention."""
    SELECTIVE = "selective"
    DIVIDED = "divided"
    SUSTAINED = "sustained"
    EXECUTIVE = "executive"


@dataclass
class AttentionState:
    """Represents the current attention state."""
    focus_location: np.ndarray
    focus_intensity: float
    distraction_level: float
    switch_cost: float


class AttentionMechanism:
    """
    Implements attention allocation and control.
    """
    
    def __init__(self, feature_dim: int = 256,
                 capacity: float = 1.0):
        self.feature_dim = feature_dim
        self.capacity = capacity
        
        # Attention weights
        self.focus_weights = np.ones(feature_dim) / feature_dim
        self.inhibition_weights = np.zeros(feature_dim)
        
        # State
        self.current_focus = np.zeros(feature_dim)
        self.attention_reserve = capacity
    
    def compute_salience(self, features: np.ndarray) -> np.ndarray:
        """Compute salience map from features."""
        # Salience based on feature magnitude and novelty
        magnitude = np.abs(features)
        
        # Novelty (deviation from recent average)
        novelty = np.abs(features - self.current_focus)
        
        salience = magnitude + 0.5 * novelty
        return salience
    
    def allocate_attention(self, features: np.ndarray,
                          salience: np.ndarray = None,
                          goals: List = None) -> Tuple[np.ndarray, AttentionState]:
        """Allocate attention across features."""
        if salience is None:
            salience = self.compute_salience(features)
        
        # Goal modulation
        if goals:
            goal_weights = self._compute_goal_weights(goals)
            salience = salience * goal_weights
        
        # Normalize to capacity
        total_salience = np.sum(salience) + 1e-8
        normalized = salience / total_salience * self.capacity
        
        # Spotlight attention (winner-take-all with inhibition)
        top_k = int(self.capacity * 10)  # Top 10% get attention
        top_indices = np.argsort(salience)[-top_k:]
        
        attention_map = np.zeros(self.feature_dim)
        attention_map[top_indices] = salience[top_indices]
        attention_map = attention_map / (np.sum(attention_map) + 1e-8)
        
        # Update focus
        self.current_focus = attention_map
        
        state = AttentionState(
            focus_location=attention_map,
            focus_intensity=np.mean(attention_map[top_indices]) if top_indices.size > 0 else 0.0,
            distraction_level=1.0 - self.capacity,
            switch_cost=0.0
        )
        
        return attention_map, state
    
    def _compute_goal_weights(self, goals: List) -> np.ndarray:
        """Compute attention weights based on goals."""
        weights = np.ones(self.feature_dim)
        
        for goal in goals:
            if hasattr(goal, 'attention_bias'):
                weights = weights * (1 + goal.attention_bias)
        
        return weights
    
    def attend_to_location(self, features: np.ndarray,
                           location: np.ndarray) -> np.ndarray:
        """Shift attention to a specific location."""
        # Attention shift cost
        shift_cost = np.sum(np.abs(self.current_focus - location))
        
        # Smooth transition
        new_focus = 0.8 * location + 0.2 * self.current_focus
        
        self.current_focus = new_focus
        
        return new_focus, shift_cost
    
    def suppress_distraction(self, features: np.ndarray,
                            threshold: float = 0.5) -> np.ndarray:
        """Suppress distracting features."""
        distraction_mask = np.abs(features) < threshold
        
        # Strong inhibition of distractions
        inhibited = np.where(distraction_mask, features * 0.1, features)
        
        return inhibited
    
    def get_attention_stats(self) -> Dict:
        """Get attention statistics."""
        return {
            'focus_entropy': -np.sum(self.current_focus * np.log(self.current_focus + 1e-8)),
            'capacity_used': np.sum(self.current_focus),
            'focus_peaks': np.max(self.current_focus),
            'attention_reserve': self.attention_reserve
        }


class SelectiveAttention(AttentionMechanism):
    """
    Implements selective attention - focusing on relevant stimuli.
    """
    
    def __init__(self, feature_dim: int = 256):
        super().__init__(feature_dim)
        self.filter_weights = np.ones(feature_dim)
    
    def filter(self, features: np.ndarray,
               relevance: np.ndarray) -> np.ndarray:
        """Filter features based on relevance."""
        relevance = np.clip(relevance, 0, 1)
        
        filtered = features * relevance
        
        # Learn filter weights
        self.filter_weights = 0.9 * self.filter_weights + 0.1 * relevance
        
        return filtered
    
    def enhance_relevant(self, features: np.ndarray,
                         relevance: np.ndarray) -> np.ndarray:
        """Enhance relevant features."""
        enhanced = features * (1 + relevance)
        return enhanced


class DividedAttention(AttentionMechanism):
    """
    Implements divided attention - distributing attention across tasks.
    """
    
    def __init__(self, feature_dim: int = 256, n_tasks: int = 2):
        super().__init__(feature_dim)
        self.n_tasks = n_tasks
        self.task_allocations = np.ones(n_tasks) / n_tasks
        self.task_performance = np.zeros(n_tasks)
    
    def allocate_across_tasks(self, task_features: List[np.ndarray]) -> List[np.ndarray]:
        """Allocate attention across multiple tasks."""
        results = []
        
        for i, features in enumerate(task_features):
            allocation = self.task_allocations[i]
            
            # Allocate portion of attention
            attended = features * allocation
            results.append(attended)
            
            # Performance update (simplified)
            self.task_performance[i] = 0.9 * self.task_performance[i] + \
                                        0.1 * np.mean(np.abs(features))
        
        # Reallocate based on performance
        total_perf = np.sum(self.task_performance) + 1e-8
        self.task_allocations = self.task_performance / total_perf
        
        return results
    
    def adjust_division(self, priorities: np.ndarray) -> None:
        """Adjust attention division based on priorities."""
        priorities = np.clip(priorities, 0, 1)
        total_priority = np.sum(priorities) + 1e-8
        self.task_allocations = priorities / total_priority


class SustainedAttention(AttentionMechanism):
    """
    Implements sustained attention - maintaining focus over time.
    """
    
    def __init__(self, feature_dim: int = 256, decay_rate: float = 0.01):
        super().__init__(feature_dim)
        self.decay_rate = decay_rate
        self.vigilance = 1.0
        self.fatigue = 0.0
    
    def maintain_focus(self, features: np.ndarray,
                       target_features: np.ndarray) -> Tuple[np.ndarray, float]:
        """Maintain focus on target over time."""
        # Vigilance decreases over time
        self.vigilance *= (1 - self.decay_rate)
        
        # Fatigue increases
        self.fatigue = 1.0 - self.vigilance
        
        # Attention effectiveness
        effectiveness = self.vigilance * (1 - self.fatigue)
        
        # Focus on target
        attention = self._match_target(features, target_features)
        
        attended = features * attention * effectiveness
        
        return attended, effectiveness
    
    def _match_target(self, features: np.ndarray,
                       target: np.ndarray) -> np.ndarray:
        """Compute matching score with target."""
        similarity = np.dot(features, target) / \
                     (np.linalg.norm(features) * np.linalg.norm(target) + 1e-8)
        return np.ones_like(features) * (similarity + 0.5)
    
    def reset_vigilance(self) -> None:
        """Reset vigilance after break."""
        self.vigilance = 1.0
        self.fatigue = 0.0
    
    def get_vigilance_report(self) -> Dict:
        """Get vigilance status report."""
        return {
            'vigilance': self.vigilance,
            'fatigue': self.fatigue,
            'attention_span': 1.0 / self.decay_rate if self.decay_rate > 0 else float('inf')
        }
