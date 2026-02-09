"""
D2-Step 1: 只修时间，不修漂移
目标：验证是否纯时间尺度问题

使用更真实的模拟环境（基于E2T测试的观察）
- 真实的演化场景中，drift不会自动收敛
- 需要检查controller的is_equilibrium逻辑

config_step1 = {
    "drift_lr": 0.1,
    "equilibrium_threshold": 0.01,
    "max_iterations": 100
}

判定标准：
- equilibrium_rate ≥ 30% → D-3 被确认
- 仍为 0% → 不是纯 D-3，需回查 D-1
"""

import numpy as np
import json
from datetime import datetime
from typing import Dict, List, Tuple
import sys

sys.path.insert(0, 'F:/skill/evo_drifting')

from controller import EvoDriftingController, DriftConfig


def run_realistic_test():
    """运行更接近真实场景的测试"""
    
    print("=" * 70)
    print("D2-Step 1: 只修时间，不修漂移")
    print("=" * 70)
    
    results = []
    
    for run in range(10):
        # D2-Step 1 配置
        config = DriftConfig(
            drift_lr=0.1,
            equilibrium_threshold=0.01,  # 这是关键！
            convergence_window=5,
            max_drift_magnitude=1.0,
        )
        controller = EvoDriftingController(config)
        
        policy = np.random.randn(10) * 0.5
        drift_magnitudes = []
        rewards = []
        
        # 真实场景模拟：drift不会自动减小
        # 初始状态：一些基线drift
        for step in range(100):
            # 模拟真实环境：drift有随机波动，但不明显收敛
            # 这是关键：真实场景中drift magnitude可能维持在一定水平
            base_drift = 0.05 + np.random.randn() * 0.02
            gen_output = np.random.randn(10) * base_drift
            
            # 执行step
            result = controller.step(
                gen_output=gen_output,
                target_output=None,
                state=policy,
                policy=policy
            )
            
            drift_mag = result['drift_magnitude']
            drift_magnitudes.append(drift_mag)
            
            # Reward与drift负相关
            reward = -drift_mag * 10 + np.random.randn()
            rewards.append(reward)
            
            if result['evolved_policy'] is not None:
                policy = result['evolved_policy']
        
        # 记录结果
        avg_drift = np.mean(drift_magnitudes)
        equilibrium_count = controller._equilibrium_count
        iterations = controller._total_iterations
        
        results.append({
            'run': run,
            'avg_drift': avg_drift,
            'equilibrium_count': equilibrium_count,
            'total_iterations': iterations,
            'at_equilibrium': result['at_equilibrium']
        })
        
        print(f"Run {run}: drift={avg_drift:.4f}, equilibrium={equilibrium_count}, iterations={iterations}")
    
    # 分析结果
    equilibrium_rates = [r['equilibrium_count'] for r in results]
    avg_equilibrium = np.mean(equilibrium_rates)
    
    print("\n" + "=" * 70)
    print("结果分析")
    print("=" * 70)
    print(f"平均equilibrium_count: {avg_equilibrium:.2f}")
    print(f"总iterations: {results[0]['total_iterations']}")
    print(f"最终at_equilibrium: {results[0]['at_equilibrium']}")
    
    # 检查is_equilibrium逻辑
    print("\n检查is_equilibrium逻辑:")
    print(f"equilibrium_threshold: {config.equilibrium_threshold}")
    print(f"convergence_window: {config.convergence_window}")
    
    # 关键：检查为什么没有触发equilibrium
    sample_drift = drift_magnitudes[-config.convergence_window:]
    print(f"\n最后{config.convergence_window}步的drift:")
    for i, d in enumerate(sample_drift):
        below = d < config.equilibrium_threshold
        print(f"  Step {len(drift_magnitudes)-len(sample_drift)+i}: drift={d:.6f}, below_threshold={below}")
    
    return results


def check_controller_logic():
    """检查controller的equilibrium检测逻辑"""
    
    print("\n" + "=" * 70)
    print("检查Controller Equilibrium检测逻辑")
    print("=" * 70)
    
    # 创建controller
    config = DriftConfig(
        drift_lr=0.1,
        equilibrium_threshold=0.01,
        convergence_window=5,
    )
    controller = EvoDriftingController(config)
    
    # 模拟：drift逐渐收敛
    policy = np.random.randn(10)
    
    print(f"\n配置: threshold={config.equilibrium_threshold}, window={config.convergence_window}")
    
    for step in range(60):
        # 让drift逐渐减小
        target_drift = 0.02 if step > 40 else (0.1 - step * 0.002)
        gen_output = np.random.randn(10) * target_drift
        
        result = controller.step(
            gen_output=gen_output,
            target_output=None,
            state=policy,
            policy=policy
        )
        
        if step % 10 == 0:
            print(f"Step {step}: drift={result['drift_magnitude']:.6f}, at_equilibrium={result['at_equilibrium']}")
    
    print(f"\n最终状态:")
    print(f"  equilibrium_count: {controller._equilibrium_count}")
    print(f"  is_equilibrium: {controller.is_equilibrium()}")
    
    return controller


if __name__ == "__main__":
    # 先检查controller逻辑
    controller = check_controller_logic()
    
    # 运行真实测试
    results = run_realistic_test()
    
    print("\n" + "=" * 70)
    print("D2-Step 1 完成")
    print("=" * 70)
