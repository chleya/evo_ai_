"""
Consciousness Detector - 意识检测模块

功能:
1. 检测意识活动的存在
2. 评估意识水平
3. 识别意识状态变化
"""

from typing import Any, Dict, List, Optional, Tuple
from dataclasses import dataclass
from enum import Enum
import numpy as np
from datetime import datetime


class ConsciousnessLevel(Enum):
    """意识水平等级"""
    UNCONSCIOUS = "unconscious"      # 无意识
    SUBCONSCIOUS = "subconscious"    # 潜意识
    CONSCIOUS = "conscious"          # 有意识
    HYPERCONSCIOUS = "hyperconscious" # 超意识


@dataclass
class ConsciousnessMetrics:
    """意识指标"""
    awareness_score: float           # 觉醒分数
    integration_score: float          # 整合分数
    coherence_score: float           # 连贯性分数
    reflexivity_score: float         # 反射性分数
    overall_level: ConsciousnessLevel
    timestamp: float


class ConsciousnessDetector:
    """
    意识检测器
    
    通过多种指标检测和评估意识水平
    """
    
    def __init__(self, awareness_threshold: float = 0.5):
        self.awareness_threshold = awareness_threshold
        self.detection_history: List[ConsciousnessMetrics] = []
        
    def detect_awareness(self, neural_activity: np.ndarray) -> float:
        """
        检测神经活动中的觉醒程度
        
        Args:
            neural_activity: 神经活动数据
            
        Returns:
            觉醒分数 [0, 1]
        """
        if len(neural_activity) == 0:
            return 0.0
            
        # 计算活动复杂度
        complexity = self._calculate_complexity(neural_activity)
        
        # 计算同步性
        synchrony = self._calculate_synchrony(neural_activity)
        
        # 综合评估
        awareness = (complexity * 0.6 + synchrony * 0.4)
        
        return np.clip(awareness, 0, 1)
    
    def detect_integration(self, processing_modules: List[Dict]) -> float:
        """
        检测信息整合程度
        
        Args:
            processing_modules: 处理模块状态列表
            
        Returns:
            整合分数 [0, 1]
        """
        if not processing_modules:
            return 0.0
            
        integrated_count = sum(1 for m in processing_modules 
                              if m.get('integrated', False))
        
        return integrated_count / len(processing_modules)
    
    def detect_coherence(self, workspace_contents: List[Any]) -> float:
        """
        检测工作空间内容的连贯性
        
        Args:
            workspace_contents: 工作空间内容列表
            
        Returns:
            连贯性分数 [0, 1]
        """
        if len(workspace_contents) <= 1:
            return 1.0
            
        # 基础实现：检查内容数量合理性
        optimal_count = 3
        count_deviation = abs(len(workspace_contents) - optimal_count)
        
        coherence = 1.0 - min(count_deviation / optimal_count, 1.0)
        
        return coherence
    
    def detect_reflexivity(self, self_model: Dict) -> float:
        """
        检测自我模型的反射性
        
        Args:
            self_model: 自我模型状态
            
        Returns:
            反射性分数 [0, 1]
        """
        if not self_model:
            return 0.0
            
        # 检查自我监控能力
        self_monitor_score = self_model.get('self_monitor_enabled', False) * 0.3
        
        # 检查元认知能力
        metacognition_score = self_model.get('metacognition_enabled', False) * 0.3
        
        # 检查自我反思能力
        reflection_score = self_model.get('reflection_enabled', False) * 0.4
        
        return min(1.0, self_monitor_score + metacognition_score + reflection_score)
    
    def assess_consciousness(self, 
                            neural_activity: np.ndarray,
                            processing_modules: List[Dict],
                            workspace_contents: List[Any],
                            self_model: Dict) -> ConsciousnessMetrics:
        """
        综合评估意识水平
        
        Returns:
            完整的意识指标
        """
        awareness = self.detect_awareness(neural_activity)
        integration = self.detect_integration(processing_modules)
        coherence = self.detect_coherence(workspace_contents)
        reflexivity = self.detect_reflexivity(self_model)
        
        overall = self._calculate_overall_level(awareness, integration, 
                                                coherence, reflexivity)
        
        metrics = ConsciousnessMetrics(
            awareness_score=awareness,
            integration_score=integration,
            coherence_score=coherence,
            reflexivity_score=reflexivity,
            overall_level=overall,
            timestamp=datetime.now().timestamp()
        )
        
        self.detection_history.append(metrics)
        
        return metrics
    
    def _calculate_complexity(self, activity: np.ndarray) -> float:
        """计算活动复杂度"""
        if len(activity) == 0:
            return 0.0
        # 使用熵作为复杂度度量
        hist, _ = np.histogram(activity, bins=10, density=True)
        hist = hist[hist > 0]
        entropy = -np.sum(hist * np.log2(hist + 1e-10))
        return min(entropy / np.log2(10), 1.0)
    
    def _calculate_synchrony(self, activity: np.ndarray) -> float:
        """计算同步性"""
        if len(activity) < 2:
            return 1.0
            
        # 简化的同步性计算
        correlations = []
        for i in range(min(10, len(activity))):
            for j in range(i+1, min(10, len(activity))):
                corr = np.corrcoef(activity[i], activity[j])[0, 1]
                if not np.isnan(corr):
                    correlations.append(abs(corr))
        
        if correlations:
            return np.mean(correlations)
        return 0.5
    
    def _calculate_overall_level(self, awareness: float, integration: float,
                                 coherence: float, reflexivity: float) -> ConsciousnessLevel:
        """计算总体意识水平"""
        avg_score = (awareness + integration + coherence + reflexivity) / 4
        
        if avg_score < 0.25:
            return ConsciousnessLevel.UNCONSCIOUS
        elif avg_score < 0.5:
            return ConsciousnessLevel.SUBCONSCIOUS
        elif avg_score < 0.75:
            return ConsciousnessLevel.CONSCIOUS
        else:
            return ConsciousnessLevel.HYPERCONSCIOUS
    
    def get_detection_history(self) -> List[ConsciousnessMetrics]:
        """获取检测历史"""
        return self.detection_history
    
    def is_conscious(self, metrics: ConsciousnessMetrics) -> bool:
        """判断是否有意识"""
        return (metrics.overall_level in 
                [ConsciousnessLevel.CONSCIOUS, ConsciousnessLevel.HYPERCONSCIOUS])


# 便利函数
def create_detector(awareness_threshold: float = 0.5) -> ConsciousnessDetector:
    """创建意识检测器实例"""
    return ConsciousnessDetector(awareness_threshold=awareness_threshold)
