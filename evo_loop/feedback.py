"""
Feedback Processing (反馈处理)

实现演化反馈的收集、处理和分析。
"""

import time
from typing import Dict, List, Optional, Any
from dataclasses import dataclass, field
from collections import deque
import numpy as np
import sys
sys.path.append('../..')
from base import EvoLoopBase


@dataclass
class FeedbackData:
    """反馈数据"""
    timestamp: float
    source: str
    type: str
    value: float
    confidence: float = 1.0
    metadata: Dict[str, Any] = field(default_factory=dict)


class FeedbackProcessor(EvoLoopBase):
    """
    反馈处理器
    
    负责收集、处理和分析执行反馈。
    
    特点：
    - 即时反馈处理
    - 历史反馈积累
    - 趋势分析
    """
    
    def __init__(self,
                 window_size: int = 100,
                 decay_factor: float = 0.95):
        """
        初始化反馈处理器
        
        Args:
            window_size: 滑动窗口大小
            decay_factor: 旧反馈的衰减因子
        """
        super().__init__()
        self.window_size = window_size
        self.decay_factor = decay_factor
        self.feedback_history = deque(maxlen=window_size)
        self.feedback_by_type: Dict[str, deque] = {}
        self.last_feedback_time = time.time()
    
    def process_feedback(self,
                         result,
                         feedback_type: str = 'performance') -> FeedbackData:
        """
        处理反馈
        
        Args:
            result: 执行结果
            feedback_type: 反馈类型
            
        Returns:
            处理后的反馈数据
        """
        feedback = FeedbackData(
            timestamp=time.time(),
            source=str(result.individual_id),
            type=feedback_type,
            value=result.fitness,
            confidence=self._calculate_confidence(result),
            metadata=result.metrics
        )
        
        # 添加到历史
        self.feedback_history.append(feedback)
        
        # 按类型分类
        if feedback_type not in self.feedback_by_type:
            self.feedback_by_type[feedback_type] = deque(maxlen=self.window_size)
        self.feedback_by_type[feedback_type].append(feedback)
        
        self.last_feedback_time = time.time()
        
        return feedback
    
    def _calculate_confidence(self, result) -> float:
        """计算反馈置信度"""
        base_confidence = 1.0
        
        # 根据执行状态调整
        if result.status.value == 'failed':
            base_confidence *= 0.5
        elif result.status.value == 'timeout':
            base_confidence *= 0.3
        
        # 根据执行时间调整
        if result.execution_time > 10:
            base_confidence *= 0.8
        
        return base_confidence
    
    def get_average_feedback(self,
                             feedback_type: Optional[str] = None) -> float:
        """
        获取平均反馈值
        
        Args:
            feedback_type: 反馈类型
            
        Returns:
            平均反馈值
        """
        if feedback_type:
            feedback_list = list(self.feedback_by_type.get(feedback_type, []))
        else:
            feedback_list = list(self.feedback_history)
        
        if not feedback_list:
            return 0.0
        
        # 加权平均（新的反馈权重更高）
        weights = np.array([
            self.decay_factor ** (len(feedback_list) - i - 1)
            for i in range(len(feedback_list))
        ])
        weights = weights / weights.sum()
        
        values = np.array([f.value for f in feedback_list])
        return float(np.dot(weights, values))
    
    def get_feedback_trend(self,
                           feedback_type: str = 'performance') -> Dict:
        """
        获取反馈趋势
        
        Args:
            feedback_type: 反馈类型
            
        Returns:
            趋势分析结果
        """
        feedback_list = list(self.feedback_by_type.get(feedback_type, []))
        
        if len(feedback_list) < 2:
            return {'trend': 'insufficient_data', 'slope': 0.0}
        
        values = np.array([f.value for f in feedback_list])
        x = np.arange(len(values))
        
        # 线性拟合
        slope, intercept = np.polyfit(x, values, 1)
        
        # 判断趋势
        if slope > 0.001:
            trend = 'improving'
        elif slope < -0.001:
            trend = 'declining'
        else:
            trend = 'stable'
        
        return {
            'trend': trend,
            'slope': float(slope),
            'mean': float(np.mean(values)),
            'std': float(np.std(values)),
            'recent_mean': float(np.mean(values[-10:])),
            'change_ratio': float((np.mean(values[-5:]) - np.mean(values[:5])) / 
                                  (np.mean(values[:5]) + 1e-10))
        }
    
    def get_statistics(self) -> Dict:
        """获取反馈统计"""
        return {
            'total_feedback': len(self.feedback_history),
            'types': list(self.feedback_by_type.keys()),
            'average_performance': self.get_average_feedback('performance'),
            'trends': {
                t: self.get_feedback_trend(t)['trend'] 
                for t in self.feedback_by_type.keys()
            }
        }
    
    def get_info(self) -> dict:
        return {
            'name': 'FeedbackProcessor',
            'window_size': self.window_size,
            'decay_factor': self.decay_factor,
            'total_feedback': len(self.feedback_history),
            'description': '反馈处理器，分析执行反馈趋势'
        }


class AdaptiveFeedbackProcessor(FeedbackProcessor):
    """
    自适应反馈处理器
    
    根据反馈模式自动调整处理参数。
    """
    
    def __init__(self,
                 initial_window_size: int = 100,
                 min_window_size: int = 20,
                 max_window_size: int = 500):
        super().__init__(window_size=initial_window_size)
        self.min_window_size = min_window_size
        self.max_window_size = max_window_size
        self.variance_history = deque(maxlen=50)
    
    def process_feedback(self, result, feedback_type: str = 'performance') -> FeedbackData:
        """处理并自适应调整"""
        feedback = super().process_feedback(result, feedback_type)
        
        # 记录方差
        self.variance_history.append(feedback.value)
        if len(self.variance_history) >= 10:
            variance = np.var(list(self.variance_history))
            self._adapt_window_size(variance)
        
        return feedback
    
    def _adapt_window_size(self, variance: float):
        """根据方差自适应调整窗口大小"""
        # 高方差：增大窗口以平滑噪声
        # 低方差：减小窗口以快速响应变化
        
        if variance > 0.1:
            new_size = min(self.window_size + 10, self.max_window_size)
        elif variance < 0.01:
            new_size = max(self.window_size - 10, self.min_window_size)
        else:
            return
        
        self.window_size = new_size
        self.feedback_history = deque(list(self.feedback_history), maxlen=new_size)
    
    def get_info(self) -> dict:
        info = super().get_info()
        info['type'] = 'adaptive'
        info['current_window'] = self.window_size
        return info


class MultiSourceFeedbackProcessor(FeedbackProcessor):
    """
    多源反馈处理器
    
    整合多个反馈源的反馈。
    """
    
    def __init__(self,
                 source_weights: Optional[Dict[str, float]] = None,
                 window_size: int = 100):
        super().__init__(window_size=window_size)
        self.source_weights = source_weights or {}
        self.source_processors: Dict[str, FeedbackProcessor] = {}
    
    def add_source(self, source_name: str, weight: float = 1.0):
        """添加反馈源"""
        self.source_weights[source_name] = weight
        self.source_processors[source_name] = FeedbackProcessor(
            window_size=self.window_size
        )
    
    def process_feedback(self,
                         result,
                         feedback_type: str = 'performance',
                         source: str = 'default') -> FeedbackData:
        """处理多源反馈"""
        # 更新对应源的处理器
        if source not in self.source_processors:
            self.add_source(source)
        
        feedback = self.source_processors[source].process_feedback(
            result, feedback_type
        )
        
        # 同时更新全局历史
        self.feedback_history.append(feedback)
        
        return feedback
    
    def get_weighted_average(self, feedback_type: str = 'performance') -> float:
        """计算加权平均反馈"""
        total_weight = 0.0
        weighted_sum = 0.0
        
        for source, processor in self.source_processors.items():
            weight = self.source_weights.get(source, 1.0)
            avg = processor.get_average_feedback(feedback_type)
            
            weighted_sum += weight * avg
            total_weight += weight
        
        return weighted_sum / (total_weight + 1e-10)
    
    def get_info(self) -> dict:
        info = super().get_info()
        info['type'] = 'multi_source'
        info['sources'] = list(self.source_processors.keys())
        return info
