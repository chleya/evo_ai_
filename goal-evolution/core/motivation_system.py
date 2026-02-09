"""
Motivation System - 动机系统模块

功能:
1. 内在动机管理
2. 外在动机处理
3. 动机强度调节
4. 动机冲突解决
"""

from typing import Any, Dict, List, Optional
from dataclasses import dataclass
from enum import Enum
import numpy as np


class MotivationType(Enum):
    """动机类型"""
    INTRINSIC = "intrinsic"       # 内在动机
    EXTRINSIC = "extrinsic"       # 外在动机
    ACHIEVEMENT = "achievement"   # 成就动机
    AFFILIATION = "affiliation"   # 亲和动机
    POWER = "power"               # 权力动机
    AUTONOMY = "autonomy"         # 自主性动机


class MotivationState(Enum):
    """动机状态"""
    ACTIVE = "active"             # 活跃
    DORMANT = "dormant"           # 潜伏
    SATISFIED = "satisfied"       # 已满足
    FRUSTRATED = "frustrated"     # 受挫


@dataclass
class Motivation:
    """动机"""
    motivation_id: str
    motivation_type: MotivationType
    description: str
    intensity: float              # 强度 [0, 1]
    state: MotivationState
    related_goals: List[str]      # 相关目标
    satisfaction_threshold: float # 满足阈值
    current_satisfaction: float   # 当前满足度


class MotivationSystem:
    """
    动机系统
    
    管理多类型动机:
    1. 内在动机 - 基于兴趣和好奇心
    2. 外在动机 - 基于奖励和惩罚
    3. 成就动机 - 追求成功和卓越
    4. 亲和动机 - 建立关系
    5. 权力动机 - 影响和控制
    6. 自主性动机 - 自我决定
    """
    
    def __init__(self):
        self.motivations: Dict[str, Motivation] = {}
        self.motivation_history: List[Dict] = []
        self.active_motivation: List[str] = []
        
    def add_motivation(self, motivation_type: MotivationType, description: str,
                      intensity: float = 0.5,
                      satisfaction_threshold: float = 0.8) -> Motivation:
        """
        添加新动机
        
        Args:
            motivation_type: 动机类型
            description: 描述
            intensity: 初始强度
            satisfaction_threshold: 满足阈值
            
        Returns:
            创建的动机
        """
        motivation = Motivation(
            motivation_id=f"motivation_{len(self.motivations)}",
            motivation_type=motivation_type,
            description=description,
            intensity=intensity,
            state=MotivationState.DORMANT,
            related_goals=[],
            satisfaction_threshold=satisfaction_threshold,
            current_satisfaction=0.0
        )
        
        self.motivations[motivation.motivation_id] = motivation
        return motivation
    
    def activate_motivation(self, motivation_id: str) -> bool:
        """
        激活动机
        
        Args:
            motivation_id: 动机ID
            
        Returns:
            是否成功
        """
        if motivation_id not in self.motivations:
            return False
        
        motivation = self.motivations[motivation_id]
        motivation.state = MotivationState.ACTIVE
        
        if motivation_id not in self.active_motivation:
            self.active_motivation.append(motivation_id)
        
        return True
    
    def update_intensity(self, motivation_id: str, delta: float) -> bool:
        """
        更新动机强度
        
        Args:
            motivation_id: 动机ID
            delta: 变化量
            
        Returns:
            是否成功
        """
        if motivation_id not in self.motivations:
            return False
        
        motivation = self.motivations[motivation_id]
        motivation.intensity = np.clip(motivation.intensity + delta, 0, 1)
        
        # 记录变化
        self.motivation_history.append({
            'motivation_id': motivation_id,
            'old_intensity': motivation.intensity - delta,
            'new_intensity': motivation.intensity,
            'timestamp': np.datetime64('now').astype('float64') / 1e9
        })
        
        return True
    
    def satisfy_motivation(self, motivation_id: str, amount: float) -> bool:
        """
        满足动机
        
        Args:
            motivation_id: 动机ID
            amount: 满足量
            
        Returns:
            是否完全满足
        """
        if motivation_id not in self.motivations:
            return False
        
        motivation = self.motivations[motivation_id]
        motivation.current_satisfaction = min(
            1.0,
            motivation.current_satisfaction + amount
        )
        
        if motivation.current_satisfaction >= motivation.satisfaction_threshold:
            motivation.state = MotivationState.SATISFIED
            if motivation_id in self.active_motivation:
                self.active_motivation.remove(motivation_id)
            return True
        
        return False
    
    def frustrate_motivation(self, motivation_id: str, reason: str) -> bool:
        """
        使动机受挫
        
        Args:
            motivation_id: 动机ID
            reason: 受挫原因
            
        Returns:
            是否成功
        """
        if motivation_id not in self.motivations:
            return False
        
        motivation = self.motivations[motivation_id]
        motivation.state = MotivationState.FRUSTRATED
        motivation.intensity = max(0.1, motivation.intensity - 0.2)
        
        return True
    
    def get_dominant_motivation(self) -> Optional[Motivation]:
        """
        获取主导动机
        
        Returns:
            最强烈的动机
        """
        if not self.active_motivation:
            return None
        
        return max(
            [self.motivations[mid] for mid in self.active_motivation],
            key=lambda m: m.intensity
        )
    
    def get_motivation_profile(self) -> Dict:
        """获取动机画像"""
        by_type = {}
        for motivation in self.motivations.values():
            mt = motivation.motivation_type.value
            if mt not in by_type:
                by_type[mt] = []
            by_type[mt].append(motivation.motivation_id)
        
        return {
            'total_motivations': len(self.motivations),
            'active_motivations': len(self.active_motivation),
            'by_type': by_type,
            'dominant_motivation': self.get_dominant_motivation().motivation_id if self.get_dominant_motivation() else None,
            'avg_intensity': np.mean([m.intensity for m in self.motivations.values()]) if self.motivations else 0
        }
    
    def generate_motivation_from_goal(self, goal_id: str, 
                                     goal_description: str) -> Motivation:
        """
        从目标生成动机
        
        Args:
            goal_id: 目标ID
            goal_description: 目标描述
            
        Returns:
            生成的动机
        """
        # 基于目标类型选择动机类型
        if '学习' in goal_description:
            m_type = MotivationType.INTRINSIC
        elif '成就' in goal_description:
            m_type = MotivationType.ACHIEVEMENT
        elif '合作' in goal_description:
            m_type = MotivationType.AFFILIATION
        elif '控制' in goal_description:
            m_type = MotivationType.POWER
        else:
            m_type = MotivationType.INTRINSIC
        
        motivation = self.add_motivation(
            motivation_type=m_type,
            description=f"追求目标: {goal_description}",
            intensity=0.6
        )
        
        motivation.related_goals.append(goal_id)
        
        return motivation
    
    def get_motivation_statistics(self) -> Dict:
        """获取动机统计"""
        return {
            'total': len(self.motivations),
            'active': len(self.active_motivation),
            'by_state': {
                state.value: sum(1 for m in self.motivations.values() if m.state == state)
                for state in MotivationState
            },
            'avg_intensity': np.mean([m.intensity for m in self.motivations.values()]) if self.motivations else 0
        }


# 便利函数
def create_motivation_system() -> MotivationSystem:
    """创建动机系统"""
    return MotivationSystem()
