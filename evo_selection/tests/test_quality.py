"""
Test module for quality assessment
"""

import unittest
import numpy as np
import sys
sys.path.append('../..')
from evo_selection.quality import (
    QualityAssessment, 
    QualityMetrics,
    HypervolumeIndicator,
    QualitySelector
)


class TestQualityAssessment(unittest.TestCase):
    """Test quality assessment"""
    
    def setUp(self):
        self.fitness = np.array([0.1, 0.5, 0.3, 0.8, 0.6, 0.9, 0.2, 0.7, 0.4, 0.5])
        self.assessor = QualityAssessment()
    
    def test_calculate_metrics(self):
        metrics = self.assessor.calculate_metrics(self.fitness)
        self.assertIsInstance(metrics, QualityMetrics)
        self.assertGreater(metrics.mean, 0)
        self.assertGreater(metrics.diversity, 0)
    
    def test_calculate_diversity(self):
        diversity = self.assessor._calculate_diversity(self.fitness)
        self.assertGreater(diversity, 0)
    
    def test_calculate_fitness_ratio(self):
        ratio = self.assessor.calculate_fitness_ratio(self.fitness, baseline=0.5)
        self.assertIsInstance(ratio, float)
    
    def test_evaluate_selection_quality(self):
        selected = np.array([0.6, 0.7, 0.8, 0.9, 0.95])
        original = np.array([0.1, 0.2, 0.3, 0.4, 0.5])
        result = self.assessor.evaluate_selection_quality(selected, original)
        self.assertIn('improvement', result)
        self.assertIn('selection_diversity', result)
        self.assertGreater(result['improvement'], 0)


class TestHypervolumeIndicator(unittest.TestCase):
    """Test hypervolume indicator"""
    
    def setUp(self):
        self.objectives = np.random.rand(20, 2)
        self.indicator = HypervolumeIndicator()
    
    def test_calculate(self):
        hypervolume = self.indicator.calculate(self.objectives)
        self.assertGreater(hypervolume, 0)
    
    def test_with_reference(self):
        ref = np.array([1.5, 1.5])
        indicator = HypervolumeIndicator(reference_point=ref)
        hypervolume = indicator.calculate(self.objectives)
        self.assertGreater(hypervolume, 0)


class TestQualitySelector(unittest.TestCase):
    """Test quality selector"""
    
    def setUp(self):
        self.population = list(range(10))
        self.fitness = np.array([0.1, 0.3, 0.5, 0.7, 0.9, 0.2, 0.4, 0.6, 0.8, 1.0])
        self.selector = QualitySelector()
    
    def test_select_count(self):
        selected = self.selector.select(self.population, self.fitness, 5)
        self.assertEqual(len(selected), 5)
    
    def test_get_info(self):
        info = self.selector.get_info()
        self.assertIn('weights', info)


if __name__ == '__main__':
    unittest.main()
