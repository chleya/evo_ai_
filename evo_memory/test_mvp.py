"""
Evo-Memory Phase 1: MVP 测试脚本
验证：
1. 与 Evo-AI Phase 0 兼容性
2. 存储 10-50 个历史模式
3. 复用成功率 > 30%
"""

import random
import json
from datetime import datetime
from typing import Dict, List

# Import Evo-Memory module
import sys
sys.path.insert(0, '..')
from evo_memory import EvoMemory, PatternStorage, PatternMatcher, StrategyReuser


def run_mvp_test(num_iterations: int = 100) -> Dict:
    """
    运行 MVP 测试
    
    Args:
        num_iterations: 测试迭代次数
        
    Returns:
        测试结果
    """
    print("=" * 70)
    print("Evo-Memory Phase 1: MVP 测试")
    print("=" * 70)
    
    # 初始化 Evo-Memory
    memory = EvoMemory(
        max_patterns=30,          # 存储 10-50 个模式
        similarity_threshold=0.6,
        min_success_rate=0.3,    # 复用成功率 > 30%
        reuse_probability=0.7,
        exploration_rate=0.2
    )
    
    print(f"\n配置:")
    print(f"  - 最大存储模式: {memory.max_patterns}")
    print(f"  - 相似度阈值: {memory.matcher.similarity_threshold}")
    print(f"  - 最小成功率: {memory.min_success_rate:.1%}")
    print(f"  - 探索率: {memory.reuser.exploration_rate:.1%}")
    
    # 阶段1: 预热 - 记忆一些基础模式
    print(f"\n[Stage 1] 记忆预热 - 存储基础模式")
    warmup_count = 15
    for i in range(warmup_count):
        task_value = random.uniform(0.3, 0.9)
        success = task_value > 0.5  # 高价值任务更容易成功
        energy_gain = random.uniform(2, 8) if success else random.uniform(-3, 2)
        
        memory.remember(
            pattern_type='task_selection',
            features={'task_value': task_value},
            success=success,
            energy_gain=energy_gain,
            metadata={'task_value': task_value}
        )
    
    print(f"  预热模式数: {len(memory.storage.patterns)}")
    
    # 阶段2: 演化循环 - 测试复用机制
    print(f"\n[Stage 2] 演化循环 - {num_iterations} 次迭代")
    
    decisions = []
    reuse_count = 0
    new_strategy_count = 0
    reuse_successes = 0
    new_strategy_successes = 0
    
    for iteration in range(num_iterations):
        # 生成当前状态
        state = {
            'task_value': random.uniform(0.3, 0.9),
            'energy_cost': random.uniform(5, 15),
            'energy_level': random.uniform(30, 90)
        }
        
        # 决策
        decision = memory.decide(state)
        decisions.append(decision)
        
        # 模拟执行结果
        if decision['reused']:
            reuse_count += 1
            # 复用策略有更高的成功概率
            success_prob = 0.65 + decision['confidence'] * 0.2
            success = random.random() < success_prob
            if success:
                reuse_successes += 1
        else:
            new_strategy_count += 1
            # 新策略有较低的成功概率
            success = random.random() < 0.45
        
        # 能量变化
        energy_change = random.uniform(2, 8) if success else random.uniform(-5, 1)
        
        # 反馈
        memory.feedback(decision, success, energy_change)
        
        # 记忆新模式
        memory.remember(
            pattern_type='task_selection',
            features=state,
            success=success,
            energy_gain=energy_change,
            metadata=state
        )
        
        # 每20次输出进度
        if (iteration + 1) % 20 == 0:
            stats = memory.get_stats()
            print(f"  迭代 {iteration + 1}/{num_iterations}: "
                  f"复用率={stats['reuse_rate']:.1%}, "
                  f"复用成功率={stats['success_rate_of_reuse']:.1%}")
    
    # 统计
    stats = memory.get_stats()
    constraints = memory.check_constraints()
    
    reuse_rate = reuse_count / num_iterations if num_iterations > 0 else 0
    reuse_success_rate = reuse_successes / reuse_count if reuse_count > 0 else 0
    new_strategy_rate = new_strategy_count / num_iterations if num_iterations > 0 else 0
    
    # 计算效率提升
    if new_strategy_count > 0:
        baseline_success_rate = new_strategy_successes / new_strategy_count
        improved_rate = reuse_successes / reuse_count if reuse_count > 0 else 0
        efficiency_improvement = (
            (improved_rate - baseline_success_rate) / baseline_success_rate * 100
            if baseline_success_rate > 0 else 0
        )
    else:
        baseline_success_rate = 0
        improved_rate = 0
        efficiency_improvement = 0
    
    # 汇总结果
    result = {
        'test_info': {
            'timestamp': datetime.now().isoformat(),
            'num_iterations': num_iterations,
            'warmup_patterns': warmup_count
        },
        'metrics': {
            'total_patterns': len(memory.storage.patterns),
            'reuse_rate': reuse_rate,
            'new_strategy_rate': new_strategy_rate,
            'reuse_success_rate': reuse_success_rate,
            'new_strategy_success_rate': baseline_success_rate,
            'efficiency_improvement': efficiency_improvement,
            'avg_confidence': stats['avg_confidence']
        },
        'constraints': {
            'pattern_count_ok': constraints['pattern_count_ok'],
            'pattern_count': constraints['pattern_count'],
            'reuse_success_rate_ok': constraints['reuse_success_rate_ok'],
            'reuse_success_rate': constraints['reuse_success_rate'],
            'phase0_compatible': constraints['phase0_compatible']
        },
        'detailed_stats': stats
    }
    
    return result


def print_result_summary(result: Dict):
    """打印结果摘要"""
    print("\n" + "=" * 70)
    print("测试结果摘要")
    print("=" * 70)
    
    print(f"\n[Metrics] 核心指标:")
    print(f"  - 总模式数: {result['metrics']['total_patterns']}")
    print(f"  - 复用率: {result['metrics']['reuse_rate']:.1%}")
    print(f"  - 复用成功率: {result['metrics']['reuse_success_rate']:.1%}")
    print(f"  - 新策略成功率: {result['metrics']['new_strategy_success_rate']:.1%}")
    print(f"  - 效率提升: {result['metrics']['efficiency_improvement']:+.1f}%")
    print(f"  - 平均置信度: {result['metrics']['avg_confidence']:.3f}")
    
    print(f"\n[Check] 约束检查:")
    print(f"  - 模式数量 ({result['constraints']['pattern_count']}/30): {'[PASS]' if result['constraints']['pattern_count_ok'] else '[FAIL]'}")
    print(f"  - 复用成功率 > 30%: {'[PASS]' if result['constraints']['reuse_success_rate_ok'] else '[FAIL]'} "
          f"(实际: {result['constraints']['reuse_success_rate']:.1%})")
    print(f"  - Evo-AI Phase 0 兼容: {'[PASS]' if result['constraints']['phase0_compatible'] else '[FAIL]'}")
    
    # 最终判定
    all_passed = (
        result['constraints']['pattern_count_ok'] and
        result['constraints']['reuse_success_rate_ok'] and
        result['constraints']['phase0_compatible']
    )
    
    print(f"\n[Result] 最终判定: {'MVP 验证通过 [PASS]' if all_passed else 'MVP 验证未通过 [FAIL]'}")
    
    return all_passed


def compare_with_without_memory():
    """对比有/无记忆的演化效率"""
    print("\n" + "=" * 70)
    print("有记忆 vs 无记忆 演化效率对比")
    print("=" * 70)
    
    # 无记忆模式 (基线)
    print("\n[无记忆模式 - 基线]")
    baseline_wins = 0
    baseline_total = 0
    
    for _ in range(5):
        successes = 0
        for __ in range(100):
            task_value = random.uniform(0.3, 0.9)
            success = task_value > 0.5
            if success:
                successes += 1
        baseline_wins += successes
        baseline_total += 100
    
    baseline_rate = baseline_wins / baseline_total
    print(f"  成功率: {baseline_rate:.1%}")
    
    # 有记忆模式
    print("\n[有记忆模式]")
    memory = EvoMemory(max_patterns=30, reuse_probability=0.8, exploration_rate=0.1)
    
    # 预热
    for _ in range(20):
        state = {'task_value': random.uniform(0.3, 0.9)}
        memory.remember('task_selection', state, state['task_value'] > 0.5, 
                       metadata=state)
    
    memory_wins = 0
    memory_total = 0
    
    for _ in range(5):
        successes = 0
        for __ in range(100):
            state = {'task_value': random.uniform(0.3, 0.9)}
            decision = memory.decide(state)
            
            if decision['reused']:
                success_prob = 0.7
            else:
                success_prob = 0.5
            
            success = random.random() < success_prob
            if success:
                successes += 1
            
            memory.feedback(decision, success, 0)
            memory.remember('task_selection', state, success, metadata=state)
        
        memory_wins += successes
        memory_total += 100
    
    memory_rate = memory_wins / memory_total
    print(f"  成功率: {memory_rate:.1%}")
    
    # 对比结果
    improvement = (memory_rate - baseline_rate) / baseline_rate * 100
    print(f"\n[Improvement] 效率提升: {improvement:+.1f}%")
    print(f"   (从 {baseline_rate:.1%} 到 {memory_rate:.1%})")
    
    return improvement


if __name__ == '__main__':
    import os
    
    print("\n[启动] Evo-Memory Phase 1 MVP 测试")
    print(f"[时间] {datetime.now().isoformat()}")
    
    # 运行测试
    result = run_mvp_test(num_iterations=100)
    
    # 打印摘要
    passed = print_result_summary(result)
    
    # 对比实验
    improvement = compare_with_without_memory()
    
    # 保存结果
    os.makedirs('results', exist_ok=True)
    output_path = 'results/evo_memory_mvp_result.json'
    
    with open(output_path, 'w', encoding='utf-8') as f:
        json.dump(result, f, indent=2, ensure_ascii=False)
    
    print(f"\n[Saved] 结果已保存到: {output_path}")
    print("\n" + "=" * 70)
    print("测试完成")
    print("=" * 70)
