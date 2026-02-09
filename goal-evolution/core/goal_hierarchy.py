"""
Goal Hierarchy - 目标层级模块

功能:
1. 构建目标层级结构
2. 维护目标关系
3. 目标间协调
4. 层级遍历
"""

from typing import Any, Dict, List, Optional, Set
from dataclasses import dataclass, field
from enum import Enum
import numpy as np
from collections import deque


class GoalLevel(Enum):
    """目标层级"""
    STRATEGIC = "strategic"       # 战略目标
    TACTICAL = "tactical"         # 战术目标
    OPERATIONAL = "operational"   # 操作目标


@dataclass
class HierarchyNode:
    """层级节点"""
    goal_id: str
    level: GoalLevel
    children: List[str]
    parents: List[str]
    breadth: int          # 广度
    depth: int            # 深度


class GoalHierarchy:
    """
    目标层级管理器
    
    管理多层次目标结构:
    1. 战略目标 - 长期愿景
    2. 战术目标 - 中期计划
    3. 操作目标 - 日常任务
    """
    
    def __init__(self):
        self.hierarchy: Dict[str, HierarchyNode] = {}
        self.goal_to_level: Dict[str, GoalLevel] = {}
        self.root_goals: List[str] = []
        
    def add_goal_to_hierarchy(self, goal_id: str, level: GoalLevel,
                             parent_ids: List[str] = None) -> HierarchyNode:
        """
        将目标添加到层级结构
        
        Args:
            goal_id: 目标ID
            level: 目标层级
            parent_ids: 父目标ID列表
            
        Returns:
            创建的层级节点
        """
        node = HierarchyNode(
            goal_id=goal_id,
            level=level,
            children=[],
            parents=parent_ids or [],
            breadth=0,
            depth=0
        )
        
        self.hierarchy[goal_id] = node
        self.goal_to_level[goal_id] = level
        
        # 更新父子关系
        for parent_id in node.parents:
            if parent_id in self.hierarchy:
                self.hierarchy[parent_id].children.append(goal_id)
        
        # 更新广度和深度
        self._update_node_properties(goal_id)
        
        return node
    
    def _update_node_properties(self, goal_id: str) -> None:
        """更新节点属性"""
        if goal_id not in self.hierarchy:
            return
            
        node = self.hierarchy[goal_id]
        
        # 计算深度（从根节点到当前节点的路径长度）
        node.depth = self._calculate_depth(goal_id)
        
        # 计算广度（直接子节点数量）
        node.breadth = len(node.children)
    
    def _calculate_depth(self, goal_id: str) -> int:
        """计算节点深度"""
        if goal_id not in self.hierarchy:
            return 0
            
        node = self.hierarchy[goal_id]
        
        if not node.parents:
            return 0
            
        max_parent_depth = 0
        for parent_id in node.parents:
            if parent_id in self.hierarchy:
                max_parent_depth = max(max_parent_depth, 
                                      self._calculate_depth(parent_id))
        
        return max_parent_depth + 1
    
    def get_ancestors(self, goal_id: str) -> List[str]:
        """
        获取目标的所有祖先
        
        Args:
            goal_id: 目标ID
            
        Returns:
            祖先ID列表（从直接父节点到根节点）
        """
        ancestors = []
        current = goal_id
        
        while current in self.hierarchy:
            node = self.hierarchy[current]
            if node.parents:
                ancestors.extend(node.parents)
                current = node.parents[-1]  # 只跟一个父节点
            else:
                break
        
        return ancestors
    
    def get_descendants(self, goal_id: str) -> List[str]:
        """
        获取目标的所有后代
        
        Args:
            goal_id: 目标ID
            
        Returns:
            后代ID列表
        """
        descendants = []
        queue = deque([goal_id])
        
        while queue:
            current = queue.popleft()
            
            if current in self.hierarchy:
                for child in self.hierarchy[current].children:
                    descendants.append(child)
                    queue.append(child)
        
        return descendants
    
    def get_subtree_goals(self, goal_id: str) -> List[str]:
        """
        获取目标及其所有子目标的完整子树
        
        Args:
            goal_id: 根目标ID
            
        Returns:
            所有目标ID列表
        """
        subtree = [goal_id]
        subtree.extend(self.get_descendants(goal_id))
        return subtree
    
    def get_goals_by_level(self, level: GoalLevel) -> List[str]:
        """
        获取指定层级的所有目标
        
        Args:
            level: 目标层级
            
        Returns:
            目标ID列表
        """
        return [goal_id for goal_id, lvl in self.goal_to_level.items() 
               if lvl == level]
    
    def find_lca(self, goal_id_1: str, goal_id_2: str) -> Optional[str]:
        """
        找到两个目标的最近公共祖先
        
        Args:
            goal_id_1: 第一个目标
            goal_id_2: 第二个目标
            
        Returns:
            最近公共祖先ID
        """
        ancestors1 = set(self.get_ancestors(goal_id_1))
        ancestors1.add(goal_id_1)
        
        for ancestor in self.get_ancestors(goal_id_2):
            if ancestor in ancestors1:
                return ancestor
        
        return None
    
    def validate_hierarchy(self) -> Tuple[bool, List[str]]:
        """
        验证层级结构有效性
        
        Returns:
            (是否有效, 问题列表)
        """
        issues = []
        
        # 检查循环依赖
        for goal_id in self.hierarchy:
            if self._has_cycle(goal_id, set()):
                issues.append(f"目标{goal_id}存在循环依赖")
        
        # 检查孤立节点
        for goal_id, node in self.hierarchy.items():
            if not node.parents and not node.children and len(self.hierarchy) > 1:
                issues.append(f"目标{goal_id}是孤立节点")
        
        return len(issues) == 0, issues
    
    def _has_cycle(self, goal_id: str, visited: Set[str]) -> bool:
        """检查是否有循环依赖"""
        if goal_id in visited:
            return True
            
        visited.add(goal_id)
        
        if goal_id in self.hierarchy:
            for child in self.hierarchy[goal_id].children:
                if self._has_cycle(child, visited.copy()):
                    return True
        
        return False
    
    def get_hierarchy_statistics(self) -> Dict:
        """获取层级统计"""
        return {
            'total_nodes': len(self.hierarchy),
            'root_nodes': len(self.root_goals),
            'by_level': {
                level.value: len(self.get_goals_by_level(level))
                for level in GoalLevel
            },
            'avg_breadth': np.mean([n.breadth for n in self.hierarchy.values()]) if self.hierarchy else 0,
            'max_depth': max((n.depth for n in self.hierarchy.values()), default=0)
        }
    
    def print_hierarchy(self, goal_id: str, indent: int = 0) -> str:
        """
        打印层级结构
        
        Args:
            goal_id: 根目标ID
            indent: 缩进
            
        Returns:
            格式化的层级字符串
        """
        if goal_id not in self.hierarchy:
            return ""
        
        node = self.hierarchy[goal_id]
        prefix = "  " * indent
        result = f"{prefix}[{node.level.value}] {goal_id}\n"
        
        for child_id in node.children:
            result += self.print_hierarchy(child_id, indent + 1)
        
        return result


# 便利函数
def create_goal_hierarchy() -> GoalHierarchy:
    """创建目标层级管理器"""
    return GoalHierarchy()
