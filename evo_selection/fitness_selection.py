"""
Fitness Proportional Selection (Roulette Wheel Selection)

实现基于适应度的概率选择机制，适应度高的个体有更大概率被选中。
"""

import random
import numpy as np
from typing import List, Optional
import sys
sys.path.append('../..')
from base import SelectionStrategy


class FitnessProportionalSelection(SelectionStrategy):
    """
    适应度比例选择（轮盘赌选择）
    
    特点：
    - 适应度越高的个体，被选中的概率越大
    - 基于概率轮盘进行选择
    - 简单直观，易于实现
    
    优点：
    - 实现简单
    - 保留多样性
    
    缺点：
    - 容易受到极端适应度值影响
    - 可能陷入局部最优
    """
    
    def __init__(self, 
                 minimize: bool = False,
                 epsilon: float = 1e-10,
                 transform: str = 'linear'):
        """
        初始化适应度比例选择器
        
        Args:
            minimize: 是否最小化适应度
            epsilon: 防止除零的小常数
            transform: 适应度变换方式 ('linear', 'rank', 'sigmoid')
        """
        super().__init__(minimize=minimize)
        self.epsilon = epsilon
        self.transform = transform
    
    def select(self, 
               population: List, 
               fitness_scores: np.ndarray,
               num_select: Optional[int] = None) -> List:
        """
        基于适应度比例选择个体
        
        Args:
            population: 种群列表
            fitness_scores: 适应度分数数组
            num_select: 选择数量，默认为种群大小
            
        Returns:
            选中的个体列表
        """
        num_select = num_select or len(population)
        
        # 转换适应度（确保为正）
        if self.transform == 'linear':
            fitness = self._linear_transform(fitness_scores)
        elif self.transform == 'rank':
            fitness = self._rank_transform(fitness_scores)
        elif self.transform == 'sigmoid':
            fitness = self._sigmoid_transform(fitness_scores)
        else:
            fitness = np.maximum(fitness_scores, self.epsilon)
        
        # 计算选择概率
        total_fitness = np.sum(fitness)
        if total_fitness < self.epsilon:
            # 所有适应度相等，随机选择
            probabilities = np.ones(len(population)) / len(population)
        else:
            probabilities = fitness / total_fitness
        
        # 轮盘赌选择
        selected_indices = np.random.choice(
            len(population),
            size=num_select,
            replace=True,
            p=probabilities
        )
        
        return [population[i] for i in selected_indices]
    
    def _linear_transform(self, fitness: np.ndarray) -> np.ndarray:
        """线性变换确保适应度为正"""
        if self.minimize:
            fitness = -fitness
        
        min_fitness = np.min(fitness)
        if min_fitness < 0:
            fitness = fitness - min_fitness + self.epsilon
        
        return np.maximum(fitness, self.epsilon)
    
    def _rank_transform(self, fitness: np.ndarray) -> np.ndarray:
        """排名变换"""
        if self.minimize:
            fitness = -fitness
        
        ranks = np.argsort(np.argsort(-fitness)) + 1
        return ranks.astype(float)
    
    def _sigmoid_transform(self, fitness: np.ndarray) -> np.ndarray:
        """Sigmoid变换"""
        if self.minimize:
            fitness = -fitness
        
        # 归一化到[0, 1]
        fitness_min, fitness_max = fitness.min(), fitness.max()
        if fitness_max - fitness_min < self.epsilon:
            return np.ones_like(fitness)
        
        normalized = (fitness - fitness_min) / (fitness_max - fitness_min)
        return self.epsilon + normalized * (1 - 2 * self.epsilon)
    
    def get_info(self) -> dict:
        """获取选择器信息"""
        return {
            'name': 'FitnessProportionalSelection',
            'type': 'roulette_wheel',
            'minimize': self.minimize,
            'transform': self.transform,
            'description': '基于适应度比例的概率选择'
        }


class StochasticUniversalSampling(SelectionStrategy):
    """
    随机通用采样 (SUS)
    
    特点：
    - 轮盘赌的改进版本
    - 使用等间距指针同时选择多个个体
    - 保持种群多样性
    """
    
    def __init__(self, minimize: bool = False):
        super().__init__(minimize=minimize)
    
    def select(self, 
               population: List,
               fitness_scores: np.ndarray,
               num_select: Optional[int] = None) -> List:
        """
        使用SUS选择个体
        
        Args:
            population: 种群列表
            fitness_scores: 适应度分数数组
            num_select: 选择数量
            
        Returns:
            选中的个体列表
        """
        num_select = num_select or len(population)
        n = len(population)
        
        # 转换适应度
        if self.minimize:
            fitness = -fitness_scores
        else:
            fitness = fitness_scores
        
        fitness = np.maximum(fitness, 1e-10)
        total_fitness = np.sum(fitness)
        
        # 计算累积概率
        probabilities = fitness / total_fitness
        cumsum = np.cumsum(probabilities)
        
        # 等间距指针
        pointer_distance = 1.0 / num_select
        pointers = [random.random() * pointer_distance + i * pointer_distance 
                    for i in range(num_select)]
        
        # 选择个体
        selected = []
        for pointer in pointers:
            idx = np.searchsorted(cumsum, pointer)
            idx = min(idx, n - 1)
            selected.append(population[idx])
        
        return selected
    
    def get_info(self) -> dict:
        return {
            'name': 'StochasticUniversalSampling',
            'type': 'sus',
            'minimize': self.minimize,
            'description': '随机通用采样，保持种群多样性'
        }
