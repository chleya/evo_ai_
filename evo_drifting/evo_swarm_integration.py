"""
Evo-Swarm Integration: AgentDriftCoordination

Integration Target: Evo-Swarm → AgentDriftCoordination

This module integrates swarm coordination with Drifting's
drift-based agent coordination system.
"""

import logging
from typing import Dict, List, Optional, Tuple
from dataclasses import dataclass, field
from datetime import datetime
from collections import defaultdict
import random

logger = logging.getLogger(__name__)


@dataclass
class AgentDriftState:
    """Agent 漂移状态"""
    agent_id: int
    current_position: float  # 0-1 归一化位置
    drift_velocity: float   # 漂移速度
    drift_direction: str    # 'toward_valuable', 'toward_non_valuable', 'stable'
    coordination_score: float
    energy_level: float
    task_affinity: float   # 任务亲和度
    last_update: str


@dataclass
class SwarmDriftPattern:
    """群体漂移模式"""
    pattern_id: str
    pattern_type: str      # 'convergent', 'divergent', 'oscillating', 'stable'
    dominant_direction: str
    coherence_score: float
    agent_count: int
    timestamp: str


class EvoSwarmDriftingIntegration:
    """
    Evo-Swarm 与 Drifting Agent 协调的集成模块
    
    职责：
    - 协调多个 Agent 的漂移行为
    - 检测群体漂移模式
    - 实现基于漂移的分布式决策
    """
    
    def __init__(
        self,
        num_agents: int = 8,
        coherence_threshold: float = 0.7,
        drift_alignment_threshold: float = 0.15,
        coordination_rate: float = 0.1
    ):
        """
        Args:
            num_agents: Agent 数量
            coherence_threshold: 群体一致性阈值
            drift_alignment_threshold: 漂移对齐阈值
            coordination_rate: 协调速率
        """
        self.num_agents = min(num_agents, 20)
        self.coherence_threshold = coherence_threshold
        self.drift_alignment_threshold = drift_alignment_threshold
        self.coordination_rate = coordination_rate
        
        # Agent 漂移状态
        self.agent_states: Dict[int, AgentDriftState] = {}
        self._initialize_agents()
        
        # 群体模式追踪
        self.swarm_patterns: List[SwarmDriftPattern] = []
        self.pattern_history: List[Dict] = []
        
        # 协调事件
        self.coordination_events: List[Dict] = []
        
        logger.info(f"EvoSwarmDriftingIntegration 初始化完成: {self.num_agents} agents")
    
    def _initialize_agents(self):
        """初始化 Agent 状态"""
        for i in range(self.num_agents):
            self.agent_states[i] = AgentDriftState(
                agent_id=i,
                current_position=0.5,
                drift_velocity=0.0,
                drift_direction='stable',
                coordination_score=0.5,
                energy_level=100.0,
                task_affinity=0.5,
                last_update=datetime.now().isoformat()
            )
    
    def integrate_agent_decisions(
        self,
        agent_decisions: List[Dict],
        global_energy: float = None
    ) -> Dict:
        """
        集成 Agent 决策到漂移协调系统
        
        Args:
            agent_decisions: Agent 决策列表
            global_energy: 全局能量水平（可选）
            
        Returns:
            协调结果
        """
        # 更新 Agent 漂移状态
        self._update_agent_states(agent_decisions)
        
        # 计算群体一致性
        coherence = self._calculate_coherence()
        
        # 检测群体漂移模式
        pattern = self._detect_swarm_pattern(coherence)
        
        # 执行协调（如果需要）
        coordination_needed = coherence < self.coherence_threshold
        coordination_actions = []
        
        if coordination_needed:
            coordination_actions = self._coordinate_agents()
        
        # 更新全局状态
        self._update_swarm_state(pattern, coordination_actions)
        
        return {
            'coherence_score': coherence,
            'pattern_detected': pattern.pattern_type,
            'pattern_coherence': pattern.coherence_score,
            'coordination_needed': coordination_needed,
            'coordination_actions': coordination_actions,
            'agent_states_summary': self._get_agent_summary(),
            'drift_recommendations': self._generate_drift_recommendations()
        }
    
    def _update_agent_states(self, decisions: List[Dict]):
        """更新 Agent 漂移状态"""
        for decision in decisions:
            agent_id = decision.get('agent_id')
            if agent_id not in self.agent_states:
                continue
            
            state = self.agent_states[agent_id]
            
            # 更新位置（基于决策的价值倾向）
            task_value = decision.get('task_value', 0.5)
            accepted = decision.get('accepted', False)
            
            # 移动位置向决策结果
            if accepted:
                target = task_value
            else:
                target = 0.5  # 拒绝时回归中性
            
            # 渐进式移动
            movement = (target - state.current_position) * self.coordination_rate
            state.current_position = max(0, min(1, state.current_position + movement))
            
            # 更新漂移速度
            state.drift_velocity = movement
            state.drift_direction = self._determine_drift_direction(movement)
            
            # 更新能量
            energy_change = decision.get('energy_change', 0)
            state.energy_level = max(0, min(200, state.energy_level + energy_change))
            
            # 更新任务亲和度
            state.task_affinity = 0.7 * state.task_affinity + 0.3 * task_value if accepted else state.task_affinity
            
            state.coordination_score = self._calculate_agent_coordination(state)
            state.last_update = datetime.now().isoformat()
    
    def _determine_drift_direction(self, velocity: float) -> str:
        """确定漂移方向"""
        if velocity > 0.02:
            return 'toward_valuable'
        elif velocity < -0.02:
            return 'toward_non_valuable'
        else:
            return 'stable'
    
    def _calculate_coherence(self) -> float:
        """计算群体一致性"""
        if not self.agent_states:
            return 0.0
        
        positions = [s.current_position for s in self.agent_states.values()]
        if len(positions) < 2:
            return 1.0
        
        # 使用标准差计算一致性（标准差越小，一致性越高）
        mean_pos = sum(positions) / len(positions)
        variance = sum((p - mean_pos) ** 2 for p in positions) / len(positions)
        std = variance ** 0.5
        
        # 转换为一致性分数
        coherence = max(0, 1 - std * 2)  # 标准差 0.5 时一致性为 0
        return coherence
    
    def _calculate_agent_coordination(self, state: AgentDriftState) -> float:
        """计算单个 Agent 的协调分数"""
        # 能量水平贡献
        energy_score = min(1.0, state.energy_level / 100)
        
        # 稳定性贡献
        stability_score = 1 - abs(state.current_position - 0.5) * 2
        
        # 亲和度贡献
        affinity_score = state.task_affinity
        
        return (energy_score + stability_score + affinity_score) / 3
    
    def _detect_swarm_pattern(self, coherence: float) -> SwarmDriftPattern:
        """检测群体漂移模式"""
        directions = [s.drift_direction for s in self.agent_states.values()]
        velocities = [abs(s.drift_velocity) for s in self.agent_states.values()]
        
        # 分析方向分布
        direction_counts = defaultdict(int)
        for d in directions:
            direction_counts[d] += 1
        
        dominant = max(direction_counts, key=direction_counts.get)
        
        # 总体漂移强度
        avg_velocity = sum(velocities) / len(velocities) if velocities else 0
        
        # 确定模式类型
        if coherence > 0.8 and avg_velocity < 0.01:
            pattern_type = 'stable'
        elif coherence > 0.6 and direction_counts.get('toward_valuable', 0) > self.num_agents * 0.6:
            pattern_type = 'convergent'
        elif coherence > 0.6 and direction_counts.get('toward_non_valuable', 0) > self.num_agents * 0.6:
            pattern_type = 'convergent'
        elif coherence < 0.4 and avg_velocity > 0.02:
            pattern_type = 'divergent'
        elif avg_velocity > 0.03 and coherence > 0.5:
            pattern_type = 'oscillating'
        else:
            pattern_type = 'stable'
        
        pattern = SwarmDriftPattern(
            pattern_id=f"pattern_{datetime.now().strftime('%Y%m%d_%H%M%S')}",
            pattern_type=pattern_type,
            dominant_direction=dominant,
            coherence_score=coherence,
            agent_count=len(self.agent_states),
            timestamp=datetime.now().isoformat()
        )
        
        self.swarm_patterns.append(pattern)
        return pattern
    
    def _coordinate_agents(self) -> List[Dict]:
        """协调 Agent 行为"""
        actions = []
        
        # 识别需要调整的 Agent
        avg_position = sum(s.current_position for s in self.agent_states.values()) / len(self.agent_states)
        
        for agent_id, state in self.agent_states.items():
            # 偏离群体的 Agent 需要调整
            deviation = state.current_position - avg_position
            
            if abs(deviation) > self.drift_alignment_threshold:
                # 生成协调动作
                action = {
                    'agent_id': agent_id,
                    'action_type': 'align_position',
                    'target_position': avg_position,
                    'adjustment': -deviation * self.coordination_rate,
                    'reason': f'偏离群体中心 {deviation:.3f}'
                }
                actions.append(action)
                
                # 记录协调事件
                self.coordination_events.append({
                    'timestamp': datetime.now().isoformat(),
                    'agent_id': agent_id,
                    'action': action['action_type'],
                    'deviation': deviation
                })
        
        return actions
    
    def _update_swarm_state(self, pattern: SwarmDriftPattern, actions: List[Dict]):
        """更新群体状态"""
        self.pattern_history.append({
            'timestamp': datetime.now().isoformat(),
            'pattern_type': pattern.pattern_type,
            'coherence': pattern.coherence_score,
            'coordination_actions': len(actions)
        })
        
        # 保持历史记录在合理范围内
        if len(self.pattern_history) > 100:
            self.pattern_history = self.pattern_history[-50:]
    
    def _get_agent_summary(self) -> Dict:
        """获取 Agent 状态摘要"""
        if not self.agent_states:
            return {}
        
        states = list(self.agent_states.values())
        
        return {
            'total_agents': len(states),
            'avg_position': sum(s.current_position for s in states) / len(states),
            'avg_energy': sum(s.energy_level for s in states) / len(states),
            'avg_coordination': sum(s.coordination_score for s in states) / len(states),
            'direction_distribution': {
                s.drift_direction: list(self.agent_states.keys())[i]
                for i, s in enumerate(states)
            } if False else {d: sum(1 for s in states if s.drift_direction == d) for d in ['toward_valuable', 'toward_non_valuable', 'stable']}
        }
    
    def _generate_drift_recommendations(self) -> List[Dict]:
        """生成漂移建议"""
        recommendations = []
        
        coherence = self._calculate_coherence()
        avg_energy = sum(s.energy_level for s in self.agent_states.values()) / len(self.agent_states)
        
        if coherence < self.coherence_threshold:
            recommendations.append({
                'priority': 'high',
                'type': 'improve_coherence',
                'description': '群体一致性低，需要加强协调',
                'action': '增加 Agent 间信息共享'
            })
        
        if avg_energy < 50:
            recommendations.append({
                'priority': 'high',
                'type': 'energy_conservation',
                'description': 'Agent 能量水平低',
                'action': '减少漂移活动，优先任务执行'
            })
        
        # 检查是否需要发散
        pattern = self.swarm_patterns[-1] if self.swarm_patterns else None
        if pattern and pattern.pattern_type == 'convergent':
            recommendations.append({
                'priority': 'medium',
                'type': 'introduce_diversity',
                'description': '群体过度收敛，需要增加多样性',
                'action': '鼓励探索新策略'
            })
        
        return recommendations
    
    def get_swarm_drift_report(self) -> Dict:
        """获取群体漂移报告"""
        coherence = self._calculate_coherence()
        
        return {
            'report_time': datetime.now().isoformat(),
            'agent_count': len(self.agent_states),
            'current_coherence': coherence,
            'current_pattern': self.swarm_patterns[-1].pattern_type if self.swarm_patterns else 'unknown',
            'coordination_events': len(self.coordination_events),
            'recent_history': self.pattern_history[-20:],
            'agent_states': {
                aid: {
                    'position': state.current_position,
                    'drift_direction': state.drift_direction,
                    'energy': state.energy_level,
                    'coordination': state.coordination_score
                }
                for aid, state in self.agent_states.items()
            }
        }
    
    def reset(self):
        """重置集成状态"""
        self.agent_states.clear()
        self.swarm_patterns.clear()
        self.pattern_history.clear()
        self.coordination_events.clear()
        self._initialize_agents()
        logger.info("EvoSwarmDriftingIntegration 已重置")


def create_evo_swarm_drifting(
    num_agents: int = 8,
    config: dict = None
) -> EvoSwarmDriftingIntegration:
    """创建 Evo-Swarm Drifting 集成实例"""
    config = config or {}
    return EvoSwarmDriftingIntegration(
        num_agents=num_agents,
        coherence_threshold=config.get('coherence_threshold', 0.7),
        drift_alignment_threshold=config.get('drift_alignment_threshold', 0.15),
        coordination_rate=config.get('coordination_rate', 0.1)
    )
