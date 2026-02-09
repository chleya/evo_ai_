"""
Global Workspace Theory - 理论实现
基于Baars的全局工作空间理论
"""

from typing import Any, List, Set, Dict, Optional
from dataclasses import dataclass
from enum import Enum
import numpy as np


class ConsciousnessTheater(Enum):
    """意识剧场中的位置"""
    STAGE = "stage"           # 舞台 - 当前焦点
    SPOTLIGHT = "spotlight"   # 聚光灯 - 注意力焦点
    AUDIENCE = "audience"     # 观众 - 背景处理
    BACKSTAGE = "backstage"   # 后台 - 无意识处理


@dataclass
class TheaterElement:
    """剧场元素"""
    element_id: str
    content: Any
    location: ConsciousnessTheater
    accessibility: float  # 可访问性
    activation_level: float


class GlobalWorkspaceTheory:
    """
    全局工作空间理论实现
    
    核心理论:
    1. 意识 = 全局广播
    2. 无意识处理在专门模块中进行
    3. 全局工作空间作为信息整合中心
    """
    
    def __init__(self):
        self.theater_elements: Dict[str, TheaterElement] = {}
        self.broadcast_history: List[Dict] = []
        self.global_workspace_set: Set[Any] = set()
        
    def add_element(self, element_id: str, content: Any, 
                   accessibility: float = 0.5) -> TheaterElement:
        """
        添加剧场元素
        
        Args:
            element_id: 元素ID
            content: 内容
            accessibility: 可访问性
            
        Returns:
            创建的元素
        """
        element = TheaterElement(
            element_id=element_id,
            content=content,
            location=ConsciousnessTheater.BACKSTAGE,
            accessibility=accessibility,
            activation_level=0.0
        )
        
        self.theater_elements[element_id] = element
        return element
    
    def move_to_stage(self, element_id: str) -> bool:
        """将元素移动到舞台"""
        if element_id not in self.theater_elements:
            return False
            
        element = self.theater_elements[element_id]
        element.location = ConsciousnessTheater.STAGE
        element.activation_level = min(1.0, element.activation_level + 0.1)
        return True
    
    def spotlight(self, element_id: str) -> bool:
        """聚光灯聚焦"""
        if element_id not in self.theater_elements:
            return False
            
        element = self.theater_elements[element_id]
        
        # 聚光灯只能照亮可访问性高的元素
        if element.accessibility < 0.6:
            return False
            
        element.location = ConsciousnessTheater.SPOTLIGHT
        element.activation_level = min(1.0, element.activation_level + 0.3)
        
        # 全局广播
        self._global_broadcast(element)
        return True
    
    def _global_broadcast(self, element: TheaterElement) -> None:
        """执行全局广播"""
        self.global_workspace_set.add(element.content)
        
        self.broadcast_history.append({
            'element_id': element.element_id,
            'content': element.content,
            'timestamp': np.datetime64('now').astype('float64') / 1e9
        })
    
    def get_theater_state(self) -> Dict:
        """获取剧场状态"""
        by_location = {
            'stage': [],
            'spotlight': [],
            'audience': [],
            'backstage': []
        }
        
        for element_id, element in self.theater_elements.items():
            by_location[element.location.value].append(element_id)
            
        return {
            'total_elements': len(self.theater_elements),
            'by_location': by_location,
            'broadcast_count': len(self.broadcast_history),
            'workspace_size': len(self.global_workspace_set)
        }


# 便利函数
def create_workspace_theory() -> GlobalWorkspaceTheory:
    """创建全局工作空间理论实例"""
    return GlobalWorkspaceTheory()
