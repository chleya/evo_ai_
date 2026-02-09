"""
Collaboration - 协作模块

功能:
1. 智能体间协作
2. 任务分配
3. 协作策略
4. 协作效果评估
"""

from typing import Any, Dict, List, Optional, Set
from dataclasses import dataclass, field
from enum import Enum
import numpy as np
from collections import defaultdict


class CollaborationMode(Enum):
    """协作模式"""
    PARALLEL = "parallel"         # 并行
    SEQUENTIAL = "sequential"     # 串行
    HIERARCHICAL = "hierarchical" # 层级
    PEER = "peer"                 # 对等


@dataclass
class Agent:
    """智能体"""
    agent_id: str
    capabilities: List[str]
    current_load: float
    performance: float
    availability: float


@dataclass
class CollaborationTask:
    """协作任务"""
    task_id: str
    description: str
    required_capabilities: List[str]
    estimated_duration: float
    subtasks: List[Dict]
    assigned_agents: List[str]


class Collaboration:
    """
    协作引擎
    
    管理智能体间的协作:
    1. 任务分配
    2. 协作协调
    3. 通信管理
    4. 冲突解决
    """
    
    def __init__(self):
        self.agents: Dict[str, Agent] = {}
        self.tasks: Dict[str, CollaborationTask] = {}
        self.collaboration_history: List[Dict] = []
        self.agent_capabilities: Dict[str, Set[str]] = defaultdict(set)
        
    def register_agent(self, agent_id: str, capabilities: List[str],
                      performance: float = 0.8) -> Agent:
        """
        注册智能体
        
        Args:
            agent_id: 智能体ID
            capabilities: 能力列表
            performance: 性能
            
        Returns:
            注册的智能体
        """
        agent = Agent(
            agent_id=agent_id,
            capabilities=capabilities,
            current_load=0.0,
            performance=performance,
            availability=1.0
        )
        
        self.agents[agent_id] = agent
        self.agent_capabilities[agent_id] = set(capabilities)
        
        return agent
    
    def assign_task(self, task_id: str, agent_ids: List[str]) -> bool:
        """
        分配任务给智能体
        
        Args:
            task_id: 任务ID
            agent_ids: 智能体ID列表
            
        Returns:
            是否成功
        """
        if task_id not in self.tasks:
            return False
        
        task = self.tasks[task_id]
        
        for agent_id in agent_ids:
            if agent_id not in self.agents:
                return False
            
            agent = self.agents[agent_id]
            
            # 检查能力匹配
            if not self._check_capability_match(agent.capabilities, 
                                               task.required_capabilities):
                return False
            
            # 分配任务
            agent.current_load = min(1.0, agent.current_load + 
                                    task.estimated_duration / 10)
            task.assigned_agents.append(agent_id)
        
        return True
    
    def _check_capability_match(self, agent_caps: List[str],
                               required_caps: List[str]) -> bool:
        """检查能力匹配"""
        agent_set = set(agent_caps)
        
        for cap in required_caps:
            if cap not in agent_set:
                return False
        
        return True
    
    def create_task(self, task_id: str, description: str,
                   required_capabilities: List[str],
                   estimated_duration: float = 1.0) -> CollaborationTask:
        """
        创建协作任务
        
        Args:
            task_id: 任务ID
            description: 描述
            required_capabilities: 必需能力
            estimated_duration: 估计时长
            
        Returns:
            创建的任务
        """
        task = CollaborationTask(
            task_id=task_id,
            description=description,
            required_capabilities=required_capabilities,
            estimated_duration=estimated_duration,
            subtasks=[],
            assigned_agents=[]
        )
        
        self.tasks[task_id] = task
        return task
    
    def find_suitable_agents(self, required_capabilities: List[str],
                            num_agents: int = 2) -> List[str]:
        """
        找到合适的智能体
        
        Args:
            required_capabilities: 必需能力
            num_agents: 需要的数量
            
        Returns:
            合适的智能体ID列表
        """
        suitable = []
        
        for agent_id, agent in self.agents.items():
            if (agent.availability > 0.3 and 
                self._check_capability_match(agent.capabilities, required_capabilities)):
                suitable.append((agent_id, agent.performance * (1 - agent.current_load)))
        
        # 按得分排序
        suitable.sort(key=lambda x: x[1], reverse=True)
        
        return [aid for aid, _ in suitable[:num_agents]]
    
    def execute_collaboration(self, task_id: str, 
                             mode: CollaborationMode = CollaborationMode.PARALLEL) -> Dict:
        """
        执行协作
        
        Args:
            task_id: 任务ID
            mode: 协作模式
            
        Returns:
            执行结果
        """
        if task_id not in self.tasks:
            return {'status': 'task_not_found'}
        
        task = self.tasks[task_id]
        
        if not task.assigned_agents:
            return {'status': 'no_agents'}
        
        # 模拟执行
        agent_results = {}
        
        for agent_id in task.assigned_agents:
            if agent_id in self.agents:
                agent = self.agents[agent_id]
                # 模拟执行结果
                success_prob = agent.performance * agent.availability
                agent_results[agent_id] = {
                    'success': np.random.random() < success_prob,
                    'performance': agent.performance
                }
        
        # 计算协作效果
        success_count = sum(1 for r in agent_results.values() if r['success'])
        collaboration_score = success_count / len(agent_results)
        
        result = {
            'task_id': task_id,
            'mode': mode.value,
            'agent_results': agent_results,
            'collaboration_score': collaboration_score,
            'status': 'success' if collaboration_score > 0.5 else 'partial'
        }
        
        self.collaboration_history.append(result)
        
        # 更新智能体状态
        for agent_id, res in agent_results.items():
            if agent_id in self.agents:
                agent = self.agents[agent_id]
                agent.current_load = max(0, agent.current_load - 0.1)
                agent.availability = min(1.0, agent.availability + 0.05)
        
        return result
    
    def optimize_team_composition(self, task_requirements: Dict) -> List[str]:
        """
        优化团队组成
        
        Args:
            task_requirements: 任务需求
            
        Returns:
            推荐的智能体ID列表
        """
        required_caps = task_requirements.get('capabilities', [])
        budget = task_requirements.get('budget', 3)
        
        suitable = []
        
        for agent_id, agent in self.agents.items():
            if agent.current_load < 0.7:
                cap_match = len(set(agent.capabilities) & set(required_caps))
                if cap_match > 0:
                    suitable.append((agent_id, cap_match / len(required_caps), agent.performance))
        
        # 选择最佳组合
        if not suitable:
            return []
        
        # 简化的组合优化
        selected = []
        remaining_budget = budget
        
        suitable.sort(key=lambda x: x[1], reverse=True)
        
        for agent_id, coverage, performance in suitable:
            if remaining_budget >= 1:
                selected.append(agent_id)
                remaining_budget -= 1
        
        return selected
    
    def get_collaboration_statistics(self) -> Dict:
        """获取协作统计"""
        return {
            'total_agents': len(self.agents),
            'total_tasks': len(self.tasks),
            'completed_collaborations': len(self.collaboration_history),
            'avg_collaboration_score': np.mean([c['collaboration_score'] 
                                               for c in self.collaboration_history]) if self.collaboration_history else 0,
            'agent_utilization': {
                aid: {'load': a.current_load, 'availability': a.availability}
                for aid, a in self.agents.items()
            }
        }


# 便利函数
def create_collaboration() -> Collaboration:
    """创建协作引擎"""
    return Collaboration()
