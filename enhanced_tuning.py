#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Evo-Memory 探索率调优 - 增强版
用于修复记忆对比性能下降问题
"""

import json
import random
from typing import Dict, List, Tuple, Optional
from dataclasses import dataclass, field
import sys
import os

# 添加路径
sys.path.insert(0, 'F:/skill/evo-memory')
from phase1.pattern_library import PatternLibrary, EvoPattern
from phase2.evo_network import EvoNetwork, EvoCell


@dataclass
class TuningConfig:
    """调优配置"""
    exploration_rate: float = 0.15
    exploitation_rate: float = 0.85
    retention_rate: float = 0.85
    exploration_bonus: float = 0.05
    random_selection_rate: float = 0.1
    min_fitness_threshold: float = 0.3


@dataclass
class TuningResult:
    """调优结果"""
    config: Dict
    match_success_rate: float
    avg_fitness: float
    exploration_efficiency: float
    convergence_speed: float
    improvement_percentage: float


class EnhancedMemoryMatcher:
    """增强版记忆匹配器 - 带探索率调优"""
    
    def __init__(self, config: TuningConfig = None):
        self.config = config or TuningConfig()
        self.library = PatternLibrary(max_size=50)
        self.stats = {
            "explorations": 0,
            "exploitations": 0,
            "successful_matches": 0,
            "total_attempts": 0,
            "new_patterns_created": 0
        }
    
    def match(self, task_type: str, new_pattern: Dict) -> Tuple[bool, float, str]:
        """
        增强版记忆匹配 - 探索-利用平衡
        
        Returns:
            (是否成功, 匹配分数, 动作类型)
        """
        self.stats["total_attempts"] += 1
        
        # ε-greedy 策略
        if random.random() < self.config.exploration_rate:
            return self._explore(task_type, new_pattern)
        else:
            return self._exploit(task_type, new_pattern)
    
    def _explore(self, task_type: str, new_pattern: Dict) -> Tuple[bool, float, str]:
        """探索策略：尝试新模式或随机已有模式"""
        self.stats["explorations"] += 1
        
        # 探索子策略：30% 创建新模式，70% 随机选择已有模式
        if random.random() < (1 - self.config.random_selection_rate):
            # 创建新模式
            pattern = EvoPattern.create(
                task_type=task_type,
                fitness=self.config.exploration_bonus,  # 探索奖励
                genotype=new_pattern,
                phenotype={"accuracy": self.config.exploration_bonus}
            )
            self.library.add(pattern)
            self.stats["new_patterns_created"] += 1
            return (False, self.config.exploration_bonus, "explore_new")
        else:
            # 随机选择已有模式
            existing = self.library.query(task_type, top_k=10)
            if existing:
                selected = random.choice(existing)
                score = self._calculate_match_score(selected, new_pattern)
                return (score > 0.7, score, "explore_random")
        
        return (False, 0.0, "explore_fail")
    
    def _exploit(self, task_type: str, new_pattern: Dict) -> Tuple[bool, float, str]:
        """利用策略：选择最佳匹配模式"""
        self.stats["exploitations"] += 1
        
        best_matches = self.library.query(task_type, top_k=1)
        if best_matches:
            best = best_matches[0]
            score = self._calculate_match_score(best, new_pattern)
            if score > 0.7:
                self.stats["successful_matches"] += 1
            return (score > 0.7, score, "exploit_best")
        
        return (False, 0.0, "exploit_fail")
    
    def _calculate_match_score(self, pattern: EvoPattern, new_pattern: Dict) -> float:
        """计算匹配分数"""
        if not pattern.genotype:
            return 0.0
        
        matches = sum(
            1 for key, value in pattern.genotype.items()
            if key in new_pattern and abs(value - new_pattern[key]) < 0.3
        )
        
        return matches / max(1, len(pattern.genotype))
    
    def get_success_rate(self) -> float:
        """获取成功率"""
        if self.stats["total_attempts"] == 0:
            return 0.0
        return self.stats["successful_matches"] / self.stats["total_attempts"]
    
    def get_exploration_efficiency(self) -> float:
        """获取探索效率"""
        total = self.stats["explorations"] + self.stats["exploitations"]
        if total == 0:
            return 0.0
        return self.stats["explorations"] / total


def run_enhanced_test(config: TuningConfig, iterations: int = 100) -> TuningResult:
    """运行增强版测试"""
    # 创建模式库基础数据
    library = PatternLibrary(max_size=50)
    
    for i in range(30):
        pattern = EvoPattern.create(
            task_type="pattern_match",
            fitness=0.5 + (i % 10) * 0.05,
            genotype={
                "feature1": random.random() * 2,
                "feature2": random.random(),
                "feature3": random.random() * 0.5
            },
            phenotype={"accuracy": 0.6 + (i % 10) * 0.02}
        )
        library.add(pattern)
    
    # 创建匹配器
    matcher = EnhancedMemoryMatcher(config)
    matcher.library = library
    
    successful = 0
    total = iterations
    fitness_sum = 0.0
    
    for i in range(iterations):
        new_pattern = {
            "feature1": random.random() * 2,
            "feature2": random.random(),
            "feature3": random.random() * 0.5
        }
        
        success, score, action = matcher.match("pattern_match", new_pattern)
        
        if success:
            successful += 1
            fitness_sum += score
    
    # 计算改进百分比（相对于基准 70.5%）
    baseline = 0.705
    current = successful / total if total > 0 else 0
    improvement = (current - baseline) / baseline * 100 if baseline > 0 else 0
    
    return TuningResult(
        config={
            "exploration_rate": config.exploration_rate,
            "retention_rate": config.retention_rate,
            "exploration_bonus": config.exploration_bonus,
            "random_selection_rate": config.random_selection_rate
        },
        match_success_rate=successful / total if total > 0 else 0,
        avg_fitness=fitness_sum / successful if successful > 0 else 0,
        exploration_efficiency=matcher.get_exploration_efficiency(),
        convergence_speed=successful / total,
        improvement_percentage=improvement
    )


def optimize_parameters() -> Dict:
    """参数优化测试"""
    print("=" * 70)
    print("Evo-Memory 探索率参数优化")
    print("=" * 70)
    
    # 测试不同配置
    configs = [
        # 基准配置 (当前实现)
        TuningConfig(
            exploration_rate=0.0,
            retention_rate=0.8,
            exploration_bonus=0.0,
            random_selection_rate=0.0
        ),
        # 改进配置 1: 轻度探索
        TuningConfig(
            exploration_rate=0.1,
            retention_rate=0.85,
            exploration_bonus=0.05,
            random_selection_rate=0.05
        ),
        # 改进配置 2: 中度探索 (推荐)
        TuningConfig(
            exploration_rate=0.15,
            retention_rate=0.85,
            exploration_bonus=0.05,
            random_selection_rate=0.1
        ),
        # 改进配置 3: 积极探索
        TuningConfig(
            exploration_rate=0.2,
            retention_rate=0.9,
            exploration_bonus=0.1,
            random_selection_rate=0.15
        ),
        # 改进配置 4: 高探索率
        TuningConfig(
            exploration_rate=0.25,
            retention_rate=0.9,
            exploration_bonus=0.1,
            random_selection_rate=0.2
        )
    ]
    
    results = []
    
    print(f"\n{'探索率':<10} {'保留率':<10} {'探索奖励':<12} {'随机率':<10} {'成功率':<12} {'改进%':<10}")
    print("-" * 74)
    
    for config in configs:
        result = run_enhanced_test(config, iterations=200)
        results.append(result)
        
        print(f"{config.exploration_rate:<10.2f} "
              f"{config.retention_rate:<10.2f} "
              f"{config.exploration_bonus:<12.2f} "
              f"{config.random_selection_rate:<10.2f} "
              f"{result.match_success_rate:<12.2%} "
              f"{result.improvement_percentage:<10.1f}")
    
    # 找到最佳配置
    best = max(results, key=lambda r: r.match_success_rate)
    
    print("\n" + "=" * 70)
    print(f"最佳配置:")
    print(f"  探索率: {best.config['exploration_rate']}")
    print(f"  保留率: {best.config['retention_rate']}")
    print(f"  探索奖励: {best.config['exploration_bonus']}")
    print(f"  随机选择率: {best.config['random_selection_rate']}")
    print(f"  匹配成功率: {best.match_success_rate:.2%}")
    print(f"  相对于基准改进: {best.improvement_percentage:+.1f}%")
    print("=" * 70)
    
    return {
        "best_config": best.config,
        "best_success_rate": best.match_success_rate,
        "all_results": [
            {
                "exploration_rate": r.config["exploration_rate"],
                "retention_rate": r.config["retention_rate"],
                "success_rate": r.match_success_rate,
                "improvement": r.improvement_percentage
            }
            for r in results
        ]
    }


def create_patched_code():
    """生成补丁代码"""
    
    patch_code = '''
# ============================================================
# Evo-Memory 探索率补丁代码
# 应用于: F:\\skill\\evo-memory\\phase1\\pattern_library.py
# ============================================================

class EnhancedPatternLibrary(PatternLibrary):
    """增强版模式库 - 带探索率支持"""
    
    def __init__(self, max_size: int = 50, retention_rate: float = 0.85):
        super().__init__(max_size)
        self.retention_rate = retention_rate  # 探索率相关：提高保留率
        self.exploration_count = 0
        self.total_patterns_ever = 0
    
    def add(self, pattern: EvoPattern) -> str:
        """添加模式 - 增强版"""
        self.total_patterns_ever += 1
        
        # 动态保留策略：提高保留率以支持探索
        if len(self.patterns) >= self.max_size:
            sorted_patterns = sorted(
                self.patterns.values(), 
                key=lambda p: p.fitness, 
                reverse=True
            )
            # 保留更多模式 (85% instead of 80%)
            keep_count = int(self.max_size * self.retention_rate)
            
            # 保留高分模式 + 随机保留部分低分模式用于探索
            for i, p in enumerate(sorted_patterns[keep_count:]):
                # 10% 概率保留低分模式用于探索
                if i < len(sorted_patterns) - keep_count and random.random() < 0.1:
                    continue
                del self.patterns[p.id]
        
        self.patterns[pattern.id] = pattern
        
        # 更新索引
        if pattern.task_type not in self.index_by_task:
            self.index_by_task[pattern.task_type] = []
        if pattern.id not in self.index_by_task[pattern.task_type]:
            self.index_by_task[pattern.task_type].append(pattern.id)
        
        return pattern.id


# ============================================================
# Evo-Memory 探索率补丁代码
# 应用于: F:\\skill\\evo-memory\\phase2\\evo_network.py
# ============================================================

class EnhancedEvoNetwork(EvoNetwork):
    """增强版演化网络 - 带探索率支持"""
    
    def __init__(self, max_cells: int = 10, exploration_rate: float = 0.1):
        super().__init__(max_cells)
        self.exploration_rate = exploration_rate  # 探索率
        self.random_selection_rate = 0.1  # 随机选择率
    
    def collective_decision(self, task: Dict) -> Dict:
        """集体决策 - ε-greedy 策略"""
        # ε-greedy: 有概率随机选择以支持探索
        if not self.cells:
            return {"winner": None, "method": "no_cells"}
        
        if random.random() < self.exploration_rate:
            # 探索：随机选择
            selected = random.choice(list(self.cells.values()))
            return {
                "winner": selected.id,
                "fitness": selected.fitness,
                "method": "exploration_random"
            }
        else:
            # 利用：选择最高分
            best = max(self.cells.values(), key=lambda c: c.fitness)
            return {
                "winner": best.id,
                "fitness": best.fitness,
                "method": "exploitation_best"
            }
'''
    
    return patch_code


if __name__ == "__main__":
    # 运行参数优化
    results = optimize_parameters()
    
    # 生成补丁代码
    patch = create_patched_code()
    
    # 保存结果
    output = {
        "optimization_results": results,
        "patch_code": patch,
        "summary": {
            "target_success_rate": 0.85,
            "current_baseline": 0.705,
            "required_improvement": "+20.6%",
            "recommended_exploration_rate": 0.15,
            "recommended_retention_rate": 0.85
        }
    }
    
    with open("optimization_results.json", "w", encoding="utf-8") as f:
        json.dump(output, f, indent=2, ensure_ascii=False)
    
    print("\n优化结果已保存到 optimization_results.json")
