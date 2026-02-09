"""
Evo-Memory Integration: PatternDriftMatching

Integration Target: Evo-Memory → PatternDriftMatching

This module integrates Evo-Memory's pattern matching with Drifting's
drift-based pattern recognition and matching system.
"""

import logging
from typing import Dict, List, Optional, Tuple
from dataclasses import dataclass, field
from datetime import datetime
from collections import defaultdict
import math

logger = logging.getLogger(__name__)


@dataclass
class DriftPatternMatch:
    """漂移模式匹配结果"""
    pattern_id: str
    drift_type: str           # 'converging', 'diverging', 'oscillating', 'stable'
    similarity: float
    drift_velocity: float
    confidence: float
    match_reason: str
    timestamp: str
    
    def to_dict(self) -> dict:
        return {
            'pattern_id': self.pattern_id,
            'drift_type': self.drift_type,
            'similarity': self.similarity,
            'drift_velocity': self.drift_velocity,
            'confidence': self.confidence,
            'match_reason': self.match_reason,
            'timestamp': self.timestamp
        }


@dataclass
class PatternDriftRecord:
    """模式漂移记录"""
    record_id: str
    pattern_type: str
    previous_state: Dict
    current_state: Dict
    drift_detected: bool
    drift_direction: Optional[str]
    drift_magnitude: float
    timestamp: str


class EvoMemoryDriftingIntegration:
    """
    Evo-Memory 与 Drifting 模式匹配的集成模块
    
    职责：
    - 将 Evo-Memory 的模式匹配与漂移检测结合
    - 追踪模式的漂移历史
    - 提供基于漂移的策略复用建议
    """
    
    def __init__(
        self,
        drift_similarity_threshold: float = 0.6,
        drift_velocity_threshold: float = 0.02,
        history_window: int = 20
    ):
        """
        Args:
            drift_similarity_threshold: 漂移相似度阈值
            drift_velocity_threshold: 漂移速度阈值
            history_window: 历史窗口大小
        """
        self.similarity_threshold = drift_similarity_threshold
        self.velocity_threshold = drift_velocity_threshold
        self.history_window = history_window
        
        # 漂移模式存储
        self.drift_patterns: Dict[str, List[DriftPatternMatch]] = defaultdict(list)
        self.drift_records: List[PatternDriftRecord] = []
        
        # 模式状态追踪
        self.pattern_states: Dict[str, Dict] = {}
        self.state_history: Dict[str, List[Dict]] = defaultdict(list)
        
        logger.info("EvoMemoryDriftingIntegration 初始化完成")
    
    def integrate_pattern_matching(
        self,
        current_state: Dict,
        stored_patterns: List[Dict],
        pattern_type: str = 'task_selection'
    ) -> Dict:
        """
        集成模式匹配到漂移系统
        
        Args:
            current_state: 当前状态
            stored_patterns: 存储的模式列表
            pattern_type: 模式类型
            
        Returns:
            漂移匹配结果
        """
        # 追踪模式状态变化
        state_change = self._track_pattern_state(pattern_type, current_state)
        
        # 计算漂移相似度
        drift_similarity = self._calculate_drift_similarity(
            current_state, stored_patterns
        )
        
        # 检测漂移
        drift_detected, drift_info = self._detect_drift(
            pattern_type, current_state, state_change
        )
        
        # 查找匹配的漂移模式
        matched_patterns = self._find_drift_patterns(
            current_state, drift_detected, pattern_type
        )
        
        # 生成策略建议
        strategy_suggestions = self._generate_strategy_suggestions(
            drift_detected, drift_info, matched_patterns
        )
        
        # 记录漂移
        if drift_detected:
            self._record_drift(pattern_type, current_state, drift_info)
        
        return {
            'drift_detected': drift_detected,
            'drift_info': drift_info,
            'drift_similarity': drift_similarity,
            'state_change': state_change,
            'matched_patterns': [m.to_dict() for m in matched_patterns],
            'strategy_suggestions': strategy_suggestions,
            'pattern_stability': self._assess_pattern_stability(pattern_type)
        }
    
    def _track_pattern_state(
        self,
        pattern_type: str,
        current_state: Dict
    ) -> Dict:
        """追踪模式状态变化"""
        if pattern_type not in self.pattern_states:
            self.pattern_states[pattern_type] = current_state.copy()
            return {'changed': False, 'previous': None, 'current': current_state}
        
        previous = self.pattern_states[pattern_type]
        current = current_state.copy()
        
        # 更新状态
        self.pattern_states[pattern_type] = current
        
        # 记录历史
        self.state_history[pattern_type].append({
            'timestamp': datetime.now().isoformat(),
            'state': current
        })
        
        # 保持历史在窗口内
        if len(self.state_history[pattern_type]) > self.history_window:
            self.state_history[pattern_type] = self.state_history[pattern_type][-self.history_window:]
        
        # 计算变化
        changes = self._calculate_state_changes(previous, current)
        
        return {
            'changed': len(changes) > 0,
            'previous': previous,
            'current': current,
            'changes': changes
        }
    
    def _calculate_state_changes(
        self,
        previous: Dict,
        current: Dict
    ) -> Dict:
        """计算状态变化"""
        changes = {}
        
        key_fields = ['task_value', 'energy_cost', 'acceptance_rate', 'success_rate']
        
        for field in key_fields:
            if field in previous and field in current:
                prev_val = previous[field]
                curr_val = current[field]
                
                if isinstance(prev_val, (int, float)) and isinstance(curr_val, (int, float)):
                    change = curr_val - prev_val
                    if abs(change) > 0.1:
                        changes[field] = {
                            'previous': prev_val,
                            'current': curr_val,
                            'change': change
                        }
        
        return changes
    
    def _calculate_drift_similarity(
        self,
        current_state: Dict,
        stored_patterns: List[Dict]
    ) -> Dict:
        """计算漂移相似度"""
        if not stored_patterns:
            return {'similarity': 0.0, 'closest_pattern': None}
        
        similarities = []
        
        for pattern in stored_patterns:
            similarity = self._compute_pattern_similarity(current_state, pattern)
            similarities.append((pattern.get('pattern_id'), similarity))
        
        if not similarities:
            return {'similarity': 0.0, 'closest_pattern': None}
        
        similarities.sort(key=lambda x: x[1], reverse=True)
        closest_id, closest_sim = similarities[0]
        avg_sim = sum(s for _, s in similarities) / len(similarities)
        
        return {
            'similarity': closest_sim,
            'average_similarity': avg_sim,
            'closest_pattern': closest_id,
            'pattern_count': len(similarities)
        }
    
    def _compute_pattern_similarity(
        self,
        state: Dict,
        pattern: Dict
    ) -> float:
        """计算单个模式的相似度"""
        features = pattern.get('features', pattern.get('pattern_features', {}))
        
        if not features:
            return 0.0
        
        similarities = []
        
        if 'task_value' in state and 'task_value' in features:
            sim = 1 - abs(state['task_value'] - features['task_value'])
            similarities.append(sim)
        
        if 'energy_cost' in state and 'energy_cost' in features:
            cost_diff = abs(state['energy_cost'] - features['energy_cost'])
            max_cost = max(state['energy_cost'], features['energy_cost'], 1)
            sim = 1 - cost_diff / max_cost
            similarities.append(sim)
        
        if 'success_rate' in state and 'success_rate' in features:
            sim = 1 - abs(state['success_rate'] - features['success_rate'])
            similarities.append(sim)
        
        if not similarities:
            return 0.0
        
        return sum(similarities) / len(similarities)
    
    def _detect_drift(
        self,
        pattern_type: str,
        current_state: Dict,
        state_change: Dict
    ) -> Tuple[bool, Dict]:
        """检测漂移"""
        history = self.state_history[pattern_type]
        
        if len(history) < 2:
            return False, {'reason': '历史数据不足'}
        
        # 计算漂移速度
        drift_velocity = self._calculate_drift_velocity(history)
        
        # 计算漂移方向
        drift_direction = self._determine_drift_direction(history)
        
        # 检测是否发生显著漂移
        drift_magnitude = abs(drift_velocity)
        
        drift_detected = (
            drift_magnitude > self.velocity_threshold or
            state_change['changed']
        )
        
        drift_info = {
            'drift_velocity': drift_velocity,
            'drift_direction': drift_direction,
            'drift_magnitude': drift_magnitude,
            'state_changed': state_change['changed'],
            'change_details': state_change.get('changes', {})
        }
        
        return drift_detected, drift_info
    
    def _calculate_drift_velocity(self, history: List[Dict]) -> float:
        """计算漂移速度"""
        if len(history) < 2:
            return 0.0
        
        # 使用任务价值作为主要指标
        recent = [h['state'].get('task_value', 0.5) for h in history[-5:] if 'task_value' in h['state']]
        
        if len(recent) < 2:
            return 0.0
        
        # 计算变化率
        return (recent[-1] - recent[0]) / len(recent)
    
    def _determine_drift_direction(self, history: List[Dict]) -> str:
        """确定漂移方向"""
        if len(history) < 2:
            return 'stable'
        
        recent = [h['state'].get('task_value', 0.5) for h in history[-5:] if 'task_value' in h['state']]
        
        if len(recent) < 2:
            return 'stable'
        
        change = recent[-1] - recent[0]
        
        if change > 0.05:
            return 'toward_valuable'
        elif change < -0.05:
            return 'toward_non_valuable'
        else:
            return 'stable'
    
    def _find_drift_patterns(
        self,
        current_state: Dict,
        drift_detected: bool,
        pattern_type: str
    ) -> List[DriftPatternMatch]:
        """查找匹配的漂移模式"""
        patterns = self.drift_patterns.get(pattern_type, [])
        
        # 如果没有历史漂移模式，返回空
        if not patterns:
            return []
        
        # 过滤匹配的漂移模式
        matched = []
        
        for pattern in patterns[-10:]:  # 最近10个
            if pattern.similarity > self.similarity_threshold:
                # 计算置信度
                confidence = self._calculate_drift_confidence(pattern, drift_detected)
                
                matched.append(DriftPatternMatch(
                    pattern_id=pattern.pattern_id,
                    drift_type=pattern.drift_type,
                    similarity=pattern.similarity,
                    drift_velocity=pattern.drift_velocity,
                    confidence=confidence,
                    match_reason=f"漂移模式匹配 (相似度: {pattern.similarity:.3f})",
                    timestamp=datetime.now().isoformat()
                ))
        
        return matched[:5]
    
    def _calculate_drift_confidence(
        self,
        pattern: DriftPatternMatch,
        current_drift_detected: bool
    ) -> float:
        """计算漂移置信度"""
        base_confidence = pattern.similarity
        
        # 如果当前检测到漂移，增加置信度
        if current_drift_detected:
            base_confidence *= 1.2
        
        # 漂移方向一致增加置信度
        if pattern.drift_type in ['converging', 'diverging']:
            base_confidence *= 1.1
        
        return min(1.0, base_confidence)
    
    def _generate_strategy_suggestions(
        self,
        drift_detected: bool,
        drift_info: Dict,
        matched_patterns: List[DriftPatternMatch]
    ) -> List[Dict]:
        """生成策略建议"""
        suggestions = []
        
        if drift_detected:
            suggestions.append({
                'priority': 'high',
                'type': 'adapt_to_drift',
                'description': '检测到模式漂移，需要适应新策略',
                'action': '调整策略参数以匹配当前状态'
            })
            
            if drift_info['drift_velocity'] > 0:
                suggestions.append({
                    'priority': 'medium',
                    'type': 'follow_positive_drift',
                    'description': '正向漂移趋势',
                    'action': '鼓励探索高价值任务'
                })
            else:
                suggestions.append({
                    'priority': 'medium',
                    'type': 'correct_negative_drift',
                    'description': '负向漂移趋势',
                    'action': '加强价值判断标准'
                })
        
        if matched_patterns:
            best_match = matched_patterns[0]
            suggestions.append({
                'priority': 'low',
                'type': 'reuse_drift_strategy',
                'description': f'匹配历史漂移模式: {best_match.drift_type}',
                'action': f'复用策略 {best_match.pattern_id}'
            })
        
        return suggestions
    
    def _record_drift(
        self,
        pattern_type: str,
        current_state: Dict,
        drift_info: Dict
    ):
        """记录漂移事件"""
        record = PatternDriftRecord(
            record_id=f"drift_{datetime.now().strftime('%Y%m%d_%H%M%S_%f')}",
            pattern_type=pattern_type,
            previous_state=self.pattern_states.get(pattern_type, {}),
            current_state=current_state,
            drift_detected=True,
            drift_direction=drift_info.get('drift_direction'),
            drift_magnitude=drift_info.get('drift_magnitude', 0),
            timestamp=datetime.now().isoformat()
        )
        
        self.drift_records.append(record)
        
        # 保持记录在合理范围内
        if len(self.drift_records) > 100:
            self.drift_records = self.drift_records[-50:]
    
    def _assess_pattern_stability(self, pattern_type: str) -> Dict:
        """评估模式稳定性"""
        history = self.state_history[pattern_type]
        
        if len(history) < 5:
            return {'stable': True, 'confidence': 0.5, 'reason': '数据不足'}
        
        # 计算历史波动
        values = [h['state'].get('task_value', 0.5) for h in history]
        mean_val = sum(values) / len(values)
        variance = sum((v - mean_val) ** 2 for v in values) / len(values)
        std = variance ** 0.5
        
        # 稳定性评估
        stable = std < 0.1
        
        return {
            'stable': stable,
            'volatility': std,
            'confidence': 1 - min(1, std * 2),
            'history_points': len(history)
        }
    
    def register_drift_pattern(
        self,
        pattern_id: str,
        drift_type: str,
        pattern_features: Dict,
        success_rate: float = 0.5
    ):
        """注册新的漂移模式"""
        match = DriftPatternMatch(
            pattern_id=pattern_id,
            drift_type=drift_type,
            similarity=1.0,
            drift_velocity=0.0,
            confidence=1.0,
            match_reason='初始模式注册',
            timestamp=datetime.now().isoformat()
        )
        
        self.drift_patterns[drift_type].append(match)
    
    def get_drift_matching_report(self) -> Dict:
        """获取漂移匹配报告"""
        return {
            'report_time': datetime.now().isoformat(),
            'total_drift_records': len(self.drift_records),
            'pattern_types_tracked': list(self.pattern_states.keys()),
            'stability_assessment': {
                ptype: self._assess_pattern_stability(ptype)
                for ptype in self.pattern_states
            },
            'recent_drift_records': [
                {
                    'record_id': r.record_id,
                    'pattern_type': r.pattern_type,
                    'drift_detected': r.drift_detected,
                    'drift_direction': r.drift_direction,
                    'timestamp': r.timestamp
                }
                for r in self.drift_records[-10:]
            ]
        }
    
    def reset(self):
        """重置集成状态"""
        self.drift_patterns.clear()
        self.drift_records.clear()
        self.pattern_states.clear()
        self.state_history.clear()
        logger.info("EvoMemoryDriftingIntegration 已重置")


def create_evo_memory_drifting(config: dict = None) -> EvoMemoryDriftingIntegration:
    """创建 Evo-Memory Drifting 集成实例"""
    config = config or {}
    return EvoMemoryDriftingIntegration(
        drift_similarity_threshold=config.get('similarity_threshold', 0.6),
        drift_velocity_threshold=config.get('velocity_threshold', 0.02),
        history_window=config.get('history_window', 20)
    )
