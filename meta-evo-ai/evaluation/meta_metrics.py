"""
Meta Metrics - 元评估指标

功能:
1. 评估元学习效果
2. 评估演化进度
3. 计算元知识质量
4. 预测学习性能
"""

from typing import Any, Dict, List, Optional
from dataclasses import dataclass
from enum import Enum
import numpy as np


class MetaMetricType(Enum):
    """元指标类型"""
    LEARNING_EFFICIENCY = "learning_efficiency"
    ADAPTATION_SPEED = "adaptation_speed"
    KNOWLEDGE_TRANSFER = "knowledge_transfer"
    SEARCH_EFFECTIVENESS = "search_effectiveness"
    CONVERGENCE_RATE = "convergence_rate"


@dataclass
class MetaMetrics:
    """元指标"""
    metric_type: MetaMetricType
    value: float
    confidence: float
    timestamp: float


class MetaMetricsCalculator:
    """
    元指标计算器
    
    评估元学习系统的性能:
    1. 学习效率
    2. 适应速度
    3. 知识迁移
    4. 搜索效果
    5. 收敛速度
    """
    
    def __init__(self):
        self.metrics_history: List[MetaMetrics] = []
        
    def calculate_learning_efficiency(self, task_performance: List[float],
                                     resources_used: float) -> float:
        """
        计算学习效率
        
        Args:
            task_performance: 任务性能列表
            resources_used: 使用的资源
            
        Returns:
            学习效率 [0, 1]
        """
        avg_performance = np.mean(task_performance) if task_performance else 0
        
        if resources_used <= 0:
            return 0.0
        
        efficiency = avg_performance / resources_used
        return np.clip(efficiency, 0, 1)
    
    def calculate_adaptation_speed(self, adaptation_steps: List[int],
                                   baseline_steps: int) -> float:
        """
        计算适应速度
        
        Args:
            adaptation_steps: 适应所需的步数列表
            baseline_steps: 基线步数
            
        Returns:
            适应速度 [0, 1]
        """
        if not adaptation_steps:
            return 0.5
        
        avg_steps = np.mean(adaptation_steps)
        speed = baseline_steps / max(avg_steps, 1)
        
        return np.clip(speed, 0, 1)
    
    def calculate_knowledge_transfer(self, source_performance: float,
                                    target_performance: float,
                                    no_transfer_performance: float) -> float:
        """
        计算知识迁移效果
        
        Args:
            source_performance: 源任务性能
            target_performance: 目标任务性能
            no_transfer_performance: 无迁移时的性能
            
        Returns:
            迁移效果 [0, 1]
        """
        if no_transfer_performance == source_performance:
            return 0.0
        
        improvement = (target_performance - no_transfer_performance) / max(
            source_performance - no_transfer_performance, 0.01
        )
        
        return np.clip(improvement, 0, 1)
    
    def calculate_search_effectiveness(self, search_results: List[Dict],
                                       optimal_result: Dict) -> float:
        """
        计算搜索效果
        
        Args:
            search_results: 搜索结果列表
            optimal_result: 最优结果
            
        Returns:
            搜索效果 [0, 1]
        """
        if not search_results or not optimal_result:
            return 0.5
        
        best_result = max(search_results, key=lambda r: r.get('score', 0))
        
        # 比较与最优的差距
        if optimal_result.get('score', 1) > 0:
            effectiveness = best_result.get('score', 0) / optimal_result.get('score', 1)
        else:
            effectiveness = 0.5
        
        return np.clip(effectiveness, 0, 1)
    
    def calculate_convergence_rate(self, fitness_history: List[float]) -> float:
        """
        计算收敛速度
        
        Args:
            fitness_history: 适应度历史
            
        Returns:
            收敛速度 [0, 1]
        """
        if len(fitness_history) < 2:
            return 0.5
        
        # 计算收敛趋势
        early_fitness = np.mean(fitness_history[:min(5, len(fitness_history)//4)])
        late_fitness = np.mean(fitness_history[-min(5, len(fitness_history)//4):])
        
        if early_fitness == 0:
            return 0.5
        
        improvement = (late_fitness - early_fitness) / early_fitness
        
        return np.clip(0.5 + improvement * 0.5, 0, 1)
    
    def calculate_overall_meta_quality(self, metrics: Dict) -> float:
        """
        计算综合元质量
        
        Args:
            metrics: 各指标字典
            
        Returns:
            综合质量 [0, 1]
        """
        weights = {
            'learning_efficiency': 0.25,
            'adaptation_speed': 0.25,
            'knowledge_transfer': 0.2,
            'search_effectiveness': 0.15,
            'convergence_rate': 0.15
        }
        
        total = 0
        for metric_name, weight in weights.items():
            if metric_name in metrics:
                total += metrics[metric_name] * weight
        
        return total
    
    def evaluate_meta_system(self, system_data: Dict) -> Dict:
        """
        评估元学习系统
        
        Args:
            system_data: 系统数据
            
        Returns:
            评估结果
        """
        # 计算各项指标
        metrics = {
            'learning_efficiency': self.calculate_learning_efficiency(
                system_data.get('task_performance', []),
                system_data.get('resources_used', 1)
            ),
            'adaptation_speed': self.calculate_adaptation_speed(
                system_data.get('adaptation_steps', [10]),
                system_data.get('baseline_steps', 20)
            ),
            'knowledge_transfer': self.calculate_knowledge_transfer(
                system_data.get('source_performance', 0.7),
                system_data.get('target_performance', 0.75),
                system_data.get('no_transfer_performance', 0.6)
            ),
            'search_effectiveness': self.calculate_search_effectiveness(
                system_data.get('search_results', []),
                system_data.get('optimal_result', {})
            ),
            'convergence_rate': self.calculate_convergence_rate(
                system_data.get('fitness_history', [0.5])
            )
        }
        
        # 计算综合质量
        overall_quality = self.calculate_overall_meta_quality(metrics)
        
        return {
            'metrics': metrics,
            'overall_quality': overall_quality,
            'timestamp': np.datetime64('now').astype('float64') / 1e9
        }
    
    def get_meta_metrics_summary(self) -> Dict:
        """获取元指标摘要"""
        return {
            'total_evaluations': len(self.metrics_history),
            'recent_metrics': [m.__dict__ for m in self.metrics_history[-10:]]
        }


# 便利函数
def create_meta_metrics_calculator() -> MetaMetricsCalculator:
    """创建元指标计算器"""
    return MetaMetricsCalculator()
