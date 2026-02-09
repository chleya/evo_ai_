"""
Concept Drift - 概念漂移模块

功能:
1. 检测概念漂移
2. 评估漂移严重程度
3. 触发模型更新
4. 适应新概念
"""

from typing import Any, Dict, List, Optional, Tuple
from dataclasses import dataclass
from enum import Enum
import numpy as np
from collections import deque


class DriftType(Enum):
    """漂移类型"""
    SUDDEN = "sudden"           # 突变
    GRADUAL = "gradual"         # 渐变
    INCREMENTAL = "incremental" # 增量
    RECURRING = "recurring"     # 循环


@dataclass
class DriftEvent:
    """漂移事件"""
    event_id: str
    drift_type: DriftType
    severity: float            # 严重程度 [0, 1]
    detection_time: float
    affected_features: List[str]
    timestamp: float


class ConceptDrift:
    """
    概念漂移检测器
    
    检测和适应数据分布的变化:
    1. 统计检测
    2. 性能检测
    3. 模型检测
    4. 自适应响应
    """
    
    def __init__(self, window_size: int = 100):
        self.window_size = window_size
        self.reference_window: deque = deque(maxlen=window_size)
        self.current_window: deque = deque(maxlen=window_size)
        self.drift_history: List[DriftEvent] = []
        self.performance_history: List[Dict] = []
        
    def add_reference_sample(self, sample: np.ndarray) -> None:
        """
        添加参考样本
        
        Args:
            sample: 样本
        """
        self.reference_window.append(sample)
    
    def add_current_sample(self, sample: np.ndarray) -> Optional[DriftEvent]:
        """
        添加当前样本并检测漂移
        
        Args:
            sample: 样本
            
        Returns:
            漂移事件，如果没有漂移则返回None
        """
        self.current_window.append(sample)
        
        # 检测漂移
        drift_detected = self._detect_drift()
        
        if drift_detected:
            return self._create_drift_event()
        
        return None
    
    def _detect_drift(self) -> bool:
        """检测漂移"""
        if len(self.reference_window) < 10 or len(self.current_window) < 10:
            return False
        
        # 计算分布差异
        ref_mean = np.mean(list(self.reference_window), axis=0)
        curr_mean = np.mean(list(self.current_window), axis=0)
        
        # Kolmogorov-Smirnov 统计量
        ref_flat = np.array(list(self.reference_window)).flatten()
        curr_flat = np.array(list(self.current_window)).flatten()
        
        if len(ref_flat) == 0 or len(curr_flat) == 0:
            return False
        
        # 计算最大差异
        ref_sorted = np.sort(ref_flat)
        curr_sorted = np.sort(curr_flat)
        
        ks_stat = np.max(np.abs(
            np.arange(1, len(ref_sorted) + 1) / len(ref_sorted) -
            np.arange(1, len(curr_sorted) + 1) / len(curr_sorted)
        ))
        
        # 检测阈值
        return ks_stat > 0.3  # 简化阈值
    
    def _create_drift_event(self) -> DriftEvent:
        """创建漂移事件"""
        # 确定漂移类型
        drift_type = self._classify_drift_type()
        
        # 计算严重程度
        severity = self._calculate_severity()
        
        event = DriftEvent(
            event_id=f"drift_{len(self.drift_history)}",
            drift_type=drift_type,
            severity=severity,
            detection_time=np.datetime64('now').astype('float64') / 1e9,
            affected_features=self._identify_affected_features(),
            timestamp=np.datetime64('now').astype('float64') / 1e9
        )
        
        self.drift_history.append(event)
        
        # 更新参考窗口
        self._update_reference_window()
        
        return event
    
    def _classify_drift_type(self) -> DriftType:
        """分类漂移类型"""
        # 基于变化速度判断
        ref_mean = np.mean(list(self.reference_window)) if self.reference_window else 0
        curr_mean = np.mean(list(self.current_window)) if self.current_window else 0
        
        change_rate = abs(curr_mean - ref_mean) / max(abs(ref_mean), 0.01)
        
        if change_rate > 0.5:
            return DriftType.SUDDEN
        elif change_rate > 0.2:
            return DriftType.GRADUAL
        else:
            return DriftType.INCREMENTAL
    
    def _calculate_severity(self) -> float:
        """计算严重程度"""
        if not self.reference_window or not self.current_window:
            return 0.0
        
        ref_mean = np.mean(list(self.reference_window))
        curr_mean = np.mean(list(self.current_window))
        ref_std = np.std(list(self.reference_window))
        
        if ref_std == 0:
            return 0.5
        
        effect_size = abs(curr_mean - ref_mean) / ref_std
        
        return min(effect_size / 3, 1.0)  # 归一化到[0,1]
    
    def _identify_affected_features(self) -> List[str]:
        """识别受影响的特征"""
        affected = []
        
        if len(self.reference_window) == 0 or len(self.current_window) == 0:
            return affected
        
        ref_array = np.array(list(self.reference_window))
        curr_array = np.array(list(self.current_window))
        
        if ref_array.ndim == 1:
            ref_array = ref_array.reshape(1, -1)
            curr_array = curr_array.reshape(1, -1)
        
        if ref_array.shape[1] > 10:
            # 只检查前10个特征
            ref_array = ref_array[:, :10]
            curr_array = curr_array[:, :10]
        
        for i in range(ref_array.shape[1]):
            ref_mean = np.mean(ref_array[:, i])
            curr_mean = np.mean(curr_array[:, i])
            ref_std = np.std(ref_array[:, i]) + 0.01
            
            change = abs(curr_mean - ref_mean) / ref_std
            
            if change > 0.5:
                affected.append(f"feature_{i}")
        
        return affected
    
    def _update_reference_window(self) -> None:
        """更新参考窗口"""
        # 将当前窗口内容复制到参考窗口
        self.reference_window.clear()
        for sample in self.current_window:
            self.reference_window.append(sample)
        
        # 清空当前窗口
        self.current_window.clear()
    
    def detect_performance_drift(self, performance_history: List[float]) -> Optional[DriftEvent]:
        """
        基于性能下降检测漂移
        
        Args:
            performance_history: 性能历史
            
        Returns:
            漂移事件
        """
        if len(performance_history) < 10:
            return None
        
        recent_perf = np.mean(performance_history[-5:])
        baseline_perf = np.mean(performance_history[:5])
        
        if baseline_perf == 0:
            return None
        
        performance_drop = 1 - recent_perf / baseline_perf
        
        if performance_drop > 0.2:
            event = DriftEvent(
                event_id=f"drift_{len(self.drift_history)}",
                drift_type=DriftType.GRADUAL,
                severity=performance_drop,
                detection_time=np.datetime64('now').astype('float64') / 1e9,
                affected_features=['performance'],
                timestamp=np.datetime64('now').astype('float64') /             )
            
           1e9
 self.drift_history.append(event)
            return event
        
        return None
    
    def adapt_to_drift(self, drift_event: DriftEvent) -> Dict:
        """
        适应漂移
        
        Args:
            drift_event: 漂移事件
            
        Returns:
            适应策略
        """
        strategies = {
            DriftType.SUDDEN: {
                'action': 'model_reset',
                'description': '完全重新训练模型',
                'priority': 'high'
            },
            DriftType.GRADUAL: {
                'action': 'incremental_update',
                'description': '增量更新模型',
                'priority': 'medium'
            },
            DriftType.INCREMENTAL: {
                'action': 'fine_tune',
                'description': '微调模型',
                'priority': 'low'
            },
            DriftType.RECURRING: {
                'action': 'context_switch',
                'description': '切换到适合的上下文模型',
                'priority': 'medium'
            }
        }
        
        return strategies.get(drift_event.drift_type, {
            'action': 'monitor',
            'description': '继续监控',
            'priority': 'low'
        })
    
    def get_drift_statistics(self) -> Dict:
        """获取漂移统计"""
        return {
            'total_drift_events': len(self.drift_history),
            'by_type': {
                dt.value: sum(1 for d in self.drift_history if d.drift_type == dt)
                for dt in DriftType
            },
            'avg_severity': np.mean([d.severity for d in self.drift_history]) if self.drift_history else 0,
            'recent_events': [d.__dict__ for d in self.drift_history[-10:]],
            'window_utilization': {
                'reference': len(self.reference_window) / self.window_size,
                'current': len(self.current_window) / self.window_size
            }
        }


# 便利函数
def create_concept_drift(window_size: int = 100) -> ConceptDrift:
    """创建概念漂移检测器"""
    return ConceptDrift(window_size=window_size)
