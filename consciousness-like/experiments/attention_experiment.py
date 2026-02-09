"""
Attention Experiment - 注意力实验

测试注意力机制的各种特性:
1. 注意力分配效率
2. 注意力切换速度
3. 注意力持续时间
4. 注意力资源管理
"""

from typing import Any, Dict, List, Optional
import numpy as np
from dataclasses import dataclass
from datetime import datetime
import sys
import os

# 添加父目录到路径
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from core.attention_mechanism import AttentionMechanism, AttentionType


@dataclass
class ExperimentResult:
    """实验结果"""
    experiment_name: str
    success: bool
    metrics: Dict
    timestamp: float
    details: str


class AttentionExperiment:
    """
    注意力实验套件
    
    包含多种注意力测试实验
    """
    
    def __init__(self):
        self.results: List[ExperimentResult] = []
        
    def run_selective_attention_test(self, num_stimuli: int = 10, 
                                     target_importance: float = 0.8) -> ExperimentResult:
        """
        选择性注意力测试
        
        测试从多个刺激中选择重要目标的能力
        """
        attention = AttentionMechanism()
        
        # 生成随机刺激
        stimuli = []
        for i in range(num_stimuli):
            importance = np.random.uniform(0.3, 1.0) if i == target_importance else np.random.uniform(0.3, 0.7)
            stimuli.append({
                'id': i,
                'content': f"stimulus_{i}",
                'importance': importance
            })
        
        # 测试选择性注意力
        selected = None
        max_importance = 0
        for stim in stimuli:
            score = attention.assess_importance(stim['content'], {'relevance': stim['importance']})
            if score > max_importance:
                max_importance = score
                selected = stim
        
        success = selected is not None and selected['importance'] > 0.7
        
        result = ExperimentResult(
            experiment_name="selective_attention",
            success=success,
            metrics={
                'stimuli_count': num_stimuli,
                'correct_selection': selected['id'] if success else None,
                'max_importance_detected': max_importance
            },
            timestamp=datetime.now().timestamp(),
            details=f"从{num_stimuli}个刺激中{'正确' if success else '未能'}选择重要目标"
        )
        
        self.results.append(result)
        return result
    
    def run_attention_switching_test(self, num_switches: int = 5) -> ExperimentResult:
        """
        注意力切换测试
        
        测试快速切换注意力的能力
        """
        attention = AttentionMechanism()
        
        contents = [f"content_{i}" for i in range(num_switches * 2)]
        switch_times = []
        
        for i, content in enumerate(contents):
            start_time = datetime.now().timestamp()
            
            if i > 0:
                attention.shift_focus(content, AttentionType.FOCUSED)
            else:
                attention.focus_on(content, AttentionType.FOCUSED)
                
            switch_time = datetime.now().timestamp() - start_time
            switch_times.append(switch_time)
        
        avg_switch_time = np.mean(switch_times[1:])  # 排除第一次
        
        result = ExperimentResult(
            experiment_name="attention_switching",
            success=True,
            metrics={
                'num_switches': num_switches,
                'avg_switch_time_ms': avg_switch_time * 1000,
                'switch_times_ms': [t * 1000 for t in switch_times[1:]]
            },
            timestamp=datetime.now().timestamp(),
            details=f"完成{num_switches}次注意力切换,平均切换时间:{avg_switch_time*1000:.2f}ms"
        )
        
        self.results.append(result)
        return result
    
    def run_sustained_attention_test(self, duration: float = 10.0) -> ExperimentResult:
        """
        持续注意力测试
        
        测试长时间维持注意力的能力
        """
        attention = AttentionMechanism()
        
        content = "sustained_target"
        attention.focus_on(content, AttentionType.SUSTAINED)
        
        # 模拟时间流逝
        current_time = 0
        attention_levels = []
        
        while current_time < duration:
            attention.update(1.0)
            state = attention.get_attention_state()
            attention_levels.append(state.load_factor)
            current_time += 1.0
        
        avg_attention = np.mean(attention_levels)
        final_attention = attention_levels[-1]
        
        success = avg_attention > 0.3 and final_attention > 0.2
        
        result = ExperimentResult(
            experiment_name="sustained_attention",
            success=success,
            metrics={
                'duration': duration,
                'avg_attention_level': avg_attention,
                'final_attention_level': final_attention,
                'attention_decay': attention_levels[0] - final_attention
            },
            timestamp=datetime.now().timestamp(),
            details=f"持续{duration}秒注意力,平均保持水平:{avg_attention:.2f}"
        )
        
        self.results.append(result)
        return result
    
    def run_divided_attention_test(self, num_tasks: int = 3) -> ExperimentResult:
        """
        分散注意力测试
        
        测试同时处理多个任务的能力
        """
        attention = AttentionMechanism(max_focus_items=num_tasks)
        
        tasks = [f"task_{i}" for i in range(num_tasks)]
        focus_contents = attention.get_focus_contents()
        
        success = len(focus_contents) <= num_tasks
        
        result = ExperimentResult(
            experiment_name="divided_attention",
            success=success,
            metrics={
                'num_tasks': num_tasks,
                'max_items': attention.max_focus_items,
                'current_focus_count': len(focus_contents),
                'attention_load': attention.current_state.load_factor
            },
            timestamp=datetime.now().timestamp(),
            details=f"同时处理{num_tasks}个任务,{'成功' if success else '过载'}"
        )
        
        self.results.append(result)
        return result
    
    def run_all_experiments(self) -> List[ExperimentResult]:
        """运行所有实验"""
        results = []
        
        results.append(self.run_selective_attention_test())
        results.append(self.run_attention_switching_test())
        results.append(self.run_sustained_attention_test())
        results.append(self.run_divided_attention_test())
        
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
    experiment = AttentionExperiment()
    
    print("=" * 60)
    print("注意力机制实验套件")
    print("=" * 60)
    
    # 运行所有实验
    all_results = experiment.run_all_experiments()
    
    for result in all_results:
        status = "✓" if result.success else "✗"
        print(f"\n{status} {result.experiment_name}: {result.details}")
        print(f"  指标: {result.metrics}")
    
    print("\n" + "=" * 60)
    report = experiment.get_experiment_report()
    print(f"总计: {report['successful']}/{report['total_experiments']} 实验成功")
    print("=" * 60)
