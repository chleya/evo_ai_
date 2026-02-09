"""
Goal Adaptation - 目标适应模块

功能:
1. 动态调整目标
2. 响应环境变化
3. 目标优先级重排
4. 目标替代和重组
"""

from typing import Any, Dict, List, Optional, Tuple
from dataclasses import dataclass
from enum import Enum
import numpy as np


class AdaptationTrigger(Enum):
    """适应触发器"""
    ENVIRONMENT_CHANGE = "environment_change"   # 环境变化
    RESOURCE_CHANGE = "resource_change"         # 资源变化
    PROGRESS_STALL = "progress_stall"           # 进度停滞
    NEW_INFORMATION = "new_information"         # 新信息
    TIME_EXPIRED = "time_expired"               # 时间耗尽
    PRIORITY_SHIFT = "priority_shift"           # 优先级变化


@dataclass
class AdaptationEvent:
    """适应事件"""
    event_id: str
    trigger: AdaptationTrigger
    affected_goals: List[str]
    changes: Dict
    timestamp: float


class GoalAdaptation:
    """
    目标适应引擎
    
    动态调整目标以适应变化:
    1. 监测触发条件
    2. 评估影响范围
    3. 调整目标参数
    4. 重新规划路径
    """
    
    def __init__(self):
        self.adaptation_history: List[AdaptationEvent] = []
        self.trigger_thresholds: Dict[AdaptationTrigger, float] = {
            AdaptationTrigger.ENVIRONMENT_CHANGE: 0.3,
            AdaptationTrigger.RESOURCE_CHANGE: 0.4,
            AdaptationTrigger.PROGRESS_STALL: 0.2,
            AdaptationTrigger.NEW_INFORMATION: 0.5,
            AdaptationTrigger.TIME_EXPIRED: 1.0,
            AdaptationTrigger.PRIORITY_SHIFT: 0.3
        }
        
    def detect_environment_change(self, old_env: Dict, new_env: Dict) -> float:
        """
        检测环境变化程度
        
        Args:
            old_env: 旧环境
            new_env: 新环境
            
        Returns:
            变化程度 [0, 1]
        """
        if not old_env or not new_env:
            return 0.0
            
        changes = 0
        total = 0
        
        for key in set(old_env.keys()) | set(new_env.keys()):
            old_val = old_env.get(key, 0)
            new_val = new_env.get(key, 0)
            
            if isinstance(old_val, (int, float)) and isinstance(new_val, (int, float)):
                diff = abs(new_val - old_val) / max(abs(old_val), 1e-6)
                changes += diff
                total += 1
        
        return changes / max(total, 1)
    
    def detect_resource_change(self, old_resources: Dict, 
                               new_resources: Dict) -> Tuple[float, Dict]:
        """
        检测资源变化
        
        Args:
            old_resources: 旧资源
            new_resources: 新资源
            
        Returns:
            (变化程度, 变化详情)
        """
        changes = {}
        max_change = 0
        
        for resource in set(old_resources.keys()) | set(new_resources.keys()):
            old_val = old_resources.get(resource, 0)
            new_val = new_resources.get(resource, 0)
            
            if old_val > 0:
                change = abs(new_val - old_val) / old_val
            else:
                change = 1.0 if new_val > 0 else 0
                
            changes[resource] = change
            max_change = max(max_change, change)
        
        return max_change, changes
    
    def adapt_to_environment_change(self, affected_goals: List[str],
                                    change_magnitude: float) -> AdaptationEvent:
        """
        适应环境变化
        
        Args:
            affected_goals: 受影响的目标
            change_magnitude: 变化程度
            
        Returns:
            适应事件
        """
        event = AdaptationEvent(
            event_id=f"adapt_{len(self.adaptation_history)}",
            trigger=AdaptationTrigger.ENVIRONMENT_CHANGE,
            affected_goals=affected_goals,
            changes={
                'magnitude': change_magnitude,
                'adjustment': 'reprioritize' if change_magnitude > 0.5 else 'minor_adjust'
            },
            timestamp=np.datetime64('now').astype('float64') / 1e9
        )
        
        self.adaptation_history.append(event)
        return event
    
    def adapt_to_resource_change(self, affected_goals: List[str],
                                resource_changes: Dict) -> AdaptationEvent:
        """
        适应资源变化
        
        Args:
            affected_goals: 受影响的目标
            resource_changes: 资源变化详情
            
        Returns:
            适应事件
        """
        # 减少对资源密集型目标的优先级
        adjustments = {}
        for goal_id in affected_goals:
            adjustments[goal_id] = {
                'action': 'reduce_scope' if resource_changes.get('energy', 0) > 0.3 else 'maintain',
                'new_resource_allocation': np.random.uniform(0.5, 0.9)
            }
        
        event = AdaptationEvent(
            event_id=f"adapt_{len(self.adaptation_history)}",
            trigger=AdaptationTrigger.RESOURCE_CHANGE,
            affected_goals=affected_goals,
            changes=adjustments,
            timestamp=np.datetime64('now').astype('float64') / 1e9
        )
        
        self.adaptation_history.append(event)
        return event
    
    def adapt_progress_stall(self, goal_id: str, stall_duration: float) -> Optional[AdaptationEvent]:
        """
        适应进度停滞
        
        Args:
            goal_id: 目标ID
            stall_duration: 停滞时长
            
        Returns:
            适应事件，如果未达到阈值则返回None
        """
        if stall_duration < self.trigger_thresholds[AdaptationTrigger.PROGRESS_STALL] * 100:
            return None
        
        event = AdaptationEvent(
            event_id=f"adapt_{len(self.adaptation_history)}",
            trigger=AdaptationTrigger.PROGRESS_STALL,
            affected_goals=[goal_id],
            changes={
                'action': 'reexamine_approach',
                'alternative_strategy': True,
                'seek_assistance': True
            },
            timestamp=np.datetime64('now').astype('float64') / 1e9
        )
        
        self.adaptation_history.append(event)
        return event
    
    def adapt_priority_shift(self, goal_id: str, new_priority: float,
                            old_priority: float) -> AdaptationEvent:
        """
        适应优先级变化
        
        Args:
            goal_id: 目标ID
            new_priority: 新优先级
            old_priority: 旧优先级
            
        Returns:
            适应事件
        """
        shift_magnitude = abs(new_priority - old_priority)
        
        event = AdaptationEvent(
            event_id=f"adapt_{len(self.adaptation_history)}",
            trigger=AdaptationTrigger.PRIORITY_SHIFT,
            affected_goals=[goal_id],
            changes={
                'old_priority': old_priority,
                'new_priority': new_priority,
                'shift_magnitude': shift_magnitude,
                'action': 'reorder' if shift_magnitude > 0.3 else 'minor_adjust'
            },
            timestamp=np.datetime64('now').astype('float64') / 1e9
        )
        
        self.adaptation_history.append(event)
        return event
    
    def replan_goals(self, goal_ids: List[str], new_context: Dict) -> Dict:
        """
        重新规划目标
        
        Args:
            goal_ids: 要重新规划的目标
            new_context: 新上下文
            
        Returns:
            重新规划结果
        """
        results = {}
        
        for goal_id in goal_ids:
            results[goal_id] = {
                'replanned': True,
                'new_deadline': new_context.get('deadline'),
                'resource_adjustment': np.random.uniform(-0.2, 0.2),
                'strategy_change': np.random.choice(['maintain', 'pivot', 'abandon'])
            }
        
        return results
    
    def get_adaptation_statistics(self) -> Dict:
        """获取适应统计"""
        by_trigger = {}
        for event in self.adaptation_history:
            trigger = event.trigger.value
            by_trigger[trigger] = by_trigger.get(trigger, 0) + 1
        
        return {
            'total_adaptations': len(self.adaptation_history),
            'by_trigger': by_trigger,
            'goals_affected': sum(len(e.affected_goals) for e in self.adaptation_history)
        }


# 便利函数
def create_goal_adaptation() -> GoalAdaptation:
    """创建目标适应引擎"""
    return GoalAdaptation()
