"""
Evo-AI Integration: DriftingStrategyEvolution

Integration Target: Evo-AI → DriftingStrategyEvolution

This module integrates Evo-AI's evolutionary selection mechanisms
with Drifting's strategy evolution system.
"""

import logging
from typing import Dict, List, Optional, Tuple
from dataclasses import dataclass, field
from datetime import datetime
import random

logger = logging.getLogger(__name__)


@dataclass
class DriftStrategy:
    """漂移策略"""
    strategy_id: str
    name: str
    evolution_stage: str  # 'emerging', 'stable', 'drifting', 'converging'
    fitness_score: float
    acceptance_rate: float
    rejection_rate: float
    energy_efficiency: float
    preference_score: float
    drift_vectors: Dict = field(default_factory=dict)
    evolved_from: Optional[str] = None


class EvoAIDriftingIntegration:
    """
    Evo-AI 与 Drifting 策略演化的集成模块
    
    职责：
    - 将 Evo-AI 的选择偏好转化为 Drifting 演化方向
    - 跟踪策略的漂移轨迹和收敛状态
    - 提供策略健康度评估和演化建议
    """
    
    def __init__(
        self,
        drift_detection_threshold: float = 0.15,
        convergence_threshold: float = 0.8,
        evolution_rate: float = 0.1
    ):
        """
        Args:
            drift_detection_threshold: 漂移检测阈值
            convergence_threshold: 收敛判定阈值
            evolution_rate: 演化速率
        """
        self.drift_threshold = drift_detection_threshold
        self.convergence_threshold = convergence_threshold
        self.evolution_rate = evolution_rate
        
        # 策略状态追踪
        self.active_strategies: Dict[str, DriftStrategy] = {}
        self.strategy_history: List[Dict] = []
        self.drift_events: List[Dict] = []
        
        # Evo-AI 状态
        self.current_preference = 0.0
        self.preference_history: List[float] = []
        
        logger.info("EvoAIDriftingIntegration 初始化完成")
    
    def integrate_evo_ai_state(
        self,
        agent_states: List[Dict],
        cycle_stats: Dict,
        agent_count: int = 8
    ) -> Dict:
        """
        集成 Evo-AI 的状态到 Drifting 策略演化
        
        Args:
            agent_states: Agent 状态列表
            cycle_stats: 周期统计
            agent_count: Agent 数量
            
        Returns:
            演化建议
        """
        # 计算当前选择偏好
        valuable_accepts = cycle_stats.get('valuable_accepts', 0)
        non_valuable_accepts = cycle_stats.get('non_valuable_accepts', 0)
        rejections = cycle_stats.get('rejections', 0)
        
        total = valuable_accepts + non_valuable_accepts + rejections
        if total > 0:
            preference = (valuable_accepts - non_valuable_accepts) / total
        else:
            preference = 0.0
        
        self.current_preference = preference
        self.preference_history.append(preference)
        
        # 检测偏好漂移
        drift_detected, drift_direction = self._detect_preference_drift()
        
        # 更新或创建策略
        strategy_update = self._update_strategy_state(preference, drift_detected)
        
        # 生成演化建议
        evolution_suggestions = self._generate_evolution_suggestions(
            preference, drift_detected, strategy_update
        )
        
        return {
            'preference_score': preference,
            'preference_trend': self._get_preference_trend(),
            'drift_detected': drift_detected,
            'drift_direction': drift_direction,
            'strategy_state': strategy_update,
            'evolution_suggestions': evolution_suggestions,
            'system_health': self._assess_system_health()
        }
    
    def _detect_preference_drift(self) -> Tuple[bool, str]:
        """检测偏好漂移"""
        if len(self.preference_history) < 3:
            return False, "数据不足"
        
        recent = self.preference_history[-3:]
        avg_recent = sum(recent) / len(recent)
        
        # 与历史平均比较
        if len(self.preference_history) >= 10:
            historical_avg = sum(self.preference_history[:-3]) / (len(self.preference_history) - 3)
            drift_magnitude = abs(avg_recent - historical_avg)
            
            if drift_magnitude > self.drift_threshold:
                direction = "偏好有价值任务" if avg_recent > historical_avg else "偏好无价值任务"
                return True, direction
        
        # 检查短期趋势
        if len(recent) >= 3:
            trend = recent[-1] - recent[0]
            if abs(trend) > self.drift_threshold * 2:
                return True, f"快速{trend > 0 and '正向' or '负向'}漂移"
        
        return False, "稳定"
    
    def _update_strategy_state(
        self,
        preference: float,
        drift_detected: bool
    ) -> Dict:
        """更新策略状态"""
        # 确定演化阶段
        stage = self._determine_evolution_stage(preference, drift_detected)
        
        # 更新或创建活跃策略
        if 'current_strategy' not in self.__dict__:
            self.current_strategy = DriftStrategy(
                strategy_id='strat_initial',
                name='初始策略',
                evolution_stage=stage,
                fitness_score=0.5,
                acceptance_rate=0.5,
                rejection_rate=0.5,
                energy_efficiency=0.5,
                preference_score=preference
            )
        
        strategy = self.current_strategy
        strategy.preference_score = preference
        strategy.evolution_stage = stage
        strategy.fitness_score = self._calculate_fitness(preference)
        
        # 记录漂移事件
        if drift_detected:
            self.drift_events.append({
                'timestamp': datetime.now().isoformat(),
                'preference': preference,
                'stage': stage,
                'drift_type': 'preference_shift'
            })
        
        # 更新历史
        self.strategy_history.append({
            'timestamp': datetime.now().isoformat(),
            'preference': preference,
            'stage': stage,
            'fitness': strategy.fitness_score,
            'drift_detected': drift_detected
        })
        
        return {
            'strategy_id': strategy.strategy_id,
            'stage': stage,
            'fitness_score': strategy.fitness_score,
            'preference_score': preference,
            'drift_events_count': len(self.drift_events)
        }
    
    def _determine_evolution_stage(
        self,
        preference: float,
        drift_detected: bool
    ) -> str:
        """确定演化阶段"""
        abs_pref = abs(preference)
        
        if abs_pref > self.convergence_threshold:
            return 'converging' if not drift_detected else 'drifting'
        elif abs_pref > self.drift_threshold:
            return 'drifting' if drift_detected else 'stable'
        else:
            return 'emerging'
    
    def _calculate_fitness(self, preference: float) -> float:
        """计算适应度分数"""
        # 偏好越极端，适应度越高
        return 0.5 + 0.5 * abs(preference)
    
    def _get_preference_trend(self) -> Dict:
        """获取偏好趋势"""
        if len(self.preference_history) < 5:
            return {'trend': 'insufficient_data', 'direction': None}
        
        recent = self.preference_history[-5:]
        avg = sum(recent) / len(recent)
        
        # 计算趋势
        if len(recent) >= 2:
            change = recent[-1] - recent[0]
            direction = 'increasing' if change > 0.05 else ('decreasing' if change < -0.05 else 'stable')
        else:
            direction = 'stable'
        
        return {
            'trend': direction,
            'current': recent[-1] if recent else 0,
            'average_5cycle': avg,
            'volatility': self._calculate_volatility()
        }
    
    def _calculate_volatility(self) -> float:
        """计算波动性"""
        if len(self.preference_history) < 2:
            return 0.0
        
        recent = self.preference_history[-10:]
        if len(recent) < 2:
            return 0.0
        
        mean_val = sum(recent) / len(recent)
        variance = sum((x - mean_val) ** 2 for x in recent) / len(recent)
        return (variance ** 0.5)
    
    def _generate_evolution_suggestions(
        self,
        preference: float,
        drift_detected: bool,
        strategy_state: Dict
    ) -> List[Dict]:
        """生成演化建议"""
        suggestions = []
        
        abs_pref = abs(preference)
        
        if abs_pref < self.drift_threshold:
            suggestions.append({
                'type': 'encourage_exploration',
                'priority': 'high',
                'description': '偏好不明显，建议增加探索',
                'action': '降低接受阈值，增加任务多样性'
            })
        elif drift_detected:
            suggestions.append({
                'type': 'stabilize_preference',
                'priority': 'high',
                'description': '检测到偏好漂移，建议分析原因',
                'action': '检查最近任务分布，调整能量分配'
            })
        elif abs_pref > self.convergence_threshold:
            suggestions.append({
                'type': 'maintain_convergence',
                'priority': 'medium',
                'description': '策略已收敛，保持当前演化方向',
                'action': '继续监控，等待自然漂移'
            })
        
        # 添加通用建议
        suggestions.append({
            'type': 'monitor_energy',
            'priority': 'low',
            'description': '持续监控能量效率',
            'action': '跟踪能量消耗趋势'
        })
        
        return suggestions
    
    def _assess_system_health(self) -> Dict:
        """评估系统健康度"""
        if not self.preference_history:
            return {'healthy': False, 'score': 0, 'reason': '无数据'}
        
        recent = self.preference_history[-10:]
        avg = sum(recent) / len(recent)
        volatility = self._calculate_volatility()
        
        # 健康度评估
        score = 0.5
        reasons = []
        
        # 偏好稳定性 (+0.2)
        if volatility < 0.1:
            score += 0.2
            reasons.append('偏好稳定')
        elif volatility > 0.2:
            score -= 0.1
            reasons.append('偏好波动大')
        
        # 偏好明确性 (+0.2)
        if abs(avg) > 0.3:
            score += 0.2
            reasons.append('偏好明确')
        elif abs(avg) < 0.1:
            score -= 0.1
            reasons.append('偏好不明确')
        
        # 漂移控制 (+0.1)
        drift_rate = len(self.drift_events) / max(1, len(self.preference_history))
        if drift_rate < 0.1:
            score += 0.1
            reasons.append('漂移受控')
        elif drift_rate > 0.3:
            score -= 0.1
            reasons.append('漂移频繁')
        
        return {
            'healthy': score >= 0.6,
            'score': min(1.0, score),
            'reasons': reasons,
            'volatility': volatility,
            'drift_rate': drift_rate
        }
    
    def get_strategy_evolution_report(self) -> Dict:
        """获取策略演化报告"""
        return {
            'report_time': datetime.now().isoformat(),
            'total_cycles': len(self.preference_history),
            'current_preference': self.current_preference,
            'preference_trend': self._get_preference_trend(),
            'strategy_state': {
                'strategy_id': getattr(self, 'current_strategy', None) and self.current_strategy.strategy_id,
                'stage': getattr(self, 'current_strategy', None) and self.current_strategy.evolution_stage,
                'fitness': getattr(self, 'current_strategy', None) and self.current_strategy.fitness_score
            },
            'drift_events': len(self.drift_events),
            'system_health': self._assess_system_health(),
            'recent_history': self.strategy_history[-20:]
        }
    
    def reset(self):
        """重置集成状态"""
        self.active_strategies.clear()
        self.strategy_history.clear()
        self.drift_events.clear()
        self.preference_history.clear()
        self.current_preference = 0.0
        if hasattr(self, 'current_strategy'):
            del self.current_strategy
        logger.info("EvoAIDriftingIntegration 已重置")


def create_evo_ai_drifting(config: dict = None) -> EvoAIDriftingIntegration:
    """创建 Evo-AI Drifting 集成实例"""
    config = config or {}
    return EvoAIDriftingIntegration(
        drift_detection_threshold=config.get('drift_threshold', 0.15),
        convergence_threshold=config.get('convergence_threshold', 0.8),
        evolution_rate=config.get('evolution_rate', 0.1)
    )
