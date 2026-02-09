"""
Motivation Evaluation - 动机评估模块

功能:
1. 评估动机强度
2. 评估动机健康度
3. 评估动机驱动的行为
4. 提供动机优化建议
"""

from typing import Any, Dict, List, Optional
from dataclasses import dataclass
from enum import Enum
import numpy as np


class MotivationHealth(Enum):
    """动机健康度"""
    HEALTHY = "healthy"           # 健康
    BALANCED = "balanced"         # 平衡
    UNBALANCED = "unbalanced"     # 不平衡
    DYSFUNCTIONAL = "dysfunctional"  # 功能失调


@dataclass
class MotivationEvaluation:
    """动机评估"""
    motivation_id: str
    intensity_score: float        # 强度分数
    health_score: float           # 健康度分数
    alignment_score: float        # 与目标对齐分数
    sustainability_score: float   # 可持续性分数
    health_level: MotivationHealth
    recommendations: List[str]


class MotivationEvaluator:
    """
    动机评估器
    
    评估动机系统:
    1. 强度 - 动机的强烈程度
    2. 健康度 - 动机的平衡程度
    3. 对齐 - 与目标的匹配度
    4. 可持续性 - 长期维持能力
    """
    
    def __init__(self):
        self.evaluation_history: List[MotivationEvaluation] = []
        
    def evaluate_intensity(self, motivation_data: Dict) -> float:
        """
        评估动机强度
        
        Args:
            motivation_data: 动机数据
            
        Returns:
            强度分数 [0, 1]
        """
        base_intensity = motivation_data.get('intensity', 0.5)
        persistence = motivation_data.get('persistence', 0.5)  # 持续性
        urgency = motivation_data.get('urgency', 0.5)  # 紧迫性
        
        return (base_intensity * 0.4 + persistence * 0.3 + urgency * 0.3)
    
    def evaluate_health(self, motivations: List[Dict]) -> float:
        """
        评估动机健康度
        
        Args:
            motivations: 动机列表
            
        Returns:
            健康度分数 [0, 1]
        """
        if not motivations:
            return 0.0
        
        # 检查动机多样性
        types = set(m.get('type', 'unknown') for m in motivations)
        diversity = len(types) / max(len(motivations), 1)
        
        # 检查动机平衡性
        intensities = [m.get('intensity', 0.5) for m in motivations]
        balance = 1 - np.std(intensities) if intensities else 0
        
        # 检查过度主导动机
        max_intensity = max(intensities) if intensities else 0
        dominance = 1 - (max_intensity - np.mean(intensities)) if len(intensities) > 1 else 0.5
        
        return (diversity * 0.3 + balance * 0.4 + dominance * 0.3)
    
    def evaluate_alignment(self, motivation_data: Dict, 
                          goal_data: Dict) -> float:
        """
        评估动机与目标对齐度
        
        Args:
            motivation_data: 动机数据
            goal_data: 目标数据
            
        Returns:
            对齐分数 [0, 1]
        """
        # 检查动机是否支持目标
        goal_type = goal_data.get('type', 'general')
        motivation_type = motivation_data.get('type', 'intrinsic')
        
        # 类型匹配度
        type_match = 0.8 if self._check_type_compatibility(motivation_type, goal_type) else 0.5
        
        # 强度匹配
        intensity_match = 1 - abs(motivation_data.get('intensity', 0.5) - 
                                 goal_data.get('difficulty', 0.5))
        
        return (type_match * 0.6 + intensity_match * 0.4)
    
    def _check_type_compatibility(self, m_type: str, g_type: str) -> bool:
        """检查动机和目标类型的兼容性"""
        compatibilities = {
            ('intrinsic', 'learning'): True,
            ('extrinsic', 'achievement'): True,
            ('achievement', 'achievement'): True,
            ('affiliation', 'social'): True,
            ('power', 'leadership'): True
        }
        return compatibilities.get((m_type, g_type), True)
    
    def evaluate_sustainability(self, motivation_data: Dict,
                               history: List[Dict]) -> float:
        """
        评估动机可持续性
        
        Args:
            motivation_data: 动机数据
            history: 历史数据
            
        Returns:
            可持续性分数 [0, 1]
        """
        if not history:
            return motivation_data.get('intensity', 0.5)
        
        # 检查强度变化趋势
        intensities = [h.get('intensity', 0.5) for h in history]
        
        if len(intensities) < 2:
            return 0.5
        
        # 趋势
        trend = intensities[-1] - intensities[0]
        
        # 稳定性
        stability = 1 - np.std(intensities)
        
        # 持续性
        duration = len(history)
        sustainability = min(duration / 10, 1.0)
        
        return (stability * 0.4 + sustainability * 0.4 + max(0, trend) * 0.2)
    
    def evaluate_motivation(self, motivation_data: Dict,
                           goals: List[Dict] = None,
                           history: List[Dict] = None) -> MotivationEvaluation:
        """
        综合评估动机
        
        Args:
            motivation_data: 动机数据
            goals: 相关目标
            history: 历史记录
            
        Returns:
            动机评估
        """
        intensity = self.evaluate_intensity(motivation_data)
        health = self.evaluate_health([motivation_data])
        
        alignment = 0.5
        if goals:
            alignment = self.evaluate_alignment(motivation_data, goals[0])
        
        sustainability = self.evaluate_sustainability(motivation_data, history or [])
        
        # 综合健康度
        overall_health = (intensity * 0.25 + health * 0.25 + 
                         alignment * 0.25 + sustainability * 0.25)
        
        # 确定健康等级
        if overall_health > 0.75:
            level = MotivationHealth.HEALTHY
        elif overall_health > 0.55:
            level = MotivationHealth.BALANCED
        elif overall_health > 0.35:
            level = MotivationHealth.UNBALANCED
        else:
            level = MotivationHealth.DYSFUNCTIONAL
        
        # 生成建议
        recommendations = self._generate_recommendations(
            intensity, health, alignment, sustainability
        )
        
        evaluation = MotivationEvaluation(
            motivation_id=motivation_data.get('id', 'unknown'),
            intensity_score=intensity,
            health_score=health,
            alignment_score=alignment,
            sustainability_score=sustainability,
            health_level=level,
            recommendations=recommendations
        )
        
        self.evaluation_history.append(evaluation)
        return evaluation
    
    def _generate_recommendations(self, intensity: float, health: float,
                                  alignment: float, 
                                  sustainability: float) -> List[str]:
        """生成改进建议"""
        recommendations = []
        
        if intensity < 0.4:
            recommendations.append("需要增强动机强度，考虑内在激励")
        elif intensity > 0.9:
            recommendations.append("动机过强，需要适当调节，避免过度紧张")
        
        if health < 0.5:
            recommendations.append("动机结构需要优化，增加多样性")
        
        if alignment < 0.5:
            recommendations.append("动机与目标对齐度低，需要重新审视目标")
        
        if sustainability < 0.5:
            recommendations.append("动机持续性不足，需要建立习惯和奖励机制")
        
        if not recommendations:
            recommendations.append("动机状态良好，继续保持")
        
        return recommendations
    
    def get_motivation_report(self) -> Dict:
        """获取动机评估报告"""
        if not self.evaluation_history:
            return {'total_evaluated': 0}
        
        recent = self.evaluation_history[-10:]
        
        return {
            'total_evaluated': len(self.evaluation_history),
            'avg_intensity': np.mean([e.intensity_score for e in recent]),
            'avg_health': np.mean([e.health_score for e in recent]),
            'avg_alignment': np.mean([e.alignment_score for e in recent]),
            'avg_sustainability': np.mean([e.sustainability_score for e in recent]),
            'health_distribution': {
                h.value: sum(1 for e in recent if e.health_level == h)
                for h in MotivationHealth
            }
        }


# 便利函数
def create_motivation_evaluator() -> MotivationEvaluator:
    """创建动机评估器"""
    return MotivationEvaluator()
