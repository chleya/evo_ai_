"""
Workspace Broadcast Experiment - 全局工作空间广播实验

测试全局工作空间的各种特性:
1. 信息广播机制
2. 内容整合能力
3. 订阅者管理
4. 工作空间状态
"""

from typing import Any, Dict, List, Optional
import numpy as np
from dataclasses import dataclass
from datetime import datetime
import sys
import os

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from core.global_workspace import GlobalWorkspace, BroadcastStatus


@dataclass
class ExperimentResult:
    """实验结果"""
    experiment_name: str
    success: bool
    metrics: Dict
    timestamp: float
    details: str


class WorkspaceBroadcastExperiment:
    """
    全局工作空间广播实验套件
    """
    
    def __init__(self):
        self.results: List[ExperimentResult] = []
        
    def run_broadcast_mechanism_test(self, num_contents: int = 10) -> ExperimentResult:
        """
        广播机制测试
        
        测试内容广播功能
        """
        workspace = GlobalWorkspace(broadcast_threshold=0.6)
        
        # 添加订阅者
        workspace.subscribe("module_A")
        workspace.subscribe("module_B")
        workspace.subscribe("module_C")
        
        broadcast_count = 0
        for i in range(num_contents):
            activation = np.random.uniform(0.4, 1.0)
            content = workspace.submit_content(f"content_{i}", f"source_{i}", activation)
            
            if workspace.broadcast_decision(content):
                recipients = workspace.broadcast(content)
                broadcast_count += 1
        
        success = broadcast_count > 0
        
        result = ExperimentResult(
            experiment_name="broadcast_mechanism",
            success=success,
            metrics={
                'total_contents': num_contents,
                'broadcast_count': broadcast_count,
                'subscribers': len(workspace.subscribed_modules),
                'broadcast_history_length': len(workspace.broadcast_history)
            },
            timestamp=datetime.now().timestamp(),
            details=f"提交{num_contents}个内容,广播{broadcast_count}次"
        )
        
        self.results.append(result)
        return result
    
    def run_subscription_management_test(self) -> ExperimentResult:
        """
        订阅管理测试
        
        测试订阅者和取消订阅功能
        """
        workspace = GlobalWorkspace()
        
        # 添加订阅者
        for i in range(5):
            workspace.subscribe(f"module_{i}")
        
        # 取消部分订阅
        workspace.unsubscribe("module_1")
        workspace.unsubscribe("module_3")
        
        current_subscribers = list(workspace.subscribed_modules)
        success = len(current_subscribers) == 3
        
        result = ExperimentResult(
            experiment_name="subscription_management",
            success=success,
            metrics={
                'initial_subscribers': 5,
                'after_unsubscribe': len(current_subscribers),
                'current_subscribers': current_subscribers
            },
            timestamp=datetime.now().timestamp(),
            details=f"管理订阅者,当前数量:{len(current_subscribers)}"
        )
        
        self.results.append(result)
        return result
    
    def run_content_integration_test(self, num_contents: int = 5) -> ExperimentResult:
        """
        内容整合测试
        
        测试工作空间内容整合能力
        """
        workspace = GlobalWorkspace(broadcast_threshold=0.5)
        
        # 提交不同激活水平的内容
        activations = [0.3, 0.6, 0.8, 0.4, 0.9]
        broadcasted_contents = []
        
        for i, activation in enumerate(activations):
            content = workspace.submit_content(f"content_{i}", f"source_{i}", activation)
            if workspace.broadcast_decision(content):
                workspace.broadcast(content)
                broadcasted_contents.append(content)
        
        state = workspace.get_workspace_state()
        
        success = len(broadcasted_contents) >= 3
        
        result = ExperimentResult(
            experiment_name="content_integration",
            success=success,
            metrics={
                'contents_submitted': num_contents,
                'contents_broadcasted': len(broadcasted_contents),
                'workspace_state': state
            },
            timestamp=datetime.now().timestamp(),
            details=f"整合{num_contents}个内容,广播{len(broadcasted_contents)}个"
        )
        
        self.results.append(result)
        return result
    
    def run_workspace_state_test(self) -> ExperimentResult:
        """
        工作空间状态测试
        
        测试状态查询功能
        """
        workspace = GlobalWorkspace(broadcast_threshold=0.7)
        
        # 提交一些内容
        for i in range(3):
            content = workspace.submit_content(f"test_{i}", f"src_{i}", 0.8)
            workspace.broadcast(content)
            
        workspace.subscribe("test_module")
        
        state = workspace.get_workspace_state()
        
        success = (state['contents_count'] == 3 and 
                  'test_module' in state['subscribed_modules'])
        
        result = ExperimentResult(
            experiment_name="workspace_state",
            success=success,
            metrics=state,
            timestamp=datetime.now().timestamp(),
            details=f"工作空间状态: 内容{state['contents_count']}, 订阅者{state['subscribed_modules']}"
        )
        
        self.results.append(result)
        return result
    
    def run_all_experiments(self) -> List[ExperimentResult]:
        """运行所有实验"""
        results = []
        
        results.append(self.run_broadcast_mechanism_test())
        results.append(self.run_subscription_management_test())
        results.append(self.run_content_integration_test())
        results.append(self.run_workspace_state_test())
        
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
    experiment = WorkspaceBroadcastExperiment()
    
    print("=" * 60)
    print("全局工作空间广播实验套件")
    print("=" * 60)
    
    all_results = experiment.run_all_experiments()
    
    for result in all_results:
        status = "✓" if result.success else "✗"
        print(f"\n{status} {result.experiment_name}: {result.details}")
        print(f"  指标: {result.metrics}")
    
    print("\n" + "=" * 60)
    report = experiment.get_experiment_report()
    print(f"总计: {report['successful']}/{report['total_experiments']} 实验成功")
    print("=" * 60)
