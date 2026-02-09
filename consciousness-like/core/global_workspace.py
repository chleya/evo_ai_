"""
Global Workspace Theory - Consciousness Framework
基于全局工作空间理论(GWT)的意识实现

核心概念:
- 意识内容通过广播机制进入全局工作空间
- 无意识处理在专门模块中进行
"""

from typing import Any, List, Set, Optional
from dataclasses import dataclass
from enum import Enum
import numpy as np


class BroadcastStatus(Enum):
    """广播状态"""
    PENDING = "pending"
    BROADCASTING = "broadcasting"
    SUPPRESSED = "suppressed"
    INTEGRATED = "integrated"


@dataclass
class WorkspaceContent:
    """工作空间内容"""
    content: Any
    source_module: str
    broadcast_status: BroadcastStatus
    activation_level: float
    timestamp: float


class GlobalWorkspace:
    """
    全局工作空间 - 意识的核心基础设施
    
    负责:
    1. 接收来自各专门处理模块的信息
    2. 决定哪些内容进入全局广播
    3. 协调信息整合和意识流
    """
    
    def __init__(self, broadcast_threshold: float = 0.7):
        self.broadcast_threshold = broadcast_threshold
        self.workspace_contents: List[WorkspaceContent] = []
        self.subscribed_modules: Set[str] = set()
        self.broadcast_history: List[dict] = []
        
    def subscribe(self, module_name: str) -> None:
        """订阅模块接收广播"""
        self.subscribed_modules.add(module_name)
        
    def unsubscribe(self, module_name: str) -> None:
        """取消订阅"""
        self.subscribed_modules.discard(module_name)
        
    def submit_content(self, content: Any, source: str, activation: float) -> WorkspaceContent:
        """提交内容到工作空间"""
        workspace_content = WorkspaceContent(
            content=content,
            source_module=source,
            broadcast_status=BroadcastStatus.PENDING,
            activation_level=activation,
            timestamp=np.datetime64('now').astype('float64') / 1e9
        )
        self.workspace_contents.append(workspace_content)
        return workspace_content
    
    def broadcast_decision(self, content: WorkspaceContent) -> bool:
        """决定是否广播"""
        if content.activation_level >= self.broadcast_threshold:
            content.broadcast_status = BroadcastStatus.BROADCASTING
            return True
        content.broadcast_status = BroadcastStatus.SUPPRESSED
        return False
    
    def broadcast(self, content: WorkspaceContent) -> List[Any]:
        """执行广播，将内容发送到所有订阅模块"""
        if not self.broadcast_decision(content):
            return []
        
        recipients = []
        for module in self.subscribed_modules:
            recipients.append(module)
            
        self.broadcast_history.append({
            'content': content.content,
            'source': content.source_module,
            'recipients': recipients,
            'timestamp': np.datetime64('now').astype('float64') / 1e9
        })
        
        content.broadcast_status = BroadcastStatus.INTEGRATED
        return recipients
    
    def get_workspace_state(self) -> dict:
        """获取当前工作空间状态"""
        return {
            'contents_count': len(self.workspace_contents),
            'subscribed_modules': list(self.subscribed_modules),
            'recent_broadcasts': len(self.broadcast_history),
            'avg_activation': np.mean([c.activation_level for c in self.workspace_contents]) if self.workspace_contents else 0
        }


# 便利函数
def create_workspace(broadcast_threshold: float = 0.7) -> GlobalWorkspace:
    """创建新的全局工作空间实例"""
    return GlobalWorkspace(broadcast_threshold=broadcast_threshold)
