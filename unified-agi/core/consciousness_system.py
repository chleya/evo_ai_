"""
Consciousness System - 意识系统模块

功能:
1. 意识表征
2. 意识内容整合
3. 自我意识
4. 意识流
"""

from typing import Any, Dict, List, Optional
from dataclasses import dataclass
from enum import Enum
import numpy as np


class ConsciousnessLevel(Enum):
    """意识水平"""
    AWARE = "aware"
    CONSCIOUS = "conscious"
    SELF_AWARE = "self_aware"


@dataclass
class ConsciousContent:
    """意识内容"""
    content_id: str
    content: Any
    attention: float
    timestamp: float


class ConsciousnessSystem:
    """意识系统引擎"""
    
    def __init__(self):
        self.workspace: List[ConsciousContent] = []
        self.attention_focus: Optional[ConsciousContent] = None
        self.self_model: Dict = {}
        self.consciousness_history: List[Dict] = []
        
    def attend_to(self, content: Any, attention_level: float) -> ConsciousContent:
        """关注内容"""
        conscious = ConsciousContent(
            content_id=f"content_{len(self.workspace)}",
            content=content,
            attention=attention_level,
            timestamp=np.datetime64('now').astype('float64') / 1e9
        )
        
        self.workspace.append(conscious)
        self.attention_focus = conscious
        
        return conscious
    
    def broadcast_to_workspace(self, content: Any) -> List[str]:
        """广播到工作空间"""
        conscious = ConsciousContent(
            content_id=f"content_{len(self.workspace)}",
            content=content,
            attention=0.8,
            timestamp=np.datetime64('now').astype('float64') / 1e9
        )
        
        self.workspace.append(conscious)
        return [conscious.content_id]
    
    def update_self_model(self, model_updates: Dict) -> None:
        """更新自我模型"""
        self.self_model.update(model_updates)
    
    def assess_consciousness(self) -> ConsciousnessLevel:
        """评估意识水平"""
        if self.self_model:
            return ConsciousnessLevel.SELF_AWARE
        elif len(self.workspace) > 0:
            return ConsciousnessLevel.CONSCIOUS
        return ConsciousnessLevel.AWARE
    
    def get_consciousness_report(self) -> Dict:
        return {
            'workspace_size': len(self.workspace),
            'focus': self.attention_focus.content_id if self.attention_focus else None,
            'self_model_keys': list(self.self_model.keys()),
            'level': self.assess_consciousness().value
        }


# 便利函数
def create_consciousness_system() -> ConsciousnessSystem:
    return ConsciousnessSystem()
