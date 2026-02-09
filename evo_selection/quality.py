"""
Quality Assessment (质量评估)

提供个体质量评估和选择的工具函数。
"""

import numpy as np
from typing import List, Dict, Optional, Callable
from dataclasses import dataclass


@dataclass
class QualityMetrics:
    """质量指标数据类"""
    mean: float = 0.0
    std: float = 0.0
    min: float = 0.0
    max: float = 0.0
    median: float = 0.0
    best: float = 0.0
    worst: float = 0.0
    diversity: float = 0.0
    convergence: float = 0.0


class QualityAssessment:
    """
    质量评估器
    
    提供种群和个体质量的综合评估功能。
    """
    
    def __init__(self):
        pass
    
    def calculate_metrics(self, fitness_scores: np.ndarray) -> QualityMetrics:
        """
        计算适应度质量指标
        
        Args:
            fitness_scores: 适应度分数数组
            
        Returns:
            质量指标对象
        """
        metrics = QualityMetrics()
        metrics.mean = float(np.mean(fitness_scores))
        metrics.std = float(np.std(fitness_scores))
        metrics.min = float(np.min(fitness_scores))
        metrics.max = float(np.max(fitness_scores))
        metrics.median = float(np.median(fitness_scores))
        metrics.best = float(np.max(fitness_scores))
        metrics.worst = float(np.min(fitness_scores))
        metrics.diversity = self._calculate_diversity(fitness_scores)
        metrics.convergence = self._calculate_convergence(fitness_scores)
        
        return metrics
    
    def _calculate_diversity(self, fitness_scores: np.ndarray) -> float:
        """计算种群多样性"""
        return float(np.std(fitness_scores))
    
    def _calculate_convergence(self, fitness_scores: np.ndarray) -> float:
        """计算收敛度"""
        return float(1.0 - np.std(fitness_scores) / (np.mean(fitness_scores) + 1e-10))
    
    def calculate_fitness_ratio(self, 
                                 fitness_scores: np.ndarray,
                                 baseline: float = 0.0) -> float:
        """计算适应度提升比例"""
        if baseline == 0:
            return 0.0
        return float((np.mean(fitness_scores) - baseline) / abs(baseline))
    
    def evaluate_selection_quality(self,
                                    selected_fitness: np.ndarray,
                                    original_fitness: np.ndarray) -> Dict:
        """
        评估选择质量
        
        Args:
            selected_fitness: 选中个体的适应度
            original_fitness: 原始种群适应度
            
        Returns:
            质量评估结果
        """
        return {
            'improvement': float(np.mean(selected_fitness) - np.mean(original_fitness)),
            'selection_diversity': float(np.std(selected_fitness)),
            'selection_pressure': self._calculate_selection_pressure(
                selected_fitness, original_fitness
            ),
            'best_preserved': bool(np.max(selected_fitness) >= np.max(original_fitness))
        }
    
    def _calculate_selection_pressure(self,
                                       selected: np.ndarray,
                                       original: np.ndarray) -> float:
        """计算选择压力"""
        return float(np.mean(selected) / (np.mean(original) + 1e-10))


class HypervolumeIndicator:
    """
    超体积指标计算器
    
    用于评估多目标优化的质量。
    """
    
    def __init__(self, reference_point: Optional[np.ndarray] = None):
        """
        初始化超体积指示器
        
        Args:
            reference_point: 参考点
        """
        self.reference_point = reference_point
    
    def calculate(self, 
                  objectives: np.ndarray,
                  minimize: bool = True) -> float:
        """
        计算超体积
        
        Args:
            objectives: 目标矩阵
            minimize: 是否最小化
            
        Returns:
            超体积值
        """
        # 简化实现
        if self.reference_point is None:
            if minimize:
                ref = np.max(objectives, axis=0) + 1
            else:
                ref = np.min(objectives, axis=0) - 1
        else:
            ref = self.reference_point
        
        # 排序
        sorted_obj = objectives[np.argsort(objectives[:, 0])]
        
        # 计算超体积（2D情况）
        if objectives.shape[1] == 2:
            hypervolume = 0.0
            prev_f2 = ref[1] if minimize else -ref[1]
            
            for i in range(len(sorted_obj)):
                f1 = sorted_obj[i, 0]
                f2 = sorted_obj[i, 1]
                
                if minimize:
                    delta_f1 = ref[0] - f1
                    delta_f2 = prev_f2 - f2
                else:
                    delta_f1 = f1 - ref[0]
                    delta_f2 = f2 - prev_f2
                
                if delta_f1 > 0 and delta_f2 > 0:
                    hypervolume += delta_f1 * delta_f2
                    prev_f2 = f2
            
            return hypervolume
        
        return 0.0
    
    def get_info(self) -> dict:
        return {
            'name': 'HypervolumeIndicator',
            'description': '多目标优化超体积指标'
        }


class QualitySelector:
    """
    基于质量指标的选择器
    
    结合多个质量指标进行选择。
    """
    
    def __init__(self,
                 diversity_weight: float = 0.3,
                 convergence_weight: float = 0.4,
                 quality_weight: float = 0.3):
        """
        初始化质量选择器
        
        Args:
            diversity_weight: 多样性权重
            convergence_weight: 收敛性权重
            quality_weight: 质量权重
        """
        self.weights = {
            'diversity': diversity_weight,
            'convergence': convergence_weight,
            'quality': quality_weight
        }
    
    def select(self,
               population: List,
               fitness_scores: np.ndarray,
               num_select: Optional[int] = None) -> List:
        """
        基于质量指标选择
        
        Args:
            population: 种群列表
            fitness_scores: 适应度分数数组
            num_select: 选择数量
            
        Returns:
            选中的个体列表
        """
        num_select = num_select or len(population)
        
        # 计算综合分数
        metrics = QualityAssessment().calculate_metrics(fitness_scores)
        
        scores = np.zeros(len(population))
        for i in range(len(population)):
            scores[i] = (
                self.weights['diversity'] * (1 - metrics.diversity) +
                self.weights['convergence'] * metrics.convergence +
                self.weights['quality'] * (fitness_scores[i] / (np.max(fitness_scores) + 1e-10))
            )
        
        selected_indices = np.argsort(-scores)[:num_select]
        return [population[i] for i in selected_indices]
    
    def get_info(self) -> dict:
        return {
            'name': 'QualitySelector',
            'weights': self.weights,
            'description': '基于质量指标的综合选择器'
        }
