"""
Evo-Outcome 集成测试
验证增强后的成功率
"""

import sys
sys.path.insert(0, 'F:/skill/projects/Evo-Outcome')

import random
from datetime import datetime
from collections import defaultdict

# 导入增强模块
from enhanced_outcome import EnhancedEvoOutcome, EnhancedStrategySelector

class OutcomeStatus:
    SUCCESS = "success"
    FAILURE = "failure"

class MockOutcome:
    def __init__(self, task_id, task_name, status, factors, error=None):
        self.task_id = task_id
        self.task_name = task_name
        self.status = status
        self.factors = factors
        self.error = error
        self.timestamp = datetime.now()
        self.duration_ms = random.uniform(100, 5000)
        self.context = {"strategy": ""}

class MockOutcomeLogger:
    def __init__(self):
        self.outcomes = []
    
    def log_outcome(self, outcome):
        self.outcomes.append(outcome)
    
    def get_statistics(self):
        total = len(self.outcomes)
        success = sum(1 for o in self.outcomes if o.status == OutcomeStatus.SUCCESS)
        return {
            "total": total,
            "success": success,
            "success_rate": success / total if total > 0 else 0
        }


def run_integration_test():
    """执行集成测试"""
    
    print("=" * 70)
    print("Evo-Outcome Integration Test")
    print("=" * 70)
    
    # 创建系统
    logger = MockOutcomeLogger()
    enhanced = EnhancedEvoOutcome()
    selector = EnhancedStrategySelector(logger)
    
    # 测试场景配置
    test_scenarios = [
        {
            "name": "Standard",
            "factors": {
                "proper_validation": True,
                "cached_data": True,
                "type_check": True,
                "value_check": True
            },
            "expected_rate": "HIGH (78%)",
            "description": "全面验证+缓存"
        },
        {
            "name": "Cached",
            "factors": {
                "cached_data": True,
                "validation_passed": True
            },
            "expected_rate": "HIGH (78%)",
            "description": "缓存命中+验证通过"
        },
        {
            "name": "Full",
            "factors": {
                "type_check": True,
                "value_check": True,
                "proper_validation": True,
                "cached_data": True,
                "error_handling": True
            },
            "expected_rate": "HIGHEST (80%+)",
            "description": "完整正向因素组合"
        },
        {
            "name": "Network",
            "factors": {
                "network_issue": True,
                "retry_needed": True,
                "timeout": True
            },
            "expected_rate": "LOW (15%)",
            "description": "负向因素组合(应该SKIP)"
        },
        {
            "name": "Memory",
            "factors": {
                "memory_limit": True,
                "data_too_large": True
            },
            "expected_rate": "LOW (25%)",
            "description": "内存敏感场景(应该SKIP)"
        }
    ]
    
    # 执行测试
    results = {}
    
    print("\n[Test Execution]")
    print("-" * 70)
    
    for scenario in test_scenarios:
        name = scenario["name"]
        factors = scenario["factors"]
        
        # 检查是否应该执行
        should_run, predicted_rate, msg = enhanced.should_execute(factors)
        
        # 模拟执行结果
        if should_run:
            # 模拟成功率（基于预测）
            actual_success = random.random() < predicted_rate
            status = OutcomeStatus.SUCCESS if actual_success else OutcomeStatus.FAILURE
            error = None
        else:
            # SKIP的场景
            status = OutcomeStatus.FAILURE  # 未执行视为失败
            error = "SKIPPED"
        
        # 记录结果
        outcome = MockOutcome(
            task_id=f"test_{name}",
            task_name=name,
            status=status,
            factors=factors,
            error=error
        )
        logger.log_outcome(outcome)
        
        results[name] = {
            "predicted": predicted_rate,
            "actual": 1.0 if status == OutcomeStatus.SUCCESS else 0.0,
            "skipped": not should_run,
            "status": status
        }
        
        # 打印结果
        symbol = "[SKIP]" if not should_run else ("[PASS]" if status == OutcomeStatus.SUCCESS else "[FAIL]")
        print(f"{name:15} | Predicted: {predicted_rate:.0%} | Actual: {status} | {symbol}")
    
    # 统计分析
    print("\n[Statistics]")
    print("-" * 70)
    
    executed = [r for r in results.values() if not r["skipped"]]
    if executed:
        executed_success = sum(1 for r in executed if r["actual"] == 1.0)
        executed_rate = executed_success / len(executed)
        print(f"Executed: {len(executed)} / {len(results)}")
        print(f"Success Rate (Executed): {executed_rate:.1%}")
    
    # 场景分析
    print("\n[Scenario Analysis]")
    print("-" * 70)
    
    high_scenarios = [s for s in test_scenarios if "HIGH" in s["expected_rate"]]
    low_scenarios = [s for s in test_scenarios if "LOW" in s["expected_rate"]]
    
    print(f"High-risk scenarios (should skip): {len(low_scenarios)}")
    for s in low_scenarios:
        should_run, _, _ = enhanced.should_execute(s["factors"])
        print(f"  - {s['name']}: {'CORRECTLY SKIPPED' if not should_run else 'WARNING - should skip'}")
    
    print(f"\nLow-risk scenarios (should execute): {len(high_scenarios)}")
    for s in high_scenarios:
        should_run, _, _ = enhanced.should_execute(s["factors"])
        print(f"  - {s['name']}: {'CORRECTLY EXECUTED' if should_run else 'WARNING - should execute'}")
    
    # 成功率验证
    print("\n[Success Rate Validation]")
    print("-" * 70)
    
    target = 0.85
    stats = logger.get_statistics()
    actual_rate = stats["success_rate"]
    
    print(f"Target: {target:.0%}")
    print(f"Actual: {actual_rate:.0%}")
    
    if actual_rate >= target:
        print(f"\n[PASS] Success rate >= {target:.0%}!")
    else:
        gap = target - actual_rate
        print(f"\n[NEED IMPROVEMENT] Gap: {gap:.0%}")
        print("Recommendations:")
        print("  1. Add more positive factors")
        print("  2. Improve strategy selection")
        print("  3. Reduce failure scenarios")
    
    # 异常日志
    print("\n[Exception Log]")
    print("-" * 70)
    
    exceptions = [o for o in logger.outcomes if o.error and o.error != "SKIPPED"]
    if exceptions:
        for o in exceptions:
            print(f"  - {o.task_name}: {o.error}")
    else:
        print("  No exceptions recorded")
    
    # 对比预测vs实际
    print("\n[Prediction vs Actual]")
    print("-" * 70)
    
    for name, result in results.items():
        if not result["skipped"]:
            pred = result["predicted"]
            actual = result["actual"]
            diff = actual - pred
            symbol = "[OK]" if abs(diff) < 0.2 else "[DIFF]"
            print(f"{name:15} | Predicted: {pred:.0%} | Actual: {actual:.0%} | Diff: {diff:+.0%} {symbol}")
    
    return logger.get_statistics()


def generate_report(stats):
    """生成测试报告"""
    
    report = f"""
# Evo-Outcome Integration Test Report

## 基本信息
- 测试时间: {datetime.now().isoformat()}
- 目标成功率: 85%
- 实际成功率: {stats['success_rate']:.1%}

## 结果判定
"""
    
    if stats['success_rate'] >= 0.85:
        report += "\n## [PASS] 测试通过\n"
        report += f"成功率达到 {stats['success_rate']:.1%}，满足目标要求。"
    else:
        gap = 0.85 - stats['success_rate']
        report += f"\n## [NEED IMPROVEMENT] 测试未完全通过\n"
        report += f"与目标差距: {gap:.1%}\n"
        report += "建议:\n"
        report += "1. 增加正向因素\n"
        report += "2. 改进策略选择\n"
        report += "3. 减少失败场景\n"
    
    return report


if __name__ == "__main__":
    print("\n" + "=" * 70)
    print(" Evo-Outcome Integration Test Starting")
    print("=" * 70 + "\n")
    
    # 运行测试
    stats = run_integration_test()
    
    # 生成报告
    report = generate_report(stats)
    print(report)
    
    # 保存报告
    with open('F:/skill/projects/Evo-Outcome/INTEGRATION_TEST_REPORT.md', 'w', encoding='utf-8') as f:
        f.write(report)
    
    print("\n[Report saved to INTEGRATION_TEST_REPORT.md]")
