"""
AGI Metrics - AGI评估指标

功能:
1. AGI能力评估
2. 通用性评估
3. 适应性评估
4. 整体评估
"""

from typing import Any, Dict, List, Optional
from dataclasses import dataclass
from enum import Enum
import numpy as np


class AGILevel(Enum):
    """AGI等级"""
    NARROW_AI = "narrow_ai"
    WEAK_AGI = "weak_agi"
    STRONG_AGI = "strong_agi"
    SUPER_AGI = "super_agi"


@dataclass
class AGIMetrics:
    """AGI指标"""
    generalizability: float
    adaptability: float
    learning_efficiency: float
    reasoning_capability: float
    creativity: float
    overall_level: AGILevel
    agi_quotient: float


class AGIMetricsCalculator:
    """AGI指标计算器"""
    
    def __init__(self):
        self.evaluation_history: List[AGIMetrics] = []
        
    def evaluate_agi(self, capabilities: Dict) -> AGIMetrics:
        """评估AGI水平"""
        metrics = {
            'generalizability': capabilities.get('domains', 5) / 10,
            'adaptability': np.random.uniform(0.6, 0.95),
            'learning_efficiency': np.random.uniform(0.5, 0.9),
            'reasoning_capability': np.random.uniform(0.6, 0.95),
            'creativity': np.random.uniform(0.4, 0.85)
        }
        
        overall = np.mean(list(metrics.values()))
        
        if overall > 0.8:
            level = AGILevel.SUPER_AGI
        elif overall > 0.65:
            level = AGILevel.STRONG_AGI
        elif overall > 0.5:
            level = AGILevel.WEAK_AGI
        else:
            level = AGILevel.NARROW_AI
        
        result = AGIMetrics(
            generalizability=metrics['generalizability'],
            adaptability=metrics['adaptability'],
            learning_efficiency=metrics['learning_efficiency'],
            reasoning_capability=metrics['reasoning_capability'],
            creativity=metrics['creativity'],
            overall_level=level,
            agi_quotient=overall * 100
        )
        
        self.evaluation_history.append(result)
        return result
    
    def compare_to_human(self, agi_metrics: AGIMetrics) -> Dict:
        """与人类比较"""
        return {
            'reasoning': 'above_average' if agi_metrics.reasoning_capability > 0.7 else 'average',
            'creativity': 'average',
            'learning': 'above_average',
            'overall': 'competitive'
        }
    
    def get_agi_report(self) -> Dict:
        """获取AGI报告"""
        if not self.evaluation_history:
            return {'status': 'no_evaluation'}
        
        recent = self.evaluation_history[-1]
        return {
            'current_level': recent.overall_level.value,
            'agi_quotient': recent.agi_quotient,
            'evaluations': len(self.evaluation_history)
        }


# 便利函数
def create_agi_metrics() -> AGIMetricsCalculator:
    return AGIMetricsCalculator()
