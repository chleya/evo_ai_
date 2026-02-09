"""
Perception Module

Implements perceptual processing:
- Feature extraction
- Pattern recognition
- Sensory integration
- Perceptual inference
"""

import numpy as np
from typing import List, Dict, Optional, Tuple
from dataclasses import dataclass


@dataclass
class PerceptualFeature:
    """Represents a perceptual feature."""
    name: str
    value: float
    confidence: float
    category: str


class PerceptionModule:
    """
    Implements perceptual processing and feature extraction.
    """
    
    def __init__(self, feature_dim: int = 256,
                 n_categories: int = 10):
        self.feature_dim = feature_dim
        self.n_categories = n_categories
        
        # Feature detectors (learned)
        self.feature_detectors = np.random.randn(feature_dim, feature_dim) * 0.1
        
        # Category prototypes
        self.category_prototypes = np.random.randn(n_categories, feature_dim) * 0.1
        
        # Feature statistics
        self.input_stats = {'mean': 0, 'std': 1}
    
    def extract_features(self, sensory_input: np.ndarray) -> np.ndarray:
        """Extract features from sensory input."""
        # Normalize input
        normalized = (sensory_input - self.input_stats['mean']) / \
                     (self.input_stats['std'] + 1e-8)
        
        # Apply feature detectors
        features = np.dot(self.feature_detectors, normalized)
        
        # Non-linear activation
        features = np.tanh(features)
        
        return features
    
    def recognize_pattern(self, features: np.ndarray) -> Tuple[int, float]:
        """Recognize pattern against category prototypes."""
        # Compute similarities
        similarities = []
        for prototype in self.category_prototypes:
            sim = np.dot(features, prototype) / \
                  (np.linalg.norm(features) * np.linalg.norm(prototype) + 1e-8)
            similarities.append(sim)
        
        similarities = np.array(similarities)
        
        # Best match
        best_category = np.argmax(similarities)
        confidence = similarities[best_category]
        
        return best_category, confidence
    
    def update_prototypes(self, features: np.ndarray,
                          category: int,
                          learning_rate: float = 0.01) -> None:
        """Update category prototype based on new example."""
        self.category_prototypes[category] += learning_rate * \
                                               (features - self.category_prototypes[category])
    
    def process(self, sensory_input: np.ndarray) -> Dict:
        """Complete perceptual processing pipeline."""
        # Extract features
        features = self.extract_features(sensory_input)
        
        # Recognize pattern
        category, confidence = self.recognize_pattern(features)
        
        # Update statistics
        self.input_stats['mean'] = 0.9 * self.input_stats['mean'] + 0.1 * np.mean(sensory_input)
        self.input_stats['std'] = 0.9 * self.input_stats['std'] + 0.1 * np.std(sensory_input)
        
        return {
            'features': features,
            'category': category,
            'confidence': confidence,
            'input_stats': self.input_stats
        }
    
    def feature_importance(self, features: np.ndarray) -> np.ndarray:
        """Compute feature importance for interpretation."""
        importance = np.abs(features)
        importance = importance / (np.sum(importance) + 1e-8)
        return importance


class SensoryIntegration:
    """
    Integrates multiple sensory modalities.
    """
    
    def __init__(self, modalities: List[str]):
        self.modalities = modalities
        self.weights = {m: 1.0 / len(modalities) for m in modalities}
        self.cross_modal_links = {}
    
    def integrate(self, sensory_data: Dict[str, np.ndarray]) -> np.ndarray:
        """Integrate sensory data from multiple modalities."""
        integrated = np.zeros(256)  # Common feature space
        
        total_weight = 0.0
        
        for modality, data in sensory_data.items():
            weight = self.weights.get(modality, 1.0)
            integrated += weight * data[:256]
            total_weight += weight
        
        # Normalize
        if total_weight > 0:
            integrated /= total_weight
        
        return integrated
    
    def update_weights(self, modality: str,
                        performance: float) -> None:
        """Update modality weights based on performance."""
        current_weight = self.weights.get(modality, 1.0)
        self.weights[modality] = current_weight * (1 + 0.1 * (performance - 0.5))
        self.weights[modality] = np.clip(self.weights[modality], 0.1, 2.0)


class PerceptualInference:
    """
    Implements perceptual inference - filling in missing information.
    """
    
    def __init__(self, prior_strength: float = 0.5):
        self.prior_strength = prior_strength
        self.priors = {}  # Learned priors
    
    def infer(self, observation: np.ndarray,
              context: Dict = None) -> np.ndarray:
        """Perform perceptual inference."""
        # Apply prior knowledge
        prior = self._get_prior(context)
        
        # Bayesian inference (simplified)
        posterior = (1 - self.prior_strength) * observation + \
                    self.prior_strength * prior
        
        return posterior
    
    def _get_prior(self, context: Dict = None) -> np.ndarray:
        """Get prior based on context."""
        if context is None:
            return np.zeros(256)
        
        context_key = str(context.get('scene', 'default'))
        
        if context_key not in self.priors:
            self.priors[context_key] = np.random.randn(256) * 0.1
        
        return self.priors[context_key]
    
    def learn_prior(self, context: str,
                    examples: List[np.ndarray]) -> None:
        """Learn prior from examples."""
        if not examples:
            return
        
        prior = np.mean(examples, axis=0)
        self.priors[context] = prior
