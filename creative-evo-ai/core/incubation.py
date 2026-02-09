"""
Incubation - 孵化阶段模块

功能:
1. 管理创意的潜伏期
2. 处理背景加工
3. 恢复和整合
"""

from typing import Any, Dict, List, Optional
from dataclasses import dataclass
from enum import Enum
import numpy as np
from datetime import datetime, timedelta
from collections import deque


class IncubationState(Enum):
    """孵化状态"""
    ACTIVE = "active"           # 活跃处理
    INCUBATING = "incubating"   # 孵化中
    AWAITING = "awaiting"       # 等待恢复
    RESOLVED = "resolved"       # 已解决


@dataclass
class IncubatingIdea:
    """孵化中的创意"""
    idea_id: str
    content: Any
    state: IncubationState
    created_at: float
    last_processed: float
    incubation_period: float      # 孵化时长(秒)
    background_processes: int     # 背景处理次数
    insight_generated: bool


class Incubation:
    """
    创意孵化器
    
    模拟人类创意的孵化过程:
    1. 暂时搁置问题
    2. 进行无意识加工
    3. 在适当时机恢复
    """
    
    def __init__(self, default_incubation_period: float = 300.0):
        self.default_incubation_period = default_incubation_period
        self.incubating_ideas: Dict[str, IncubatingIdea] = {}
        self.completed_ideas: List[Dict] = []
        self.background_processes: List[Dict] = []
        
    def start_incubation(self, idea_id: str, content: Any, 
                        period: float = None) -> IncubatingIdea:
        """
        开始孵化创意
        
        Args:
            idea_id: 创意ID
            content: 创意内容
            period: 孵化时长(秒)
            
        Returns:
            孵化中的创意
        """
        incubation = IncubatingIdea(
            idea_id=idea_id,
            content=content,
            state=IncubationState.INCUBATING,
            created_at=datetime.now().timestamp(),
            last_processed=datetime.now().timestamp(),
            incubation_period=period or self.default_incubation_period,
            background_processes=0,
            insight_generated=False
        )
        
        self.incubating_ideas[idea_id] = incubation
        return incubation
    
    def process_background(self, idea_id: str) -> Dict:
        """
        执行背景处理
        
        模拟无意识加工过程
        
        Args:
            idea_id: 创意ID
            
        Returns:
            处理结果
        """
        if idea_id not in self.incubating_ideas:
            return {'status': 'not_found'}
            
        idea = self.incubating_ideas[idea_id]
        idea.background_processes += 1
        idea.last_processed = datetime.now().timestamp()
        
        # 记录背景处理
        self.background_processes.append({
            'idea_id': idea_id,
            'timestamp': datetime.now().timestamp(),
            'process_count': idea.background_processes
        })
        
        # 检查是否产生洞察
        if idea.background_processes >= 3:
            idea.insight_generated = True
            return {
                'status': 'insight_generated',
                'insight': f"关于{idea_id}的洞察产生了"
            }
            
        return {
            'status': 'processed',
            'process_count': idea.background_processes
        }
    
    def check_incubation_status(self, idea_id: str) -> Dict:
        """
        检查孵化状态
        
        Args:
            idea_id: 创意ID
            
        Returns:
            状态信息
        """
        if idea_id not in self.incubating_ideas:
            return {'status': 'not_found'}
            
        idea = self.incubating_ideas[idea_id]
        elapsed = datetime.now().timestamp() - idea.created_at
        
        return {
            'idea_id': idea_id,
            'state': idea.state.value,
            'elapsed_seconds': elapsed,
            'incubation_period': idea.incubation_period,
            'progress': min(elapsed / idea.incubation_period, 1.0),
            'background_processes': idea.background_processes,
            'ready': elapsed >= idea.incubation_period
        }
    
    def resume_incubation(self, idea_id: str) -> Optional[Dict]:
        """
        恢复孵化（提取洞察）
        
        Args:
            idea_id: 创意ID
            
        Returns:
            恢复的洞察，如果未准备好则返回None
        """
        if idea_id not in self.incubating_ideas:
            return None
            
        idea = self.incubating_ideas[idea_id]
        
        if not idea.insight_generated and idea.background_processes < 3:
            return None
            
        # 标记为已解决
        idea.state = IncubationState.RESOLVED
        
        result = {
            'idea_id': idea_id,
            'content': idea.content,
            'insight': f"孵化完成的洞察: {idea.content}",
            'process_count': idea.background_processes,
            'resolved_at': datetime.now().timestamp()
        }
        
        self.completed_ideas.append(result)
        del self.incubating_ideas[idea_id]
        
        return result
    
    def get_incubation_queue(self) -> List[Dict]:
        """获取孵化队列状态"""
        queue = []
        
        for idea_id, idea in self.incubating_ideas.items():
            status = self.check_incubation_status(idea_id)
            queue.append(status)
            
        return sorted(queue, key=lambda x: x['progress'])
    
    def force_resolve(self, idea_id: str) -> Optional[Dict]:
        """
        强制解决孵化
        
        跳过等待期直接提取结果
        
        Args:
            idea_id: 创意ID
            
        Returns:
            解决结果
        """
        if idea_id not in self.incubating_ideas:
            return None
            
        idea = self.incubating_ideas[idea_id]
        idea.state = IncubationState.RESOLVED
        
        result = {
            'idea_id': idea_id,
            'content': idea.content,
            'insight': f"强制提取: {idea.content}",
            'forced': True,
            'resolved_at': datetime.now().timestamp()
        }
        
        self.completed_ideas.append(result)
        del self.incubating_ideas[idea_id]
        
        return result
    
    def get_incubation_statistics(self) -> Dict:
        """获取孵化统计"""
        return {
            'currently_incubating': len(self.incubating_ideas),
            'completed': len(self.completed_ideas),
            'total_background_processes': len(self.background_processes),
            'avg_processes_per_idea': np.mean([i.background_processes for i in self.incubating_ideas.values()]) if self.incubating_ideas else 0
        }


# 便利函数
def create_incubation(default_period: float = 300.0) -> Incubation:
    """创建孵化器"""
    return Incubation(default_incubation_period=default_period)
