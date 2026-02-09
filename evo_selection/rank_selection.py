"""
Rank-based Selection (排名选择)

基于个体在种群中的排名进行选择，避免适应度尺度问题。
"""

import random
import numpy as np
from typing import List, Optional
import sys
sys.path.append('../..')
from base import SelectionStrategy


class RankSelection(SelectionStrategy):
    """
    排名选择
    
    特点：
    - 根据适应度排名进行选择
    - 不依赖适应度的绝对值
    - 避免极端适应度值的影响
    
    优点：
    - 避免过早收敛
    - 对适应度尺度不敏感
    - 保持种群多样性
    """
    
    def __init__(self, 
                 minimize: bool = False,
                 ranking_type: str = 'linear',
                 pressure: float = 1.5):
        """
        初始化排名选择器
        
        Args:
            minimize: 是否最小化适应度
            ranking_type: 排名类型 ('linear', 'exponential')
            pressure: 选择压力 (1.0 ~ 2.0)
        """
        super().__init__(minimize=minimize)
        self.ranking_type = ranking_type
        self.pressure = pressure
    
    def select(self,
               population: List,
               fitness_scores: np.ndarray,
               num_select: Optional[int] = None) -> List:
        """
        排名选择
        
        Args:
            population: 种群列表
            fitness_scores: 适应度分数数组
            num_select: 选择数量
            
        Returns:
            选中的个体列表
        """
        num_select = num_select or len(population)
        n = len(population)
        
        # 计算排名
        if self.minimize:
            ranks = np.argsort(np.argsort(fitness_scores))
        else:
            ranks = np.argsort(np.argsort(-fitness_scores))
        
        # 排名从1开始
        ranks = ranks + 1
        
        # 计算选择概率
        if self.ranking_type == 'linear':
            probabilities = self._linear_probability(n, ranks)
        else:
            probabilities = self._exponential_probability(n, ranks)
        
        # 选择
        selected_indices = np.random.choice(
            n,
            size=num_select,
            replace=True,
            p=probabilities
        )
        
        return [population[i] for i in selected_indices]
    
    def _linear_probability(self, n: int, ranks: np.ndarray) -> np.ndarray:
        """线性排名概率"""
        # P(i) = (2 - pressure) / n + 2 * pressure * (rank(i) - 1) / (n - 1)
        base_prob = (2 - self.pressure) / n
        rank_factor = 2 * self.pressure * (ranks - 1) / max(n - 1, 1)
        probs = base_prob + rank_factor
        return np.maximum(probs, 0)
    
    def _exponential_probability(self, n: int, ranks: np.ndarray) -> np.ndarray:
        """指数排名概率"""
        # 使用指数分布
        c = 1 - np.exp(-self.pressure)
        probs = c * np.exp(-self.pressure * (ranks - 1) / (n - 1))
        return probs / probs.sum()
    
    def get_info(self) -> dict:
        return {
            'name': 'RankSelection',
            'type': 'rank',
            'minimize': self.minimize,
            'ranking_type': self.ranking_type,
            'pressure': self.pressure,
            'description': '基于排名的选择，避免适应度尺度问题'
        }


class LinearRankingSelection(RankSelection):
    """
    线性排名选择
    
    简化版本，固定使用线性排名
    """
    
    def __init__(self, minimize: bool = False, pressure: float = 1.5):
        super().__init__(minimize=minimize, ranking_type='linear', pressure=pressure)
    
    def get_info(self) -> dict:
        info = super().get_info()
        info['name'] = 'LinearRankingSelection'
        return info


class ExponentialRankingSelection(RankSelection):
    """
    指数排名选择
    
    使用指数排名分布，提供更强的选择压力
    """
    
    def __init__(self, minimize: bool = False, pressure: float = 1.5):
        super().__init__(minimize=minimize, ranking_type='exponential', pressure=pressure)
    
    def get_info(self) -> dict:
        info = super().get_info()
        info['name'] = 'ExponentialRankingSelection'
        return info


class WindowRankingSelection(RankSelection):
    """
    窗口排名选择
    
    只考虑最近几代的适应度值
    """
    
    def __init__(self, window_size: int = 10, minimize: bool = False, pressure: float = 1.5):
        super().__init__(minimize=minimize, ranking_type='linear', pressure=pressure)
        self.window_size = window_size
        self.fitness_history = []
    
    def add_fitness_history(self, fitness_scores: np.ndarray):
        """添加历史适应度"""
        self.fitness_history.append(fitness_scores.copy())
        if len(self.fitness_history) > self.window_size:
            self.fitness_history.pop(0)
    
    def select(self,
               population: List,
               fitness_scores: np.ndarray,
               num_select: Optional[int] = None) -> List:
        self.add_fitness_history(fitness_scores)
        return super().select(population, fitness_scores, num_select)
    
    def get_info(self) -> dict:
        return {
            'name': 'WindowRankingSelection',
            'type': 'window_rank',
            'window_size': self.window_size,
            'minimize': self.minimize,
            'pressure': self.pressure,
            'description': '窗口排名选择，基于最近历史适应度'
        }
