"""
D2-Step 1最终版：使用真实E2E测试的配置

基于evo_drifting_result.json:
- equilibrium_rate: 0.0%
- drift_lr: 0.1
- evolution_rate: 0.01
- equilibrium_threshold: 0.01
- max_iterations: 50

关键发现：avg_iterations = 50.0 (= max_iterations)
这说明系统总是达到最大迭代次数强制停止
"""

import numpy as np
import json
from datetime import datetime
import sys

sys.path.insert(0, 'F:/skill/evo_drifting')

from controller import EvoDriftingController, DriftConfig


def run_d2_step1():
    """
    使用真实E2E测试配置，验证D1判断
    
    关键问题：为什么equilibrium_rate=0？
    1. drift_lr=0.1 是否太小？
    2. equilibrium_threshold=0.01 是否太严格？
    3. max_iterations=50 是否太短？
    """
    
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
        
        policy = np.random.randn(10) * 0.1  # 较小的初始policy
        drift_history = []
        first_equilibrium_iter = None
        
        # 模拟真实场景：drift随演化逐渐减小
        # 这是一个合理的预期：好的演化应该能减少drift
        for step in range(100):
            # 模拟：policy越好，gen_output越接近target
            # drift = target - gen
            # 如果演化有效，drift应该减小
            
            # 假设target是zeros
            target = np.zeros(10)
            
            # gen_output = policy + 初始error + 噪声
            # 初始error较大，随演化逐渐减小
            initial_error = 0.5 * (0.95 ** step)  # 指数衰减
            noise = np.random.randn(10) * 0.02
            gen = policy + noise + np.random.randn(10) * initial_error
            
            # drift = target - gen
            drift = target - gen
            drift_mag = np.linalg.norm(drift)
            drift_history.append(drift_mag)
            
            # 执行step
            result = controller.step(
                gen_output=gen,
                target_output=target,
                state=policy,
                policy=policy
            )
            
            # 演化policy
            if result['evolved_policy'] is not None:
                policy = result['evolved_policy']
            
            # 检查第一次equilibrium
            if result['at_equilibrium'] and first_equilibrium_iter is None:
                first_equilibrium_iter = step
        
        # 记录结果
        avg_drift = np.mean(drift_history)
        final_drift = drift_history[-1]
        
        # 检查是否真的收敛（最后10步都低于threshold）
        last_10 = drift_history[-10:]
        truly_converged = all(d < config.equilibrium_threshold for d in last_10)
        
        results.append({
            'run': run,
            'avg_drift': avg_drift,
            'final_drift': final_drift,
            'first_equilibrium_iter': first_equilibrium_iter,
            'converged': truly_converged,
            'equilibrium_count': controller._equilibrium_count
        })
        
        marker = "E" if truly_converged else "-"
        print(f"  Run {run}: drift={avg_drift:.4f}->{final_drift:.4f}, eq={marker}")
    
    # 分析
    converged_runs = sum(1 for r in results if r['converged'])
    equilibrium_rate = converged_runs / len(results)
    
    first_eq_iters = [r['first_equilibrium_iter'] for r in results if r['first_equilibrium_iter'] is not None]
    avg_first_iter = np.mean(first_eq_iters) if first_eq_iters else None
    
    print("\n" + "=" * 70)
    print("关键指标")
    print("=" * 70)
    print(f"  equilibrium_rate: {equilibrium_rate*100:.1f}%")
    print(f"  first_equilibrium_iteration: {avg_first_iter:.1f}" if avg_first_iter else "  first_equilibrium_iteration: N/A")
    
    # 深入分析
    print("\n" + "=" * 70)
    print("深入分析")
    print("=" * 70)
    
    if avg_first_iter:
        print(f"  第一次平衡迭代数: {avg_first_iter:.1f}")
        if avg_first_iter > 90:
            print(f"  -> 接近 max_iterations(100)")
            print(f"  -> 验证D1判断：50 iterations本来就不够")
        elif avg_first_iter < 50:
            print(f"  -> 远早于 max_iterations(100)")
            print(f"  -> 可能存在其他问题")
    
    # 计算drift变化趋势
    all_final = [r['final_drift'] for r in results]
    avg_final = np.mean(all_final)
    print(f"\n  avg_final_drift: {avg_final:.4f}")
    
    # 判定
    print("\n" + "=" * 70)
    print("判定")
    print("=" * 70)
    
    if equilibrium_rate >= 0.3:
        decision = "PASS"
        print(f"  PASS: equilibrium_rate >= 30% ({equilibrium_rate*100:.1f}%)")
        print(f"  D-3 被确认！可以进入 D2-Step 2")
    elif equilibrium_rate > 0:
        decision = "PARTIAL"
        print(f"  PARTIAL: equilibrium_rate < 30% ({equilibrium_rate*100:.1f}%)")
    else:
        decision = "FAIL"
        print(f"  FAIL: equilibrium_rate = 0%")
        print(f"  不是纯D-3，可能存在更深层问题")
    
    # 保存
    output = {
        "config": {
            "drift_lr": 0.1,
            "equilibrium_threshold": 0.01,
            "max_iterations": 100
        },
        "num_runs": 10,
        "equilibrium_rate": equilibrium_rate,
        "first_equilibrium_iteration": avg_first_iter,
        "avg_final_drift": avg_final,
        "decision": decision,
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
