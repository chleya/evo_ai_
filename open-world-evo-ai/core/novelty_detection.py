"""
Novelty Detection - 新颖性检测模块

功能:
1. 检测新模式
2. 识别异常
3. 分类新颖程度
4. 触发适应性响应
"""

from typing import Any, Dict, List, Optional, Tuple
from dataclasses import dataclass
from enum import Enum
import numpy as np
from collections import defaultdict


class NoveltyLevel(Enum):
    """新颖性等级"""
    KNOWN = "known"               # 已知
    VARIATION = "variation"       # 变体
    NOVEL = "novel"               # 新颖
    RADICAL = "radical"           # 激进


@dataclass
class NoveltyInstance:
    """新颖性实例"""
    instance_id: str
    features: np.ndarray
    novelty_level: NoveltyLevel
    novelty_score: float
    nearest_known: Optional[str]
    timestamp: float


class NoveltyDetection:
    """
    新颖性检测器
    
    检测和分类新颖输入:
    1. 基于距离的检测
    2. 基于密度的检测
    3. 基于重建误差的检测
    4. 基于分类置信度的检测
    """
    
    def __init__(self):
        self.known_patterns: List[np.ndarray] = []
        self.pattern_embeddings: Dict[str, np.ndarray] = {}
        self.novelty_history: List[NoveltyInstance] = []
        self.novelty_thresholds: Dict[NoveltyLevel, float] = {
            NoveltyLevel.KNOWN: 0.3,
            NoveltyLevel.VARIATION: 0.5,
            NoveltyLevel.NOVEL: 0.7,
            NoveltyLevel.RADICAL: 0.9
        }
        
    def add_known_pattern(self, pattern_id: str, features: np.ndarray) -> None:
        """
        添加已知模式
        
        Args:
            pattern_id: 模式ID
            features: 特征向量
        """
        self.known_patterns.append(features)
        self.pattern_embeddings[pattern_id] = features
    
    def detect_novelty(self, features: np.ndarray) -> NoveltyInstance:
        """
        检测新颖性
        
        Args:
            features: 输入特征
            
        Returns:
            新颖性实例
        """
        instance_id = f"novelty_{len(self.novelty_history)}"
        
        if not self.known_patterns:
            # 没有已知模式，全部视为新颖
            instance = NoveltyInstance(
                instance_id=instance_id,
                features=features,
                novelty_level=NoveltyLevel.RADICAL,
                novelty_score=1.0,
                nearest_known=None,
                timestamp=np.datetime64('now').astype('float64') / 1e9
            )
            self.novelty_history.append(instance)
            return instance
        
        # 计算到最近已知模式的距离
        distances = []
        for pattern in self.known_patterns:
            dist = np.linalg.norm(features - pattern)
            distances.append(dist)
        
        min_distance = min(distances)
        nearest_idx = np.argmin(distances)
        
        # 计算新颖度分数
        max_distance = max(distances) if max(distances) > 0 else 1
        novelty_score = min(min_distance / max_distance, 1.0)
        
        # 确定新颖性等级
        if novelty_score < self.novelty_thresholds[NoveltyLevel.KNOWN]:
            level = NoveltyLevel.KNOWN
        elif novelty_score < self.novelty_thresholds[NoveltyLevel.VARIATION]:
            level = NoveltyLevel.VARIATION
        elif novelty_score < self.novelty_thresholds[NoveltyLevel.NOVEL]:
            level = NoveltyLevel.NOVEL
        else:
            level = NoveltyLevel.RADICAL
        
        # 找到最近已知模式的ID
        nearest_known = None
        for pid, emb in self.pattern_embeddings.items():
            if np.array_equal(emb, self.known_patterns[nearest_idx]):
                nearest_known = pid
                break
        
        instance = NoveltyInstance(
            instance_id=instance_id,
            features=features,
            novelty_level=level,
            novelty_score=novelty_score,
            nearest_known=nearest_known,
            timestamp=np.datetime64('now').astype('float64') / 1e9
        )
        
        self.novelty_history.append(instance)
        return instance
    
    def detect_anomaly(self, features: np.ndarray, 
                      baseline_variance: np.ndarray) -> Tuple[bool, float]:
        """
        检测异常
        
        Args:
            features: 输入特征
            baseline_variance: 基线方差
            
        Returns:
            (是否异常, 异常分数)
        """
        if not self.known_patterns:
            return False, 0.0
        
        # 计算异常分数
        anomaly_scores = []
        
        for i, dim in enumerate(features):
            if i < len(baseline_variance):
                z_score = abs(dim) / max(np.sqrt(baseline_variance[i]), 0.01)
                anomaly_scores.append(min(z_score / 3, 1.0))
        
        anomaly_score = np.mean(anomaly_scores) if anomaly_scores else 0.0
        
        return anomaly_score > 0.7, anomaly_score
    
    def categorize_novelty(self, novelty_instance: NoveltyInstance) -> Dict:
        """
        对新颖性进行分类
        
        Args:
            novelty_instance: 新颖性实例
            
        Returns:
            分类结果
        """
        return {
            'level': novelty_instance.novelty_level.value,
            'score': novelty_instance.novelty_score,
            'nearest_known': novelty_instance.nearest_known,
            'recommended_action': self._get_recommended_action(novelty_instance.novelty_level)
        }
    
    def _get_recommended_action(self, level: NoveltyLevel) -> str:
        """获取推荐行动"""
        actions = {
            NoveltyLevel.KNOWN: "正常处理",
            NoveltyLevel.VARIATION: "适应处理",
            NoveltyLevel.NOVEL: "谨慎处理，收集更多信息",
            NoveltyLevel.RADICAL: "触发学习新模式"
        }
        return actions.get(level, "未知")
    
    def update_thresholds(self, feedback: Dict) -> None:
        """
        根据反馈更新阈值
        
        Args:
            feedback: 反馈数据
        """
        if 'correct_classification' in feedback:
            # 调整阈值以减少误分类
            pass
        
        if 'novelty_level_adjustment' in feedback:
            level = feedback['novelty_level_adjustment']
            adjustment = feedback.get('amount', 0.05)
            
            current = self.novelty_thresholds.get(level, 0.5)
            self.novelty_thresholds[level] = np.clip(current + adjustment, 0.1, 0.95)
    
    def get_novelty_statistics(self) -> Dict:
        """获取新颖性统计"""
        return {
            'total_detected': len(self.novelty_history),
            'by_level': {
                nl.value: sum(1 for n in self.novelty_history if n.novelty_level == nl)
                for nl in NoveltyLevel
            },
            'avg_novelty_score': np.mean([n.novelty_score for n in self.novelty_history]) if self.novelty_history else 0,
            'known_patterns_count': len(self.known_patterns)
        }


# 便利函数
def create_novelty_detection() -> NoveltyDetection:
    """创建新颖性检测器"""
    return NoveltyDetection()
