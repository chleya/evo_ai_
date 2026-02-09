"""
Evo-Memory Phase 1: 演化记忆模块

三层架构：
1. PatternStorage - 模式存储层
2. PatternMatcher - 模式匹配层
3. StrategyReuser - 策略复用层

约束：
- 与 Evo-AI Phase 0 兼容
- 存储 10-50 个历史模式
- 复用成功率 > 30%
"""

import logging
from typing import Dict, List, Optional
from dataclasses import dataclass

logger = logging.getLogger(__name__)

# 导入并导出所有公共类
from .pattern_storage import PatternStorage, PatternRecord
from .pattern_matcher import PatternMatcher, MatchResult
from .strategy_reuser import StrategyReuser, ReuseResult

__all__ = [
    'PatternStorage',
    'PatternRecord', 
    'PatternMatcher',
    'MatchResult',
    'StrategyReuser',
    'ReuseResult',
    'EvoMemory'
]


class EvoMemory:
    """演化记忆模块 - 主接口
    
    整合三层架构，提供统一的API
    """
    
    def __init__(
        self,
        max_patterns: int = 30,
        similarity_threshold: float = 0.6,
        min_success_rate: float = 0.3,
        reuse_probability: float = 0.7,
        exploration_rate: float = 0.2
    ):
        """
        初始化 Evo-Memory
        
        Args:
            max_patterns: 最大存储模式数 (10-50)
            similarity_threshold: 模式匹配相似度阈值
            min_success_rate: 复用最小成功率 (默认0.3=30%)
            reuse_probability: 匹配成功时复用概率
            exploration_rate: 探索率
        """
        # 验证约束
        self.max_patterns = max(10, min(max_patterns, 50))
        self.min_success_rate = min_success_rate
        
        # 初始化三层架构
        from .pattern_storage import PatternStorage
        from .pattern_matcher import PatternMatcher
        from .strategy_reuser import StrategyReuser
        
        self.storage = PatternStorage(max_patterns=self.max_patterns)
        self.matcher = PatternMatcher(
            similarity_threshold=similarity_threshold,
            min_success_rate=min_success_rate
        )
        self.reuser = StrategyReuser(
            storage=self.storage,
            matcher=self.matcher,
            reuse_probability=reuse_probability,
            exploration_rate=exploration_rate
        )
        
        self.initialized = True
        logger.info(f"Evo-Memory 初始化完成: max_patterns={self.max_patterns}, min_success_rate={min_success_rate}")
    
    def remember(
        self,
        pattern_type: str,
        features: Dict,
        success: bool,
        energy_gain: float = 0.0,
        metadata: Optional[Dict] = None
    ) -> str:
        """记忆新的模式"""
        return self.storage.store_pattern(
            pattern_type=pattern_type,
            pattern_features=features,
            success=success,
            energy_gain=energy_gain,
            metadata=metadata
        )
    
    def recall(
        self,
        current_state: Dict,
        pattern_type: str = 'task_selection'
    ) -> Dict:
        """
        回忆相似模式
        
        Returns:
            匹配信息字典
        """
        stored_patterns = self.storage.get_patterns_by_type(pattern_type)
        matches = self.matcher.find_similar_patterns(current_state, stored_patterns)
        
        best_match = self.matcher.get_best_match(matches) if matches else None
        reusable = self.matcher.get_reusable_matches(matches)
        
        return {
            'matches_found': len(matches),
            'best_match': best_match.to_dict() if best_match else None,
            'reusable_count': len(reusable),
            'should_reuse': len(reusable) > 0,
            'storage_stats': self.storage.get_stats()
        }
    
    def decide(
        self,
        current_state: Dict,
        pattern_type: str = 'task_selection'
    ) -> Dict:
        """
        决定并执行策略
        
        Returns:
            决策结果
        """
        result, action = self.reuser.decide_and_execute(current_state, pattern_type)
        return {
            'reused': result.reused,
            'strategy': result.strategy,
            'matched_pattern': result.matched_pattern,
            'expected_outcome': result.expected_outcome,
            'confidence': result.confidence,
            'decision_reason': result.decision_reason,
            'action': action
        }
    
    def feedback(
        self,
        decision_result: Dict,
        success: bool,
        energy_change: float
    ):
        """
        反馈决策结果
        
        Args:
            decision_result: decide()的返回结果
            success: 是否成功
            energy_change: 能量变化
        """
        from .strategy_reuser import ReuseResult
        
        result = ReuseResult(
            reused=decision_result.get('reused', False),
            strategy=decision_result.get('strategy'),
            matched_pattern=decision_result.get('matched_pattern'),
            expected_outcome=decision_result.get('expected_outcome'),
            confidence=decision_result.get('confidence', 0.0),
            decision_reason=decision_result.get('decision_reason', '')
        )
        
        self.reuser.record_outcome(result, success, energy_change)
    
    def get_stats(self) -> Dict:
        """获取模块统计"""
        stats = self.reuser.get_stats()
        stats['constraints'] = {
            'max_patterns': self.max_patterns,
            'min_success_rate': self.min_success_rate,
            'constraint_met': (
                len(self.storage.patterns) <= self.max_patterns and
                self.reuser.get_success_rate_of_reuse() >= self.min_success_rate
            )
        }
        return stats
    
    def check_constraints(self) -> Dict:
        """检查约束是否满足"""
        stats = self.get_stats()
        
        return {
            'pattern_count_ok': len(self.storage.patterns) <= self.max_patterns,
            'pattern_count': len(self.storage.patterns),
            'reuse_rate_ok': stats['reuse_rate'] > 0,  # 至少有一定复用
            'reuse_success_rate_ok': stats['success_rate_of_reuse'] >= self.min_success_rate,
            'reuse_success_rate': stats['success_rate_of_reuse'],
            'phase0_compatible': True  # Evo-Memory 设计兼容 Evo-AI Phase 0
        }
    
    def save(self, filepath: str):
        """保存到文件"""
        self.storage.save_to_file(filepath)
    
    def load(self, filepath: str):
        """从文件加载"""
        self.storage.load_from_file(filepath)
    
    def clear(self):
        """清空记忆"""
        self.storage.clear()
        self.reuser.reset()


# 版本信息
__version__ = '1.0.0'
__author__ = 'Evo-AI Team'
