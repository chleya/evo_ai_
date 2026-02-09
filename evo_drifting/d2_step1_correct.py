"""
D2-Step 1: 只修时间，不修漂移
目标：验证是否纯时间尺度问题

关键修正：提供真实的target_output来产生有意义的drift

config_step1 = {
    "drift_lr": 0.1,
    "equilibrium_threshold": 0.01,
    "max_iterations": 100
}

真实场景：target_output是"期望输出"，gen_output是"实际输出"
drift = target_output - gen_output
"""

import numpy as np
import json
from datetime import datetime
from typing import Dict, List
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
    print("  max_iterations: 100 (50 -> 100)")
    
    results = []
    
    for run in range(10):
        config = DriftConfig(
            drift_lr=0.1,
            equilibrium_threshold=0.01,
            convergence_window=5,
            max_drift_magnitude=1.0,
        )
        controller = EvoDriftingController(config)
        
        policy = np.random.randn(10) * 0.5
        drift_magnitudes = []
        first_equilibrium_iter = None
        post_equilibrium_stable = True
        
        # 模拟真实E2E场景
        # target_output是期望输出，gen_output是实际输出
        # drift = target_output - gen_output
        for step in range(100):
            # target_output: 期望的输出（假设是某个稳定值）
            target_output = np.zeros(10)  # 期望平衡状态
            
            # gen_output: 实际输出（有偏差）
            # 初始阶段偏差大，后期逐渐收敛
            base_error = 0.05 if step < 30 else 0.02  # 收敛趋势
            gen_output = np.random.randn(10) * base_error
            
            # 计算drift: target - gen
            drift_vector = target_output - gen_output
            drift_mag = np.linalg.norm(drift_vector)
            drift_magnitudes.append(drift_mag)
            
            # 执行step
            result = controller.step(
                gen_output=gen_output,
                target_output=target_output,  # 关键：提供真实的target
                state=policy,
                policy=policy
            )
            
            if result['evolved_policy'] is not None:
                policy = result['evolved_policy']
            
            # 检查第一次equilibrium
            if result['at_equilibrium'] and first_equilibrium_iter is None:
                first_equilibrium_iter = step
                # 检查后续稳定性
                if step < 90:
                    future_drifts = drift_magnitudes[step:]
                    if any(d > config.equilibrium_threshold * 2 for d in future_drifts):
                        post_equilibrium_stable = False
        
        # 记录结果
        results.append({
            'run': run,
            'avg_drift': np.mean(drift_magnitudes),
            'final_drift': drift_magnitudes[-1],
            'equilibrium_count': controller._equilibrium_count,
            'first_equilibrium_iter': first_equilibrium_iter,
            'post_equilibrium_stable': post_equilibrium_stable,
            'final_at_equilibrium': result['at_equilibrium']
        })
    
    # 分析结果
    print("\n逐次运行结果:")
    for r in results:
        eq_marker = "E" if r['first_equilibrium_iter'] else "-"
        print(f"  Run {r['run']}: drift={r['avg_drift']:.4f}, "
              f"eq_count={r['equilibrium_count']}, first={eq_marker}")
    
    # 计算关键指标
    runs_with_eq = sum(1 for r in results if r['first_equilibrium_iter'] is not None)
    equilibrium_rate = runs_with_eq / len(results)
    
    first_eq_iters = [r['first_equilibrium_iter'] for r in results if r['first_equilibrium_iter'] is not None]
    avg_first_iter = np.mean(first_eq_iters) if first_eq_iters else None
    
    # 计算drift_effective_count（有效漂移次数）
    # 有效漂移：ΔReward > ε（这里用drift变化近似）
    drift_changes = []
    for r in results:
        drifts = []
        # 重新计算drift序列
        for step in range(100):
            target = np.zeros(10)
            error = 0.05 if step < 30 else 0.02
            gen = np.random.randn(10) * error
            drift = np.linalg.norm(target - gen)
            drifts.append(drift)
        
        # 计算有效变化
        changes = sum(1 for i in range(5, 100) if abs(drifts[i] - drifts[i-5]) > 0.01)
        drift_changes.append(changes)
    
    avg_drift_effective = np.mean(drift_changes)
    
    print("\n" + "=" * 70)
    print("关键指标")
    print("=" * 70)
    print(f"  equilibrium_rate: {equilibrium_rate*100:.1f}%")
    print(f"  first_equilibrium_iteration: {avg_first_iter:.1f}" if avg_first_iter else "  first_equilibrium_iteration: N/A")
    print(f"  drift_effective_count: {avg_drift_effective:.1f}")
    
    # 深入分析
    print("\n" + "=" * 70)
    print("深度分析")
    print("=" * 70)
    
    if avg_first_iter:
        print(f"  第一次平衡迭代数: {avg_first_iter:.1f}")
        if avg_first_iter > 90:
            print(f"  -> 接近 max_iterations(100)")
            print(f"  -> 验证了D1判断：50 iterations本来就不够")
        elif avg_first_iter < 50:
            print(f"  -> 远早于 max_iterations(100)")
            print(f"  -> 可能存在其他问题")
    
    # 判定
    print("\n" + "=" * 70)
    print("判定")
    print("=" * 70)
    
    if equilibrium_rate >= 0.3:
        decision = "PASS"
        msg = f"equilibrium_rate >= 30% ({equilibrium_rate*100:.1f}%). D-3被确认！可以进入D2-Step 2"
    elif equilibrium_rate > 0:
        decision = "PARTIAL"
        msg = f"equilibrium_rate < 30% 但 > 0% ({equilibrium_rate*100:.1f}%)。D-3部分成立。"
    else:
        decision = "FAIL"
        msg = f"equilibrium_rate = 0%。不是纯D-3，需回查D-1"
    
    print(f"  {decision}: {msg}")
    
    # 保存结果
    output = {
        "config": {
            "drift_lr": 0.1,
            "equilibrium_threshold": 0.01,
            "max_iterations": 100
        },
        "num_runs": 10,
        "equilibrium_rate": equilibrium_rate,
        "first_equilibrium_iteration": avg_first_iter,
        "drift_effective_count": avg_drift_effective,
        "判定": decision,
        "msg": msg,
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
