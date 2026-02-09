#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Evo-Memory 探索率调优测试
用于验证探索率参数对记忆对比性能的影响
"""

import json
import random
from typing import Dict, List, Tuple
from dataclasses import dataclass
import sys
sys.path.insert(0, 'F:/skill/evo-memory')

from phase1.pattern_library import PatternLibrary, EvoPattern
from phase2.evo_network import EvoNetwork, EvoCell


@dataclass
class TestResult:
    """测试结果"""
    exploration_rate: float
    match_success_rate: float
    avg_fitness: float
    unique_patterns_found: int
    convergence_speed: float


class MemoryMatcher:
    """带探索率的记忆匹配器"""
    
    def __init__(self, exploration_rate: float = 0.1, library: PatternLibrary = None):
        self.exploration_rate = exploration_rate  # 探索率 (epsilon)
        self.library = library or PatternLibrary(max_size=50)
        self.exploration_count = 0
        self.exploitation_count = 0
        self.total_attempts = 0
        self.history: List[Dict] = []
    
    def match_with_exploration(self, task_type: str, new_pattern: Dict) -> Tuple[bool, float]:
        """
        带探索-利用平衡的记忆匹配
        
        Args:
            task_type: 任务类型
            new_pattern: 新模式特征
            
        Returns:
            (是否匹配成功, 匹配分数)
        """
        self.total_attempts += 1
        
        # ε-greedy 决策
        if random.random() < self.exploration_rate:
            # 探索：随机选择一个模式或创建新模式
            self.exploration_count += 1
            return self._explore(task_type, new_pattern)
        else:
            # 利用：选择最佳匹配模式
            self.exploitation_count += 1
            return self._exploit(task_type, new_pattern)
    
    def _explore(self, task_type: str, new_pattern: Dict) -> Tuple[bool, float]:
        """探索策略：尝试新模式或随机模式"""
        # 30% 概率创建新模式，70% 概率尝试随机已有模式
        if random.random() < 0.3:
            # 创建新模式
            pattern = EvoPattern.create(
                task_type=task_type,
                fitness=0.5,  # 新模式初始适应度
                genotype=new_pattern,
                phenotype={"accuracy": 0.5}
            )
            self.library.add(pattern)
            self.history.append({
                "action": "create_new",
                "task_type": task_type,
                "fitness": 0.5
            })
            return (False, 0.5)  # 新模式未经验证
        else:
            # 随机选择一个已有模式
            existing = self.library.query(task_type, top_k=10)
            if existing:
                selected = random.choice(existing)
                # 评估匹配质量
                score = self._calculate_match_score(selected, new_pattern)
                self.history.append({
                    "action": "explore_existing",
                    "pattern_id": selected.id,
                    "score": score
                })
                return (score > 0.7, score)
            return (False, 0.0)
    
    def _exploit(self, task_type: str, new_pattern: Dict) -> Tuple[bool, float]:
        """利用策略：选择最佳匹配模式"""
        best_matches = self.library.query(task_type, top_k=1)
        if best_matches:
            best = best_matches[0]
            score = self._calculate_match_score(best, new_pattern)
            self.history.append({
                "action": "exploit_best",
                "pattern_id": best.id,
                "score": score
            })
            return (score > 0.7, score)
        return (False, 0.0)
    
    def _calculate_match_score(self, pattern: EvoPattern, new_pattern: Dict) -> float:
        """计算匹配分数"""
        if not pattern.genotype:
            return 0.0
        
        # 简单的相似度计算
        matches = 0
        total = len(pattern.genotype)
        for key, value in pattern.genotype.items():
            if key in new_pattern:
                if abs(value - new_pattern[key]) < 0.2:
                    matches += 1
        
        return matches / max(1, total)
    
    def update_fitness(self, pattern_id: str, fitness: float):
        """更新模式适应度"""
        # 在实际实现中更新模式库
        pass
    
    def get_stats(self) -> Dict:
        """获取统计信息"""
        total = max(1, self.total_attempts)
        return {
            "exploration_rate": self.exploration_rate,
            "exploration_ratio": self.exploration_count / total,
            "exploitation_ratio": self.exploitation_count / total,
            "total_attempts": self.total_attempts,
            "unique_patterns": len(self.library.patterns)
        }


def run_benchmark(exploration_rate: float, iterations: int = 100) -> TestResult:
    """运行基准测试"""
    library = PatternLibrary(max_size=50)
    matcher = MemoryMatcher(exploration_rate=exploration_rate, library=library)
    
    # 初始化一些基础模式
    for i in range(20):
        pattern = EvoPattern.create(
            task_type="pattern_match",
            fitness=0.6 + i * 0.02,
            genotype={"feature": i * 0.1, "weight": random.random()},
            phenotype={"accuracy": 0.7 + i * 0.01}
        )
        library.add(pattern)
    
    successful_matches = 0
    total_matches = 0
    fitness_scores = []
    unique_patterns = set()
    
    for i in range(iterations):
        # 模拟记忆对比任务
        new_pattern = {
            "feature": random.random() * 2,
            "weight": random.random()
        }
        
        success, score = matcher.match_with_exploration("pattern_match", new_pattern)
        
        if success:
            successful_matches += 1
            fitness_scores.append(score)
        
        total_matches += 1
        
        # 记录探索到的唯一模式
        for entry in matcher.history[-1:]:
            if entry["action"] == "create_new":
                unique_patterns.add(entry.get("task_type", ""))
    
    success_rate = successful_matches / max(1, total_matches)
    avg_fitness = sum(fitness_scores) / max(1, len(fitness_scores))
    
    return TestResult(
        exploration_rate=exploration_rate,
        match_success_rate=success_rate,
        avg_fitness=avg_fitness,
        unique_patterns_found=len(unique_patterns),
        convergence_speed=success_rate  # 简化的收敛速度指标
    )


def tune_exploration_rate() -> Dict:
    """探索率调优测试"""
    print("=" * 60)
    print("Evo-Memory 探索率调优测试")
    print("=" * 60)
    
    # 测试不同的探索率
    exploration_rates = [0.0, 0.05, 0.1, 0.15, 0.2, 0.25, 0.3, 0.4, 0.5]
    results = []
    
    print(f"\n{'探索率':<12} {'匹配成功率':<15} {'平均适应度':<15} {'唯一模式数':<12} {'收敛速度':<12}")
    print("-" * 66)
    
    for rate in exploration_rates:
        result = run_benchmark(rate, iterations=100)
        results.append(result)
        print(f"{rate:<12.2f} {result.match_success_rate:<15.2%} {result.avg_fitness:<15.4f} "
              f"{result.unique_patterns_found:<12} {result.convergence_speed:<12.2%}")
    
    # 找到最佳探索率
    best_result = max(results, key=lambda r: r.match_success_rate)
    
    print("\n" + "=" * 60)
    print(f"最佳探索率: {best_result.exploration_rate}")
    print(f"最佳匹配成功率: {best_result.match_success_rate:.2%}")
    print(f"恢复 14.5% 损失后的目标: >85%")
    print("=" * 60)
    
    return {
        "best_exploration_rate": best_result.exploration_rate,
        "best_success_rate": best_result.match_success_rate,
        "all_results": [
            {
                "exploration_rate": r.exploration_rate,
                "match_success_rate": r.match_success_rate,
                "avg_fitness": r.avg_fitness,
                "unique_patterns": r.unique_patterns_found
            }
            for r in results
        ]
    }


def analyze_current_issue():
    """分析当前问题"""
    print("\n" + "=" * 60)
    print("问题分析: 探索率不足导致的性能下降")
    print("=" * 60)
    
    # 当前实现的问题
    issues = [
        {
            "问题": "Pure Exploitation",
            "影响": "缺乏探索机制，过早收敛到局部最优",
            "当前行为": "100% 利用已有模式",
            "期望行为": "ε-greedy 策略 (如 10-20% 探索)"
        },
        {
            "问题": "保留策略过严格",
            "影响": "Phase1 保留 80%，Phase2 保留 70%",
            "当前行为": "淘汰低分模式",
            "期望行为": "保留更多候选模式用于探索"
        },
        {
            "问题": "无记忆对比探索",
            "影响": "记忆对比时缺乏新模式探索",
            "当前行为": "仅选择最佳匹配",
            "期望行为": "有概率尝试新模式组合"
        }
    ]
    
    for issue in issues:
        print(f"\n【{issue['问题']}】")
        print(f"  影响: {issue['影响']}")
        print(f"  当前行为: {issue['当前行为']}")
        print(f"  期望行为: {issue['期望行为']}")
    
    return issues


def generate_fix():
    """生成修复方案"""
    print("\n" + "=" * 60)
    print("修复方案")
    print("=" * 60)
    
    fixes = [
        {
            "修复项": "添加探索率参数 (ε-greedy)",
            "实现位置": "MemoryMatcher.match_with_exploration()",
            "推荐值": "0.1 - 0.2",
            "预期效果": "提升 10-15% 匹配成功率"
        },
        {
            "修复项": "增加模式库多样性",
            "实现位置": "PatternLibrary.add()",
            "推荐值": "保留策略从 80% 提升到 85%",
            "预期效果": "保留更多候选模式"
        },
        {
            "修复项": "添加随机探索机制",
            "实现位置": "EvoNetwork.collective_decision()",
            "推荐值": "5-10% 概率随机选择",
            "预期效果": "避免过早收敛"
        },
        {
            "修复项": "探索奖励机制",
            "实现位置": "MemoryMatcher._explore()",
            "推荐值": "新模式适应度 bonus +0.05",
            "预期效果": "鼓励探索新模式"
        }
    ]
    
    for fix in fixes:
        print(f"\n【{fix['修复项']}】")
        print(f"  实现位置: {fix['实现位置']}")
        print(f"  推荐值: {fix['推荐值']}")
        print(f"  预期效果: {fix['预期效果']}")
    
    return fixes


if __name__ == "__main__":
    # 运行调优测试
    tune_results = tune_exploration_rate()
    
    # 分析问题
    analyze_current_issue()
    
    # 生成修复方案
    fixes = generate_fix()
    
    # 保存结果
    output = {
        "tune_results": tune_results,
        "analysis": analyze_current_issue(),
        "fixes": fixes
    }
    
    with open("tuning_results.json", "w", encoding="utf-8") as f:
        json.dump(output, f, indent=2, ensure_ascii=False)
    
    print("\n结果已保存到 tuning_results.json")
