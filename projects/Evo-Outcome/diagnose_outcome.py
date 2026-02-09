"""
Evo-Outcome 诊断脚本
目标：明确当前失败原因
"""

import sys
sys.path.insert(0, 'F:/skill/projects/Evo-Outcome')

import json
from datetime import datetime, timedelta
from collections import defaultdict
import random

# 模拟当前的outcome数据
# 基于evo_outcome_result.json: 5成功, 3失败

class MockOutcome:
    def __init__(self, task_id, task_name, status, factors, error=None):
        self.task_id = task_id
        self.task_name = task_name
        self.status = status
        self.factors = factors
        self.error = error
        self.timestamp = datetime.now()
        self.duration_ms = random.uniform(100, 5000)
        self.context = {"strategy": random.choice(["fast", "standard", "robust"])}

class OutcomeStatus:
    SUCCESS = "success"
    FAILURE = "failure"
    PARTIAL = "partial"

# 创建模拟数据
outcomes = []

# 成功案例 (5个)
success_factors = [
    {"proper_validation": True, "cached_data": True, "input_valid": True},
    {"error_handling": True, "retry_success": True, "input_valid": True},
    {"type_check": True, "value_check": True, "cached_data": True},
    {"network_retry": True, "timeout_handled": True, "input_valid": True},
    {"validation_passed": True, "cache_hit": True, "input_valid": True},
]

for i, factors in enumerate(success_factors):
    outcomes.append(MockOutcome(
        task_id=f"task_{i+1:03d}",
        task_name="data_processing",
        status=OutcomeStatus.SUCCESS,
        factors=factors
    ))

# 失败案例 (3个)
failure_factors = [
    {"network_issue": True, "timeout": True, "input_valid": True},
    {"memory_limit": True, "data_too_large": True, "retry_needed": True},
    {"type_mismatch": True, "value_invalid": True, "input_valid": False},
]

for i, factors in enumerate(failure_factors):
    error = None
    if "network" in str(factors):
        error = "Connection timeout"
    elif "memory" in str(factors):
        error = "Memory limit exceeded"
    else:
        error = "Type mismatch error"
    
    outcomes.append(MockOutcome(
        task_id=f"task_{i+6:03d}",
        task_name="data_processing",
        status=OutcomeStatus.FAILURE,
        factors=factors,
        error=error
    ))


def analyze_outcomes(outcomes):
    """分析outcome数据"""
    
    print("=" * 70)
    print("Evo-Outcome 诊断分析")
    print("=" * 70)
    
    # 基本统计
    total = len(outcomes)
    success = [o for o in outcomes if o.status == OutcomeStatus.SUCCESS]
    failure = [o for o in outcomes if o.status == OutcomeStatus.FAILURE]
    
    print(f"\n[基本统计]")
    print(f"  总数: {total}")
    print(f"  成功: {len(success)} ({len(success)/total*100:.1f}%)")
    print(f"  失败: {len(failure)} ({len(failure)/total*100:.1f}%)")
    
    # 因素分析
    print(f"\n[因素分析]")
    
    success_factor_counts = defaultdict(int)
    failure_factor_counts = defaultdict(int)
    
    for o in success:
        for f in o.factors:
            if o.factors[f]:
                success_factor_counts[f] += 1
    
    for o in failure:
        for f in o.factors:
            if o.factors[f]:
                failure_factor_counts[f] += 1
    
    print(f"\n  成功相关因素 (Top 5):")
    for factor, count in sorted(success_factor_counts.items(), key=lambda x: -x[1])[:5]:
        print(f"    {factor}: {count}次 ({count/len(success)*100:.0f}%)")
    
    print(f"\n  失败相关因素 (Top 5):")
    for factor, count in sorted(failure_factor_counts.items(), key=lambda x: -x[1])[:5]:
        print(f"    {factor}: {count}次 ({count/len(failure)*100:.0f}%)")
    
    # 错误类型分析
    print(f"\n[错误类型分析]")
    error_counts = defaultdict(int)
    for o in failure:
        if o.error:
            error_counts[o.error] += 1
    
    for error, count in error_counts.items():
        print(f"    {error}: {count}次")
    
    # 策略分析
    print(f"\n[策略分析]")
    strategy_stats = defaultdict(lambda: {"success": 0, "failure": 0})
    
    for o in outcomes:
        strategy = o.context.get("strategy", "unknown")
        if o.status == OutcomeStatus.SUCCESS:
            strategy_stats[strategy]["success"] += 1
        else:
            strategy_stats[strategy]["failure"] += 1
    
    for strategy, stats in strategy_stats.items():
        total_s = stats["success"] + stats["failure"]
        rate = stats["success"] / total_s if total_s > 0 else 0
        print(f"    {strategy}: {stats['success']}/{total_s} = {rate:.0%}")
    
    # 关键发现
    print(f"\n" + "=" * 70)
    print("关键发现")
    print("=" * 70)
    
    # 找到影响最大的因素
    all_factors = set(success_factor_counts.keys()) | set(failure_factor_counts.keys())
    
    factor_impact = []
    for f in all_factors:
        s_count = success_factor_counts.get(f, 0)
        f_count = failure_factor_counts.get(f, 0)
        total = s_count + f_count
        if total > 0:
            s_rate = s_count / total
            impact = abs(s_rate - 0.5) * 2  # 0-1, 越高影响越大
            factor_impact.append((f, s_rate, impact))
    
    # 按影响排序
    factor_impact.sort(key=lambda x: -x[2])
    
    print(f"\n  因素影响力排名:")
    for i, (f, rate, impact) in enumerate(factor_impact[:5], 1):
        direction = "正向" if rate > 0.5 else "负向"
        print(f"    {i}. {f}: {rate:.0%}成功 ({direction}, impact={impact:.2f})")
    
    # 建议
    print(f"\n" + "=" * 70)
    print("修复建议")
    print("=" * 70)
    
    # 基于分析给出建议
    suggestions = []
    
    # 检查是否有高影响力负向因素
    negative_factors = [f for f, rate, _ in factor_impact if rate < 0.5]
    if negative_factors:
        suggestions.append(f"避免/修复负向因素: {', '.join(negative_factors[:3])}")
    
    # 检查是否有高影响力正向因素
    positive_factors = [f for f, rate, _ in factor_impact if rate > 0.5]
    if positive_factors:
        suggestions.append(f"强化正向因素: {', '.join(positive_factors[:3])}")
    
    # 检查错误类型
    if error_counts:
        top_error = max(error_counts.items(), key=lambda x: x[1])[0]
        suggestions.append(f"处理主要错误: {top_error}")
    
    for i, s in enumerate(suggestions, 1):
        print(f"  {i}. {s}")
    
    return {
        "total": total,
        "success_rate": len(success) / total,
        "factor_impact": factor_impact[:5],
        "suggestions": suggestions,
        "strategy_stats": dict(strategy_stats)
    }


if __name__ == "__main__":
    result = analyze_outcomes(outcomes)
    
    print(f"\n" + "=" * 70)
    print("诊断完成")
    print("=" * 70)
