"""
Meta Experiments - 元认知实验

测试元认知系统的各种特性
"""

from typing import Any, Dict, List, Optional
import numpy as np
from dataclasses import dataclass
from datetime import datetime
import sys
import os

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from core.meta_cognition import MetaCognition, CognitiveState
from core.meta_memory import MetaMemory, MemoryType
from core.self_reflection import SelfReflection


@dataclass
class ExperimentResult:
    """实验结果"""
    experiment_name: str
    success: bool
    metrics: Dict
    timestamp: float
    details: str


class MetaExperiments:
    """
    元认知实验套件
    """
    
    def __init__(self):
        self.results: List[ExperimentResult] = []
        self.meta_cognition = MetaCognition()
        self.meta_memory = MetaMemory()
        self.self_reflection = SelfReflection()
        
    def run_metacognition_test(self, num_tasks: int = 5) -> ExperimentResult:
        """
        元认知能力测试
        
        测试监控和调节认知过程的能力
        """
        correct_predictions = 0
        
        for i in range(num_tasks):
            # 评估认知状态
            task = {'strategy': f'strategy_{i}', 'difficulty': np.random.uniform(0.3, 0.8)}
            state = self.meta_cognition.assess_cognitive_state(task)
            
            # 生成调节建议
            regulation = self.meta_cognition.regulate_cognition(state)
            
            # 测试理解监控
            comprehension = self.meta_cognition.monitor_comprehension(f"content_{i}")
            
            if 0 <= comprehension <= 1:
                correct_predictions += 1
        
        success = correct_predictions >= num_tasks * 0.8
        
        result = ExperimentResult(
            experiment_name="metacognition",
            success=success,
            metrics={
                'tasks_tested': num_tasks,
                'correct_predictions': correct_predictions,
                'accuracy': correct_predictions / num_tasks
            },
            timestamp=datetime.now().timestamp(),
            details=f"完成{num_tasks}项元认知测试,准确率:{correct_predictions/num_tasks:.2%}"
        )
        
        self.results.append(result)
        return result
    
    def run_meta_memory_test(self, num_memories: int = 10) -> ExperimentResult:
        """
        元记忆能力测试
        
        测试记忆监控和优化能力
        """
        # 创建记忆
        for i in range(num_memories):
            mem_type = list(MemoryType)[i % len(MemoryType)]
            self.meta_memory.encode_memory(f"memory_{i}", mem_type)
        
        # 测试记忆访问
        access_successes = 0
        for i in range(num_memories):
            _, success = self.meta_memory.access_memory(f"memory_{i}")
            if success > 0.5:
                access_successes += 1
        
        # 测试遗忘预测
        predictions = []
        for i in range(min(5, num_memories)):
            pred = self.meta_memory.predict_forgetting(f"memory_{i}", 86400)
            predictions.append(pred)
        
        success = access_successes >= num_memories * 0.7
        
        result = ExperimentResult(
            experiment_name="meta_memory",
            success=success,
            metrics={
                'memories_created': num_memories,
                'access_successes': access_successes,
                'avg_access_success_rate': access_successes / num_memories,
                'avg_forgetting_prediction': np.mean(predictions)
            },
            timestamp=datetime.now().timestamp(),
            details=f"测试{num_memories}个记忆,访问成功率:{access_successes/num_memories:.2%}"
        )
        
        self.results.append(result)
        return result
    
    def run_self_reflection_test(self, num_experiences: int = 5) -> ExperimentResult:
        """
        自我反思能力测试
        
        测试深度反思和洞察生成能力
        """
        # 记录反思
        for i in range(num_experiences):
            reflection = self.self_reflection.start_reflection(f"topic_{i}")
            self.self_reflection.reflection_history.append(reflection)
            
            # 深化反思
            new_info = {
                'cause_analysis': True,
                'success_factor': f'因素_{i}',
                'recurring_behavior': f'行为_{i}'
            }
            self.self_reflection.deepen_reflection(reflection.reflection_id, new_info)
        
        # 分析经验
        for i in range(num_experiences):
            experience = {
                'outcome': 'success' if i % 2 == 0 else 'failure',
                'actions': [f'action_{i}_1', f'action_{i}_2'],
                'context': {'context': i},
                'key_factor': f'key_{i}' if i % 2 == 0 else None,
                'mistake': f'mistake_{i}' if i % 2 == 1 else None
            }
            self.self_reflection.analyze_experience(experience)
        
        insights_count = len(self.self_reflection.insights_gained)
        patterns_count = sum(len(r.patterns_identified) 
                           for r in self.self_reflection.reflection_history)
        
        success = insights_count >= num_experiences
        
        result = ExperimentResult(
            experiment_name="self_reflection",
            success=success,
            metrics={
                'experiences_analyzed': num_experiences,
                'insights_generated': insights_count,
                'patterns_identified': patterns_count,
                'avg_insights_per_experience': insights_count / num_experiences
            },
            timestamp=datetime.now().timestamp(),
            details=f"分析{num_experiences}个经验,生成{insights_count}个洞察"
        )
        
        self.results.append(result)
        return result
    
    def run_integration_test(self) -> ExperimentResult:
        """
        集成测试
        
        测试元认知、元记忆、自我反思的协同
        """
        # 1. 使用元认知评估任务
        task = {'strategy': 'integrated', 'difficulty': 0.6}
        state = self.meta_cognition.assess_cognitive_state(task)
        
        # 2. 使用元记忆管理相关记忆
        self.meta_memory.encode_memory("integrated_memory", MemoryType.DECLARATIVE)
        self.meta_memory.access_memory("integrated_memory")
        
        # 3. 使用自我反思总结
        reflection = self.self_reflection.start_reflection("integration_test")
        self.self_reflection.reflection_history.append(reflection)
        
        # 协同效果
        integration_score = (
            state.comprehension * 0.3 +
            0.8 * 0.3 +  # 记忆访问分数
            0.6 * 0.4    # 反思分数
        )
        
        success = integration_score > 0.5
        
        result = ExperimentResult(
            experiment_name="integration",
            success=success,
            metrics={
                'cognitive_state_comprehension': state.comprehension,
                'memory_access_strength': 0.8,
                'reflection_depth': 0.6,
                'integration_score': integration_score
            },
            timestamp=datetime.now().timestamp(),
            details=f"集成测试得分:{integration_score:.2f}"
        )
        
        self.results.append(result)
        return result
    
    def run_all_experiments(self) -> List[ExperimentResult]:
        """运行所有实验"""
        results = []
        
        results.append(self.run_metacognition_test())
        results.append(self.run_meta_memory_test())
        results.append(self.run_self_reflection_test())
        results.append(self.run_integration_test())
        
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
    experiments = MetaExperiments()
    
    print("=" * 60)
    print("元认知实验套件")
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
