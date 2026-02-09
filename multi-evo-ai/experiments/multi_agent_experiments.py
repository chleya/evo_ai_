"""
Multi-Agent Experiments - 多智能体实验

测试多智能体系统的各种特性
"""

from typing import Any, Dict, List, Optional
import numpy as np
from dataclasses import dataclass
from datetime import datetime
import sys
import os

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from core.collaboration import Collaboration, CollaborationMode
from core.competition import Competition, CompetitionType
from core.communication import Communication, MessageType
from core.emergence import Emergence, EmergenceType


@dataclass
class ExperimentResult:
    """实验结果"""
    experiment_name: str
    success: bool
    metrics: Dict
    timestamp: float
    details: str


class MultiAgentExperiments:
    """
    多智能体实验套件
    """
    
    def __init__(self):
        self.results: List[ExperimentResult] = []
        self.collaboration = Collaboration()
        self.competition = Competition()
        self.communication = Communication()
        self.emergence = Emergence()
        
    def run_collaboration_experiment(self, num_agents: int = 4) -> ExperimentResult:
        """
        协作实验
        
        测试智能体协作完成任务的能力
        """
        # 注册智能体
        for i in range(num_agents):
            caps = ['perception', 'planning'] if i % 2 == 0 else ['action', 'learning']
            self.collaboration.register_agent(f"agent_{i}", caps)
        
        # 创建任务
        task = self.collaboration.create_task(
            "task_0",
            "协作完成任务",
            ['perception', 'planning', 'action', 'learning']
        )
        
        # 分配智能体
        agents = self.collaboration.find_suitable_agents(
            ['perception', 'planning', 'action', 'learning'], 4
        )
        
        self.collaboration.assign_task("task_0", agents)
        
        # 执行协作
        result = self.collaboration.execute_collaboration(
            "task_0", CollaborationMode.PARALLEL
        )
        
        success = result.get('collaboration_score', 0) > 0.5
        
        return ExperimentResult(
            experiment_name="collaboration",
            success=success,
            metrics={
                'agents': num_agents,
                'assigned': len(agents),
                'collaboration_score': result.get('collaboration_score', 0)
            },
            timestamp=datetime.now().timestamp(),
            details=f"协作实验,智能体数:{num_agents},得分:{result.get('collaboration_score', 0):.2f}"
        )
    
    def run_competition_experiment(self, num_participants: int = 4) -> ExperimentResult:
        """
        竞争实验
        
        测试智能体竞争的能力
        """
        # 创建竞争
        participants = [f"comp_agent_{i}" for i in range(num_participants)]
        
        # 运行联赛
        results = self.competition.run_league(participants)
        
        # 计算胜率
        wins = sum(1 for r in results if r.winner)
        win_rate = wins / len(results) if results else 0
        
        success = win_rate > 0.3
        
        return ExperimentResult(
            experiment_name="competition",
            success=success,
            metrics={
                'participants': num_participants,
                'matches': len(results),
                'win_rate': win_rate
            },
            timestamp=datetime.now().timestamp(),
            details=f"竞争实验,参与数:{num_participants},胜率:{win_rate:.2%}"
        )
    
    def run_communication_experiment(self, num_agents: int = 3) -> ExperimentResult:
        """
        通信实验
        
        测试智能体间通信的能力
        """
        # 发送消息
        for i in range(num_agents):
            for j in range(num_agents):
                if i != j:
                    self.communication.send_message(
                        f"comm_agent_{i}",
                        f"comm_agent_{j}",
                        MessageType.QUERY,
                        f"消息_{i}_{j}"
                    )
        
        # 接收消息
        received = self.communication.receive_message("comm_agent_0")
        
        # 启动对话
        conv = self.communication.start_conversation(
            "conv_0",
            [f"comm_agent_{i}" for i in range(num_agents)],
            "测试话题"
        )
        
        success = len(received) > 0
        
        return ExperimentResult(
            experiment_name="communication",
            success=success,
            metrics={
                'agents': num_agents,
                'messages_sent': num_agents * (num_agents - 1),
                'messages_received': len(received)
            },
            timestamp=datetime.now().timestamp(),
            details=f"通信实验,发送:{num_agents*(num_agents-1)},接收:{len(received)}"
        )
    
    def run_emergence_experiment(self) -> ExperimentResult:
        """
        涌现实验
        
        测试涌现现象的产生
        """
        # 模拟集体智能
        decisions = [{'decision': 'A'} if i % 2 == 0 else {'decision': 'A'} 
                    for i in range(5)]
        decisions[2] = {'decision': 'B'}  # 轻微不一致
        
        has_ci, ci_strength = self.emergence.detect_collective_intelligence(decisions)
        
        # 模拟协调
        actions = [
            {'location': (0, 0), 'timestamp': 1.0},
            {'location': (0.1, 0.1), 'timestamp': 1.1},
            {'location': (0.05, 0.05), 'timestamp': 1.05}
        ]
        
        has_coord, coord_strength = self.emergence.detect_coordination(actions)
        
        # 检测涌现
        system_state = {
            'agents': ['e1', 'e2', 'e3'],
            'agent_decisions': decisions,
            'actions': actions
        }
        
        events = self.emergence.detect_emergence(system_state)
        
        success = len(events) > 0
        
        return ExperimentResult(
            experiment_name="emergence",
            success=success,
            metrics={
                'collective_intelligence': {'detected': has_ci, 'strength': ci_strength},
                'coordination': {'detected': has_coord, 'strength': coord_strength},
                'total_events': len(events)
            },
            timestamp=datetime.now().timestamp(),
            details=f"涌现实验,检测到{len(events)}个涌现事件"
        )
    
    def run_integration_experiment(self) -> ExperimentResult:
        """
        集成实验
        
        测试协作、竞争、通信的综合效果
        """
        # 1. 协作
        self.collaboration.register_agent("int_agent_1", ["A", "B"])
        self.collaboration.register_agent("int_agent_2", ["C", "D"])
        
        task = self.collaboration.create_task("int_task", "集成任务", ["A", "B", "C", "D"])
        self.collaboration.assign_task("int_task", ["int_agent_1", "int_agent_2"])
        collab_result = self.collaboration.execute_collaboration("int_task")
        
        # 2. 竞争
        comp_results = self.competition.run_league(["int_agent_1", "int_agent_2"])
        
        # 3. 通信
        self.communication.send_message("int_agent_1", "int_agent_2", 
                                        MessageType.PROPOSE, "提议")
        
        # 4. 涌现
        system_state = {
            'agents': ["int_agent_1", "int_agent_2"],
            'agent_decisions': [{'decision': 'X'}, {'decision': 'X'}],
            'actions': [{'location': (0, 0), 'timestamp': 1.0}]
        }
        emergence_events = self.emergence.detect_emergence(system_state)
        
        integration_score = (
            (collab_result.get('collaboration_score', 0) if collab_result else 0) * 0.3 +
            (1 if len(comp_results) > 0 else 0) * 0.2 +
            1.0 * 0.2 +  # 通信
            (len(emergence_events) / 3) * 0.3
        )
        
        success = integration_score > 0.4
        
        return ExperimentResult(
            experiment_name="integration",
            success=success,
            metrics={
                'collaboration_score': collab_result.get('collaboration_score', 0) if collab_result else 0,
                'competition_matches': len(comp_results),
                'communication_success': 1,
                'emergence_events': len(emergence_events),
                'integration_score': integration_score
            },
            timestamp=datetime.now().timestamp(),
            details=f"集成实验,综合得分:{integration_score:.2f}"
        )
    
    def run_all_experiments(self) -> List[ExperimentResult]:
        """运行所有实验"""
        results = []
        
        results.append(self.run_collaboration_experiment())
        results.append(self.run_competition_experiment())
        results.append(self.run_communication_experiment())
        results.append(self.run_emergence_experiment())
        results.append(self.run_integration_experiment())
        
        return results
    
    def get_experiment_report(self) -> Dict:
        """获取实验报告"""
        return {
            'total_experiments': len(self.results),
            'successful': sum(1 for r in self.results if r.success),
            'results': [r.__dict__ for r in self.results]
        }


# 运行实验
if __name__ == "__main__":
    experiments = MultiAgentExperiments()
    
    print("=" * 60)
    print("多智能体系统实验套件")
    print("=" * 60)
    
    all_results = experiments.run_all_experiments()
    
    for result in all_results:
        status = "✓" if result.success else "✗"
        print(f"\n{status} {result.experiment_name}: {result.details}")
        print(f"  指标: {result.metrics}")
    
    print("\n" + "=" * 60)
    report = experiments.get_experiment_report()
    print(f"总计: {report['successful']}/{report['total_experiments']} 实验成功")
    print("=" * 60)
