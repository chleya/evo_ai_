"""
Evo-Memory Phase 1: 演化记忆模块
策略复用层（StrategyReuser）
"""

import random
from typing import Dict, List, Optional, Tuple, Any
from dataclasses import dataclass
from datetime import datetime
import logging

logger = logging.getLogger(__name__)

try:
    from pattern_storage import PatternStorage, PatternRecord
    from pattern_matcher import PatternMatcher, MatchResult
except ImportError:
    from .pattern_storage import PatternStorage, PatternRecord
    from .pattern_matcher import PatternMatcher, MatchResult


@dataclass
class ReuseResult:
    """复用结果"""
    reused: bool               # 是否复用了历史模式
    strategy: Optional[str]    # 复用策略（如果有）
    matched_pattern: Optional[str]  # 匹配的模式ID
    expected_outcome: str      # 预期结果
    confidence: float          # 置信度
    decision_reason: str       # 决策原因

    def to_dict(self) -> dict:
        return {
            'reused': self.reused,
            'strategy': self.strategy,
            'matched_pattern': self.matched_pattern,
            'expected_outcome': self.expected_outcome,
            'confidence': self.confidence,
            'decision_reason': self.decision_reason
        }


@dataclass
class WeightMigration:
    """权重迁移记录"""
    from_pattern: str
    to_pattern: str
    migrated_weight: float
    reason: str
    timestamp: str

    def to_dict(self) -> dict:
        return {
            'from_pattern': self.from_pattern,
            'to_pattern': self.to_pattern,
            'migrated_weight': self.migrated_weight,
            'reason': self.reason,
            'timestamp': self.timestamp
        }


class StrategyReuser:
    """策略复用层
    
    职责：
    - 决定何时复用历史成功模式
    - 执行策略复用并跟踪效果
    - 管理权重迁移机制
    """
    
    def __init__(
        self,
        storage: PatternStorage,
        matcher: PatternMatcher,
        reuse_probability: float = 0.7,  # 匹配成功时复用的概率
        weight_transfer_rate: float = 0.1,  # 权重转移率
        exploration_rate: float = 0.2       # 探索率（偶尔不复用）
    ):
        """
        Args:
            storage: 模式存储
            matcher: 模式匹配器
            reuse_probability: 匹配成功时复用概率
            weight_transfer_rate: 权重转移率
            exploration_rate: 探索率
        """
        self.storage = storage
        self.matcher = matcher
        self.reuse_probability = reuse_probability
        self.weight_transfer_rate = weight_transfer_rate
        self.exploration_rate = exploration_rate
        
        self.reuse_stats = {
            'total_decisions': 0,
            'reuse_count': 0,
            'exploration_count': 0,
            'success_reuse': 0,
            'failure_reuse': 0,
            'avg_confidence': 0.0
        }
        
        self.weight_migrations: List[WeightMigration] = []
        self.reuse_history: List[ReuseResult] = []
    
    def decide_and_execute(
        self,
        current_state: Dict,
        pattern_type: str = 'task_selection'
    ) -> Tuple[ReuseResult, Optional[str]]:
        """
        决定是否复用策略并执行
        
        Args:
            current_state: 当前状态
            pattern_type: 模式类型
            
        Returns:
            (复用结果, 执行的行动)
        """
        self.reuse_stats['total_decisions'] += 1
        
        # 获取该类型的存储模式
        stored_patterns = self.storage.get_patterns_by_type(pattern_type)
        
        # 查找相似模式
        matches = self.matcher.find_similar_patterns(
            current_state, stored_patterns, max_results=5
        )
        
        # 探索 vs 利用决策
        if random.random() < self.exploration_rate:
            # 探索：不复用，尝试新策略
            result = ReuseResult(
                reused=False,
                strategy=None,
                matched_pattern=None,
                expected_outcome="探索新策略",
                confidence=0.0,
                decision_reason="探索模式：随机尝试新策略"
            )
            self.reuse_stats['exploration_count'] += 1
            self.reuse_history.append(result)
            return result, self._generate_exploration_action(current_state)
        
        # 检查是否有可复用的匹配
        should_reuse, best_match = self.matcher.should_reuse(matches)
        
        if should_reuse and best_match:
            # 高置信度匹配，倾向于复用
            reuse_chance = self.reuse_probability * best_match.confidence
            if random.random() < reuse_chance:
                # 执行复用
                return self._execute_reuse(current_state, best_match, pattern_type)
        
        # 无匹配或低置信度，生成新策略
        result = ReuseResult(
            reused=False,
            strategy=None,
            matched_pattern=None,
            expected_outcome="新策略实验",
            confidence=0.0,
            decision_reason="无匹配模式或置信度过低"
        )
        self.reuse_history.append(result)
        return result, self._generate_new_action(current_state)
    
    def _execute_reuse(
        self,
        current_state: Dict,
        match: MatchResult,
        pattern_type: str
    ) -> Tuple[ReuseResult, str]:
        """执行策略复用"""
        # 获取存储的模式记录
        pattern_record = self.storage.get_pattern(match.pattern_id)
        
        if pattern_record:
            # 更新使用次数
            pattern_record.usage_count += 1
        
        # 根据模式类型生成策略
        strategy = self._derive_strategy(match, current_state)
        
        result = ReuseResult(
            reused=True,
            strategy=strategy,
            matched_pattern=match.pattern_id,
            expected_outcome=f"预期成功率: {match.success_rate:.1%}",
            confidence=match.confidence,
            decision_reason=f"复用模式 {match.pattern_id} (相似度: {match.similarity:.2f}, 成功率: {match.success_rate:.1%})"
        )
        
        self.reuse_stats['reuse_count'] += 1
        self._update_avg_confidence(match.confidence)
        self.reuse_history.append(result)
        
        return result, strategy
    
    def _derive_strategy(self, match: MatchResult, current_state: Dict) -> str:
        """从匹配模式派生策略"""
        if match.pattern_type == 'task_selection':
            task_value = current_state.get('task_value', 0.5)
            if task_value > 0.6:
                return "接受任务：高价值任务"
            elif task_value < 0.4:
                return "拒绝任务：低价值任务"
            else:
                return "评估任务：中等价值需评估"
        
        elif match.pattern_type == 'energy_management':
            energy = current_state.get('energy_level', 50)
            if energy < 30:
                return "能量恢复：优先补充能量"
            elif energy > 70:
                return "能量充沛：可执行高消耗任务"
            else:
                return "能量平衡：维持当前策略"
        
        else:
            return f"执行{match.pattern_type}类型的成功策略"
    
    def _generate_exploration_action(self, state: Dict) -> str:
        """生成探索行动"""
        return f"探索行动：尝试随机选择 (energy={state.get('energy_level', 'N/A')})"
    
    def _generate_new_action(self, state: Dict) -> str:
        """生成新行动"""
        return f"新策略：根据当前状态决策 (task_value={state.get('task_value', 'N/A')})"
    
    def _update_avg_confidence(self, new_confidence: float):
        """更新平均置信度"""
        n = self.reuse_stats['reuse_count']
        old_avg = self.reuse_stats['avg_confidence']
        self.reuse_stats['avg_confidence'] = (old_avg * (n - 1) + new_confidence) / n
    
    def record_outcome(
        self,
        result: ReuseResult,
        success: bool,
        energy_change: float
    ):
        """
        记录复用结果
        
        Args:
            result: 之前的复用结果
            success: 是否成功
            energy_change: 能量变化
        """
        if result.reused and result.matched_pattern:
            # 更新模式记录
            pattern_record = self.storage.get_pattern(result.matched_pattern)
            if pattern_record:
                self.storage._update_record(pattern_record, success, energy_change)
                
                # 检查是否需要权重迁移
                if success and pattern_record.success_rate > 0.7:
                    self._try_weight_migration(pattern_record)
        
        # 更新统计
        if result.reused:
            if success:
                self.reuse_stats['success_reuse'] += 1
            else:
                self.reuse_stats['failure_reuse'] += 1
    
    def _try_weight_migration(self, successful_pattern: PatternRecord):
        """尝试权重迁移到相似模式"""
        # 查找相似的低权重模式
        all_patterns = self.storage.get_patterns_by_type(successful_pattern.pattern_type)
        
        for pattern in all_patterns:
            if pattern.pattern_id != successful_pattern.pattern_id:
                # 计算相似度
                similarity = self.matcher._calculate_similarity(
                    successful_pattern.metadata, pattern
                )
                
                # 如果相似且权重较低，进行迁移
                if similarity > 0.5 and pattern.weight < successful_pattern.weight:
                    migrate_amount = (
                        successful_pattern.weight * self.weight_transfer_rate
                    )
                    migrate_amount = min(migrate_amount, 1 - pattern.weight)
                    
                    if migrate_amount > 0.01:
                        # 执行迁移
                        pattern.weight += migrate_amount
                        successful_pattern.weight -= migrate_amount
                        
                        migration = WeightMigration(
                            from_pattern=successful_pattern.pattern_id,
                            to_pattern=pattern.pattern_id,
                            migrated_weight=migrate_amount,
                            reason=f"成功模式权重迁移到相似模式 (相似度: {similarity:.2f})",
                            timestamp=datetime.now().isoformat()
                        )
                        self.weight_migrations.append(migration)
                        
                        logger.info(
                            f"权重迁移: {successful_pattern.pattern_id[:20]}... -> "
                            f"{pattern.pattern_id[:20]}... (+{migrate_amount:.3f})"
                        )
    
    def get_reuse_rate(self) -> float:
        """获取复用率"""
        total = self.reuse_stats['total_decisions']
        if total == 0:
            return 0.0
        return self.reuse_stats['reuse_count'] / total
    
    def get_success_rate_of_reuse(self) -> float:
        """获取复用的成功率"""
        total_reuse = self.reuse_stats['success_reuse'] + self.reuse_stats['failure_reuse']
        if total_reuse == 0:
            return 0.0
        return self.reuse_stats['success_reuse'] / total_reuse
    
    def get_stats(self) -> Dict:
        """获取统计"""
        return {
            'total_decisions': self.reuse_stats['total_decisions'],
            'reuse_count': self.reuse_stats['reuse_count'],
            'exploration_count': self.reuse_stats['exploration_count'],
            'reuse_rate': self.get_reuse_rate(),
            'success_reuse': self.reuse_stats['success_reuse'],
            'failure_reuse': self.reuse_stats['failure_reuse'],
            'success_rate_of_reuse': self.get_success_rate_of_reuse(),
            'avg_confidence': self.reuse_stats['avg_confidence'],
            'weight_migrations': len(self.weight_migrations),
            'storage_stats': self.storage.get_stats(),
            'matcher_stats': self.matcher.get_stats()
        }
    
    def get_weight_migrations(self) -> List[Dict]:
        """获取权重迁移历史"""
        return [m.to_dict() for m in self.weight_migrations]
    
    def reset(self):
        """重置所有状态"""
        self.reuse_stats = {
            'total_decisions': 0,
            'reuse_count': 0,
            'exploration_count': 0,
            'success_reuse': 0,
            'failure_reuse': 0,
            'avg_confidence': 0.0
        }
        self.weight_migrations.clear()
        self.reuse_history.clear()
        self.matcher.reset_stats()


if __name__ == '__main__':
    # 集成测试
    from pattern_storage import PatternStorage
    from pattern_matcher import PatternMatcher
    
    print("=" * 60)
    print("Evo-Memory 策略复用层测试")
    print("=" * 60)
    
    # 初始化组件
    storage = PatternStorage(max_patterns=30)
    matcher = PatternMatcher(similarity_threshold=0.5, min_success_rate=0.3)
    reuser = StrategyReuser(storage, matcher)
    
    # 预填充一些成功模式
    for i in range(10):
        storage.store_pattern(
            pattern_type='task_selection',
            pattern_features={'task_value': 0.7 + random.uniform(-0.2, 0.2)},
            success=random.random() > 0.3,  # 70%成功率
            energy_gain=random.uniform(2, 8),
            metadata={'task_value': 0.7 + random.uniform(-0.1, 0.1)}
        )
    
    print(f"\n预填充模式数: {len(storage.patterns)}")
    
    # 模拟决策
    print("\n模拟决策过程:")
    for i in range(5):
        state = {
            'task_value': random.uniform(0.3, 0.9),
            'energy_cost': random.uniform(5, 15),
            'energy_level': random.uniform(30, 90)
        }
        
        result, action = reuser.decide_and_execute(state)
        
        print(f"\n  状态: task_value={state['task_value']:.2f}, energy={state['energy_level']:.0f}")
        print(f"  决策: {'复用' if result.reused else '新策略'}")
        print(f"  原因: {result.decision_reason}")
        print(f"  行动: {action}")
        
        # 模拟结果
        success = random.random() > 0.4
        energy_change = random.uniform(-3, 8) if success else random.uniform(-5, 1)
        reuser.record_outcome(result, success, energy_change)
    
    # 统计
    print(f"\n" + "=" * 60)
    print("最终统计")
    print("=" * 60)
    stats = reuser.get_stats()
    print(f"总决策数: {stats['total_decisions']}")
    print(f"复用率: {stats['reuse_rate']:.1%}")
    print(f"复用成功率: {stats['success_rate_of_reuse']:.1%}")
    print(f"平均置信度: {stats['avg_confidence']:.3f}")
    print(f"权重迁移次数: {stats['weight_migrations']}")
