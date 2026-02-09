"""
Style Transfer - 风格迁移模块

功能:
1. 提取和编码风格特征
2. 将风格应用到新内容
3. 风格混合和变换
"""

from typing import Any, Dict, List, Optional, Tuple
from dataclasses import dataclass
from enum import Enum
import numpy as np
from collections import defaultdict


class StyleType(Enum):
    """风格类型"""
    VISUAL = "visual"           # 视觉风格
    LINGUISTIC = "linguistic"   # 语言风格
    STRUCTURAL = "structural"   # 结构风格
    THEMATIC = "thematic"       # 主题风格
    EMOTIONAL = "emotional"     # 情感风格


@dataclass
class StyleVector:
    """风格向量"""
    style_id: str
    style_type: StyleType
    dimensions: Dict[str, float]
    intensity: float
    coherence: float


@dataclass
class StyleTransferResult:
    """风格迁移结果"""
    result_id: str
    source_content: Any
    target_style: str
    transferred_content: Any
    style_preservation: float
    content_preservation: float
    transfer_fidelity: float


class StyleTransfer:
    """
    风格迁移引擎
    
    支持多种风格特征的提取和应用:
    1. 风格特征提取
    2. 风格编码为向量
    3. 风格应用到新内容
    4. 风格混合
    """
    
    def __init__(self):
        self.style_registry: Dict[str, StyleVector] = {}
        self.transfer_history: List[StyleTransferResult] = []
        self.style_samples: Dict[str, List[Any]] = defaultdict(list)
        
    def extract_style(self, content: Any, style_type: StyleType) -> StyleVector:
        """
        从内容中提取风格特征
        
        Args:
            content: 内容样本
            style_type: 风格类型
            
        Returns:
            风格向量
        """
        # 模拟风格提取
        style_id = f"style_{len(self.style_registry)}"
        
        # 随机生成风格维度
        dimensions = {
            'formality': np.random.uniform(0.3, 0.9),
            'simplicity': np.random.uniform(0.2, 0.8),
            'expressiveness': np.random.uniform(0.4, 0.9),
            'structure': np.random.uniform(0.3, 0.8),
            'rhythm': np.random.uniform(0.3, 0.9)
        }
        
        style_vector = StyleVector(
            style_id=style_id,
            style_type=style_type,
            dimensions=dimensions,
            intensity=np.random.uniform(0.5, 1.0),
            coherence=np.random.uniform(0.6, 0.95)
        )
        
        self.style_registry[style_id] = style_vector
        return style_vector
    
    def register_style_sample(self, style_id: str, content: Any) -> None:
        """
        注册风格样本
        
        Args:
            style_id: 风格ID
            content: 样本内容
        """
        self.style_samples[style_id].append(content)
        
    def learn_style(self, style_id: str, samples: List[Any]) -> StyleVector:
        """
        从样本学习风格
        
        Args:
            style_id: 风格ID
            samples: 风格样本列表
            
        Returns:
            学习到的风格向量
        """
        for sample in samples:
            self.register_style_sample(style_id, sample)
            
        # 简化: 基于样本数量调整强度
        intensity = min(0.5 + len(samples) * 0.1, 1.0)
        
        dimensions = {
            'formality': np.random.uniform(0.4, 0.8),
            'simplicity': np.random.uniform(0.3, 0.7),
            'expressiveness': np.random.uniform(0.5, 0.9),
            'structure': np.random.uniform(0.4, 0.8),
            'rhythm': np.random.uniform(0.4, 0.9)
        }
        
        style_vector = StyleVector(
            style_id=style_id,
            style_type=StyleType.LINGUISTIC,
            dimensions=dimensions,
            intensity=intensity,
            coherence=np.random.uniform(0.7, 0.95)
        )
        
        self.style_registry[style_id] = style_vector
        return style_vector
    
    def transfer_style(self, content: Any, source_style_id: str,
                      target_content: Any) -> StyleTransferResult:
        """
        迁移风格到新内容
        
        Args:
            content: 原始内容
            source_style_id: 源风格ID
            target_content: 目标内容
            
        Returns:
            迁移结果
        """
        if source_style_id not in self.style_registry:
            source_style = None
            style_preservation = 0.0
        else:
            source_style = self.style_registry[source_style_id]
            style_preservation = source_style.intensity
            
        # 模拟风格迁移
        transferred = f"[{source_style_id}风格] {target_content}"
        
        result = StyleTransferResult(
            result_id=f"transfer_{len(self.transfer_history)}",
            source_content=content,
            target_style=source_style_id,
            transferred_content=transferred,
            style_preservation=style_preservation,
            content_preservation=np.random.uniform(0.6, 0.9),
            transfer_fidelity=np.mean([style_preservation, np.random.uniform(0.6, 0.9)]) if source_style else 0
        )
        
        self.transfer_history.append(result)
        return result
    
    def blend_styles(self, style_ids: List[str], 
                    weights: List[float] = None) -> StyleVector:
        """
        混合多种风格
        
        Args:
            style_ids: 风格ID列表
            weights: 混合权重
            
        Returns:
            混合风格向量
        """
        if not style_ids:
            return None
            
        if weights is None:
            weights = [1.0 / len(style_ids)] * len(style_ids)
        elif len(weights) != len(style_ids):
            weights = [1.0 / len(style_ids)] * len(style_ids)
            
        # 混合维度
        blended_dimensions = defaultdict(float)
        
        for style_id, weight in zip(style_ids, weights):
            if style_id in self.style_registry:
                style = self.style_registry[style_id]
                for dim, value in style.dimensions.items():
                    blended_dimensions[dim] += value * weight
        
        # 归一化
        total_weight = sum(weights)
        for dim in blended_dimensions:
            blended_dimensions[dim] /= total_weight
            
        blended = StyleVector(
            style_id=f"blend_{len(self.style_registry)}",
            style_type=StyleType.EMOTIONAL,
            dimensions=dict(blended_dimensions),
            intensity=np.mean(weights),
            coherence=np.random.uniform(0.6, 0.85)
        )
        
        self.style_registry[blended.style_id] = blended
        return blended
    
    def get_style_distance(self, style_id_1: str, style_id_2: str) -> float:
        """
        计算两个风格之间的距离
        
        Args:
            style_id_1: 第一个风格ID
            style_id_2: 第二个风格ID
            
        Returns:
            风格距离 [0, 1]
        """
        if style_id_1 not in self.style_registry or style_id_2 not in self.style_registry:
            return 1.0
            
        style1 = self.style_registry[style_id_1]
        style2 = self.style_registry[style_id_2]
        
        # 计算欧氏距离
        diff = 0
        for dim in style1.dimensions:
            if dim in style2.dimensions:
                diff += (style1.dimensions[dim] - style2.dimensions[dim]) ** 2
                
        return np.sqrt(diff)
    
    def get_style_statistics(self) -> Dict:
        """获取风格统计"""
        return {
            'total_styles': len(self.style_registry),
            'transfer_count': len(self.transfer_history),
            'by_type': {},
            'avg_coherence': np.mean([s.coherence for s in self.style_registry.values()]) if self.style_registry else 0
        }


# 便利函数
def create_style_transfer() -> StyleTransfer:
    """创建风格迁移引擎"""
    return StyleTransfer()
