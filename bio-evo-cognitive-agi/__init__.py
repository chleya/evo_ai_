"""
Bio-Evo-Cognitive-AGI Package

Bio-inspired evolutionary cognitive AGI system.
"""

from .theory.evolution_theory import EvolutionTheory
from .theory.cognition_theory import CognitionTheory
from .biology.synaptic_plasticity import SynapticPlasticity
from .biology.neuromodulation import Neuromodulation
from .biology.homeostasis import Homeostasis
from .cognition.perception import Perception
from .cognition.attention import Attention
from .cognition.memory import CognitiveMemory
from .cognition.decision import DecisionMaking

__all__ = [
    'EvolutionTheory',
    'CognitionTheory',
    'SynapticPlasticity',
    'Neuromodulation',
    'Homeostasis',
    'Perception',
    'Attention',
    'CognitiveMemory',
    'DecisionMaking',
]
