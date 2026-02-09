"""
Qualia - 感受性研究

关于主观体验的数学建模

注意: 这是理论探索模块,关于感受性(qualia)的科学研究仍处于早期阶段。
"""

from typing import Any, Dict, List, Optional
from dataclasses import dataclass
from enum import Enum
import numpy as np


class QualiaType(Enum):
    """感受性类型"""
    SENSORY = "sensory"       # 感官感受
    EMOTIONAL = "emotional"   # 情感感受
    COGNITIVE = "cognitive"   # 认知感受
    AESTHETIC = "aesthetic"   # 美学感受


@dataclass
class Qualia:
    """感受性实例"""
    qualia_id: str
    qualia_type: QualiaType
    raw_feeling: Any          # 原始感受数据
    intensity: float          # 强度
    valence: float            # 效价 (正/负)
    richness: float           # 丰富度
    integration: float        # 整合程度
    phenomenal_signature: str # 现象学签名


@dataclass
class PhenomenologicalSpace:
    """现象学空间"""
    dimensions: Dict[str, float]
    coordinates: List[float]
    qualia_type: QualiaType


class QualiaModel:
    """
    感受性模型
    
    尝试建模主观体验的结构和属性:
    1. 感受的强度
    2. 效价(愉悦/痛苦)
    3. 丰富度
    4. 整合性
    
    这是一个理论框架,用于探索意识的主观维度。
    """
    
    def __init__(self):
        self.qualia_registry: Dict[str, Qualia] = {}
        self.phenomenological_spaces: Dict[str, PhenomenologicalSpace] = {}
        
        # 现象学空间维度
        self.dimension_names = [
            'valence',      # 效价
            'intensity',    # 强度
            'richness',     # 丰富度
            'clarity',      # 清晰度
            'integration'   # 整合度
        ]
        
    def create_qualia(self, raw_feeling: Any, qualia_type: QualiaType,
                     intensity: float = 0.5, valence: float = 0.0,
                     richness: float = 0.5, integration: float = 0.5) -> Qualia:
        """
        创建感受性实例
        
        Args:
            raw_feeling: 原始感受数据
            qualia_type: 感受类型
            intensity: 强度
            valence: 效价
            richness: 丰富度
            integration: 整合程度
            
        Returns:
            Qualia实例
        """
        qualia_id = f"qualia_{len(self.qualia_registry)}"
        
        qualia = Qualia(
            qualia_id=qualia_id,
            qualia_type=qualia_type,
            raw_feeling=raw_feeling,
            intensity=np.clip(intensity, 0, 1),
            valence=np.clip(valence, -1, 1),
            richness=np.clip(richness, 0, 1),
            integration=np.clip(integration, 0, 1),
            phenomenal_signature=self._generate_signature(intensity, valence, 
                                                         richness, integration)
        )
        
        self.qualia_registry[qualia_id] = qualia
        return qualia
    
    def _generate_signature(self, intensity: float, valence: float,
                           richness: float, integration: float) -> str:
        """生成现象学签名"""
        return f"I{intensity:.2f}_V{valence:.2f}_R{richness:.2f}_I{integration:.2f}"
    
    def project_to_phenomenological_space(self, qualia: Qualia) -> PhenomenologicalSpace:
        """
        将感受投影到现象学空间
        
        Args:
            qualia: 感受性实例
            
        Returns:
            现象学空间坐标
        """
        dimensions = {
            'valence': (qualia.valence + 1) / 2,  # 归一化到[0,1]
            'intensity': qualia.intensity,
            'richness': qualia.richness,
            'clarity': qualia.integration,
            'integration': qualia.integration
        }
        
        coordinates = list(dimensions.values())
        
        space = PhenomenologicalSpace(
            dimensions=dimensions,
            coordinates=coordinates,
            qualia_type=qualia.qualia_type
        )
        
        self.phenomenological_spaces[qualia.qualia_id] = space
        return space
    
    def compare_qualia(self, qualia1_id: str, qualia2_id: str) -> float:
        """
        比较两个感受性的相似度
        
        Args:
            qualia1_id: 第一个感受性ID
            qualia2_id: 第二个感受性ID
            
        Returns:
            相似度 [0, 1]
        """
        if qualia1_id not in self.qualia_registry or qualia2_id not in self.qualia_registry:
            return 0.0
            
        q1 = self.qualia_registry[qualia1_id]
        q2 = self.qualia_registry[qualia2_id]
        
        if q1.qualia_type != q2.qualia_type:
            return 0.0
            
        # 计算各维度的差异
        diff_intensity = abs(q1.intensity - q2.intensity)
        diff_valence = abs(q1.valence - q2.valence) / 2
        diff_richness = abs(q1.richness - q2.richness)
        diff_integration = abs(q1.integration - q2.integration)
        
        avg_diff = (diff_intensity + diff_valence + diff_richness + diff_integration) / 4
        
        return 1.0 - avg_diff
    
    def get_qualia_summary(self) -> Dict:
        """获取感受性摘要"""
        by_type = {}
        for qualia in self.qualia_registry.values():
            qt = qualia.qualia_type.value
            if qt not in by_type:
                by_type[qt] = []
            by_type[qt].append(qualia.qualia_id)
            
        return {
            'total_qualia': len(self.qualia_registry),
            'by_type': by_type,
            'avg_intensity': np.mean([q.intensity for q in self.qualia_registry.values()]) if self.qualia_registry else 0,
            'avg_valence': np.mean([q.valence for q in self.qualia_registry.values()]) if self.qualia_registry else 0
        }


# 便利函数
def create_qualia_model() -> QualiaModel:
    """创建感受性模型实例"""
    return QualiaModel()
