"""
Goal Conflict - 目标冲突模块

功能:
1. 检测目标间冲突
2. 评估冲突严重程度
3. 冲突解决策略
4. 目标协调
"""

from typing import Any, Dict, List, Optional, Tuple
from dataclasses import dataclass
from enum import Enum
import numpy as np


class ConflictType(Enum):
    """冲突类型"""
    RESOURCE_COMPETITION = "resource_competition"   # 资源竞争
    PRIORITY_INCOMPATIBLE = "priority_incompatible" # 优先级不兼容
    DIRECTLY_OPPOSITE = "directly_opposite"         # 直接对立
    LOGICAL_INCONSISTENT = "logical_inconsistent"   # 逻辑不一致
    TEMPORAL_CONFLICT = "temporal_conflict"         # 时间冲突


class ConflictResolutionStrategy(Enum):
    """冲突解决策略"""
    PRIORITY_BASED = "priority_based"       # 基于优先级
    RESOURCE_SHARING = "resource_sharing"   # 资源共享
    TEMPORAL_SEPARATION = "temporal"        # 时间分离
    GOAL_MODIFICATION = "modification"      # 目标修改
    GOAL_ELIMINATION = "elimination"        # 目标消除
    COMPROMISE = "compromise"               # 妥协


@dataclass
class GoalConflict:
    """目标冲突"""
    conflict_id: str
    goal_1: str
    goal_2: str
    conflict_type: ConflictType
    severity: float        # 严重程度 [0, 1]
    resource_contention: Dict[str, float]
    resolution: Optional[Dict]


class GoalConflictManager:
    """
    目标冲突管理器
    
    检测和解决目标间冲突:
    1. 冲突检测
    2. 冲突分析
    3. 解决策略选择
    4. 执行解决
    """
    
    def __init__(self):
        self.conflicts: List[GoalConflict] = []
        self.resolution_history: List[Dict] = []
        
    def detect_conflict(self, goal_1: Dict, goal_2: Dict) -> Optional[GoalConflict]:
        """
        检测两个目标是否冲突
        
        Args:
            goal_1: 目标1
            goal_2: 目标2
            
        Returns:
            冲突实例，如果没有冲突则返回None
        """
        # 检查资源竞争
        resources_1 = goal_1.get('resources', {})
        resources_2 = goal_2.get('resources', {})
        
        resource_contention = {}
        for resource in set(resources_1.keys()) | set(resources_2.keys()):
            amount_1 = resources_1.get(resource, 0)
            amount_2 = resources_2.get(resource, 0)
            
            if amount_1 > 0 and amount_2 > 0:
                contention = min(amount_1, amount_2) / max(amount_1, amount_2)
                resource_contention[resource] = contention
        
        # 检查时间冲突
        time_1 = goal_1.get('time_requirement', 0)
        time_2 = goal_2.get('time_requirement', 0)
        temporal_conflict = time_1 + time_2 > 1.0
        
        # 检查直接对立
        directly_opposed = goal_1.get('effect') == f"negate_{goal_2.get('id', '')}"
        
        # 确定冲突类型
        if directly_opposed:
            conflict_type = ConflictType.DIRECTLY_OPPOSITE
            severity = 1.0
        elif resource_contention and any(v > 0.5 for v in resource_contention.values()):
            conflict_type = ConflictType.RESOURCE_COMPETITION
            severity = max(resource_contention.values()) if resource_contention else 0.3
        elif temporal_conflict:
            conflict_type = ConflictType.TEMPORAL_CONFLICT
            severity = (time_1 + time_2 - 1.0) if temporal_conflict else 0.0
        elif goal_1.get('priority') == goal_2.get('priority'):
            conflict_type = ConflictType.PRIORITY_INCOMPATIBLE
            severity = 0.4
        else:
            return None  # 没有明显冲突
        
        conflict = GoalConflict(
            conflict_id=f"conflict_{len(self.conflicts)}",
            goal_1=goal_1.get('id', ''),
            goal_2=goal_2.get('id', ''),
            conflict_type=conflict_type,
            severity=severity,
            resource_contention=resource_contention,
            resolution=None
        )
        
        self.conflicts.append(conflict)
        return conflict
    
    def analyze_conflict(self, conflict_id: str) -> Dict:
        """
        分析冲突详情
        
        Args:
            conflict_id: 冲突ID
            
        Returns:
            分析结果
        """
        if conflict_id not in [c.conflict_id for c in self.conflicts]:
            return {'status': 'not_found'}
        
        conflict = next(c for c in self.conflicts if c.conflict_id == conflict_id)
        
        return {
            'conflict_id': conflict_id,
            'goals_involved': [conflict.goal_1, conflict.goal_2],
            'type': conflict.conflict_type.value,
            'severity': conflict.severity,
            'resource_contention': conflict.resource_contention,
            'recommended_strategy': self._recommend_strategy(conflict)
        }
    
    def _recommend_strategy(self, conflict: GoalConflict) -> ConflictResolutionStrategy:
        """推荐解决策略"""
        if conflict.severity > 0.8:
            return ConflictResolutionStrategy.GOAL_ELIMINATION
        elif conflict.conflict_type == ConflictType.RESOURCE_COMPETITION:
            return ConflictResolutionStrategy.RESOURCE_SHARING
        elif conflict.conflict_type == ConflictType.TEMPORAL_CONFLICT:
            return ConflictResolutionStrategy.TEMPORAL_SEPARATION
        elif conflict.severity > 0.5:
            return ConflictResolutionStrategy.COMPROMISE
        else:
            return ConflictResolutionStrategy.PRIORITY_BASED
    
    def resolve_conflict(self, conflict_id: str, 
                        strategy: ConflictResolutionStrategy = None) -> Dict:
        """
        解决冲突
        
        Args:
            conflict_id: 冲突ID
            strategy: 解决策略
            
        Returns:
            解决结果
        """
        if conflict_id not in [c.conflict_id for c in self.conflicts]:
            return {'status': 'not_found'}
        
        conflict = next(c for c in self.conflicts if c.conflict_id == conflict_id)
        
        if strategy is None:
            strategy = self._recommend_strategy(conflict)
        
        resolution = {
            'strategy': strategy.value,
            'outcome': self._execute_strategy(conflict, strategy)
        }
        
        conflict.resolution = resolution
        self.resolution_history.append({
            'conflict_id': conflict_id,
            'strategy': strategy.value,
            'timestamp': np.datetime64('now').astype('float64') / 1e9
        })
        
        return resolution
    
    def _execute_strategy(self, conflict: GoalConflict,
                         strategy: ConflictResolutionStrategy) -> str:
        """执行解决策略"""
        if strategy == ConflictResolutionStrategy.PRIORITY_BASED:
            return f"基于优先级选择{conflict.goal_1}"
        elif strategy == ConflictResolutionStrategy.RESOURCE_SHARING:
            return f"资源共享: {conflict.goal_1}和{conflict.goal_2}分割资源"
        elif strategy == ConflictResolutionStrategy.TEMPORAL_SEPARATION:
            return f"时间分离: 先执行{conflict.goal_1},再执行{conflict.goal_2}"
        elif strategy == ConflictResolutionStrategy.GOAL_MODIFICATION:
            return f"修改目标: 调整{conflict.goal_1}和{conflict.goal_2}"
        elif strategy == ConflictResolutionStrategy.GOAL_ELIMINATION:
            return f"消除: 放弃{conflict.goal_2}"
        elif strategy == ConflictResolutionStrategy.COMPROMISE:
            return f"妥协: 双方各退一步"
        return "未知策略"
    
    def get_all_conflicts(self) -> List[Dict]:
        """获取所有冲突"""
        return [c.__dict__ for c in self.conflicts]
    
    def get_conflict_statistics(self) -> Dict:
        """获取冲突统计"""
        return {
            'total_conflicts': len(self.conflicts),
            'resolved': sum(1 for c in self.conflicts if c.resolution),
            'unresolved': sum(1 for c in self.conflicts if not c.resolution),
            'by_type': {
                ct.value: sum(1 for c in self.conflicts if c.conflict_type == ct)
                for ct in ConflictType
            },
            'avg_severity': np.mean([c.severity for c in self.conflicts]) if self.conflicts else 0
        }


# 便利函数
def create_goal_conflict_manager() -> GoalConflictManager:
    """创建目标冲突管理器"""
    return GoalConflictManager()
