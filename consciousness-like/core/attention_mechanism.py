"""
Attention Mechanism - Consciousness Attention System
意识注意力机制

实现:
- 选择性注意力的计算模型
- 注意力焦点管理
- 注意力资源分配
"""

from typing import Any, List, Dict, Optional, Tuple
from dataclasses import dataclass, field
from enum import Enum
import numpy as np
from collections import deque


class AttentionType(Enum):
    """注意力类型"""
    FOCUSED = "focused"
    DIVIDED = "divided"
    SUSTAINED = "sustained"
    SELECTIVE = "selective"
    EXECUTIVE = "executive"


@dataclass
class AttentionItem:
    """注意力项"""
    content: Any
    attention_type: AttentionType
    intensity: float
    duration: float
    timestamp: float


@dataclass
class AttentionState:
    """注意力状态"""
    current_focus: Optional[AttentionItem] = None
    attentional_resources: float = 1.0
    load_factor: float = 0.0
    fatigue_level: float = 0.0


class AttentionMechanism:
    """
    注意力机制 - 意识的信息筛选器
    
    功能:
    1. 评估输入信息的重要性
    2. 分配注意力资源
    3. 维护注意力焦点
    4. 处理注意力切换
    """
    
    def __init__(self, max_focus_items: int = 4, resource_capacity: float = 1.0):
        self.max_focus_items = max_focus_items
        self.resource_capacity = resource_capacity
        self.focus_queue: deque = deque(maxlen=max_focus_items)
        self.attention_history: List[AttentionItem] = []
        self.current_state = AttentionState()
        
    def assess_importance(self, content: Any, context: Dict = None) -> float:
        """
        评估内容的重要性
        
        Args:
            content: 待评估的内容
            context: 上下文信息
            
        Returns:
            重要性分数 [0, 1]
        """
        # 基础实现 - 后续可扩展
        base_importance = 0.5
        
        if context:
            # 根据上下文调整
            if context.get('novelty', 0) > 0.7:
                base_importance += 0.2
            if context.get('relevance', 0.5) > 0.7:
                base_importance += 0.15
            if context.get('urgency', False):
                base_importance += 0.15
                
        return np.clip(base_importance, 0, 1)
    
    def allocate_resources(self, importance: float, current_load: float) -> float:
        """
        分配注意力资源
        
        Args:
            importance: 内容重要性
            current_load: 当前注意力负载
            
        Returns:
            分配的资源量
        """
        available = self.resource_capacity - current_load
        if available <= 0:
            return 0
            
        allocated = min(available, importance * available)
        return allocated
    
    def focus_on(self, content: Any, attention_type: AttentionType = AttentionType.FOCUSED) -> AttentionItem:
        """
        将注意力聚焦到特定内容
        
        Args:
            content: 目标内容
            attention_type: 注意力类型
            
        Returns:
            创建的注意力项
        """
        importance = self.assess_importance(content)
        allocated = self.allocate_resources(importance, self.current_state.load_factor)
        
        item = AttentionItem(
            content=content,
            attention_type=attention_type,
            intensity=allocated,
            duration=5.0,  # 默认持续5秒
            timestamp=np.datetime64('now').astype('float64') / 1e9
        )
        
        self.focus_queue.append(item)
        self.current_state.current_focus = item
        self.current_state.load_factor += allocated
        self.attention_history.append(item)
        
        return item
    
    def shift_focus(self, new_content: Any, attention_type: AttentionType = AttentionType.FOCUSED) -> Optional[AttentionItem]:
        """
        切换注意力焦点
        
        Args:
            new_content: 新目标内容
            attention_type: 注意力类型
            
        Returns:
            新的注意力项，如果无法分配资源则返回None
        """
        if self.current_state.load_factor >= self.resource_capacity * 0.9:
            return None  # 注意力过载，无法切换
            
        return self.focus_on(new_content, attention_type)
    
    def get_attention_state(self) -> AttentionState:
        """获取当前注意力状态"""
        return self.current_state
    
    def get_focus_contents(self) -> List[Any]:
        """获取当前焦点内容列表"""
        return [item.content for item in self.focus_queue]
    
    def update(self, delta_time: float) -> None:
        """更新注意力状态"""
        # 更新焦点持续时间
        if self.current_state.current_focus:
            self.current_state.current_focus.duration -= delta_time
            
            # 检查是否应该释放注意力
            if self.current_state.current_focus.duration <= 0:
                self.current_state.load_factor -= self.current_state.current_focus.intensity
                self.current_state.current_focus = None
        
        # 更新疲劳度
        self.current_state.fatigue_level = min(1.0, 
            self.current_state.fatigue_level + delta_time * 0.01)


# 便利函数
def create_attention_mechanism(max_focus_items: int = 4) -> AttentionMechanism:
    """创建注意力机制实例"""
    return AttentionMechanism(max_focus_items=max_focus_items)
