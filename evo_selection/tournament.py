"""
Tournament Selection (锦标赛选择)

实现锦标赛选择机制，通过随机竞争选择优秀个体。
"""

import random
import numpy as np
from typing import List, Optional, Callable
import sys
sys.path.append('../..')
from base import SelectionStrategy


class TournamentSelection(SelectionStrategy):
    """
    锦标赛选择
    
    特点：
    - 随机选择k个个体进行竞争
    - 适应度最高的个体被选中
    - 选择压力可通过锦标赛大小调节
    
    优点：
    - 简单高效
    - 可调节选择压力
    - 保持种群多样性
    """
    
    def __init__(self, 
                 tournament_size: int = 3,
                 minimize: bool = False,
                 probability: float = 1.0,
                 deterministic: bool = False):
        """
        初始化锦标赛选择器
        
        Args:
            tournament_size: 锦标赛大小（每次选择的候选个体数）
            minimize: 是否最小化适应度
            probability: 选择最优个体的概率（概率锦标赛）
            deterministic: 是否确定性选择（总是选择最优）
        """
        super().__init__(minimize=minimize)
        self.tournament_size = tournament_size
        self.probability = probability
        self.deterministic = deterministic
    
    def select(self,
               population: List,
               fitness_scores: np.ndarray,
               num_select: Optional[int] = None) -> List:
        """
        锦标赛选择
        
        Args:
            population: 种群列表
            fitness_scores: 适应度分数数组
            num_select: 选择数量
            
        Returns:
            选中的个体列表
        """
        num_select = num_select or len(population)
        n = len(population)
        selected = []
        
        for _ in range(num_select):
            # 随机选择tournament_size个候选个体
            candidates_idx = random.sample(range(n), 
                                          min(self.tournament_size, n))
            
            if self.deterministic:
                # 确定性：选择最优
                if self.minimize:
                    best_idx = min(candidates_idx, key=lambda i: fitness_scores[i])
                else:
                    best_idx = max(candidates_idx, key=lambda i: fitness_scores[i])
            else:
                # 概率锦标赛
                if self.minimize:
                    candidates_idx.sort(key=lambda i: fitness_scores[i])
                else:
                    candidates_idx.sort(key=lambda i: fitness_scores[i], reverse=True)
                
                # 轮盘赌选择
                probs = self._get_selection_probs(len(candidates_idx))
                selected_idx = np.random.choice(candidates_idx, p=probs)
                best_idx = selected_idx
            
            selected.append(population[best_idx])
        
        return selected
    
    def _get_selection_probs(self, k: int) -> np.ndarray:
        """计算选择概率"""
        # 线性概率分布
        probs = np.arange(1, k + 1) / (k * (k + 1) / 2)
        return probs
    
    def get_info(self) -> dict:
        return {
            'name': 'TournamentSelection',
            'type': 'tournament',
            'tournament_size': self.tournament_size,
            'minimize': self.minimize,
            'probability': self.probability,
            'deterministic': self.deterministic,
            'description': '锦标赛选择，可调节选择压力'
        }


class BinaryTournamentSelection(TournamentSelection):
    """
    二元锦标赛选择
    
    简化版本的锦标赛选择，固定tournament_size=2
    """
    
    def __init__(self, minimize: bool = False, probability: float = 1.0):
        super().__init__(
            tournament_size=2,
            minimize=minimize,
            probability=probability
        )
    
    def get_info(self) -> dict:
        info = super().get_info()
        info['name'] = 'BinaryTournamentSelection'
        return info


class AdaptiveTournamentSelection(TournamentSelection):
    """
    自适应锦标赛选择
    
    特点：
    - 锦标赛大小随进化代数动态调整
    - 早期小锦标赛保持多样性
    - 后期大锦标赛加强选择压力
    """
    
    def __init__(self,
                 min_size: int = 2,
                 max_size: int = 10,
                 minimize: bool = False):
        super().__init__(tournament_size=min_size, minimize=minimize)
        self.min_size = min_size
        self.max_size = max_size
        self.current_generation = 0
        self.total_generations = 100  # 默认值
    
    def set_generation(self, current: int, total: int):
        """设置当前进化代数"""
        self.current_generation = current
        self.total_generations = total
    
    def select(self,
               population: List,
               fitness_scores: np.ndarray,
               num_select: Optional[int] = None) -> List:
        """根据进化进度调整锦标赛大小"""
        if self.total_generations > 0:
            progress = self.current_generation / self.total_generations
            # 线性增加锦标赛大小
            self.tournament_size = int(
                self.min_size + (self.max_size - self.min_size) * progress
            )
            self.tournament_size = min(self.tournament_size, self.max_size)
        
        return super().select(population, fitness_scores, num_select)
    
    def get_info(self) -> dict:
        return {
            'name': 'AdaptiveTournamentSelection',
            'type': 'adaptive_tournament',
            'min_size': self.min_size,
            'max_size': self.max_size,
            'current_size': self.tournament_size,
            'minimize': self.minimize,
            'description': '自适应锦标赛大小，平衡探索与利用'
        }


class KBestSelection(SelectionStrategy):
    """
    K-Best选择
    
    直接选择适应度最高的k个个体
    """
    
    def __init__(self, k: int = 10, minimize: bool = False):
        super().__init__(minimize=minimize)
        self.k = k
    
    def select(self,
               population: List,
               fitness_scores: np.ndarray,
               num_select: Optional[int] = None) -> List:
        num_select = num_select or len(population)
        
        if self.minimize:
            indices = np.argsort(fitness_scores)[:self.k]
        else:
            indices = np.argsort(fitness_scores)[-self.k:][::-1]
        
        # 重复选择直到达到num_select
        selected = []
        for _ in range(num_select):
            selected.append(population[indices[_ % len(indices)]])
        
        return selected
    
    def get_info(self) -> dict:
        return {
            'name': 'KBestSelection',
            'type': 'k_best',
            'k': self.k,
            'minimize': self.minimize,
            'description': '选择适应度最高的k个个体'
        }
