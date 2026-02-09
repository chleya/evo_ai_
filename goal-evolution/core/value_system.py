"""
Value System - 价值系统模块

功能:
1. 核心价值定义
2. 价值评估
3. 价值冲突处理
4. 价值进化
"""

from typing import Any, Dict, List, Optional, Tuple
from dataclasses import dataclass
from enum import Enum
import numpy as np


class ValueCategory(Enum):
    """价值类别"""
    MORAL = "moral"             # 道德价值
    PERSONAL = "personal"       # 个人价值
    SOCIAL = "social"           # 社会价值
    AESTHETIC = "aesthetic"     # 美学价值
    UTILITY = "utility"         # 功利价值
    EPISTEMIC = "epistemic"     # 认知价值


@dataclass
class Value:
    """价值"""
    value_id: str
    category: ValueCategory
    description: str
    importance: float           # 重要性 [0, 1]
    hierarchy_level: int        # 层级（更高更核心）
    current_expression: float   # 当前表达程度 [0, 1]


@dataclass
class ValueConflict:
    """价值冲突"""
    conflict_id: str
    value_1: str
    value_2: str
    conflict_type: str
    severity: float


class ValueSystem:
    """
    价值系统
    
    管理核心价值和价值层次:
    1. 价值定义和分类
    2. 价值重要性评估
    3. 价值冲突解决
    4. 价值进化
    """
    
    def __init__(self):
        self.values: Dict[str, Value] = {}
        self.value_hierarchy: Dict[int, List[str]] = {}  # 按层级组织
        self.value_conflicts: List[ValueConflict] = []
        
    def add_value(self, category: ValueCategory, description: str,
                 importance: float = 0.5, hierarchy_level: int = 1) -> Value:
        """
        添加价值
        
        Args:
            category: 价值类别
            description: 描述
            importance: 重要性
            hierarchy_level: 层级
            
        Returns:
            创建的价值
        """
        value = Value(
            value_id=f"value_{len(self.values)}",
            category=category,
            description=description,
            importance=importance,
            hierarchy_level=hierarchy_level,
            current_expression=0.5
        )
        
        self.values[value.value_id] = value
        
        # 添加到层级结构
        if hierarchy_level not in self.value_hierarchy:
            self.value_hierarchy[hierarchy_level] = []
        self.value_hierarchy[hierarchy_level].append(value.value_id)
        
        return value
    
    def evaluate_value_expression(self, value_id: str, action: Dict) -> float:
        """
        评估行动对价值的表达程度
        
        Args:
            value_id: 价值ID
            action: 行动
            
        Returns:
            表达程度 [0, 1]
        """
        if value_id not in self.values:
            return 0.0
        
        # 简化: 随机评估
        return np.random.uniform(0.3, 0.9)
    
    def update_value_expression(self, value_id: str, delta: float) -> bool:
        """
        更新价值表达程度
        
        Args:
            value_id: 价值ID
            delta: 变化量
            
        Returns:
            是否成功
        """
        if value_id not in self.values:
            return False
        
        self.values[value_id].current_expression = np.clip(
            self.values[value_id].current_expression + delta,
            0, 1
        )
        return True
    
    def compare_values(self, value_id_1: str, value_id_2: str) -> Dict:
        """
        比较两个价值
        
        Args:
            value_id_1: 第一个价值
            value_id_2: 第二个价值
            
        Returns:
            比较结果
        """
        if value_id_1 not in self.values or value_id_2 not in self.values:
            return {'status': 'not_found'}
        
        v1 = self.values[value_id_1]
        v2 = self.values[value_id_2]
        
        return {
            'value1': {
                'id': value_id_1,
                'description': v1.description,
                'importance': v1.importance,
                'hierarchy': v1.hierarchy_level
            },
            'value2': {
                'id': value_id_2,
                'description': v2.description,
                'importance': v2.importance,
                'hierarchy': v2.hierarchy_level
            },
            'more_important': value_id_1 if v1.importance > v2.importance else value_id_2,
            'hierarchy_difference': v1.hierarchy_level - v2.hierarchy_level
        }
    
    def detect_value_conflict(self, action: Dict) -> List[ValueConflict]:
        """
        检测行动中的价值冲突
        
        Args:
            action: 行动
            
        Returns:
            冲突列表
        """
        conflicts = []
        
        # 检查高优先级价值
        high_priority = [v for v in self.values.values() 
                        if v.hierarchy_level >= 3]
        
        for i, v1 in enumerate(high_priority):
            for v2 in high_priority[i+1:]:
                # 模拟冲突检测
                if np.random.random() < 0.3:
                    conflict = ValueConflict(
                        conflict_id=f"conflict_{len(self.value_conflicts)}",
                        value_1=v1.value_id,
                        value_2=v2.value_id,
                        conflict_type="expression_conflict",
                        severity=np.random.uniform(0.3, 0.7)
                    )
                    conflicts.append(conflict)
                    self.value_conflicts.append(conflict)
        
        return conflicts
    
    def resolve_value_conflict(self, conflict_id: str) -> Dict:
        """
        解决价值冲突
        
        Args:
            conflict_id: 冲突ID
            
        Returns:
            解决结果
        """
        if conflict_id not in [c.conflict_id for c in self.value_conflicts]:
            return {'status': 'not_found'}
        
        conflict = next(c for c in self.value_conflicts 
                       if c.conflict_id == conflict_id)
        
        v1 = self.values.get(conflict.value_1)
        v2 = self.values.get(conflict.value_2)
        
        if not v1 or not v2:
            return {'status': 'values_not_found'}
        
        # 基于层级解决
        if v1.hierarchy_level > v2.hierarchy_level:
            winner = conflict.value_1
            loser = conflict.value_2
        elif v2.hierarchy_level > v1.hierarchy_level:
            winner = conflict.value_2
            loser = conflict.value_1
        else:
            # 同层级按重要性
            if v1.importance >= v2.importance:
                winner = conflict.value_1
                loser = conflict.value_2
            else:
                winner = conflict.value_2
                loser = conflict.value_1
        
        return {
            'conflict_id': conflict_id,
            'resolution': 'hierarchy_based',
            'winner': winner,
            'loser': loser,
            'reason': f"{self.values[winner].description}优先级更高"
        }
    
    def get_core_values(self, min_hierarchy: int = 3) -> List[Value]:
        """
        获取核心价值
        
        Args:
            min_hierarchy: 最小层级
            
        Returns:
            核心价值列表
        """
        return [v for v in self.values.values() 
               if v.hierarchy_level >= min_hierarchy]
    
    def evolve_value(self, value_id: str, importance_delta: float) -> Value:
        """
        演化价值重要性
        
        Args:
            value_id: 价值ID
            importance_delta: 重要性变化
            
        Returns:
            更新后的价值
        """
        if value_id not in self.values:
            return None
        
        value = self.values[value_id]
        value.importance = np.clip(value.importance + importance_delta, 0, 1)
        
        return value
    
    def get_value_statistics(self) -> Dict:
        """获取价值统计"""
        return {
            'total_values': len(self.values),
            'by_category': {
                cat.value: sum(1 for v in self.values.values() if v.category == cat)
                for cat in ValueCategory
            },
            'by_hierarchy': {
                level: len(ids) for level, ids in self.value_hierarchy.items()
            },
            'avg_importance': np.mean([v.importance for v in self.values.values()]) if self.values else 0,
            'core_values_count': len(self.get_core_values())
        }


# 便利函数
def create_value_system() -> ValueSystem:
    """创建价值系统"""
    return ValueSystem()
