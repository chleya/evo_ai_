"""
Goal Metrics - 目标评估指标

功能:
1. 评估目标进度
2. 评估目标质量
3. 评估目标达成率
4. 预测目标完成情况
"""

from typing import Any, Dict, List, Optional
from dataclasses import dataclass
from enum import Enum
import numpy as np
from datetime import datetime


class GoalQuality(Enum):
    """目标质量等级"""
    EXCELLENT = "excellent"       # 优秀
    GOOD = "good"                 # 良好
    AVERAGE = "average"           # 一般
    POOR = "poor"                 # 差


@dataclass
class GoalMetrics:
    """目标指标"""
    goal_id: str
    progress_score: float         # 进度分数
    quality_score: float          # 质量分数
    efficiency_score: float       # 效率分数
    completion_prediction: float  # 完成预测
    quality_level: GoalQuality
    timestamp: float


class GoalMetricsCalculator:
    """
    目标指标计算器
    
    多维度评估目标:
    1. 进度 - 完成了多少
    2. 质量 - 目标本身的好坏
    3. 效率 - 资源利用效率
    4. 预测 - 能否按时完成
    """
    
    def __init__(self):
        self.metrics_history: List[GoalMetrics] = []
        
    def calculate_progress(self, current: float, target: float) -> float:
        """
        计算进度分数
        
        Args:
            current: 当前值
            target: 目标值
            
        Returns:
            进度分数 [0, 1]
        """
        if target == 0:
            return 1.0 if current == 0 else 0.0
        
        progress = current / target
        return np.clip(progress, 0, 1)
    
    def calculate_quality(self, goal_data: Dict) -> float:
        """
        计算目标质量分数
        
        Args:
            goal_data: 目标数据
            
        Returns:
            质量分数 [0, 1]
        """
        factors = {
            'clarity': goal_data.get('clarity', 0.5),         # 清晰度
            'specificity': goal_data.get('specificity', 0.5), # 具体性
            'achievability': goal_data.get('achievability', 0.5),  # 可实现性
            'relevance': goal_data.get('relevance', 0.5),     # 相关性
            'time_bound': goal_data.get('time_bound', 0.5)    # 时间限制
        }
        
        return np.mean(list(factors.values()))
    
    def calculate_efficiency(self, resource_used: float, progress: float) -> float:
        """
        计算效率分数
        
        Args:
            resource_used: 已使用资源
            progress: 进度
            
        Returns:
            效率分数 [0, 1]
        """
        if progress == 0:
            return 0.0
            
        efficiency = progress / max(resource_used, 0.01)
        return np.clip(efficiency, 0, 1)
    
    def calculate_completion_prediction(self, goal_data: Dict, 
                                        current_progress: float) -> float:
        """
        计算完成预测
        
        Args:
            goal_data: 目标数据
            current_progress: 当前进度
            
        Returns:
            完成概率 [0, 1]
        """
        remaining = 1.0 - current_progress
        time_elapsed = goal_data.get('time_elapsed', 0)
        total_time = goal_data.get('total_time', 100)
        
        # 基于时间比例的预测
        time_ratio = time_elapsed / max(total_time, 1)
        
        # 进度与时间的关系
        if time_ratio >= 1.0:
            return 0.0 if current_progress < 1.0 else 1.0
        
        expected_progress = time_ratio
        pace = current_progress / max(time_ratio, 0.01)
        
        # 如果进度落后于预期，完成概率降低
        if pace < 1.0:
            prediction = current_progress * pace
        else:
            prediction = min(1.0, current_progress + (1 - current_progress) * 0.1)
        
        return prediction
    
    def evaluate_goal(self, goal_id: str, goal_data: Dict) -> GoalMetrics:
        """
        综合评估目标
        
        Args:
            goal_id: 目标ID
            goal_data: 目标数据
            
        Returns:
            目标指标
        """
        # 计算各项分数
        progress = self.calculate_progress(
            goal_data.get('current', 0),
            goal_data.get('target', 100)
        )
        
        quality = self.calculate_quality(goal_data)
        
        efficiency = self.calculate_efficiency(
            goal_data.get('resources_used', 1),
            progress
        )
        
        prediction = self.calculate_completion_prediction(
            goal_data,
            progress
        )
        
        # 确定质量等级
        if quality > 0.8:
            level = GoalQuality.EXCELLENT
        elif quality > 0.6:
            level = GoalQuality.GOOD
        elif quality > 0.4:
            level = GoalQuality.AVERAGE
        else:
            level = GoalQuality.POOR
        
        metrics = GoalMetrics(
            goal_id=goal_id,
            progress_score=progress,
            quality_score=quality,
            efficiency_score=efficiency,
            completion_prediction=prediction,
            quality_level=level,
            timestamp=datetime.now().timestamp()
        )
        
        self.metrics_history.append(metrics)
        return metrics
    
    def compare_goals(self, goals: List[Dict]) -> List[Tuple[str, GoalMetrics]]:
        """
        比较多个目标
        
        Args:
            goals: 目标数据列表
            
        Returns:
            排序后的(目标ID, 指标)列表
        """
        evaluations = []
        
        for goal in goals:
            metrics = self.evaluate_goal(
                goal.get('id', f"goal_{len(evaluations)}"),
                goal
            )
            evaluations.append((goal.get('id'), metrics))
        
        # 按综合分数排序
        evaluations.sort(key=lambda x: 
                        (x[1].progress_score * 0.3 + 
                         x[1].quality_score * 0.3 +
                         x[1].efficiency_score * 0.2 +
                         x[1].completion_prediction * 0.2),
                        reverse=True)
        
        return evaluations
    
    def get_goal_statistics(self) -> Dict:
        """获取目标统计"""
        if not self.metrics_history:
            return {'total_evaluated': 0}
        
        recent = self.metrics_history[-20:]
        
        return {
            'total_evaluated': len(self.metrics_history),
            'avg_progress': np.mean([m.progress_score for m in recent]),
            'avg_quality': np.mean([m.quality_score for m in recent]),
            'avg_efficiency': np.mean([m.efficiency_score for m in recent]),
            'avg_prediction': np.mean([m.completion_prediction for m in recent]),
            'quality_distribution': {
                q.value: sum(1 for m in recent if m.quality_level == q)
                for q in GoalQuality
            }
        }


# 便利函数
def create_goal_metrics_calculator() -> GoalMetricsCalculator:
    """创建目标指标计算器"""
    return GoalMetricsCalculator()
