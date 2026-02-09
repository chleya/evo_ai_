"""
Stability - 稳定性评估模块

功能:
1. 评估生态系统稳定性
2. 测量抵抗力
3. 测量恢复力
4. 预测长期稳定性
"""

from typing import Any, Dict, List, Optional
from dataclasses import dataclass
from enum import Enum
import numpy as np
from collections import defaultdict


class StabilityDimension(Enum):
    """稳定性维度"""
    RESISTANCE = "resistance"     # 抵抗力
    RESILIENCE = "resilience"     # 恢复力
    PREDICTABILITY = "predictability"  # 可预测性
    VARIABILITY = "variability"   # 变异性


@dataclass
class StabilityMetrics:
    """稳定性指标"""
    resistance_score: float
    resilience_score: float
    predictability_score: float
    variability_score: float
    overall_stability: float
    stability_status: str


class StabilityEvaluator:
    """
    稳定性评估器
    
    多维度评估生态系统稳定性:
    1. 抵抗力 - 抵抗干扰的能力
    2. 恢复力 - 从干扰中恢复的能力
    3. 可预测性 - 状态变化的可预测程度
    4. 变异性 - 状态的波动程度
    """
    
    def __init__(self):
        self.evaluation_history: List[StabilityMetrics] = []
        self.disturbance_events: List[Dict] = []
        
    def evaluate_resistance(self, ecosystem_data: Dict) -> float:
        """
        评估抵抗力
        
        生态系统抵抗外部干扰的能力
        
        Args:
            ecosystem_data: 生态系统数据
            
        Returns:
            抵抗力分数 [0, 1]
        """
        factors = {
            'diversity': ecosystem_data.get('diversity', 0.6),
            'redundancy': ecosystem_data.get('redundancy', 0.5),
            'buffer_capacity': ecosystem_data.get('buffer', 0.5)
        }
        
        # 抵抗力与多样性、冗余、缓冲能力正相关
        return np.mean(list(factors.values()))
    
    def evaluate_resilience(self, ecosystem_data: Dict) -> float:
        """
        评估恢复力
        
        生态系统从干扰中恢复的能力
        
        Args:
            ecosystem_data: 生态系统数据
            
        Returns:
            恢复力分数 [0, 1]
        """
        factors = {
            'connectivity': ecosystem_data.get('connectivity', 0.6),
            'adaptive_capacity': ecosystem_data.get('adaptive', 0.5),
            'regeneration_rate': ecosystem_data.get('regeneration', 0.5)
        }
        
        return np.mean(list(factors.values()))
    
    def evaluate_predictability(self, state_history: List[Dict]) -> float:
        """
        评估可预测性
        
        状态变化的可预测程度
        
        Args:
            state_history: 状态历史
            
        Returns:
            可预测性分数 [0, 1]
        """
        if len(state_history) < 2:
            return 0.5
            
        # 基于状态变化的方差
        changes = []
        for i in range(1, len(state_history)):
            change = abs(state_history[i].get('value', 0) - 
                        state_history[i-1].get('value', 0))
            changes.append(change)
        
        if not changes:
            return 0.5
            
        change_variance = np.var(changes)
        
        # 低方差 = 高可预测性
        predictability = 1 - min(change_variance * 10, 1)
        
        return predictability
    
    def evaluate_variability(self, state_history: List[Dict]) -> float:
        """
        评估变异性
        
        状态的波动程度
        
        Args:
            state_history: 状态历史
            
        Returns:
            变异性分数 [0, 1]
        """
        if len(state_history) < 2:
            return 0.5
            
        values = [s.get('value', 0) for s in state_history]
        
        # 基于变异系数
        mean_val = np.mean(values)
        if mean_val == 0:
            return 0.5
            
        cv = np.std(values) / mean_val
        
        return min(cv, 1)
    
    def assess_stability(self, ecosystem_data: Dict,
                        state_history: List[Dict] = None) -> StabilityMetrics:
        """
        综合评估稳定性
        
        Args:
            ecosystem_data: 生态系统数据
            state_history: 状态历史
            
        Returns:
            稳定性指标
        """
        resistance = self.evaluate_resistance(ecosystem_data)
        resilience = self.evaluate_resilience(ecosystem_data)
        
        if state_history:
            predictability = self.evaluate_predictability(state_history)
            variability = self.evaluate_variability(state_history)
        else:
            predictability = np.random.uniform(0.5, 0.8)
            variability = np.random.uniform(0.2, 0.5)
        
        # 综合稳定性
        overall = (resistance * 0.3 + 
                  resilience * 0.3 +
                  predictability * 0.2 +
                  (1 - variability) * 0.2)
        
        # 确定状态
        if overall > 0.75:
            status = "高度稳定"
        elif overall > 0.55:
            status = "稳定"
        elif overall > 0.35:
            status = "中等波动"
        else:
            status = "不稳定"
        
        metrics = StabilityMetrics(
            resistance_score=resistance,
            resilience_score=resilience,
            predictability_score=predictability,
            variability_score=variability,
            overall_stability=overall,
            stability_status=status
        )
        
        self.evaluation_history.append(metrics)
        return metrics
    
    def simulate_disturbance(self, disturbance_type: str, 
                            severity: float) -> Dict:
        """
        模拟干扰事件
        
        Args:
            disturbance_type: 干扰类型
            severity: 严重程度 [0, 1]
            
        Returns:
            模拟结果
        """
        # 记录干扰
        event = {
            'type': disturbance_type,
            'severity': severity,
            'timestamp': np.datetime64('now').astype('float64') / 1e9
        }
        
        self.disturbance_events.append(event)
        
        # 计算影响
        if severity < 0.3:
            impact = "轻微"
            recovery_time = np.random.uniform(1, 5)
        elif severity < 0.6:
            impact = "中等"
            recovery_time = np.random.uniform(5, 15)
        else:
            impact = "严重"
            recovery_time = np.random.uniform(15, 50)
        
        return {
            'event': event,
            'impact': impact,
            'estimated_recovery_time': recovery_time,
            'immediate_effect': severity * np.random.uniform(0.5, 0.8)
        }
    
    def predict_stability(self, years: int = 10,
                         trend: str = "stable") -> Dict:
        """
        预测未来稳定性
        
        Args:
            years: 预测年份
            trend: 趋势
            
        Returns:
            预测结果
        """
        if not self.evaluation_history:
            current = 0.5
        else:
            current = self.evaluation_history[-1].overall_stability
        
        trends = {
            "improving": 0.01,
            "stable": 0.0,
            "declining": -0.02
        }
        
        annual_change = trends.get(trend, 0)
        predicted = np.clip(current + annual_change * years, 0, 1)
        
        return {
            'current_stability': current,
            'predicted_stability': predicted,
            'years': years,
            'trend': trend,
            'confidence': 0.8 if trend == "stable" else 0.6
        }
    
    def get_stability_report(self) -> Dict:
        """获取稳定性报告"""
        return {
            'total_evaluations': len(self.evaluation_history),
            'current_stability': self.evaluation_history[-1].__dict__ if self.evaluation_history else None,
            'disturbance_events': len(self.disturbance_events),
            'recent_events': self.disturbance_events[-10:],
            'avg_resistance': np.mean([m.resistance_score for m in self.evaluation_history]) if self.evaluation_history else 0,
            'avg_resilience': np.mean([m.resilience_score for m in self.evaluation_history]) if self.evaluation_history else 0
        }


# 便利函数
def create_stability_evaluator() -> StabilityEvaluator:
    """创建稳定性评估器"""
    return StabilityEvaluator()
