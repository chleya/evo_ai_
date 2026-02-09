"""
Self Model Experiment - 自我模型实验

测试自我模型的各种特性:
1. 自我状态追踪
2. 自我信念更新
3. 自我反思能力
4. 自我连续性
"""

from typing import Any, Dict, List, Optional
import numpy as np
from dataclasses import dataclass
from datetime import datetime
import sys
import os

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from theory.self_model import SelfModel, SelfAspect


@dataclass
class ExperimentResult:
    """实验结果"""
    experiment_name: str
    success: bool
    metrics: Dict
    timestamp: float
    details: str


class SelfModelExperiment:
    """
    自我模型实验套件
    """
    
    def __init__(self):
        self.results: List[ExperimentResult] = []
        
    def run_self_state_tracking_test(self, num_updates: int = 10) -> ExperimentResult:
        """
        自我状态追踪测试
        
        测试持续更新自我状态的能力
        """
        model = SelfModel()
        
        for i in range(num_updates):
            model.update_aspect(SelfAspect.PHYSICAL, {'energy': np.random.uniform()})
            model.update_aspect(SelfAspect.COGNITIVE, {'focus': np.random.uniform()})
            model.update_aspect(SelfAspect.EMOTIONAL, {'mood': np.random.uniform(-1, 1)})
            
        state = model.get_current_state()
        
        success = len(model.state_history) == num_updates
        
        result = ExperimentResult(
            experiment_name="self_state_tracking",
            success=success,
            metrics={
                'updates_performed': num_updates,
                'state_history_length': len(model.state_history),
                'physical_aspect_keys': list(state.physical_state.keys()),
                'cognitive_aspect_keys': list(state.cognitive_state.keys())
            },
            timestamp=datetime.now().timestamp(),
            details=f"完成{num_updates}次状态更新,历史记录长度:{len(model.state_history)}"
        )
        
        self.results.append(result)
        return result
    
    def run_self_belief_update_test(self, num_beliefs: int = 5) -> ExperimentResult:
        """
        自我信念更新测试
        
        测试添加和更新自我信念的能力
        """
        model = SelfModel()
        
        # 添加信念
        for i in range(num_beliefs):
            aspect = list(SelfAspect)[i % len(SelfAspect)]
            model.add_belief(
                belief_id=f"belief_{i}",
                aspect=aspect,
                content=f"自我信念{i}",
                confidence=np.random.uniform(0.5, 0.9),
                valence=np.random.uniform(-0.5, 0.5)
            )
        
        # 更新信念
        model.update_belief("belief_0", confidence=0.95, content="更新后的信念")
        
        belief_0 = model.beliefs.get("belief_0")
        success = belief_0 is not None and belief_0.confidence == 0.95
        
        result = ExperimentResult(
            experiment_name="self_belief_update",
            success=success,
            metrics={
                'beliefs_added': num_beliefs,
                'beliefs_in_registry': len(model.beliefs),
                'updated_belief_confidence': belief_0.confidence if belief_0 else None,
                'updated_belief_content': belief_0.content if belief_0 else None
            },
            timestamp=datetime.now().timestamp(),
            details=f"添加{num_beliefs}个信念,更新测试{'成功' if success else '失败'}"
        )
        
        self.results.append(result)
        return result
    
    def run_self_reflection_test(self) -> ExperimentResult:
        """
        自我反思测试
        
        测试自我反思和元认知能力
        """
        model = SelfModel()
        
        # 设置初始状态
        model.update_aspect(SelfAspect.COGNITIVE, {
            'strength': 0.7,
            'weakness': 0.3,
            'learning_rate': 0.5
        })
        
        # 执行自我反思
        confidence = model.get_aspect_confidence(SelfAspect.COGNITIVE)
        
        snapshot = model.snapshot()
        
        success = confidence > 0 and 'cognitive' in str(snapshot)
        
        result = ExperimentResult(
            experiment_name="self_reflection",
            success=success,
            metrics={
                'cognitive_confidence': confidence,
                'snapshot_keys': list(snapshot.keys()),
                'aspects_count': len(model.self_aspects)
            },
            timestamp=datetime.now().timestamp(),
            details=f"自我反思完成,认知方面置信度:{confidence:.2f}"
        )
        
        self.results.append(result)
        return result
    
    def run_self_continuity_test(self, num_snapshots: int = 5) -> ExperimentResult:
        """
        自我连续性测试
        
        测试维持自我连续性的能力
        """
        model = SelfModel()
        
        # 创建多个时间点的状态快照
        snapshots = []
        for i in range(num_snapshots):
            model.update_aspect(SelfAspect.TEMPORAL, {
                'time_point': i,
                'self_continuity': 1.0 - (i * 0.05)  # 逐渐降低但保持连续
            })
            snapshot = model.get_current_state()
            snapshots.append(snapshot)
        
        # 检查连续性
        continuity_scores = [s.temporal_state.get('self_continuity', 0) for s in snapshots]
        avg_continuity = np.mean(continuity_scores)
        
        success = avg_continuity > 0.8
        
        result = ExperimentResult(
            experiment_name="self_continuity",
            success=success,
            metrics={
                'snapshots_taken': num_snapshots,
                'continuity_scores': continuity_scores,
                'avg_continuity': avg_continuity
            },
            timestamp=datetime.now().timestamp(),
            details=f"捕获{num_snapshots}个时间点,平均连续性:{avg_continuity:.2f}"
        )
        
        self.results.append(result)
        return result
    
    def run_all_experiments(self) -> List[ExperimentResult]:
        """运行所有实验"""
        results = []
        
        results.append(self.run_self_state_tracking_test())
        results.append(self.run_self_belief_update_test())
        results.append(self.run_self_reflection_test())
        results.append(self.run_self_continuity_test())
        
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
    experiment = SelfModelExperiment()
    
    print("=" * 60)
    print("自我模型实验套件")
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
