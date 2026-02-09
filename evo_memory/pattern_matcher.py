"""
Evo-Memory Phase 1: 演化记忆模块
模式匹配层（PatternMatcher）
"""

import math
from typing import Dict, List, Optional, Tuple, Any
from dataclasses import dataclass
from collections import defaultdict
import logging

logger = logging.getLogger(__name__)


@dataclass
class MatchResult:
    """匹配结果"""
    pattern_id: str
    pattern_type: str
    similarity: float          # 0-1 相似度
    success_rate: float        # 历史成功率
    expected_energy: float     # 预期能量收益
    confidence: float         # 综合置信度
    match_features: Dict       # 匹配的特征
    is_reusable: bool          # 是否可复用

    def to_dict(self) -> dict:
        return {
            'pattern_id': self.pattern_id,
            'pattern_type': self.pattern_type,
            'similarity': self.similarity,
            'success_rate': self.success_rate,
            'expected_energy': self.expected_energy,
            'confidence': self.confidence,
            'match_features': self.match_features,
            'is_reusable': self.is_reusable
        }


class PatternMatcher:
    """模式匹配器
    
    职责：
    - 计算当前状态与历史模式的相似度
    - 找出最匹配的成功模式
    - 返回可复用的策略建议
    """
    
    def __init__(
        self,
        similarity_threshold: float = 0.6,
        min_success_rate: float = 0.3,
        use_weighted_similarity: bool = True
    ):
        """
        Args:
            similarity_threshold: 相似度阈值（默认0.6）
            min_success_rate: 最低成功率（默认0.3=30%）
            use_weighted_similarity: 是否使用加权相似度
        """
        self.similarity_threshold = similarity_threshold
        self.min_success_rate = min_success_rate
        self.use_weighted_similarity = use_weighted_similarity
        
        # 特征权重（可调整）
        self.feature_weights = {
            'task_value': 0.3,
            'energy_cost': 0.2,
            'energy_level': 0.2,
            'acceptance_rate': 0.15,
            'rejection_rate': 0.15
        }
        
        self.matcher_stats = {
            'total_matches': 0,
            'found_matches': 0,
            'avg_similarity': 0.0,
            'avg_confidence': 0.0
        }
    
    def find_similar_patterns(
        self,
        current_state: Dict,
        stored_patterns: List,
        max_results: int = 5
    ) -> List[MatchResult]:
        """
        查找相似的模式
        
        Args:
            current_state: 当前状态特征
            stored_patterns: 存储的模式列表
            max_results: 最大返回数量
            
        Returns:
            匹配结果列表（按相似度排序）
        """
        if not stored_patterns:
            self.matcher_stats['total_matches'] += 1
            return []
        
        matches = []
        
        for pattern in stored_patterns:
            # 计算相似度
            similarity = self._calculate_similarity(current_state, pattern)
            
            # 检查是否可复用
            is_reusable = (
                similarity >= self.similarity_threshold and
                pattern.success_rate >= self.min_success_rate
            )
            
            # 计算置信度
            confidence = self._calculate_confidence(similarity, pattern)
            
            if similarity > 0:  # 至少有一定相似性
                match_result = MatchResult(
                    pattern_id=pattern.pattern_id,
                    pattern_type=pattern.pattern_type,
                    similarity=similarity,
                    success_rate=pattern.success_rate,
                    expected_energy=pattern.avg_energy_gain,
                    confidence=confidence,
                    match_features=self._extract_matching_features(current_state, pattern),
                    is_reusable=is_reusable
                )
                matches.append(match_result)
        
        # 按置信度排序
        matches.sort(key=lambda x: x.confidence, reverse=True)
        
        # 统计
        self.matcher_stats['total_matches'] += 1
        if matches:
            self.matcher_stats['found_matches'] += 1
            self.matcher_stats['avg_similarity'] = (
                (self.matcher_stats['avg_similarity'] * (self.matcher_stats['found_matches'] - 1) +
                 sum(m.similarity for m in matches)) / self.matcher_stats['found_matches']
            )
            self.matcher_stats['avg_confidence'] = (
                (self.matcher_stats['avg_confidence'] * (self.matcher_stats['found_matches'] - 1) +
                 sum(m.confidence for m in matches)) / self.matcher_stats['found_matches']
            )
        
        return matches[:max_results]
    
    def _calculate_similarity(self, state: Dict, pattern) -> float:
        """计算状态与模式的相似度"""
        if not state:
            return 0.0
        
        similarities = []
        
        # 任务价值相似度
        if 'task_value' in state and hasattr(pattern, 'metadata'):
            task_val = state.get('task_value', 0.5)
            stored_val = pattern.metadata.get('task_value', 0.5)
            sim = 1 - abs(task_val - stored_val)
            similarities.append(('task_value', sim))
        
        # 能量成本相似度
        if 'energy_cost' in state and hasattr(pattern, 'metadata'):
            cost = state.get('energy_cost', 10)
            stored_cost = pattern.metadata.get('energy_cost', 10)
            # 使用相对差异
            max_cost = max(cost, stored_cost, 1)
            sim = 1 - abs(cost - stored_cost) / max_cost
            similarities.append(('energy_cost', sim))
        
        # 能量水平相似度
        if 'energy_level' in state and hasattr(pattern, 'metadata'):
            energy = state.get('energy_level', 50)
            stored_energy = pattern.metadata.get('energy_level', 50)
            max_energy = max(energy, stored_energy, 1)
            sim = 1 - abs(energy - stored_energy) / max_energy
            similarities.append(('energy_level', sim))
        
        # 接受率相似度
        if 'acceptance_rate' in state:
            stored_rate = pattern.success_rate
            sim = 1 - abs(state['acceptance_rate'] - stored_rate)
            similarities.append(('acceptance_rate', sim))
        
        # 拒绝率相似度
        if 'rejection_rate' in state:
            stored_reject = 1 - pattern.success_rate
            sim = 1 - abs(state['rejection_rate'] - stored_reject)
            similarities.append(('rejection_rate', sim))
        
        if not similarities:
            return 0.0
        
        if self.use_weighted_similarity:
            # 加权平均
            total_weight = 0
            weighted_sum = 0
            for feature, sim in similarities:
                weight = self.feature_weights.get(feature, 0.2)
                weighted_sum += sim * weight
                total_weight += weight
            return weighted_sum / total_weight if total_weight > 0 else 0.0
        else:
            # 简单平均
            return sum(sim for _, sim in similarities) / len(similarities)
    
    def _calculate_confidence(self, similarity: float, pattern) -> float:
        """计算综合置信度"""
        # 置信度 = 相似度 * 成功率 * (使用次数权重)
        usage_weight = min(1.0, math.log2(pattern.usage_count + 2) / 4)  # 最多log2(16)=4
        return similarity * pattern.success_rate * (0.5 + 0.5 * usage_weight)
    
    def _extract_matching_features(self, state: Dict, pattern) -> Dict:
        """提取匹配的特征"""
        return {
            'task_value': {
                'current': state.get('task_value'),
                'stored': pattern.metadata.get('task_value')
            },
            'energy_cost': {
                'current': state.get('energy_cost'),
                'stored': pattern.metadata.get('energy_cost')
            }
        }
    
    def get_best_match(self, matches: List[MatchResult]) -> Optional[MatchResult]:
        """获取最佳匹配"""
        if not matches:
            return None
        return matches[0]
    
    def get_reusable_matches(self, matches: List[MatchResult]) -> List[MatchResult]:
        """获取所有可复用匹配"""
        return [m for m in matches if m.is_reusable]
    
    def should_reuse(self, matches: List[MatchResult]) -> Tuple[bool, Optional[MatchResult]]:
        """
        判断是否应该复用历史模式
        
        Returns:
            (是否复用, 最佳匹配)
        """
        if not matches:
            return False, None
        
        best = self.get_best_match(matches)
        if best and best.is_reusable and best.confidence > self.min_success_rate:
            return True, best
        
        return False, None
    
    def set_feature_weight(self, feature: str, weight: float):
        """设置特征权重"""
        if feature in self.feature_weights:
            self.feature_weights[feature] = max(0, min(1, weight))
    
    def get_stats(self) -> Dict:
        """获取匹配器统计"""
        return {
            'total_matches': self.matcher_stats['total_matches'],
            'found_matches': self.matcher_stats['found_matches'],
            'match_rate': (
                self.matcher_stats['found_matches'] / self.matcher_stats['total_matches']
                if self.matcher_stats['total_matches'] > 0 else 0
            ),
            'avg_similarity': self.matcher_stats['avg_similarity'],
            'avg_confidence': self.matcher_stats['avg_confidence'],
            'similarity_threshold': self.similarity_threshold,
            'min_success_rate': self.min_success_rate,
            'feature_weights': self.feature_weights.copy()
        }
    
    def reset_stats(self):
        """重置统计"""
        self.matcher_stats = {
            'total_matches': 0,
            'found_matches': 0,
            'avg_similarity': 0.0,
            'avg_confidence': 0.0
        }


if __name__ == '__main__':
    # 测试
    from pattern_storage import PatternStorage, PatternRecord
    
    storage = PatternStorage(max_patterns=20)
    
    # 添加测试模式
    storage.store_pattern(
        pattern_type='task_selection',
        pattern_features={'task_value': 0.8, 'energy_cost': 10},
        success=True,
        energy_gain=5.0,
        metadata={'task_value': 0.8, 'energy_cost': 10}
    )
    
    storage.store_pattern(
        pattern_type='task_selection',
        pattern_features={'task_value': 0.7, 'energy_cost': 12},
        success=True,
        energy_gain=4.5,
        metadata={'task_value': 0.7, 'energy_cost': 12}
    )
    
    storage.store_pattern(
        pattern_type='task_selection',
        pattern_features={'task_value': 0.2, 'energy_cost': 5},
        success=False,
        energy_gain=-1.0,
        metadata={'task_value': 0.2, 'energy_cost': 5}
    )
    
    matcher = PatternMatcher(similarity_threshold=0.5, min_success_rate=0.3)
    
    # 测试匹配
    current_state = {'task_value': 0.75, 'energy_cost': 11}
    patterns = storage.get_patterns_by_type('task_selection')
    matches = matcher.find_similar_patterns(current_state, patterns, max_results=3)
    
    print("当前状态:", current_state)
    print("匹配结果:")
    for m in matches:
        print(f"  - {m.pattern_id}: 相似度={m.similarity:.3f}, 成功率={m.success_rate:.3f}, 置信度={m.confidence:.3f}")
    
    should_reuse, best = matcher.should_reuse(matches)
    print(f"\n是否复用: {should_reuse}")
    if best:
        print(f"最佳匹配: {best.pattern_id}")
