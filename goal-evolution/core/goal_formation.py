"""
Goal Formation - 目标形成模块

功能:
1. 从需求生成目标
2. 目标分解
3. 目标验证
4. 目标优先级设定
"""

from typing import Any, Dict, List, Optional, Tuple
from dataclasses import dataclass, field
from enum import Enum
import numpy as np
from collections import deque


class GoalType(Enum):
    """目标类型"""
    LEARNING = "learning"         # 学习目标
    ACHIEVEMENT = "achievement"   # 成就目标
    MAINTENANCE = "maintenance"   # 维护目标
    EXPLORATION = "exploration"   # 探索目标
    SOCIAL = "social"             # 社交目标


class GoalStatus(Enum):
    """目标状态"""
    PENDING = "pending"           # 待处理
    ACTIVE = "active"             # 活跃
    PROGRESSING = "progressing"   # 进行中
    COMPLETED = "completed"       # 已完成
    ABANDONED = "abandoned"       # 已放弃
    BLOCKED = "blocked"           # 被阻止


@dataclass
class Goal:
    """目标"""
    goal_id: str
    description: str
    goal_type: GoalType
    status: GoalStatus
    priority: float               # 优先级 [0, 1]
    difficulty: float             # 难度 [0, 1]
    progress: float               # 进度 [0, 1]
    sub_goals: List[str]          # 子目标ID列表
    requirements: List[str]       # 前置条件
    created_at: float
    deadline: Optional[float]     # 截止时间
    reward: float                 # 完成后奖励


class GoalFormation:
    """
    目标形成引擎
    
    从需求生成结构化目标:
    1. 需求分析
    2. 目标创建
    3. 目标分解
    4. 优先级排序
    """
    
    def __init__(self):
        self.goals: Dict[str, Goal] = {}
        self.goal_dependencies: Dict[str, List[str]] = {}
        self.goal_library: Dict[str, List[str]] = {}  # 目标模板库
        
    def analyze_needs(self, needs: Dict[str, float]) -> List[Dict]:
        """
        分析需求，生成目标建议
        
        Args:
            needs: 需求字典
            
        Returns:
            目标建议列表
        """
        suggestions = []
        
        for need_type, urgency in needs.items():
            if urgency > 0.5:
                suggestions.append({
                    'type': need_type,
                    'urgency': urgency,
                    'suggested_goal': f"满足{need_type}需求",
                    'priority': urgency
                })
        
        return sorted(suggestions, key=lambda x: x['priority'], reverse=True)
    
    def create_goal(self, description: str, goal_type: GoalType,
                   requirements: List[str] = None,
                   deadline: float = None,
                   reward: float = 0.5) -> Goal:
        """
        创建新目标
        
        Args:
            description: 目标描述
            goal_type: 目标类型
            requirements: 前置条件
            deadline: 截止时间
            reward: 奖励
            
        Returns:
            创建的目标
        """
        goal_id = f"goal_{len(self.goals)}"
        
        goal = Goal(
            goal_id=goal_id,
            description=description,
            goal_type=goal_type,
            status=GoalStatus.PENDING,
            priority=np.random.uniform(0.4, 0.9),
            difficulty=np.random.uniform(0.3, 0.8),
            progress=0.0,
            sub_goals=[],
            requirements=requirements or [],
            created_at=np.datetime64('now').astype('float64') / 1e9,
            deadline=deadline,
            reward=reward
        )
        
        self.goals[goal_id] = goal
        
        if requirements:
            self.goal_dependencies[goal_id] = requirements
            
        return goal
    
    def decompose_goal(self, goal_id: str, num_sub_goals: int = 3) -> List[Goal]:
        """
        分解目标为子目标
        
        Args:
            goal_id: 目标ID
            num_sub_goals: 子目标数量
            
        Returns:
            子目标列表
        """
        if goal_id not in self.goals:
            return []
        
        parent_goal = self.goals[goal_id]
        sub_goals = []
        
        for i in range(num_sub_goals):
            sub_goal = self.create_goal(
                description=f"{parent_goal.description} - 步骤{i+1}",
                goal_type=parent_goal.goal_type,
                requirements=[goal_id] if i == 0 else [],
                reward=parent_goal.reward / num_sub_goals
            )
            
            sub_goals.append(sub_goal)
            parent_goal.sub_goals.append(sub_goal.goal_id)
        
        return sub_goals
    
    def validate_goal(self, goal_id: str) -> Tuple[bool, List[str]]:
        """
        验证目标可行性
        
        Args:
            goal_id: 目标ID
            
        Returns:
            (是否可行, 问题列表)
        """
        if goal_id not in self.goals:
            return False, ["目标不存在"]
        
        goal = self.goals[goal_id]
        issues = []
        
        # 检查前置条件
        for req in goal.requirements:
            if req not in self.goals:
                issues.append(f"前置条件{req}不存在")
            elif self.goals[req].status != GoalStatus.COMPLETED:
                issues.append(f"前置条件{req}未完成")
        
        # 检查描述
        if not goal.description:
            issues.append("目标描述为空")
        
        return len(issues) == 0, issues
    
    def set_priority(self, goal_id: str, priority: float) -> bool:
        """
        设置目标优先级
        
        Args:
            goal_id: 目标ID
            priority: 优先级 [0, 1]
            
        Returns:
            是否成功
        """
        if goal_id not in self.goals:
            return False
            
        self.goals[goal_id].priority = np.clip(priority, 0, 1)
        return True
    
    def get_sorted_goals(self, by: str = "priority") -> List[Goal]:
        """
        获取排序后的目标列表
        
        Args:
            by: 排序标准
            
        Returns:
            排序后的目标列表
        """
        goal_list = list(self.goals.values())
        
        if by == "priority":
            return sorted(goal_list, key=lambda g: g.priority, reverse=True)
        elif by == "difficulty":
            return sorted(goal_list, key=lambda g: g.difficulty, reverse=True)
        elif by == "deadline":
            return sorted(goal_list, key=lambda g: g.deadline or float('inf'))
        elif by == "progress":
            return sorted(goal_list, key=lambda g: g.progress, reverse=True)
        
        return goal_list
    
    def activate_goal(self, goal_id: str) -> bool:
        """
        激活目标
        
        Args:
            goal_id: 目标ID
            
        Returns:
            是否成功
        """
        if goal_id not in self.goals:
            return False
        
        # 检查前置条件
        valid, _ = self.validate_goal(goal_id)
        if not valid:
            return False
        
        self.goals[goal_id].status = GoalStatus.ACTIVE
        return True
    
    def complete_goal(self, goal_id: str) -> bool:
        """
        完成目标
        
        Args:
            goal_id: 目标ID
            
        Returns:
            是否成功
        """
        if goal_id not in self.goals:
            return False
        
        self.goals[goal_id].status = GoalStatus.COMPLETED
        self.goals[goal_id].progress = 1.0
        
        # 完成所有子目标
        for sub_id in self.goals[goal_id].sub_goals:
            if sub_id in self.goals:
                self.complete_goal(sub_id)
        
        return True
    
    def get_goal_statistics(self) -> Dict:
        """获取目标统计"""
        return {
            'total_goals': len(self.goals),
            'by_status': {
                status.value: sum(1 for g in self.goals.values() if g.status == status)
                for status in GoalStatus
            },
            'by_type': {
                gt.value: sum(1 for g in self.goals.values() if g.goal_type == gt)
                for gt in GoalType
            },
            'avg_priority': np.mean([g.priority for g in self.goals.values()]) if self.goals else 0,
            'avg_progress': np.mean([g.progress for g in self.goals.values()]) if self.goals else 0
        }


# 便利函数
def create_goal_formation() -> GoalFormation:
    """创建目标形成引擎"""
    return GoalFormation()
