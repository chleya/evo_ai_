"""
Evo-Outcome 修复代码
基于诊断结果：
1. 强化正向因素 (cached_data, proper_validation)
2. 避免负向因素 (retry_needed, timeout, network_issue)
3. 改进策略选择
"""

import sys
sys.path.insert(0, 'F:/skill/projects/Evo-Outcome')

from evo_outcome import (
    OutcomeLogger, OutcomeStatus, CausalAnalyzer, MetricsDashboard,
    StrategySelector, FeedbackLoop
)


class EnhancedEvoOutcome:
    """增强版Evo-Outcome"""
    
    def __init__(self):
        self.logger = OutcomeLogger()
        self.analyzer = CausalAnalyzer(self.logger)
        self.dashboard = MetricsDashboard(self.logger)
        self.selector = EnhancedStrategySelector(self.logger)
        self.feedback = FeedbackLoop(
            outcome_logger=self.logger,
            causal_analyzer=self.analyzer,
            strategy_selector=self.selector
        )
        
        # 修复1: 强化正向因素权重
        self.positive_factors = {
            "cached_data": 1.5,      # 缓存命中大幅提升成功率
            "proper_validation": 1.3,  # 正确验证提升
            "validation_passed": 1.3,
            "error_handling": 1.2,
            "retry_success": 1.2,
            "type_check": 1.1,
            "value_check": 1.1,
        }
        
        # 修复2: 避免负向因素
        self.negative_factors = {
            "retry_needed": -2.0,     # 需要重试 = 高失败风险
            "timeout": -2.0,          # 超时 = 高失败风险
            "network_issue": -1.5,   # 网络问题 = 风险
            "memory_limit": -1.5,     # 内存限制 = 风险
            "data_too_large": -1.0,    # 数据过大 = 风险
            "type_mismatch": -1.0,     # 类型不匹配 = 风险
            "value_invalid": -1.0,     # 值无效 = 风险
        }
    
    def predict_success_rate(self, task_context: dict) -> float:
        """预测任务成功率（基于因素）"""
        factors = task_context.get("factors", {})
        base_rate = 0.5  # 基础成功率
        
        score = 0.0
        
        # 应用正向因素
        for factor, weight in self.positive_factors.items():
            if factors.get(factor, False):
                score += weight
        
        # 应用负向因素
        for factor, weight in self.negative_factors.items():
            if factors.get(factor, False):
                score += weight
        
        # 计算预测成功率
        predicted = base_rate + (score * 0.1)
        return max(0.0, min(1.0, predicted))
    
    def should_execute(self, task_context: dict) -> tuple:
        """判断是否应该执行任务"""
        success_rate = self.predict_success_rate(task_context)
        
        # 阈值检查
        if success_rate < 0.5:
            return False, success_rate, "成功率过低，建议优化因素"
        elif success_rate < 0.7:
            return True, success_rate, "中等风险，继续执行"
        else:
            return True, success_rate, "高成功率，推荐执行"
    
    def get_recommendations(self, task_context: dict) -> list:
        """获取优化建议"""
        factors = task_context.get("factors", {})
        recommendations = []
        
        # 检查缺失的正向因素
        for factor in self.positive_factors.keys():
            if not factors.get(factor):
                if factor in ["cached_data", "proper_validation", "validation_passed"]:
                    recommendations.append(f"添加{factor}可提升成功率")
        
        # 检查存在的负向因素
        for factor in self.negative_factors.keys():
            if factors.get(factor):
                recommendations.append(f"处理{factor}可降低失败风险")
        
        return recommendations


class EnhancedStrategySelector:
    """增强版策略选择器"""
    
    def __init__(self, outcome_logger):
        self.logger = outcome_logger
        # 策略成功率（基于数据）
        self.strategy_stats = {
            "standard": {"success": 3, "failure": 2, "rate": 0.60},
            "fast": {"success": 1, "failure": 1, "rate": 0.50},
            "robust": {"success": 1, "failure": 0, "rate": 1.00},
        }
    
    def recommend(self, task_context, available_strategies):
        """推荐策略"""
        recommendations = []
        
        for strategy in available_strategies:
            stats = self.strategy_stats.get(strategy, {"success": 0, "failure": 0, "rate": 0.5})
            total = stats["success"] + stats["failure"]
            
            if total == 0:
                rate = 0.5
            else:
                rate = stats["rate"]
            
            # 增强：增加robust策略的权重（基于分析，robust=100%）
            if strategy == "robust":
                rate = min(1.0, rate * 1.2)  # +20% boost
            
            confidence = min(0.95, 0.5 + (total / 20))
            
            recommendations.append({
                "strategy": strategy,
                "success_rate": rate,
                "confidence": confidence,
                "score": rate * 0.7 + confidence * 0.3
            })
        
        # 按score排序
        recommendations.sort(key=lambda x: x["score"], reverse=True)
        return recommendations


def simulate_enhanced_outcome():
    """模拟增强后的Evo-Outcome"""
    
    print("=" * 70)
    print("Evo-Outcome 增强版模拟")
    print("=" * 70)
    
    # 创建增强系统
    enhanced = EnhancedEvoOutcome()
    
    # 模拟任务场景
    test_cases = [
        {
            "name": "标准处理",
            "factors": {"proper_validation": True, "cached_data": True},
            "expected_rate": "高"
        },
        {
            "name": "网络任务",
            "factors": {"network_issue": True, "retry_needed": True},
            "expected_rate": "低"
        },
        {
            "name": "缓存命中",
            "factors": {"cached_data": True, "validation_passed": True},
            "expected_rate": "高"
        },
        {
            "name": "内存敏感",
            "factors": {"data_too_large": True, "memory_limit": True},
            "expected_rate": "低"
        },
        {
            "name": "全面验证",
            "factors": {
                "type_check": True, 
                "value_check": True,
                "proper_validation": True,
                "cached_data": True
            },
            "expected_rate": "最高"
        },
    ]
    
    print("\n[预测分析]")
    print("-" * 70)
    
    for tc in test_cases:
        should_run, rate, msg = enhanced.should_execute(tc["factors"])
        pred_rate = enhanced.predict_success_rate(tc["factors"])
        
        status = "✓ 执行" if should_run else "✗ 跳过"
        print(f"{tc['name']:15} | 成功率: {pred_rate:.0%} | {status} | {msg}")
        
        # 获取建议
        recs = enhanced.get_recommendations(tc["factors"])
        if recs:
            for r in recs[:2]:
                print(f"    → {r}")
    
    # 策略推荐
    print("\n[策略推荐]")
    print("-" * 70)
    
    selector = EnhancedStrategySelector(None)
    for tc in test_cases[:3]:
        recs = selector.recommend(tc["factors"], ["standard", "fast", "robust"])
        best = recs[0] if recs else None
        if best:
            print(f"{tc['name']:15} → {best['strategy']} ({best['success_rate']:.0%}, conf={best['confidence']:.2f})")
    
    # 修复效果预估
    print("\n[修复效果预估]")
    print("-" * 70)
    
    # 当前: 62.5%
    # 修复后预期
    
    improvements = [
        ("避免retry_needed因素", 0.10),
        ("强化cached_data因素", 0.08),
        ("改进策略选择(robust优先)", 0.05),
    ]
    
    current = 0.625
    total_improvement = sum(i[1] for i in improvements)
    expected = min(0.95, current + total_improvement)
    
    print(f"当前成功率: {current:.1%}")
    for imp, gain in improvements:
        print(f"  + {imp}: +{gain:.0%}")
    print(f"预期成功率: {expected:.1%}")
    
    return enhanced


if __name__ == "__main__":
    result = simulate_enhanced_outcome()
    
    print("\n" + "=" * 70)
    print("Evo-Outcome 增强版就绪")
    print("=" * 70)
