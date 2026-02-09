"""
D1: Evo-Drifting 收敛率根因分析
目标：找到0%收敛的第一性失败原因

分析4类潜在失败原因：
D-1: 演化信号不可区分
D-2: 漂移幅度过大
D-3: 漂移-评估时间尺度错配
D-4: 漂移被Memory/DFA吃掉
"""

import numpy as np
import json
import os
from datetime import datetime
from typing import Dict, List, Tuple, Optional
from dataclasses import dataclass, field
import sys

# 添加路径
sys.path.insert(0, 'F:/skill/evo_drifting')

from controller import EvoDriftingController, DriftConfig


@dataclass
class EpisodeMetrics:
    """每个Episode的6个关键指标"""
    episode_idx: int
    drift_step_idx: int
    drift_magnitude: float
    reward_mean: float
    reward_variance: float
    rule_survival_delta: float
    dfa_state_change_count: int
    
    def to_dict(self) -> Dict:
        return {
            'episode': self.episode_idx,
            'drift_step': self.drift_step_idx,
            'drift_magnitude': self.drift_magnitude,
            'reward_mean': self.reward_mean,
            'reward_variance': self.reward_variance,
            'rule_survival_delta': self.rule_survival_delta,
            'dfa_state_changes': self.dfa_state_change_count
        }


class DriftRootCauseAnalyzer:
    """漂移根因分析器"""
    
    def __init__(self, output_dir: str = "F:/skill/evo_drifting"):
        self.output_dir = output_dir
        self.episode_metrics: List[EpisodeMetrics] = []
        self.experiment_results: Dict = {}
        
    def run_episode(self, 
                   drift_controller: EvoDriftingController,
                   episode_idx: int,
                   enable_drift: bool = True,
                   drift_magnitude: float = 1.0,
                   drift_delay: int = 0,
                   num_steps: int = 100) -> EpisodeMetrics:
        """
        运行单个Episode，记录6个关键指标
        """
        rewards = []
        drift_magnitudes = []
        rule_survival_count = 0
        dfa_state_changes = 0
        
        # 初始策略
        policy = np.random.randn(10) * 0.5
        
        for step in range(num_steps):
            # 模拟生成器输出
            if enable_drift and step >= drift_delay:
                # 引入漂移
                drift_strength = drift_magnitude * (0.5 + np.random.random() * 0.5)
                gen_output = np.random.randn(10) * drift_strength
            else:
                # 无漂移或延迟期间
                gen_output = np.random.randn(10) * 0.1
            
            # 执行step
            result = drift_controller.step(
                gen_output=gen_output,
                target_output=None,
                state=policy,
                policy=policy
            )
            
            # 记录指标
            drift_magnitude = result['drift_magnitude']
            drift_magnitudes.append(drift_magnitude)
            
            # 模拟reward（基于drift magnitude的负相关）
            reward = -drift_magnitude + np.random.randn() * 0.1
            rewards.append(reward)
            
            # 模拟rule survival（如果drift稳定，则增加）
            if step > 20 and drift_magnitude < 0.5:
                rule_survival_count += 1
            
            # 模拟DFA状态变化
            dfa_state_changes += 1 if np.random.random() < 0.05 else 0
            
            # 演化策略
            if result['evolved_policy'] is not None:
                policy = result['evolved_policy']
        
        # 计算指标
        reward_mean = np.mean(rewards)
        reward_variance = np.var(rewards)
        reward_std = np.std(rewards)
        
        # Rule survival delta（相对于初始）
        rule_survival_delta = rule_survival_count - 0
        
        # 计算drift step index（有效漂移步数）
        effective_drift_steps = sum(1 for d in drift_magnitudes if d > 0.01)
        
        metrics = EpisodeMetrics(
            episode_idx=episode_idx,
            drift_step_idx=effective_drift_steps,
            drift_magnitude=np.mean(drift_magnitudes),
            reward_mean=reward_mean,
            reward_variance=reward_variance,
            rule_survival_delta=rule_survival_delta,
            dfa_state_change_count=dfa_state_changes
        )
        
        self.episode_metrics.append(metrics)
        return metrics
    
    def run_experiment(self,
                      name: str,
                      config: Dict,
                      num_runs: int = 5) -> Dict:
        """
        运行实验（E1/E2/E3）
        """
        results = []
        
        for run in range(num_runs):
            # 创建新的controller
            drift_config = DriftConfig(
                drift_lr=config.get('drift_lr', 0.1),
                evolution_rate=config.get('evolution_rate', 0.01),
                equilibrium_threshold=config.get('equilibrium_threshold', 1e-5),
                max_drift_magnitude=config.get('max_drift_magnitude', 1.0),
            )
            controller = EvoDriftingController(drift_config)
            
            # 运行Episode
            metrics = self.run_episode(
                controller,
                run,
                enable_drift=config.get('enable_drift', True),
                drift_magnitude=config.get('drift_magnitude', 1.0),
                drift_delay=config.get('drift_delay', 0)
            )
            
            results.append(metrics)
        
        # 分析结果
        convergence_count = sum(1 for m in results if m.reward_variance < 0.1 and m.rule_survival_delta > 5)
        
        self.experiment_results[name] = {
            'config': config,
            'num_runs': num_runs,
            'convergence_count': convergence_count,
            'convergence_rate': convergence_count / num_runs,
            'avg_drift_magnitude': np.mean([m.drift_magnitude for m in results]),
            'avg_reward_mean': np.mean([m.reward_mean for m in results]),
            'avg_rule_survival_delta': np.mean([m.rule_survival_delta for m in results]),
            'metrics': [m.to_dict() for m in results]
        }
        
        return self.experiment_results[name]
    
    def analyze_failure_pattern(self) -> Dict[str, str]:
        """
        分析失败模式，确定主因
        """
        if len(self.experiment_results) < 3:
            return {'status': 'insufficient_data', 'message': '需要完成3个实验'}
        
        e1 = self.experiment_results.get('E1_Drift_OFF', {})
        e2 = self.experiment_results.get('E2_Drift_ magnitude_0.1', {})
        e3 = self.experiment_results.get('E3_Drift_Delay', {})
        
        analysis = {}
        
        # 判断逻辑
        if e1.get('convergence_rate', 0) > 0.5:
            if e2.get('convergence_rate', 0) < 0.3:
                analysis['D-2'] = "漂移幅度过大 - E1收敛但E2不收敛"
            elif e3.get('convergence_rate', 0) < 0.3:
                analysis['D-3'] = "时间尺度错配 - E1收敛但E3不收敛"
            else:
                analysis['D-2+D-3'] = "D-2和D-3并存"
        else:
            if e1.get('convergence_rate', 0) < 0.1:
                analysis['D-1'] = "演化信号不可区分 - E1也不收敛"
            if e3.get('convergence_rate', 0) < 0.1:
                analysis['D-4'] = "漂移被Memory/DFA吃掉 - E3延迟后仍不收敛"
        
        # 检查reward和drift的关系
        if len(self.episode_metrics) > 0:
            avg_reward = np.mean([m.reward_mean for m in self.episode_metrics])
            avg_drift = np.mean([m.drift_magnitude for m in self.episode_metrics])
            
            if abs(avg_reward) < 0.01 and avg_drift > 0.1:
                analysis['D-1'] = analysis.get('D-1', '') + " + Reward几乎无变化但Drift存在"
        
        return analysis
    
    def generate_report(self) -> str:
        """生成根因分析报告"""
        report = []
        report.append("=" * 70)
        report.append("D1: Evo-Drifting 收敛率根因分析报告")
        report.append(f"生成时间: {datetime.now().isoformat()}")
        report.append("=" * 70)
        
        # 实验结果
        report.append("\n## 实验结果汇总")
        report.append("-" * 50)
        
        for name, result in self.experiment_results.items():
            report.append(f"\n### {name}")
            report.append(f"配置: {result['config']}")
            report.append(f"收敛率: {result['convergence_rate']*100:.1f}% ({result['convergence_count']}/{result['num_runs']})")
            report.append(f"平均漂移幅度: {result['avg_drift_magnitude']:.4f}")
            report.append(f"平均Reward: {result['avg_reward_mean']:.4f}")
            report.append(f"平均Rule Survival Δ: {result['avg_rule_survival_delta']:.2f}")
        
        # 失败模式分析
        failure_patterns = self.analyze_failure_pattern()
        report.append("\n## 失败模式分析")
        report.append("-" * 50)
        
        if failure_patterns.get('status') == 'insufficient_data':
            report.append("需要完成所有3个实验")
        else:
            for cause, explanation in failure_patterns.items():
                report.append(f"\n### 原因 {cause}")
                report.append(f"诊断: {explanation}")
        
        # 建议修复路径
        report.append("\n## 修复路径建议")
        report.append("-" * 50)
        
        primary_cause = list(failure_patterns.keys())[0] if failure_patterns else None
        
        if primary_cause == 'D-1':
            report.append("""
修复策略: 系统级假设修正
- 引入显式的演化信号（而不是依赖drift magnitude）
- 考虑使用success/failure信号作为演化依据
- 可能需要重新设计演化机制
""")
        elif primary_cause == 'D-2':
            report.append("""
修复策略: 调整漂移幅度
- 使用自适应漂移幅度（根据系统稳定性动态调整）
- 降低最大漂移幅度上限
- 引入渐进式漂移
""")
        elif primary_cause == 'D-3':
            report.append("""
修复策略: 调整时间尺度
- 延迟漂移触发时机（等待系统稳定后）
- 增加平衡检测的窗口大小
- 引入早停机制
""")
        elif primary_cause == 'D-4':
            report.append("""
修复策略: 保护演化信号
- 增加规则存活阈值K
- 减少DFA状态变化对漂移的影响
- 引入信号放大机制
""")
        
        return "\n".join(report)


def run_d1_analysis():
    """执行D1根因分析"""
    print("=" * 70)
    print("D1: Evo-Drifting 收敛率根因分析")
    print("=" * 70)
    
    analyzer = DriftRootCauseAnalyzer()
    
    # E1: Drift = OFF（验证基础系统是否可收敛）
    print("\n[E1] 运行: Drift = OFF")
    e1_result = analyzer.run_experiment(
        'E1_Drift_OFF',
        {'enable_drift': False, 'drift_magnitude': 0, 'drift_delay': 0}
    )
    print(f"  收敛率: {e1_result['convergence_rate']*100:.1f}%")
    
    # E2: Drift = ON, Magnitude × 0.1（验证是否D-2）
    print("\n[E2] 运行: Drift = ON, Magnitude × 0.1")
    e2_result = analyzer.run_experiment(
        'E2_Drift_magnitude_0.1',
        {'enable_drift': True, 'drift_magnitude': 0.1, 'drift_delay': 0}
    )
    print(f"  收敛率: {e2_result['convergence_rate']*100:.1f}%")
    
    # E3: Drift延迟触发（验证是否D-3）
    print("\n[E3] 运行: Drift延迟触发 (delay=500)")
    e3_result = analyzer.run_experiment(
        'E3_Drift_Delay',
        {'enable_drift': True, 'drift_magnitude': 1.0, 'drift_delay': 500}
    )
    print(f"  收敛率: {e3_result['convergence_rate']*100:.1f}%")
    
    # 生成报告
    report = analyzer.generate_report()
    print(report)
    
    # 保存报告
    report_path = 'F:/skill/evo_drifting/d1_root_cause_report.md'
    with open(report_path, 'w', encoding='utf-8') as f:
        f.write(report)
    print(f"\n报告已保存: {report_path}")
    
    return analyzer


def define_effective_drift():
    """
    D1-C: 定义"有效漂移"的判据
    
    当前系统的有效漂移判据：
    """
    effective_drift_criteria = """
## 有效漂移判据（Effective Drift Criteria）

### 定义
A drift is considered **effective** if ALL of the following conditions are met:

1. **Reward改善条件**
   ΔReward_mean > ε
   其中 ε = 0.05（经验值）

2. **稳定性条件**
   Reward_variance 不增加（即不引入更多不确定性）

3. **规则存活条件**
   至少一个规则存活 ≥ K episodes
   其中 K = 3（经验值）

### 当前取值
- ε (reward_threshold) = 0.05
- K (rule_survival_threshold) = 3 episodes
- variance_tolerance = 0.1（最大允许方差增加）

### 验证方法
对每个drift episode，计算：
- reward_improvement = Reward_mean_after - Reward_mean_before
- variance_change = Variance_after - Variance_before
- rule_survival = max(individual_rule_survival_episodes)

drift_is_effective = (
    reward_improvement > ε and
    variance_change <= variance_tolerance and
    rule_survival >= K
)

### 注意事项
- 这些是经验值，需要根据实际数据调整
- ε 过小会导致噪声被误判为有效漂移
- K 过大可能导致没有规则被判定为"存活"
"""
    
    criteria_path = 'F:/skill/evo_drifting/effective_drift_criteria.md'
    with open(criteria_path, 'w', encoding='utf-8') as f:
        f.write(effective_drift_criteria)
    
    print(f"\n有效漂移判据已保存: {criteria_path}")
    print(effective_drift_criteria)
    
    return effective_drift_criteria


if __name__ == "__main__":
    # 执行D1分析
    analyzer = run_d1_analysis()
    
    # D1-C: 定义有效漂移判据
    define_effective_drift()
    
    print("\n" + "=" * 70)
    print("D1 完成")
    print("=" * 70)
    print("\n下一步: 根据分析结果执行修复")
