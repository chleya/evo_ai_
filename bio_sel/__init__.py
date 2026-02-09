"""
Bio-SEL Package

Self-Evolving Learning system combining selection, evolution, and learning.
"""

from .theory.sel_theory import SELTheory
from .selection.fitness_selection import FitnessSelection
from .selection.novelty_selection import NoveltySelection
from .evolution.genetic_operators import GeneticOperators
from .evolution.population import Population
from .learning.hebbian import HebbianLearning
from .learning.reinforcement import ReinforcementLearning

__all__ = [
    'SELTheory',
    'FitnessSelection',
    'NoveltySelection',
    'GeneticOperators',
    'Population',
    'HebbianLearning',
    'ReinforcementLearning',
]
