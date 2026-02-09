"""
D2-Step 1: 只修时间，不修漂移
目标：验证是否纯时间尺度问题

关键：使用与真实E2T测试一致的参数
- equilibrium_threshold: 0.01
- drift_lr: 0.1
- max_iterations: 50 → 100

重点：gen_output必须产生足够大的drift magnitude
"""

import numpy as np
import json
from datetime import datetime
from typing import Dict, List, Tuple
import sys

sys.path.insert(0, 'F:/skill/evo_drifting')

from controller import EvoDriftingController, DriftConfig


def run_d2_step1():
    """运行D2-Step 1测试"""
    
    print("=" * 70)
    print("D2-Step 1: 只修时间，不修漂移")
    print("=" * 70)
    
    print("\n配置:")
    print("  drift_lr: 0.1 (保持不变)")
    print("  equilibrium_threshold: 0.01 (保持不变)")
    print("  max_iterations: 100 (50 → 100)")
    
    results = []
    
    for run in range(10):
        # D2-Step 1 配置
        config = DriftConfig(
            drift_lr=0.1,
            equilibrium_threshold=0.01,
            convergence_window=5,
            max_drift_magnitude=1.0,
        )
        controller = EvoDriftingController(config)
        
        policy = np.random.randn(10) * 0.5
        drift_magnitudes = []
        equilibrium_count = 0
        first_equilibrium_iter = None
        post_equilibrium_stable = True
        
        # 模拟真实E2E场景
        # 关键：gen_output需要产生有意义的drift
        # 不能太小（立即equilibrium），也不能太大（无法收敛）
        for step in range(100):
            # 模拟真实场景：drift在0.02-0.08之间波动
            # 这会保持在threshold之上
            base_drift = 0.02 + (step % 10) * 0.005  # 0.02 → 0.07 循环
            gen_output = np.random.randn(10) * base_drift
            
            result = controller.step(
                gen_output=gen_output,
                target_output=None,
                state=policy,
                policy=policy
            )
            
            drift_mag = result['drift_magnitude']
            drift_magnitudes.append(drift_mag)
            
            if result['evolved_policy'] is not None:
                policy = result['evolved_policy']
            
            # 检查是否第一次达到equilibrium
            if result['at_equilibrium'] and first_equilibrium_iter is None:
                first_equilibrium_iter = step
                # 检查后续是否稳定（检查最后20步）
                if step < 80:
                    future_drifts = drift_magnitudes[step:]
                    if any(d > config.equilibrium_threshold * 2 for d in future_drifts):
                        post_equilibrium_stable = False
        
        # 记录结果
        avg_drift = np.mean(drift_magnitudes)
        results.append({
            'run': run,
            'avg_drift': avg_drift,
            'equilibrium_count': controller._equilibrium_count,
            'total_iterations': controller._total_iterations,
            'first_equilibrium_iter': first_equilibrium_iter,
            'post_equilibrium_stable': post_equilibrium_stable,
            'final_at_equilibrium': result['at_equilibrium']
        })
    
    # 分析结果
    print("\n逐次运行结果:")
    for r in results:
        print(f"  Run {r['run']}: drift={r['avg_drift']:.4f}, "
              f"eq_count={r['equilibrium_count']}, "
              f"first_eq={r['first_equilibrium_iter']}")
    
    # 计算关键指标
    equilibrium_rates = [r['equilibrium_count'] for r in results]
    avg_equilibrium_count = np.mean(equilibrium_rates)
    
    # 检查是否有任何一次达到equilibrium
    runs_with_equilibrium = sum(1 for r in results if r['first_equilibrium_iter'] is not None)
    equilibrium_rate = runs_with_equilibrium / len(results)
    
    # 平均第一次equilibrium迭代
    first_eq_iters = [r['first_equilibrium_iter'] for r in results if r['first_equilibrium_iter'] is not None]
    avg_first_iter = np.mean(first_eq_iters) if first_eq_iters else None
    
    # 检查平衡后稳定性
    stable_runs = sum(1 for r in results if r['post_equilibrium_stable'])
    stability_rate = stable_runs / len(results) if runs_with_equilibrium > 0 else None
    
    print("\n" + "=" * 70)
    print("关键指标")
    print("=" * 70)
    print(f"  equilibrium_rate: {equilibrium_rate*100:.1f}%")
    print(f"  avg_equilibrium_count: {avg_equilibrium_count:.1f}")
    print(f"  first_equilibrium_iteration: {avg_first_iter:.1f}" if avg_first_iter else "  first_equilibrium_iteration: N/A")
    print(f"  post_equilibrium_stability: {stability_rate*100:.1f}%" if stability_rate else "  post_equilibrium_stability: N/A")
    
    # 深入分析
    print("\n" + "=" * 70)
    print("深度分析")
    print("=" * 70)
    
    if avg_first_iter:
        print(f"  第一次平衡迭代数: {avg_first_iter:.1f}")
        if avg_first_iter > 90:
            print(f"  → 接近 max_iterations(100)")
            print(f"  → 验证了D1判断：50 iterations本来就不够")
        elif avg_first_iter < 50:
            print(f"  → 远早于 max_iterations(100)")
            print(f"  → 可能存在其他问题")
    
    # 判定
    print("\n" + "=" * 70)
    print("判定")
    print("=" * 70)
    
    if equilibrium_rate >= 0.3:
        print(f"  ✅ equilibrium_rate ≥ 30% ({equilibrium_rate*100:.1f}%)")
        print(f"  D-3 被确认！可以进入 D2-Step 2")
        next_step = "D2-Step 2"
    elif equilibrium_rate > 0:
        print(f"  ⚠️ equilibrium_rate < 30% 但 > 0% ({equilibrium_rate*100:.1f}%)")
        print(f"  D-3 部分成立，需分析原因")
        next_step = "分析原因或D2-Step 2"
    else:
        print(f"  ❌ equilibrium_rate = 0%")
        print(f"  不是纯 D-3，需回查 D-1")
        next_step = "回查 D-1"
    
    # 保存结果
    output = {
        "config": {
            "drift_lr": 0.1,
            "equilibrium_threshold": 0.01,
            "max_iterations": 100
        },
        "num_runs": 10,
        "equilibrium_rate": equilibrium_rate,
        "avg_equilibrium_count": avg_equilibrium_count,
        "first_equilibrium_iteration": avg_first_iter,
        "post_equilibrium_stability": stability_rate,
        "判定": next_step,
        "timestamp": datetime.now().isoformat()
    }
    
    output_path = 'F:/skill/evo_drifting/d2_step1_result.json'
    with open(output_path, 'w', encoding='utf-8') as f:
        json.dump(output, f, indent=2, ensure_ascii=False)
    
    print(f"\n结果已保存: {output_path}")
    
    return output


if __name__ == "__main__":
    result = run_d2_step1()
    
    print("\n" + "=" * 70)
    print("D2-Step 1 执行完成")
    print("=" * 70)
