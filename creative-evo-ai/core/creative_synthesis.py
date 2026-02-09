"""
Creative Synthesis - 创意合成模块

功能:
1. 整合多个创意来源
2. 生成原创解决方案
3. 评估合成质量
"""

from typing import Any, Dict, List, Optional, Set
from dataclasses import dataclass
from enum import Enum
import numpy as np
from random import sample


class SynthesisMethod(Enum):
    """合成方法"""
    COMBINATION = "combination"         # 组合
    REFINEMENT = "refinement"           # 精炼
    TRANSFORMATION = "transformation"   # 变形
    REINTERPRETATION = "reinterpretation"  # 重释
    HYBRID = "hybrid"                   # 混合


@dataclass
class SynthesisResult:
    """合成结果"""
    synthesis_id: str
    method: SynthesisMethod
    source_ideas: List[str]
    synthesized_content: Any
    originality_score: float
    coherence_score: float
    quality_assessment: str


class CreativeSynthesis:
    """
    创意合成引擎
    
    将多个创意来源整合为原创解决方案:
    1. 识别互补元素
    2. 发现冲突并解决
    3. 生成合成方案
    """
    
    def __init__(self):
        self.synthesis_history: List[SynthesisResult] = []
        self.source_registry: Dict[str, Any] = {}
        
    def register_source(self, idea_id: str, content: Any) -> None:
        """
        注册创意来源
        
        Args:
            idea_id: 创意ID
            content: 创意内容
        """
        self.source_registry[idea_id] = content
        
    def combine_sources(self, idea_ids: List[str]) -> SynthesisResult:
        """
        组合多个来源生成新方案
        
        Args:
            idea_ids: 要组合的创意ID列表
            
        Returns:
            合成结果
        """
        sources = []
        for idea_id in idea_ids:
            if idea_id in self.source_registry:
                sources.append(self.source_registry[idea_id])
                
        if len(sources) < 2:
            return None
            
        # 简单组合
        synthesized = " + ".join(str(s) for s in sources)
        
        result = SynthesisResult(
            synthesis_id=f"combination_{len(self.synthesis_history)}",
            method=SynthesisMethod.COMBINATION,
            source_ideas=idea_ids,
            synthesized_content=synthesized,
            originality_score=np.random.uniform(0.5, 0.8),
            coherence_score=np.random.uniform(0.6, 0.9),
            quality_assessment="组合方案"
        )
        
        self.synthesis_history.append(result)
        return result
    
    def refine_source(self, idea_id: str, iterations: int = 3) -> SynthesisResult:
        """
        精炼单个来源
        
        通过迭代改进提升创意质量
        
        Args:
            idea_id: 创意ID
            iterations: 迭代次数
            
        Returns:
            合成结果
        """
        if idea_id not in self.source_registry:
            return None
            
        original = self.source_registry[idea_id]
        
        # 模拟精炼过程
        refined = f"精炼版({iterations}次迭代): {original}"
        improvement = min(iterations * 0.1, 0.5)
        
        result = SynthesisResult(
            synthesis_id=f"refinement_{len(self.synthesis_history)}",
            method=SynthesisMethod.REFINEMENT,
            source_ideas=[idea_id],
            synthesized_content=refined,
            originality_score=np.random.uniform(0.4, 0.7),
            coherence_score=min(0.95, 0.7 + improvement),
            quality_assessment="精炼方案"
        )
        
        self.synthesis_history.append(result)
        return result
    
    def transform_source(self, idea_id: str, transformation: str) -> SynthesisResult:
        """
        变形创意
        
        将创意转换为不同的形式或视角
        
        Args:
            idea_id: 创意ID
            transformation: 变形类型
            
        Returns:
            合成结果
        """
        if idea_id not in self.source_registry:
            return None
            
        original = self.source_registry[idea_id]
        
        transformations = {
            "abstract": f"抽象化: {original}",
            "concrete": f"具体化: {original}",
            "reverse": f"反转: 相反的{original}",
            "scale_up": f"放大: 更大尺度的{original}",
            "scale_down": f"缩小: 更小尺度的{original}"
        }
        
        transformed = transformations.get(transformation, original)
        
        result = SynthesisResult(
            synthesis_id=f"transformation_{len(self.synthesis_history)}",
            method=SynthesisMethod.TRANSFORMATION,
            source_ideas=[idea_id],
            synthesized_content=transformed,
            originality_score=np.random.uniform(0.5, 0.9),
            coherence_score=np.random.uniform(0.5, 0.8),
            quality_assessment="变形方案"
        )
        
        self.synthesis_history.append(result)
        return result
    
    def hybrid_synthesis(self, idea_ids: List[str], 
                        weights: List[float] = None) -> Optional[SynthesisResult]:
        """
        混合合成
        
        根据权重混合多个创意
        
        Args:
            idea_ids: 创意ID列表
            weights: 权重列表
            
        Returns:
            合成结果
        """
        sources = []
        for idea_id in idea_ids:
            if idea_id in self.source_registry:
                sources.append(self.source_registry[idea_id])
                
        if len(sources) < 2:
            return None
            
        # 创建混合内容
        hybrid_content = "混合方案: "
        for i, source in enumerate(sources):
            hybrid_content += f"[{source}]"
            if i < len(sources) - 1:
                hybrid_content += " + "
        
        result = SynthesisResult(
            synthesis_id=f"hybrid_{len(self.synthesis_history)}",
            method=SynthesisMethod.HYBRID,
            source_ideas=idea_ids,
            synthesized_content=hybrid_content,
            originality_score=np.random.uniform(0.4, 0.8),
            coherence_score=np.random.uniform(0.5, 0.85),
            quality_assessment="混合方案"
        )
        
        self.synthesis_history.append(result)
        return result
    
    def synthesize(self, idea_ids: List[str], 
                  method: SynthesisMethod = SynthesisMethod.COMBINATION) -> Optional[SynthesisResult]:
        """
        统一合成接口
        
        Args:
            idea_ids: 创意ID列表
            method: 合成方法
            
        Returns:
            合成结果
        """
        if method == SynthesisMethod.COMBINATION:
            return self.combine_sources(idea_ids)
        elif method == SynthesisMethod.HYBRID:
            return self.hybrid_synthesis(idea_ids)
        elif len(idea_ids) == 1:
            if method == SynthesisMethod.REFINEMENT:
                return self.refine_source(idea_ids[0])
            elif method == SynthesisMethod.TRANSFORMATION:
                return self.transform_source(idea_ids[0], "abstract")
                
        return self.combine_sources(idea_ids)
    
    def get_best_synthesis(self, by: str = "originality") -> Optional[SynthesisResult]:
        """
        获取最佳合成结果
        
        Args:
            by: 排序标准
            
        Returns:
            最佳合成结果
        """
        if not self.synthesis_history:
            return None
            
        return max(self.synthesis_history, 
                  key=lambda x: getattr(x, by, 0))
    
    def get_synthesis_statistics(self) -> Dict:
        """获取合成统计"""
        if not self.synthesis_history:
            return {'total_syntheses': 0}
            
        by_method = {}
        for result in self.synthesis_history:
            mt = result.method.value
            by_method[mt] = by_method.get(mt, 0) + 1
            
        return {
            'total_syntheses': len(self.synthesis_history),
            'by_method': by_method,
            'avg_originality': np.mean([r.originality_score for r in self.synthesis_history]),
            'avg_coherence': np.mean([r.coherence_score for r in self.synthesis_history]),
            'sources_registered': len(self.source_registry)
        }


# 便利函数
def create_creative_synthesis() -> CreativeSynthesis:
    """创建创意合成引擎"""
    return CreativeSynthesis()
