"""
Novelty Metrics - 新颖性评估指标

功能:
1. 评估新颖性检测效果
2. 评估开放世界适应性
3. 计算检测性能
4. 监控持续学习效果
"""

from typing import Any, Dict, List, Optional
from dataclasses import dataclass
from enum import Enum
import numpy as np


class MetricType(Enum):
    """指标类型"""
    NOVELTY_DETECTION = "novelty_detection"
    CLASSIFICATION = "classification"
    ADAPTATION = "adaptation"
    LEARNING = "learning"


@dataclass
class NoveltyMetrics:
    """新颖性指标"""
    detection_rate: float         # 检测率
    false_alarm_rate: float       # 误报率
    miss_rate: float              # 漏检率
    adaptation_speed: float       # 适应速度
    overall_score: float          # 综合分数


class NoveltyMetricsCalculator:
    """
    新颖性指标计算器
    
    评估开放世界学习性能:
    1. 新颖性检测指标
    2. 分类性能指标
    3. 适应能力指标
    4. 学习效率指标
    """
    
    def __init__(self):
        self.metrics_history: List[NoveltyMetrics] = []
        self.detection_records: List[Dict] = []
        
    def calculate_detection_metrics(self, true_novel: List[bool],
                                   detected_novel: List[bool]) -> Dict:
        """
        计算新颖性检测指标
        
        Args:
            true_novel: 真实新颖性标签
            detected_novel: 检测到的新颖性
            
        Returns:
            检测指标
        """
        if not true_novel or not detected_novel:
            return {'error': 'empty_data'}
        
        tp = sum(1 for t, d in zip(true_novel, detected_novel) if t and d)
        tn = sum(1 for t, d in zip(true_novel, detected_novel) if not t and not d)
        fp = sum(1 for t, d in zip(true_novel, detected_novel) if not t and d)
        fn = sum(1 for t, d in zip(true_novel, detected_novel) if t and not d)
        
        total = len(true_novel)
        
        detection_rate = tp / max(tp + fn, 1)
        false_alarm_rate = fp / max(fp + tn, 1)
        miss_rate = fn / max(tp + fn, 1)
        precision = tp / max(tp + fp, 1)
        f1 = 2 * precision * detection_rate / max(precision + detection_rate, 0.01)
        
        return {
            'detection_rate': detection_rate,
            'false_alarm_rate': false_alarm_rate,
            'miss_rate': miss_rate,
            'precision': precision,
            'f1_score': f1
        }
    
    def calculate_adaptation_metrics(self, drift_events: List[Dict],
                                     adaptation_actions: List[Dict]) -> Dict:
        """
        计算适应能力指标
        
        Args:
            drift_events: 漂移事件列表
            adaptation_actions: 适应行动列表
            
        Returns:
            适应指标
        """
        if not drift_events:
            return {'adaptation_speed': 1.0, 'adaptation_success': 0.0}
        
        # 计算适应速度
        adaptation_times = []
        for drift, action in zip(drift_events, adaptation_actions):
            if 'timestamp' in drift and 'completion_time' in action:
                adaptation_times.append(action['completion_time'] - drift['timestamp'])
        
        avg_time = np.mean(adaptation_times) if adaptation_times else 1.0
        
        # 速度分数（时间越短越好）
        speed_score = max(0, 1 - avg_time / 10)  # 假设10秒为基准
        
        # 计算适应成功率
        successful = sum(1 for a in adaptation_actions if a.get('success', False))
        success_rate = successful / max(len(adaptation_actions), 1)
        
        return {
            'adaptation_speed': speed_score,
            'adaptation_success': success_rate,
            'avg_adaptation_time': avg_time
        }
    
    def calculate_open_world_score(self, novelty_metrics: Dict,
                                   classification_metrics: Dict,
                                   adaptation_metrics: Dict) -> float:
        """
        计算开放世界综合得分
        
        Args:
            novelty_metrics: 新颖性指标
            classification_metrics: 分类指标
            adaptation_metrics: 适应指标
            
        Returns:
            综合得分 [0, 1]
        """
        weights = {
            'detection_rate': 0.25,
            'classification_accuracy': 0.25,
            'adaptation_speed': 0.25,
            'adaptation_success': 0.25
        }
        
        score = (
            novelty_metrics.get('detection_rate', 0.5) * weights['detection_rate'] +
            classification_metrics.get('accuracy', 0.5) * weights['classification_accuracy'] +
            adaptation_metrics.get('adaptation_speed', 0.5) * weights['adaptation_speed'] +
            adaptation_metrics.get('adaptation_success', 0.5) * weights['adaptation_success']
        )
        
        return score
    
    def evaluate_system(self, evaluation_data: Dict) -> NoveltyMetrics:
        """
        综合评估系统
        
        Args:
            evaluation_data: 评估数据
            
        Returns:
            新颖性指标
        """
        # 计算各项指标
        detection = self.calculate_detection_metrics(
            evaluation_data.get('true_novel', []),
            evaluation_data.get('detected_novel', [])
        )
        
        adaptation = self.calculate_adaptation_metrics(
            evaluation_data.get('drift_events', []),
            evaluation_data.get('adaptation_actions', [])
        )
        
        metrics = NoveltyMetrics(
            detection_rate=detection.get('detection_rate', 0.5),
            false_alarm_rate=detection.get('false_alarm_rate', 0.5),
            miss_rate=detection.get('miss_rate', 0.5),
            adaptation_speed=adaptation.get('adaptation_speed', 0.5),
            overall_score=self.calculate_open_world_score(
                detection,
                evaluation_data.get('classification', {}),
                adaptation
            )
        )
        
        self.metrics_history.append(metrics)
        return metrics
    
    def get_metrics_summary(self) -> Dict:
        """获取指标摘要"""
        return {
            'total_evaluations': len(self.metrics_history),
            'avg_detection_rate': np.mean([m.detection_rate for m in self.metrics_history]) if self.metrics_history else 0,
            'avg_adaptation_speed': np.mean([m.adaptation_speed for m in self.metrics_history]) if self.metrics_history else 0,
            'avg_overall_score': np.mean([m.overall_score for m in self.metrics_history]) if self.metrics_history else 0,
            'recent_evaluations': [m.__dict__ for m in self.metrics_history[-10:]]
        }


# 便利函数
def create_novelty_metrics() -> NoveltyMetricsCalculator:
    """创建新颖性指标计算器"""
    return NoveltyMetricsCalculator()
