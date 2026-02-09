"""
Test module for selection strategies
"""

import unittest
import numpy as np
import sys
sys.path.append('../..')
from evo_selection.base import SelectionStrategy
from evo_selection.fitness_selection import FitnessProportionalSelection, StochasticUniversalSampling
from evo_selection.tournament import TournamentSelection, BinaryTournamentSelection
from evo_selection.rank_selection import RankSelection
from evo_selection.crowding import CrowdingDistanceSelection
from evo_selection.nsga2 import NSGA2Selection


class TestFitnessProportionalSelection(unittest.TestCase):
    """Test fitness proportional selection"""
    
    def setUp(self):
        self.population = list(range(10))
        self.fitness = np.array([0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9, 1.0])
    
    def test_select_count(self):
        selector = FitnessProportionalSelection()
        selected = selector.select(self.population, self.fitness, 5)
        self.assertEqual(len(selected), 5)
    
    def test_higher_fitness_more_likely(self):
        selector = FitnessProportionalSelection()
        selected = selector.select(self.population, self.fitness, 1000)
        # 高适应度个体(9)被选中的次数应该更多
        count_9 = selected.count(9)
        count_0 = selected.count(0)
        self.assertGreater(count_9, count_0)
    
    def test_get_info(self):
        selector = FitnessProportionalSelection()
        info = selector.get_info()
        self.assertIn('name', info)
        self.assertIn('type', info)


class TestTournamentSelection(unittest.TestCase):
    """Test tournament selection"""
    
    def setUp(self):
        self.population = list(range(20))
        self.fitness = np.arange(20)
    
    def test_select_count(self):
        selector = TournamentSelection(tournament_size=3)
        selected = selector.select(self.population, self.fitness, 10)
        self.assertEqual(len(selected), 10)
    
    def test_tournament_size(self):
        selector = TournamentSelection(tournament_size=5)
        selected = selector.select(self.population, self.fitness, 100)
        # 较高的适应度值应该更常被选中
        mean_selected = np.mean(selected)
        self.assertGreater(mean_selected, 10)
    
    def test_deterministic(self):
        selector = TournamentSelection(tournament_size=3, deterministic=True)
        selected = selector.select(self.population, self.fitness, 10)
        # 确定选择应该总是选择最高适应度
        self.assertEqual(set(selected), {19})


class TestRankSelection(unittest.TestCase):
    """Test rank selection"""
    
    def setUp(self):
        self.population = list(range(10))
        self.fitness = np.random.rand(10)
    
    def test_select_count(self):
        selector = RankSelection()
        selected = selector.select(self.population, self.fitness, 5)
        self.assertEqual(len(selected), 5)
    
    def test_get_info(self):
        selector = RankSelection(ranking_type='linear', pressure=1.5)
        info = selector.get_info()
        self.assertEqual(info['ranking_type'], 'linear')


class TestNSGA2Selection(unittest.TestCase):
    """Test NSGA-II selection"""
    
    def setUp(self):
        self.population = list(range(20))
        # 两个目标
        self.objectives = np.random.rand(20, 2)
    
    def test_pareto_front(self):
        selector = NSGA2Selection()
        front, front_obj = selector.get_pareto_front(self.population, self.objectives)
        self.assertTrue(len(front) > 0)
        self.assertEqual(len(front), len(front_obj))
    
    def test_select_count(self):
        selector = NSGA2Selection()
        selected = selector.select(self.population, np.zeros(20), 10, self.objectives)
        self.assertEqual(len(selected), 10)


if __name__ == '__main__':
    unittest.main()
