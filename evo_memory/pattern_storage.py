"""
Evo-Memory Phase 1: 演化记忆模块
模式存储层（PatternStorage）
"""

import json
import hashlib
from datetime import datetime
from typing import Dict, List, Optional, Tuple, Any
from dataclasses import dataclass, field
from collections import deque
import logging

logger = logging.getLogger(__name__)


@dataclass
class PatternRecord:
    """模式记录"""
    pattern_id: str
    pattern_type: str           # 例如: 'task_selection', 'energy_management'
    pattern_hash: str           # 模式特征哈希
    success_count: int = 0
    failure_count: int = 0
    success_rate: float = 0.0
    avg_energy_gain: float = 0.0
    metadata: Dict = field(default_factory=dict)
    created_at: str = field(default_factory=lambda: datetime.now().isoformat())
    last_used: str = field(default_factory=lambda: datetime.now().isoformat())
    usage_count: int = 0
    weight: float = 1.0         # 演化权重

    def to_dict(self) -> dict:
        return {
            'pattern_id': self.pattern_id,
            'pattern_type': self.pattern_type,
            'pattern_hash': self.pattern_hash,
            'success_count': self.success_count,
            'failure_count': self.failure_count,
            'success_rate': self.success_rate,
            'avg_energy_gain': self.avg_energy_gain,
            'metadata': self.metadata,
            'created_at': self.created_at,
            'last_used': self.last_used,
            'usage_count': self.usage_count,
            'weight': self.weight
        }

    @classmethod
    def from_dict(cls, data: dict) -> 'PatternRecord':
        return cls(**data)


class PatternStorage:
    """模式存储层
    
    职责：
    - 存储和管理成功/失败模式
    - 维护模式元数据（成功率、使用次数等）
    - 支持模式哈希和去重
    """
    
    def __init__(self, max_patterns: int = 50):
        """
        Args:
            max_patterns: 最大存储模式数 (10-50)
        """
        self.max_patterns = max(10, min(max_patterns, 50))
        self.patterns: Dict[str, PatternRecord] = {}
        self.pattern_queue: deque = deque()  # 保持插入顺序，用于LRU
        self.storage_stats = {
            'total_stored': 0,
            'total_queries': 0,
            'hits': 0,
            'misses': 0
        }
    
    def store_pattern(
        self,
        pattern_type: str,
        pattern_features: Dict,
        success: bool,
        energy_gain: float = 0.0,
        metadata: Optional[Dict] = None
    ) -> str:
        """
        存储新模式或更新现有模式
        
        Args:
            pattern_type: 模式类型
            pattern_features: 模式特征字典
            success: 是否成功
            energy_gain: 获得的能量
            metadata: 额外元数据
            
        Returns:
            pattern_id
        """
        # 生成模式哈希
        pattern_hash = self._compute_hash(pattern_features)
        pattern_id = f"{pattern_type}_{pattern_hash[:12]}"
        
        if pattern_id in self.patterns:
            # 更新现有模式
            record = self.patterns[pattern_id]
            self._update_record(record, success, energy_gain)
            # 移到队尾（更新LRU）
            self._move_to_back(pattern_id)
        else:
            # 创建新记录
            record = PatternRecord(
                pattern_id=pattern_id,
                pattern_type=pattern_type,
                pattern_hash=pattern_hash,
                success_count=1 if success else 0,
                failure_count=0 if success else 1,
                success_rate=1.0 if success else 0.0,
                avg_energy_gain=energy_gain,
                metadata=metadata or {},
                usage_count=0,
                weight=1.0
            )
            self.patterns[pattern_id] = record
            self.pattern_queue.append(pattern_id)
            
            # 如果超出容量，移除最旧的模式
            if len(self.patterns) > self.max_patterns:
                oldest = self.pattern_queue.popleft()
                if oldest in self.patterns:
                    del self.patterns[oldest]
        
        self.storage_stats['total_stored'] += 1
        return pattern_id
    
    def _compute_hash(self, features: Dict) -> str:
        """计算特征字典的哈希值"""
        # 排序确保一致性
        sorted_items = sorted(features.items())
        feature_str = json.dumps(sorted_items, sort_keys=True)
        return hashlib.sha256(feature_str.encode()).hexdigest()
    
    def _update_record(self, record: PatternRecord, success: bool, energy_gain: float):
        """更新记录统计"""
        if success:
            record.success_count += 1
        else:
            record.failure_count += 1
        
        total = record.success_count + record.failure_count
        record.success_rate = record.success_count / total if total > 0 else 0.0
        
        # 更新平均能量收益
        if record.avg_energy_gain == 0:
            record.avg_energy_gain = energy_gain
        else:
            record.avg_energy_gain = (record.avg_energy_gain * (total - 1) + energy_gain) / total
        
        record.last_used = datetime.now().isoformat()
    
    def _move_to_back(self, pattern_id: str):
        """将模式移到队列尾部（LRU更新）"""
        try:
            self.pattern_queue.remove(pattern_id)
            self.pattern_queue.append(pattern_id)
        except ValueError:
            pass
    
    def get_pattern(self, pattern_id: str) -> Optional[PatternRecord]:
        """获取模式记录"""
        self.storage_stats['total_queries'] += 1
        if pattern_id in self.patterns:
            self.storage_stats['hits'] += 1
            self._move_to_back(pattern_id)
            return self.patterns[pattern_id]
        self.storage_stats['misses'] += 1
        return None
    
    def get_patterns_by_type(self, pattern_type: str) -> List[PatternRecord]:
        """获取指定类型的所有模式"""
        return [
            self.patterns[p] for p in self.pattern_queue
            if p in self.patterns and self.patterns[p].pattern_type == pattern_type
        ]
    
    def get_top_patterns(self, n: int = 5, min_success_rate: float = 0.0) -> List[PatternRecord]:
        """
        获取最成功的模式
        
        Args:
            n: 返回数量
            min_success_rate: 最低成功率过滤
        """
        candidates = [
            p for p in self.patterns.values()
            if p.success_rate >= min_success_rate
        ]
        # 按成功率和权重排序
        candidates.sort(key=lambda x: (x.success_rate, x.weight, x.usage_count), reverse=True)
        return candidates[:n]
    
    def get_stats(self) -> Dict:
        """获取存储统计"""
        total = self.storage_stats['hits'] + self.storage_stats['misses']
        hit_rate = self.storage_stats['hits'] / total if total > 0 else 0
        
        return {
            'total_patterns': len(self.patterns),
            'max_patterns': self.max_patterns,
            'total_stored': self.storage_stats['total_stored'],
            'total_queries': self.storage_stats['total_queries'],
            'hit_rate': hit_rate,
            'hit_count': self.storage_stats['hits'],
            'miss_count': self.storage_stats['misses']
        }
    
    def clear(self):
        """清空存储"""
        self.patterns.clear()
        self.pattern_queue.clear()
        self.storage_stats = {
            'total_stored': 0,
            'total_queries': 0,
            'hits': 0,
            'misses': 0
        }
    
    def save_to_file(self, filepath: str):
        """保存到文件"""
        data = {
            'max_patterns': self.max_patterns,
            'patterns': {k: v.to_dict() for k, v in self.patterns.items()},
            'storage_stats': self.storage_stats,
            'saved_at': datetime.now().isoformat()
        }
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
        logger.info(f"PatternStorage saved to {filepath}")
    
    def load_from_file(self, filepath: str):
        """从文件加载"""
        with open(filepath, 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        self.max_patterns = data.get('max_patterns', 50)
        self.patterns = {k: PatternRecord.from_dict(v) for k, v in data.get('patterns', {}).items()}
        self.storage_stats = data.get('storage_stats', {
            'total_stored': 0,
            'total_queries': 0,
            'hits': 0,
            'misses': 0
        })
        # 重建队列
        self.pattern_queue = deque(list(self.patterns.keys()))
        logger.info(f"PatternStorage loaded from {filepath}")


if __name__ == '__main__':
    # 测试
    storage = PatternStorage(max_patterns=20)
    
    # 存储一些测试模式
    storage.store_pattern(
        pattern_type='task_selection',
        pattern_features={'task_value': 0.8, 'energy_cost': 10},
        success=True,
        energy_gain=5.0
    )
    
    storage.store_pattern(
        pattern_type='task_selection',
        pattern_features={'task_value': 0.3, 'energy_cost': 5},
        success=False,
        energy_gain=-2.0
    )
    
    storage.store_pattern(
        pattern_type='energy_management',
        pattern_features={'energy': 50, 'threshold': 30},
        success=True,
        energy_gain=10.0
    )
    
    print("存储统计:", storage.get_stats())
    print("top模式:", storage.get_top_patterns(n=2))
