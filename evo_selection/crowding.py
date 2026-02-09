"""
Crowding Distance Selection (拥挤距离选择)

用于NSGA-II等多目标进化算法，保持Pareto前沿的多样性。
"""

import numpy as np
from typing import List, Optional, Tuple
import sys
sys.path.append('../..')
from base import SelectionStrategy


class CrowdingDistanceSelection(SelectionStrategy):
    """
    拥挤距离选择
    
    特点：
    - 在NSGA-II中使用
    - 基于拥挤距离保持Pareto前沿多样性
    - 优先选择拥挤距离大的个体
    
    优点：
    - 保持种群多样性
    - 无需参数设置
    - 在Pareto前沿均匀分布
    """
    
    def __init__(self):
        super().__init__(minimize=False)
    
    def calculate_crowding_distance(self, 
                                     objectives: np.ndarray) -> np.ndarray:
        """
        计算拥挤距离
        
        Args:
            objectives: 多目标数组 (n_individuals, n_objectives)
            
        Returns:
            拥挤距离数组
        """
        n_individuals, n_objectives = objectives.shape
        crowding = np.zeros(n_individuals)
        
        if n_individuals <= 2:
            return crowding
        
        for m in range(n_objectives):
            # 获取目标值和排序索引
            obj_values = objectives[:, m]
            sorted_indices = np.argsort(obj_values)
            
            # 边界个体拥挤距离设为无穷大
            crowding[sorted_indices[0]] = np.inf
            crowding[sorted_indices[-1]] = np.inf
            
            # 计算其他个体的拥挤距离
            obj_range = obj_values[sorted_indices[-1]] - obj_values[sorted_indices[0]]
            if obj_range > 0:
                for i in range(1, n_individuals - 1):
                    prev_idx = sorted_indices[i - 1]
                    next_idx = sorted_indices[i + 1]
                    crowding[sorted_indices[i]] += (
                        (obj_values[next_idx] - obj_values[prev_idx]) / obj_range
                    )
        
        return crowding
    
    def select(self,
               population: List,
               fitness_scores: np.ndarray,
               num_select: Optional[int] = None,
               objectives: Optional[np.ndarray] = None) -> List:
        """
        基于拥挤距离选择
        
        Args:
            population: 种群列表
            fitness_scores: 适应度分数数组
            num_select: 选择数量
            objectives: 多目标数组（可选）
            
        Returns:
            选中的个体列表
        """
        num_select = num_select or len(population)
        n = len(population)
        
        if objectives is None:
            # 单目标：使用适应度
            crowding = np.abs(fitness_scores)
        else:
            # 多目标：计算拥挤距离
            crowding = self.calculate_crowding_distance(objectives)
        
        # 优先选择拥挤距离大的个体
        selected_indices = np.argsort(-crowding)[:num_select]
        
        return [population[i] for i in selected_indices]
    
    def get_info(self) -> dict:
        return {
            'name': 'CrowdingDistanceSelection',
            'type': 'crowding',
            'description': '拥挤距离选择，保持Pareto前沿多样性'
        }


class RestrictedTournamentSelection(SelectionStrategy):
    """
    限制锦标赛选择 (RTS)
    
    特点：
    - 与随机选择的个体比较
    - 只在相似个体间竞争
    - 保持解的多样性
    """
    
    def __init__(self, 
                 window_size: int = 3,
                 minimize: bool = False):
        super().__init__(minimize=minimize)
        self.window_size = window_size
    
    def select(self,
               population: List,
               fitness_scores: np.ndarray,
               num_select: Optional[int] = None) -> List:
        num_select = num_select or len(population)
        n = len(population)
        selected = []
        
        for i in range(num_select):
            # 随机选择一个个体
            candidate_idx = i % n
            candidate_fitness = fitness_scores[candidate_idx]
            
            # 在窗口内找最差的个体
            worst_fitness = candidate_fitness
            worst_idx = candidate_idx
            
            for _ in range(self.window_size - 1):
                compare_idx = np.random.randint(0, n)
                compare_fitness = fitness_scores[compare_idx]
                
                if self.minimize:
                    if compare_fitness > worst_fitness:
                        worst_fitness = compare_fitness
                        worst_idx = compare_idx
                else:
                    if compare_fitness < worst_fitness:
                        worst_fitness = compare_fitness
                        worst_idx = compare_idx
            
            # 用当前个体替换最差的
            if self.minimize:
                if fitness_scores[i] < worst_fitness:
                    selected.append(population[i])
                else:
                    selected.append(population[worst_idx])
            else:
                if fitness_scores[i] > worst_fitness:
                    selected.append(population[i])
                else:
                    selected.append(population[worst_idx])
        
        return selected
    
    def get_info(self) -> dict:
        return {
            'name': 'RestrictedTournamentSelection',
            'type': 'rts',
            'window_size': self.window_size,
            'minimize': self.minimize,
            'description': '限制锦标赛选择，保持解的多样性'
        }


class FitnessSharingSelection(SelectionStrategy):
    """
    适应度共享选择
    
    特点：
    - 基于共享函数降低相似个体的适应度
    - 鼓励探索新区域
    - 保持种群多样性
    """
    
    def __init__(self,
                 sigma_share: float = 1.0,
                 alpha: float = 1.0,
                 minimize: bool = False):
        super().__init__(minimize=minimize)
        self.sigma_share = sigma_share
        self.alpha = alpha
    
    def calculate_sharing_function(self, 
                                    distance_matrix: np.ndarray) -> np.ndarray:
        """计算共享函数"""
        sharing = np.zeros_like(distance_matrix)
        sharing[distance_matrix < self.sigma_share] = (
            1 - (distance_matrix[distance_matrix < self.sigma_share] / 
                 self.sigma_share) ** self.alpha
        )
        return sharing
    
    def select(self,
               population: List,
               fitness_scores: np.ndarray,
               num_select: Optional[int] = None,
               distances: Optional[np.ndarray] = None) -> List:
        num_select = num_select or len(population)
        n = len(population)
        
        if distances is None:
            # 假设欧氏距离
            positions = np.array([ind.position for ind in population])
            distances = np.zeros((n, n))
            for i in range(n):
                for j in range(i + 1, n):
                    d = np.linalg.norm(positions[i] - positions[j])
                    distances[i, j] = d
                    distances[j, i] = d
        
        # 计算共享适应度
        sharing = self.calculate_sharing_function(distances)
        niche_count = sharing.sum(axis=1)
        shared_fitness = fitness_scores / np.maximum(niche_count, 1)
        
        # 基于共享适应度选择
        if self.minimize:
            selected_indices = np.argsort(shared_fitness)[:num_select]
        else:
            selected_indices = np.argsort(-shared_fitness)[:num_select]
        
        return [population[i] for i in selected_indices]
    
    def get_info(self) -> dict:
        return {
            'name': 'FitnessSharingSelection',
            'type': 'sharing',
            'sigma_share': self.sigma_share,
            'alpha': self.alpha,
            'minimize': self.minimize,
            'description': '适应度共享，鼓励探索新区域'
        }
