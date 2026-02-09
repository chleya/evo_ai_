"""
Emergence - 涌现模块

功能:
1. 涌现现象检测
2. 涌现模式识别
3. 涌现条件分析
4. 涌现效果评估
"""

from typing import Any, Dict, List, Optional, Tuple
from dataclasses import dataclass
from enum import Enum
import numpy as np
from collections import defaultdict


class EmergenceType(Enum):
    """涌现类型"""
    COLLECTIVE_INTELLIGENCE = "collective_intelligence"  # 集体智能
    COORDINATION = "coordination"                        # 协调
    ADAPTATION = "adaptation"                            # 适应
    INNOVATION = "innovation"                            # 创新
    CONSENSUS = "consensus"                              # 共识


@dataclass
class EmergenceEvent:
    """涌现事件"""
    event_id: str
    emergence_type: EmergenceType
    involved_agents: List[str]
    description: str
    strength: float              # 涌现强度 [0, 1]
    timestamp: float
    conditions: Dict


class Emergence:
    """
    涌现检测器
    
    检测和分析多智能体系统中的涌现现象:
    1. 集体智能
    2. 协调配合
    3. 适应演化
    4. 创新产生
    5. 共识形成
    """
    
    def __init__(self):
        self.emergence_events: List[EmergenceEvent] = []
        self.collective_behaviors: List[Dict] = []
        self.emergence_patterns: Dict[str, List[Dict]] = defaultdict(list)
        
    def detect_collective_intelligence(self, agent_decisions: List[Dict]) -> Tuple[bool, float]:
        """
        检测集体智能
        
        Args:
            agent_decisions: 智能体决策列表
            
        Returns:
            (是否存在集体智能, 强度)
        """
        if len(agent_decisions) < 3:
            return False, 0.0
        
        # 计算决策一致性
        decisions = [d.get('decision') for d in agent_decisions]
        
        # 简化的集体智能检测
        unique_decisions = len(set(decisions))
        total_decisions = len(decisions)
        
        # 高一致性但不是完全一致 = 集体智能
        if unique_decisions < total_decisions and unique_decisions > 1:
            consistency = 1 - unique_decisions / total_decisions
            return True, consistency * np.random.uniform(0.6, 0.9)
        
        return False, 0.0
    
    def detect_coordination(self, actions: List[Dict]) -> Tuple[bool, float]:
        """
        检测协调配合
        
        Args:
            actions: 动作列表
            
        Returns:
            (是否存在协调, 强度)
        """
        if len(actions) < 2:
            return False, 0.0
        
        # 检查动作的时空协调
        timestamps = [a.get('timestamp', 0) for a in actions]
        locations = [a.get('location', (0, 0)) for a in actions]
        
        # 时间接近度
        time_variance = np.var(timestamps) if len(timestamps) > 1 else 1
        
        # 位置接近度
        if locations:
            loc_variance = np.var([l[0] for l in locations]) + np.var([l[1] for l in locations])
        else:
            loc_variance = 1
        
        # 低方差 = 高协调
        coordination = 1 - min(time_variance + loc_variance, 1)
        
        if coordination > 0.5:
            return True, coordination
        
        return False, coordination
    
    def detect_adaptation(self, behavior_history: List[Dict]) -> Tuple[bool, float]:
        """
        检测适应性
        
        Args:
            behavior_history: 行为历史
            
        Returns:
            (是否存在适应, 强度)
        """
        if len(behavior_history) < 3:
            return False, 0.0
        
        # 分析行为变化趋势
        behaviors = [b.get('behavior_type') for b in behavior_history]
        
        # 检测行为多样性变化
        early_behaviors = behaviors[:len(behaviors)//3]
        late_behaviors = behaviors[-len(behaviors)//3:]
        
        early_diversity = len(set(early_behaviors))
        late_diversity = len(set(late_behaviors))
        
        # 适应性 = 行为多样性降低（聚焦有效行为）
        adaptation = 1 - abs(early_diversity - late_diversity) / max(early_diversity, 1)
        
        if adaptation > 0.5:
            return True, adaptation
        
        return False, adaptation
    
    def detect_innovation(self, new_behaviors: List[Dict],
                         baseline_behaviors: List[Dict]) -> Tuple[bool, float]:
        """
        检测创新
        
        Args:
            new_behaviors: 新行为
            baseline_behaviors: 基线行为
            
        Returns:
            (是否存在创新, 强度)
        """
        new_types = set(b.get('behavior_type') for b in new_behaviors)
        baseline_types = set(b.get('behavior_type') for b in baseline_behaviors)
        
        # 新颖行为 = 不在基线中的行为类型
        novel_types = new_types - baseline_types
        
        if novel_types:
            novelty_ratio = len(novel_types) / max(len(new_types), 1)
            return True, novelty_ratio * np.random.uniform(0.7, 1.0)
        
        return False, 0.0
    
    def detect_consensus(self, opinions: List[Dict]) -> Tuple[bool, float]:
        """
        检测共识形成
        
        Args:
            opinions: 意见列表
            
        Returns:
            (是否存在共识, 强度)
        """
        if len(opinions) < 2:
            return False, 0.0
        
        # 计算意见一致性
        opinion_values = [o.get('opinion', 0.5) for o in opinions]
        
        # 低方差 = 共识
        if len(opinion_values) > 1:
            variance = np.var(opinion_values)
            consensus = 1 - min(variance * 4, 1)  # 放大方差的影响
        else:
            consensus = 0.5
        
        if consensus > 0.6:
            return True, consensus
        
        return False, consensus
    
    def detect_emergence(self, system_state: Dict) -> List[EmergenceEvent]:
        """
        综合检测涌现
        
        Args:
            system_state: 系统状态
            
        Returns:
            检测到的涌现事件列表
        """
        events = []
        
        # 检测各种涌现类型
        if 'agent_decisions' in system_state:
            has_ci, strength = self.detect_collective_intelligence(
                system_state['agent_decisions']
            )
            if has_ci:
                event = EmergenceEvent(
                    event_id=f"emergence_{len(self.emergence_events)}",
                    emergence_type=EmergenceType.COLLECTIVE_INTELLIGENCE,
                    involved_agents=system_state.get('agents', []),
                    description="集体智能涌现",
                    strength=strength,
                    timestamp=np.datetime64('now').astype('float64') / 1e9,
                    conditions={'decision_consistency': strength}
                )
                events.append(event)
        
        if 'actions' in system_state:
            has_coord, strength = self.detect_coordination(system_state['actions'])
            if has_coord:
                event = EmergenceEvent(
                    event_id=f"emergence_{len(self.emergence_events)}",
                    emergence_type=EmergenceType.COORDINATION,
                    involved_agents=system_state.get('agents', []),
                    description="协调配合涌现",
                    strength=strength,
                    timestamp=np.datetime64('now').astype('float64') / 1e9,
                    conditions={'coordination_level': strength}
                )
                events.append(event)
        
        if 'behavior_history' in system_state:
            has_adapt, strength = self.detect_adaptation(
                system_state['behavior_history']
            )
            if has_adapt:
                event = EmergenceEvent(
                    event_id=f"emergence_{len(self.emergence_events)}",
                    emergence_type=EmergenceType.ADAPTATION,
                    involved_agents=system_state.get('agents', []),
                    description="适应性涌现",
                    strength=strength,
                    timestamp=np.datetime64('now').astype('float64') / 1e9,
                    conditions={'adaptation_rate': strength}
                )
                events.append(event)
        
        if 'opinions' in system_state:
            has_consensus, strength = self.detect_consensus(system_state['opinions'])
            if has_consensus:
                event = EmergenceEvent(
                    event_id=f"emergence_{len(self.emergence_events)}",
                    emergence_type=EmergenceType.CONSENSUS,
                    involved_agents=system_state.get('agents', []),
                    description="共识形成",
                    strength=strength,
                    timestamp=np.datetime64('now').astype('float64') / 1e9,
                    conditions={'consensus_level': strength}
                )
                events.append(event)
        
        self.emergence_events.extend(events)
        return events
    
    def get_emergence_statistics(self) -> Dict:
        """获取涌现统计"""
        return {
            'total_emergence_events': len(self.emergence_events),
            'by_type': {
                et.value: sum(1 for e in self.emergence_events if e.emergence_type == et)
                for et in EmergenceType
            },
            'avg_strength': np.mean([e.strength for e in self.emergence_events]) if self.emergence_events else 0,
            'recent_events': [e.__dict__ for e in self.emergence_events[-10:]]
        }


# 便利函数
def create_emergence() -> Emergence:
    """创建涌现检测器"""
    return Emergence()
