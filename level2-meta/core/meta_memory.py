"""
Meta Memory - 元记忆模块

功能:
1. 记忆元数据管理
2. 记忆策略优化
3. 记忆效果评估
4. 遗忘预测和干预
"""

from typing import Any, Dict, List, Optional, Tuple
from dataclasses import dataclass
from enum import Enum
import numpy as np
from datetime import datetime, timedelta


class MemoryType(Enum):
    """记忆类型"""
    DECLARATIVE = "declarative"       # 陈述性
    PROCEDURAL = "procedural"         # 程序性
    EPISODIC = "episodic"             # 情景性
    SEMANTIC = "semantic"             # 语义性


class MemoryState(Enum):
    """记忆状态"""
    FRESH = "fresh"                   # 新鲜
    CONSOLIDATING = "consolidating"   # 巩固中
    STABLE = "stable"                 # 稳定
    FADING = "fading"                 # 衰退中
    FORGOTTEN = "forgotten"           # 已遗忘


@dataclass
class MemoryMetadata:
    """记忆元数据"""
    memory_id: str
    memory_type: MemoryType
    encoding_time: float
    last_accessed: float
    access_count: int
    importance: float
    strength: float                   # 记忆强度 [0, 1]
    associations: List[str]           # 关联记忆


@dataclass
class MemoryOptimization:
    """记忆优化建议"""
    target_memory: str
    current_strength: float
    predicted_decay: float
    recommended_actions: List[str]
    estimated_retention_gain: float


class MetaMemory:
    """
    元记忆系统
    
    管理记忆的元认知层面:
    1. 记忆监控
    2. 记忆策略
    3. 遗忘预测
    4. 记忆优化
    """
    
    def __init__(self):
        self.memory_metadata: Dict[str, MemoryMetadata] = {}
        self.access_history: List[Dict] = []
        self.optimization_history: List[MemoryOptimization] = []
        
    def encode_memory(self, memory_id: str, memory_type: MemoryType,
                     importance: float = 0.5) -> MemoryMetadata:
        """
        编码新记忆
        
        Args:
            memory_id: 记忆ID
            memory_type: 记忆类型
            importance: 重要性
            
        Returns:
            记忆元数据
        """
        metadata = MemoryMetadata(
            memory_id=memory_id,
            memory_type=memory_type,
            encoding_time=datetime.now().timestamp(),
            last_accessed=datetime.now().timestamp(),
            access_count=1,
            importance=importance,
            strength=0.8,  # 新记忆初始强度
            associations=[]
        )
        
        self.memory_metadata[memory_id] = metadata
        return metadata
    
    def access_memory(self, memory_id: str) -> Tuple[MemoryMetadata, float]:
        """
        访问记忆
        
        Args:
            memory_id: 记忆ID
            
        Returns:
            (记忆元数据, 提取成功率)
        """
        if memory_id not in self.memory_metadata:
            return None, 0.0
        
        metadata = self.memory_metadata[memory_id]
        
        # 更新访问信息
        metadata.last_accessed = datetime.now().timestamp()
        metadata.access_count += 1
        
        # 计算提取成功率（基于强度和遗忘曲线）
        time_since_encoding = metadata.last_accessed - metadata.encoding_time
        decay = self._calculate_decay(metadata, time_since_encoding)
        success_rate = max(0, metadata.strength - decay)
        
        # 访问会轻微增强记忆
        metadata.strength = min(1.0, metadata.strength + 0.05)
        
        # 记录访问
        self.access_history.append({
            'memory_id': memory_id,
            'timestamp': metadata.last_accessed,
            'success_rate': success_rate
        })
        
        return metadata, success_rate
    
    def _calculate_decay(self, metadata: MemoryMetadata, 
                        time_seconds: float) -> float:
        """计算记忆衰减"""
        # 艾宾浩斯遗忘曲线简化
        hours = time_seconds / 3600
        
        if metadata.memory_type == MemoryType.DECLARATIVE:
            decay_rate = 0.2
        elif metadata.memory_type == MemoryType.PROCEDURAL:
            decay_rate = 0.1
        elif metadata.memory_type == MemoryType.EPISODIC:
            decay_rate = 0.25
        else:
            decay_rate = 0.15
        
        decay = 1 - np.exp(-decay_rate * hours / 24)  # 每天的衰减
        
        return min(decay, 0.9)
    
    def predict_forgetting(self, memory_id: str, future_time: float) -> float:
        """
        预测未来遗忘概率
        
        Args:
            memory_id: 记忆ID
            future_time: 未来时间（秒）
            
        Returns:
            遗忘概率 [0, 1]
        """
        if memory_id not in self.memory_metadata:
            return 1.0
        
        metadata = self.memory_metadata[memory_id]
        
        current_time = datetime.now().timestamp()
        total_time = (metadata.encoding_time + future_time) - metadata.encoding_time
        
        decay = self._calculate_decay(metadata, total_time)
        
        return min(decay, 1.0)
    
    def optimize_memory(self, memory_id: str) -> MemoryOptimization:
        """
        优化记忆保持
        
        Args:
            memory_id: 记忆ID
            
        Returns:
            优化建议
        """
        if memory_id not in self.memory_metadata:
            return None
        
        metadata = self.memory_metadata[memory_id]
        
        # 预测衰减
        predicted_decay = self._calculate_decay(metadata, 86400)  # 1天后
        
        # 生成建议
        actions = []
        
        if metadata.strength < 0.6:
            actions.append("增加复习频率")
            actions.append("使用间隔重复")
        
        if len(metadata.associations) < 3:
            actions.append("建立更多关联")
        
        if metadata.access_count < 5:
            actions.append("增加主动回忆练习")
        
        # 估计保持增益
        gain = 0.0
        for action in actions:
            if "复习" in action or "间隔" in action:
                gain += 0.2
            elif "关联" in action:
                gain += 0.15
            elif "回忆" in action:
                gain += 0.1
        
        optimization = MemoryOptimization(
            target_memory=memory_id,
            current_strength=metadata.strength,
            predicted_decay=predicted_decay,
            recommended_actions=actions,
            estimated_retention_gain=min(gain, 0.5)
        )
        
        self.optimization_history.append(optimization)
        return optimization
    
    def apply_spaced_repetition(self, memory_ids: List[str]) -> Dict:
        """
        应用间隔重复
        
        Args:
            memory_ids: 要复习的记忆ID列表
            
        Returns:
            复习计划
        """
        schedule = {}
        
        for memory_id in memory_ids:
            if memory_id in self.memory_metadata:
                metadata = self.memory_metadata[memory_id]
                
                # 基于强度安排复习间隔
                if metadata.strength < 0.4:
                    interval = 1  # 1天
                elif metadata.strength < 0.7:
                    interval = 3  # 3天
                else:
                    interval = 7  # 7天
                
                schedule[memory_id] = {
                    'interval_days': interval,
                    'next_review': (datetime.now() + timedelta(days=interval)).timestamp(),
                    'priority': 1 - metadata.strength
                }
        
        return schedule
    
    def get_memory_statistics(self) -> Dict:
        """获取记忆统计"""
        if not self.memory_metadata:
            return {'total_memories': 0}
        
        return {
            'total_memories': len(self.memory_metadata),
            'by_type': {
                mt.value: sum(1 for m in self.memory_metadata.values() if m.memory_type == mt)
                for mt in MemoryType
            },
            'avg_strength': np.mean([m.strength for m in self.memory_metadata.values()]),
            'avg_access_count': np.mean([m.access_count for m in self.memory_metadata.values()]),
            'total_accesses': sum(m.access_count for m in self.memory_metadata.values())
        }


# 便利函数
def create_meta_memory() -> MetaMemory:
    """创建元记忆系统"""
    return MetaMemory()
