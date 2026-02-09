"""
Meta Learning - 元学习模块

功能:
1. 学习如何学习
2. 快速适应新任务
3. 策略优化
4. 经验迁移
"""

from typing import Any, Dict, List, Optional, Tuple
from dataclasses import dataclass
from enum import Enum
import numpy as np
from collections import defaultdict


class LearningStrategy(Enum):
    """学习策略"""
    EXPLORATION = "exploration"       # 探索
    EXPLOITATION = "exploitation"     # 利用
    BALANCED = "balanced"             # 平衡
    ADAPTIVE = "adaptive"             # 自适应


@dataclass
class MetaLearningTask:
    """元学习任务"""
    task_id: str
    task_type: str
    samples: int
    performance_history: List[float]
    current_strategy: LearningStrategy
    adaptation_rate: float


class MetaLearning:
    """
    元学习引擎
    
    学习如何更有效地学习:
    1. 策略选择
    2. 快速适应
    3. 经验迁移
    4. 自我优化
    """
    
    def __init__(self):
        self.tasks: Dict[str, MetaLearningTask] = {}
        self.strategy_performance: Dict[LearningStrategy, List[float]] = defaultdict(list)
        self.learning_history: List[Dict] = []
        
    def start_task(self, task_id: str, task_type: str, 
                  samples: int = 100) -> MetaLearningTask:
        """
        开始新任务
        
        Args:
            task_id: 任务ID
            task_type: 任务类型
            samples: 样本数
            
        Returns:
            元学习任务
        """
        task = MetaLearningTask(
            task_id=task_id,
            task_type=task_type,
            samples=samples,
            performance_history=[],
            current_strategy=LearningStrategy.BALANCED,
            adaptation_rate=0.1
        )
        
        self.tasks[task_id] = task
        return task
    
    def select_strategy(self, task_id: str) -> LearningStrategy:
        """
        选择最佳学习策略
        
        Args:
            task_id: 任务ID
            
        Returns:
            选择的策略
        """
        if task_id not in self.tasks:
            return LearningStrategy.BALANCED
        
        task = self.tasks[task_id]
        
        # 基于历史表现选择策略
        strategy_scores = {}
        for strategy in LearningStrategy:
            performances = self.strategy_performance[strategy]
            if performances:
                strategy_scores[strategy] = np.mean(performances[-10:])
            else:
                strategy_scores[strategy] = 0.5
        
        # 选择最佳策略
        if strategy_scores:
            best_strategy = max(strategy_scores, key=strategy_scores.get)
            task.current_strategy = best_strategy
            return best_strategy
        
        return LearningStrategy.BALANCED
    
    def adapt_strategy(self, task_id: str, feedback: float) -> Tuple[bool, LearningStrategy]:
        """
        适应策略
        
        Args:
            task_id: 任务ID
            feedback: 反馈信号
            
        Returns:
            (是否切换策略, 新策略)
        """
        if task_id not in self.tasks:
            return False, LearningStrategy.BALANCED
        
        task = self.tasks[task_id]
        
        # 记录性能
        task.performance_history.append(feedback)
        self.strategy_performance[task.current_strategy].append(feedback)
        
        # 检查是否需要切换策略
        recent_performance = np.mean(task.performance_history[-5:])
        
        if recent_performance < 0.4:
            # 性能差，切换策略
            new_strategy = self._select_alternative(task.current_strategy)
            task.current_strategy = new_strategy
            return True, new_strategy
        
        return False, task.current_strategy
    
    def _select_alternative(self, current: LearningStrategy) -> LearningStrategy:
        """选择替代策略"""
        alternatives = [s for s in LearningStrategy if s != current]
        return np.random.choice(alternatives)
    
    def learn_from_task(self, task_id: str) -> Dict:
        """
        从任务学习（提取元知识）
        
        Args:
            task_id: 任务ID
            
        Returns:
            学习到的元知识
        """
        if task_id not in self.tasks:
            return {}
        
        task = self.tasks[task_id]
        
        # 分析任务特征
        task_features = {
            'task_type': task.task_type,
            'optimal_strategy': task.current_strategy.value,
            'convergence_speed': len(task.performance_history),
            'final_performance': np.mean(task.performance_history[-5:]) if task.performance_history else 0
        }
        
        self.learning_history.append({
            'task_id': task_id,
            'learned': task_features,
            'timestamp': np.datetime64('now').astype('float64') / 1e9
        })
        
        return task_features
    
    def transfer_knowledge(self, source_task: str, target_task: str) -> Dict:
        """
        迁移知识
        
        Args:
            source_task: 源任务
            target_task: 目标任务
            
        Returns:
            迁移结果
        """
        if source_task not in self.learning_history or target_task not in self.tasks:
            return {'status': 'failed'}
        
        # 获取源任务学到的知识
        source_knowledge = None
        for entry in self.learning_history:
            if entry['task_id'] == source_task:
                source_knowledge = entry['learned']
                break
        
        if not source_knowledge:
            return {'status': 'no_knowledge'}
        
        # 应用于目标任务
        target = self.tasks[target_task]
        
        # 调整适应率
        if source_knowledge.get('task_type') == target.task_type:
            target.adaptation_rate = min(0.3, target.adaptation_rate * 1.5)
        
        return {
            'status': 'transferred',
            'source_knowledge': source_knowledge,
            'target_adaptation_rate': target.adaptation_rate
        }
    
    def few_shot_learn(self, task_id: str, examples: List[Dict]) -> float:
        """
        少样本学习
        
        Args:
            task_id: 任务ID
            examples: 少量示例
            
        Returns:
            预测性能
        """
        if task_id not in self.tasks:
            return 0.5
        
        task = self.tasks[task_id]
        
        # 基于示例数量调整
        if len(examples) >= 5:
            base_performance = 0.85
        elif len(examples) >= 3:
            base_performance = 0.7
        elif len(examples) >= 1:
            base_performance = 0.5
        else:
            base_performance = 0.3
        
        # 考虑策略适应性
        strategy_bonus = {
            LearningStrategy.EXPLORATION: 0.1,
            LearningStrategy.EXPLOITATION: 0.05,
            LearningStrategy.BALANCED: 0.0,
            LearningStrategy.ADAPTIVE: 0.15
        }
        
        performance = base_performance + strategy_bonus.get(task.current_strategy, 0)
        
        return min(1.0, performance)
    
    def get_meta_learning_statistics(self) -> Dict:
        """获取元学习统计"""
        return {
            'total_tasks': len(self.tasks),
            'by_strategy': {
                s.value: len([t for t in self.tasks.values() if t.current_strategy == s])
                for s in LearningStrategy
            },
            'learning_events': len(self.learning_history),
            'avg_performance': np.mean([
                np.mean(t.performance_history) if t.performance_history else 0
                for t in self.tasks.values()
            ]) if self.tasks else 0
        }


# 便利函数
def create_meta_learning() -> MetaLearning:
    """创建元学习引擎"""
    return MetaLearning()
