"""
Continual Learning - 持续学习模块

功能:
1. 灾难性遗忘预防
2. 增量学习
3. 经验回放
4. 知识巩固
"""

from typing import Any, Dict, List, Optional, Tuple
from dataclasses import dataclass
from enum import Enum
import numpy as np
from collections import deque


class LearningStrategy(Enum):
    """学习策略"""
    INCREMENTAL = "incremental"     # 增量
    REPLAY = "replay"               # 回放
    REGULARIZATION = "regularization"  # 正则化
    EWC = "ewc"                     # 弹性权重巩固
    PROGRESSIVE = "progressive"     # 渐进式


@dataclass
class Experience:
    """经验"""
    experience_id: str
    data: Any
    label: Any
    task_id: str
    timestamp: float
    importance: float


@dataclass
class ContinualLearningConfig:
    """持续学习配置"""
    buffer_size: int               # 回放缓冲区大小
    replay_ratio: float            # 回放比例
    importance_sampling: bool      # 重要性采样
    ewc_lambda: float              # EWC正则化强度
    task_sequence: List[str]       # 任务序列


class ContinualLearning:
    """
    持续学习引擎
    
    支持在不遗忘旧知识的情况下学习新任务:
    1. 经验回放
    2. 弹性权重巩固(EWC)
    3. 渐进式网络
    4. 记忆巩固
    """
    
    def __init__(self, config: ContinualLearningConfig = None):
        self.config = config or ContinualLearningConfig(
            buffer_size=1000,
            replay_ratio=0.2,
            importance_sampling=True,
            ewc_lambda=5000,
            task_sequence=[]
        )
        
        self.experience_buffer: deque = deque(maxlen=self.config.buffer_size)
        self.task_experiences: Dict[str, List[Experience]] = {}
        self.fisher_information: Dict[str, np.ndarray] = {}
        self.optimal_parameters: Dict[str, np.ndarray] = {}
        self.current_task: str = "task_0"
        
    def add_experience(self, data: Any, label: Any, 
                      task_id: str = None, importance: float = 0.5) -> Experience:
        """
        添加经验
        
        Args:
            data: 数据
            label: 标签
            task_id: 任务ID
            importance: 重要性
            
        Returns:
            创建的经验
        """
        task = task_id or self.current_task
        
        experience = Experience(
            experience_id=f"exp_{len(self.experience_buffer)}",
            data=data,
            label=label,
            task_id=task,
            timestamp=np.datetime64('now').astype('float64') / 1e9,
            importance=importance
        )
        
        self.experience_buffer.append(experience)
        
        if task not in self.task_experiences:
            self.task_experiences[task] = []
        self.task_experiences[task].append(experience)
        
        return experience
    
    def sample_for_replay(self, batch_size: int) -> List[Experience]:
        """
        采样回放样本
        
        Args:
            batch_size: 批量大小
            
        Returns:
            经验样本列表
        """
        if len(self.experience_buffer) == 0:
            return []
        
        # 重要性采样
        if self.config.importance_sampling:
            weights = [exp.importance for exp in self.experience_buffer]
            total_weight = sum(weights)
            probabilities = [w / total_weight for w in weights]
        else:
            probabilities = None
        
        # 采样
        indices = np.random.choice(
            len(self.experience_buffer),
            size=min(batch_size, len(self.experience_buffer)),
            replace=False,
            p=probabilities
        )
        
        return [self.experience_buffer[i] for i in indices]
    
    def compute_ewc_penalty(self, current_params: np.ndarray) -> float:
        """
        计算EWC惩罚项
        
        Args:
            current_params: 当前参数
            
        Returns:
            惩罚值
        """
        penalty = 0.0
        
        for task_id, old_params in self.optimal_parameters.items():
            fisher = self.fisher_information.get(task_id)
            if fisher is not None:
                diff = current_params - old_params
                penalty += np.sum(fisher * (diff ** 2))
        
        return self.config.ewc_lambda * penalty
    
    def update_ewc_matrices(self, task_id: str, 
                           params: np.ndarray, 
                           fisher: np.ndarray) -> None:
        """
        更新EWC矩阵
        
        Args:
            task_id: 任务ID
            params: 参数
            fisher: Fisher信息矩阵
        """
        self.optimal_parameters[task_id] = params.copy()
        self.fisher_information[task_id] = fisher.copy()
    
    def start_new_task(self, task_id: str) -> None:
        """
        开始新任务
        
        Args:
            task_id: 任务ID
        """
        self.current_task = task_id
        
        if task_id not in self.task_experiences:
            self.task_experiences[task_id] = []
        
        self.config.task_sequence.append(task_id)
    
    def consolidate_knowledge(self) -> Dict:
        """
        巩固知识
        
        Returns:
            巩固报告
        """
        consolidated = {
            'tasks_consolidated': len(self.optimal_parameters),
            'buffer_utilization': len(self.experience_buffer) / self.config.buffer_size,
            'avg_fisher_norm': np.mean([
                np.sum(f ** 2) for f in self.fisher_information.values()
            ]) if self.fisher_information else 0
        }
        
        return consolidated
    
    def get_transfer_benefit(self, source_task: str, 
                            target_task: str) -> float:
        """
        计算知识迁移收益
        
        Args:
            source_task: 源任务
            target_task: 目标任务
            
        Returns:
            迁移收益 [0, 1]
        """
        if source_task not in self.task_experiences:
            return 0.0
        
        source_experiences = self.task_experiences[source_task]
        target_experiences = self.task_experiences.get(target_task, [])
        
        if not target_experiences:
            return 0.5
        
        # 基于经验相似性估算
        source_features = np.mean([exp.importance for exp in source_experiences])
        target_features = np.mean([exp.importance for exp in target_experiences])
        
        similarity = 1 - abs(source_features - target_features)
        
        return np.clip(similarity, 0, 1)
    
    def get_continual_learning_statistics(self) -> Dict:
        """获取持续学习统计"""
        return {
            'buffer_size': len(self.experience_buffer),
            'buffer_capacity': self.config.buffer_size,
            'tasks_completed': len(self.task_experiences),
            'current_task': self.current_task,
            'ewc_tasks': len(self.optimal_parameters),
            'avg_experiences_per_task': np.mean([
                len(exps) for exps in self.task_experiences.values()
            ]) if self.task_experiences else 0,
            'task_sequence': self.config.task_sequence
        }


# 便利函数
def create_continual_learning(config: ContinualLearningConfig = None) -> ContinualLearning:
    """创建持续学习引擎"""
    return ContinualLearning(config)
