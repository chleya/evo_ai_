"""
Convergence Detection (收敛检测)

实现演化过程的收敛检测和停止条件判断。
"""

import numpy as np
from typing import Dict, List, Optional, Callable, Any
from dataclasses import dataclass
from enum import Enum
import sys
sys.path.append('../..')
from base import EvoLoopBase


class ConvergenceStatus(Enum):
    """收敛状态"""
    NOT_CONVERGED = "not_converged"
    CONVERGED = "converged"
    DIVERGING = "diverging"
    OSCILLATING = "oscillating"
    STAGNANT = "stagnant"


@dataclass
class ConvergenceMetrics:
    """收敛指标"""
    status: ConvergenceStatus
    fitness_mean: float
    fitness_std: float
    best_fitness: float
    diversity: float
    improvement_rate: float
    generation: int


class ConvergenceDetector(EvoLoopBase):
    """
    收敛检测器
    
    检测演化过程是否收敛、停滞或发散。
    
    特点：
    - 多维度收敛检测
    - 支持自定义停止条件
    - 提前预警发散
    """
    
    def __init__(self,
                 convergence_threshold: float = 1e-6,
                 stagnation_threshold: int = 20,
                 window_size: int = 10,
                 improvement_threshold: float = 0.001):
        """
        初始化收敛检测器
        
        Args:
            convergence_threshold: 收敛阈值
            stagnation_threshold: 停滞判定代数
            window_size: 滑动窗口大小
            improvement_threshold: 改进阈值
        """
        super().__init__()
        self.convergence_threshold = convergence_threshold
        self.stagnation_threshold = stagnation_threshold
        self.window_size = window_size
        self.improvement_threshold = improvement_threshold
        
        self.fitness_history: List[float] = []
        self.best_fitness_history: List[float] = []
        self.diversity_history: List[float] = []
        self.generation = 0
        self.stagnation_count = 0
        self.previous_best = -float('inf')
    
    def check_convergence(self,
                          fitness_scores: np.ndarray,
                          best_fitness: float) -> ConvergenceMetrics:
        """
        检查收敛状态
        
        Args:
            fitness_scores: 当前代适应度分数
            best_fitness: 历史最佳适应度
            
        Returns:
            收敛指标
        """
        self.generation += 1
        
        # 记录历史
        mean_fitness = np.mean(fitness_scores)
        std_fitness = np.std(fitness_scores)
        diversity = std_fitness
        
        self.fitness_history.append(mean_fitness)
        self.best_fitness_history.append(best_fitness)
        self.diversity_history.append(diversity)
        
        # 保持历史窗口
        if len(self.fitness_history) > self.window_size * 2:
            self.fitness_history = self.fitness_history[-self.window_size * 2:]
            self.best_fitness_history = self.best_fitness_history[-self.window_size * 2:]
            self.diversity_history = self.diversity_history[-self.window_size * 2:]
        
        # 计算改进率
        improvement_rate = 0.0
        if self.previous_best > -float('inf'):
            improvement_rate = (best_fitness - self.previous_best) / (
                abs(self.previous_best) + 1e-10
            )
        self.previous_best = best_fitness
        
        # 停滞检测
        if improvement_rate < self.improvement_threshold:
            self.stagnation_count += 1
        else:
            self.stagnation_count = 0
        
        # 判断收敛状态
        status = self._determine_status(
            mean_fitness, std_fitness, best_fitness, 
            diversity, improvement_rate
        )
        
        return ConvergenceMetrics(
            status=status,
            fitness_mean=mean_fitness,
            fitness_std=std_fitness,
            best_fitness=best_fitness,
            diversity=diversity,
            improvement_rate=improvement_rate,
            generation=self.generation
        )
    
    def _determine_status(self,
                          mean_fitness: float,
                          std_fitness: float,
                          best_fitness: float,
                          diversity: float,
                          improvement_rate: float) -> ConvergenceStatus:
        """确定收敛状态"""
        # 检查收敛
        if std_fitness < self.convergence_threshold:
            return ConvergenceStatus.CONVERGED
        
        # 检查停滞
        if self.stagnation_count >= self.stagnation_threshold:
            return ConvergenceStatus.STAGNANT
        
        # 检查发散
        if len(self.fitness_history) >= self.window_size:
            recent_mean = np.mean(self.fitness_history[-self.window_size:])
            older_mean = np.mean(self.fitness_history[:self.window_size])
            if recent_mean < older_mean * 0.8:
                return ConvergenceStatus.DIVERGING
        
        # 检查振荡
        if self._is_oscillating():
            return ConvergenceStatus.OSCILLATING
        
        return ConvergenceStatus.NOT_CONVERGED
    
    def _is_oscillating(self) -> bool:
        """检测是否在振荡"""
        if len(self.fitness_history) < self.window_size * 2:
            return False
        
        recent = self.fitness_history[-self.window_size:]
        sign_changes = 0
        for i in range(1, len(recent)):
            if (recent[i] - recent[i-1]) * (recent[i-1] - recent[i-2]) < 0:
                sign_changes += 1
        
        return sign_changes >= len(recent) * 0.6
    
    def should_stop(self, metrics: ConvergenceMetrics) -> bool:
        """判断是否应该停止"""
        return metrics.status in [
            ConvergenceStatus.CONVERGED,
            ConvergenceStatus.STAGNANT
        ]
    
    def reset(self):
        """重置检测器"""
        self.fitness_history.clear()
        self.best_fitness_history.clear()
        self.diversity_history.clear()
        self.generation = 0
        self.stagnation_count = 0
        self.previous_best = -float('inf')
    
    def get_info(self) -> dict:
        return {
            'name': 'ConvergenceDetector',
            'convergence_threshold': self.convergence_threshold,
            'stagnation_threshold': self.stagnation_threshold,
            'generation': self.generation,
            'description': '收敛检测器'
        }


class AdaptiveConvergenceDetector(ConvergenceDetector):
    """自适应收敛检测器"""
    
    def __init__(self,
                 initial_threshold: float = 1e-4,
                 min_threshold: float = 1e-8,
                 max_threshold: float = 1e-2):
        super().__init__(convergence_threshold=initial_threshold)
        self.initial_threshold = initial_threshold
        self.min_threshold = min_threshold
        self.max_threshold = max_threshold
    
    def check_convergence(self,
                          fitness_scores: np.ndarray,
                          best_fitness: float) -> ConvergenceMetrics:
        """自适应调整阈值"""
        if self.generation < 10:
            self.convergence_threshold = self.initial_threshold
        else:
            recent_improvement = np.diff(self.best_fitness_history[-5:])
            if np.mean(np.abs(recent_improvement)) < 1e-4:
                self.convergence_threshold = max(
                    self.convergence_threshold * 0.5,
                    self.min_threshold
                )
            else:
                self.convergence_threshold = min(
                    self.convergence_threshold * 1.1,
                    self.max_threshold
                )
        
        return super().check_convergence(fitness_scores, best_fitness)
    
    def get_info(self) -> dict:
        info = super().get_info()
        info['type'] = 'adaptive'
        info['current_threshold'] = self.convergence_threshold
        return info


class MultiObjectiveConvergenceDetector(ConvergenceDetector):
    """多目标收敛检测器"""
    
    def __init__(self,
                 hv_threshold: float = 0.01,
                 spacing_threshold: float = 0.1):
        super().__init__()
        self.hv_threshold = hv_threshold
        self.spacing_threshold = spacing_threshold
        self.hypervolume_history: List[float] = []
        self.spacing_history: List[float] = []
    
    def _calculate_hypervolume(self, objectives: np.ndarray) -> float:
        """计算超体积"""
        if objectives.shape[1] == 2:
            ref = np.max(objectives, axis=0) + 1
            hv = 0.0
            sorted_obj = objectives[np.argsort(objectives[:, 0])]
            prev_f2 = ref[1]
            for obj in sorted_obj:
                hv += (ref[0] - obj[0]) * (prev_f2 - obj[1])
                prev_f2 = obj[1]
            return hv
        return 0.0
    
    def _calculate_spacing(self, objectives: np.ndarray) -> float:
        """计算间距"""
        n = len(objectives)
        if n < 2:
            return 0.0
        
        distances = []
        for i in range(n):
            min_dist = float('inf')
            for j in range(n):
                if i != j:
                    dist = np.linalg.norm(objectives[i] - objectives[j])
                    if dist < min_dist:
                        min_dist = dist
            distances.append(min_dist)
        
        return np.std(distances)
    
    def check_convergence(self,
                          objectives: np.ndarray,
                          best_fitness: float) -> ConvergenceMetrics:
        """检查多目标收敛"""
        hv = self._calculate_hypervolume(objectives)
        spacing = self._calculate_spacing(objectives)
        
        self.hypervolume_history.append(hv)
        self.spacing_history.append(spacing)
        
        if len(self.hypervolume_history) >= 2:
            hv_improvement = hv - self.hypervolume_history[-2]
            if hv_improvement < self.hv_threshold:
                self.stagnation_count += 1
            else:
                self.stagnation_count = 0
        
        status = ConvergenceStatus.CONVERGED if self.stagnation_count >= self.stagnation_threshold else ConvergenceStatus.NOT_CONVERGED
        
        return ConvergenceMetrics(
            status=status,
            fitness_mean=hv,
            fitness_std=spacing,
            best_fitness=best_fitness,
            diversity=spacing,
            improvement_rate=hv_improvement if len(self.hypervolume_history) > 1 else 0.0,
            generation=self.generation
        )
    
    def get_info(self) -> dict:
        info = super().get_info()
        info['type'] = 'multi_objective'
        return info
