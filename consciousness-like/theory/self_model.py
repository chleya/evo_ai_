"""
Self Model - 自我模型

功能:
1. 构建和维护自我表征
2. 追踪自我状态变化
3. 支持自我反思和元认知
"""

from typing import Any, Dict, List, Optional
from dataclasses import dataclass, field
from enum import Enum
import numpy as np
from datetime import datetime


class SelfAspect(Enum):
    """自我方面"""
    PHYSICAL = "physical"           # 物理自我
    COGNITIVE = "cognitive"         # 认知自我
    EMOTIONAL = "emotional"         # 情感自我
    SOCIAL = "social"               # 社会自我
    TEMPORAL = "temporal"           # 时间自我


@dataclass
class SelfState:
    """自我状态快照"""
    physical_state: Dict
    cognitive_state: Dict
    emotional_state: Dict
    social_state: Dict
    temporal_state: Dict
    timestamp: float


@dataclass
class SelfBelief:
    """自我信念"""
    belief_id: str
    aspect: SelfAspect
    content: str
    confidence: float
    valence: float  # 正面/负面
    last_updated: float


class SelfModel:
    """
    自我模型
    
    构建多方面的自我表征:
    1. 物理自我 - 身体状态和能力
    2. 认知自我 - 思维方式和能力
    3. 情感自我 - 情绪状态
    4. 社会自我 - 社会角色和关系
    5. 时间自我 - 连续性和变化
    """
    
    def __init__(self):
        self.self_aspects: Dict[SelfAspect, Dict] = {
            SelfAspect.PHYSICAL: {},
            SelfAspect.COGNITIVE: {},
            SelfAspect.EMOTIONAL: {},
            SelfAspect.SOCIAL: {},
            SelfAspect.TEMPORAL: {}
        }
        
        self.beliefs: Dict[str, SelfBelief] = {}
        self.state_history: List[SelfState] = []
        self.current_state: Optional[SelfState] = None
        
    def update_aspect(self, aspect: SelfAspect, data: Dict) -> None:
        """更新自我特定方面"""
        if aspect in self.self_aspects:
            self.self_aspects[aspect].update(data)
            
    def add_belief(self, belief_id: str, aspect: SelfAspect, 
                  content: str, confidence: float = 0.5, 
                  valence: float = 0.0) -> SelfBelief:
        """添加自我信念"""
        belief = SelfBelief(
            belief_id=belief_id,
            aspect=aspect,
            content=content,
            confidence=confidence,
            valence=valence,
            last_updated=datetime.now().timestamp()
        )
        
        self.beliefs[belief_id] = belief
        return belief
        
    def update_belief(self, belief_id: str, confidence: float = None,
                     content: str = None) -> Optional[SelfBelief]:
        """更新自我信念"""
        if belief_id not in self.beliefs:
            return None
            
        belief = self.beliefs[belief_id]
        
        if confidence is not None:
            belief.confidence = np.clip(confidence, 0, 1)
        if content is not None:
            belief.content = content
        belief.last_updated = datetime.now().timestamp()
        
        return belief
    
    def get_current_state(self) -> SelfState:
        """获取当前自我状态"""
        state = SelfState(
            physical_state=self.self_aspects[SelfAspect.PHYSICAL].copy(),
            cognitive_state=self.self_aspects[SelfAspect.COGNITIVE].copy(),
            emotional_state=self.self_aspects[SelfAspect.EMOTIONAL].copy(),
            social_state=self.self_aspects[SelfAspect.SOCIAL].copy(),
            temporal_state=self.self_aspects[SelfAspect.TEMPORAL].copy(),
            timestamp=datetime.now().timestamp()
        )
        
        self.current_state = state
        self.state_history.append(state)
        
        return state
    
    def snapshot(self) -> Dict:
        """获取完整快照"""
        return {
            'aspects': {k.value: v for k, v in self.self_aspects.items()},
            'beliefs': {k: v.__dict__ for k, v in self.beliefs.items()},
            'state_history_count': len(self.state_history),
            'last_update': datetime.now().timestamp()
        }
    
    def get_aspect_confidence(self, aspect: SelfAspect) -> float:
        """获取某方面的置信度"""
        aspect_beliefs = [b for b in self.beliefs.values() if b.aspect == aspect]
        if not aspect_beliefs:
            return 0.0
        return np.mean([b.confidence for b in aspect_beliefs])


# 便利函数
def create_self_model() -> SelfModel:
    """创建自我模型实例"""
    return SelfModel()
