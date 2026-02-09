"""
NSGA-II Selection (NSGA-II选择)

实现NSGA-II多目标进化算法的非支配排序和拥挤距离选择。
"""

import numpy as np
from typing import List, Optional, Tuple, Dict
import sys
sys.path.append('../..')
from base import SelectionStrategy


class NSGA2Selection(SelectionStrategy):
    """
    NSGA-II选择器
    
    特点：
    - 非支配排序
    - 拥挤距离选择
    - 精英保留策略
    
    优点：
    - 收敛到真正的Pareto前沿
    - 保持解的多样性
    - 广泛使用的多目标优化算法
    """
    
    def __init__(self):
        super().__init__(minimize=False)
    
    def dominates(self, 
                  individual_a: np.ndarray, 
                  individual_b: np.ndarray,
                  minimize: bool = False) -> bool:
        """
        判断个体a是否支配个体b
        
        Args:
            individual_a: 个体a的目标值
            individual_b: 个体b的目标值
            minimize: 是否最小化
            
        Returns:
            True如果a支配b
        """
        if minimize:
            return np.all(individual_a <= individual_b) and np.any(individual_a < individual_b)
        else:
            return np.all(individual_a >= individual_b) and np.any(individual_a > individual_b)
    
    def fast_non_dominated_sort(self, 
                                 objectives: np.ndarray,
                                 minimize: bool = False) -> List[List[int]]:
        """
        快速非支配排序
        
        Args:
            objectives: 目标矩阵 (n_individuals, n_objectives)
            minimize: 是否最小化
            
        Returns:
            非支配等级列表
        """
        n = objectives.shape[0]
        domination_count = np.zeros(n, dtype=int)
        dominated_set = [[] for _ in range(n)]
        front = [[]]
        
        for p in range(n):
            for q in range(n):
                if p == q:
                    continue
                if self.dominates(objectives[p], objectives[q], minimize):
                    dominated_set[p].append(q)
                elif self.dominates(objectives[q], objectives[p], minimize):
                    domination_count[p] += 1
            
            if domination_count[p] == 0:
                front[0].append(p)
        
        i = 0
        while front[i]:
            next_front = []
            for p in front[i]:
                for q in dominated_set[p]:
                    domination_count[q] -= 1
                    if domination_count[q] == 0:
                        next_front.append(q)
            i += 1
            front.append(next_front)
        
        front.pop()  # 移除最后一个空front
        return front
    
    def crowding_distance(self, 
                          objectives: np.ndarray,
                          front: List[int]) -> np.ndarray:
        """
        计算拥挤距离
        
        Args:
            objectives: 目标矩阵
            front: 当前Pareto前沿的个体索引
            
        Returns:
            拥挤距离数组
        """
        n_individuals = len(front)
        crowding = np.zeros(n_individuals)
        
        if n_individuals <= 2:
            return np.full(n_individuals, np.inf)
        
        objectives_front = objectives[front]
        n_objectives = objectives_front.shape[1]
        
        for m in range(n_objectives):
            obj_values = objectives_front[:, m]
            sorted_indices = np.argsort(obj_values)
            
            # 边界值设为无穷大
            crowding[0] = np.inf
            crowding[n_individuals - 1] = np.inf
            
            # 归一化
            obj_range = obj_values[sorted_indices[-1]] - obj_values[sorted_indices[0]]
            if obj_range > 0:
                for i in range(1, n_individuals - 1):
                    prev_val = obj_values[sorted_indices[i - 1]]
                    next_val = obj_values[sorted_indices[i + 1]]
                    crowding[i] += (next_val - prev_val) / obj_range
        
        return crowding
    
    def select(self,
               population: List,
               fitness_scores: np.ndarray,
               num_select: Optional[int] = None,
               objectives: Optional[np.ndarray] = None) -> List:
        """
        NSGA-II选择
        
        Args:
            population: 种群列表
            fitness_scores: 适应度分数数组
            num_select: 选择数量
            objectives: 多目标数组
            
        Returns:
            选中的个体列表
        """
        num_select = num_select or len(population)
        
        if objectives is None:
            objectives = fitness_scores.reshape(-1, 1)
        
        # 非支配排序
        fronts = self.fast_non_dominated_sort(objectives)
        
        # 计算拥挤距离
        crowding_distances = {}
        for i, front in enumerate(fronts):
            if len(front) > 0:
                cd = self.crowding_distance(objectives, front)
                for idx, individual_idx in enumerate(front):
                    crowding_distances[individual_idx] = (i, cd[idx])
        
        # 选择个体
        selected = []
        for individual_idx in range(len(population)):
            if individual_idx not in crowding_distances:
                continue
            
            front_rank, crowding = crowding_distances[individual_idx]
            
            # 检查是否应该被选择
            if len(selected) < num_select:
                selected.append(population[individual_idx])
            else:
                # 替换拥挤距离最小的
                worst = min(selected, 
                           key=lambda ind: crowding_distances[population.index(ind)][1])
                if crowding > crowding_distances[population.index(worst)][1]:
                    selected.remove(worst)
                    selected.append(population[individual_idx])
        
        return selected
    
    def get_pareto_front(self,
                          population: List,
                          objectives: np.ndarray) -> Tuple[List, np.ndarray]:
        """
        获取Pareto前沿
        
        Args:
            population: 种群列表
            objectives: 目标矩阵
            
        Returns:
            (Pareto前沿个体, 对应的目标值)
        """
        fronts = self.fast_non_dominated_sort(objectives)
        pareto_front = fronts[0] if fronts else []
        
        return ([population[i] for i in pareto_front], 
                objectives[pareto_front])
    
    def get_info(self) -> dict:
        return {
            'name': 'NSGA2Selection',
            'type': 'nsga2',
            'description': 'NSGA-II多目标选择，非支配排序+拥挤距离'
        }


class NSGA3Selection(SelectionTask):
    """
    NSGA-III选择器
    
    NSGA-II的改进版本，使用参考点引导选择。
    """
    
    def __init__(self, 
                 divisions: int = 4,
                 minimize: bool = False):
        super().__init__(minimize=minimize)
        self.divisions = divisions
        self.reference_points = None
    
    def generate_reference_points(self, n_objectives: int) -> np.ndarray:
        """生成Das-Dennis参考点"""
        from pymoo.util.misc import stack
        from pymoo.decomposition.asf import ASF
        
        # 简化的参考点生成
        points = []
        def rec(dim, left, current, step):
            if dim == n_objectives - 1:
                current.append(left)
                points.append(np.array(current) / n_objectives)
                current.pop()
            else:
                for i in range(left + 1):
                    current.append(i * step)
                    rec(dim + 1, left - i, current, step)
                    current.pop()
        
        rec(0, self.divisions, [], 1.0 / self.divisions)
        return np.array(points)
    
    def select(self, **kwargs) -> List:
        # NSGA-III选择逻辑
        pass
    
    def get_info(self) -> dict:
        return {
            'name': 'NSGA3Selection',
            'type': 'nsga3',
            'divisions': self.divisions,
            'description': 'NSGA-III多目标选择，参考点引导'
        }


class ParetoTournamentSelection(SelectionStrategy):
    """
    Pareto锦标赛选择
    
    使用Pareto支配关系进行锦标赛选择
    """
    
    def __init__(self, 
                 tournament_size: int = 3,
                 minimize: bool = False):
        super().__init__(minimize=minimize)
        self.tournament_size = tournament_size
    
    def select(self,
               population: List,
               fitness_scores: np.ndarray,
               num_select: Optional[int] = None,
               objectives: Optional[np.ndarray] = None) -> List:
        num_select = num_select or len(population)
        n = len(population)
        selected = []
        
        for _ in range(num_select):
            candidates = np.random.choice(n, self.tournament_size, replace=False)
            best = candidates[0]
            
            for c in candidates[1:]:
                if objectives is not None:
                    # 基于Pareto支配比较
                    if self._is_better(c, best, objectives):
                        best = c
                else:
                    # 基于适应度比较
                    if self.minimize:
                        if fitness_scores[c] < fitness_scores[best]:
                            best = c
                    else:
                        if fitness_scores[c] > fitness_scores[best]:
                            best = c
            
            selected.append(population[best])
        
        return selected
    
    def _is_better(self, a: int, b: int, objectives: np.ndarray) -> bool:
        """检查a是否支配b"""
        return (np.all(objectives[a] >= objectives[b]) and 
                np.any(objectives[a] > objectives[b]))
    
    def get_info(self) -> dict:
        return {
            'name': 'ParetoTournamentSelection',
            'type': 'pareto_tournament',
            'tournament_size': self.tournament_size,
            'minimize': self.minimize,
            'description': 'Pareto锦标赛选择，基于Pareto支配'
        }
