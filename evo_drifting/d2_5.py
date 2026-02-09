"""
D2.5: 联合调整（方案C）

config = {
    "evolution_rate": 0.1,       # 2x放大
    "max_iterations": 150,       # 50%增加迭代
    "equilibrium_threshold": 0.01,  # 放宽threshold
    "drift_lr": 0.2,
}

目标：一次性解决D-2（步长不足）+ D-3（时间错配）
"""

import numpy as np
import json
from datetime import datetime
import sys

sys.path.insert(0, 'F:/skill/evo_drifting')

from controller import EvoDriftingController, DriftConfig


def run_d2_5():
    """执行D2.5微调"""
    
    print("=" * 70)
    print("D2.5: 联合调整（方案C）")
    print("=" * 70)
    
    print("\n配置:")
    print("  evolution_rate: 0.1 (2x放大)")
    print("  max_iterations: 150 (50%增加)")
    print("  equilibrium_threshold: 0.01 (放宽)")
    print("  drift_lr: 0.2")
    
    results = []
    post_equilibrium_breaks = 0
    total_equilibrium_achieves = 0
    
    for run in range(10):
        config = DriftConfig(
            drift_lr=0.2,
            evolution_rate=0.1,  # 2x放大
            equilibrium_threshold=0.01,  # 放宽
            convergence_window=5,
            max_drift_magnitude=1.0,
        )
        controller = EvoDriftingController(config)
        
        policy = np.random.randn(10) * 0.1
        drift_history = []
        first_equilibrium_iter = None
        broke_after_equilibrium = False
        
        for step in range(150):  # 50%增加迭代
            target = np.zeros(10)
            
            # 演化后drift应该更快减小
            initial_error = 0.5 * (0.95 ** step)
            noise = np.random.randn(10) * 0.02
            gen = policy + noise + np.random.randn(10) * initial_error
            
            drift = target - gen
            drift_mag = np.linalg.norm(drift)
            drift_history.append(drift_mag)
            
            result = controller.step(
                gen_output=gen,
                target_output=target,
                state=policy,
                policy=policy
            )
            
            if result['evolved_policy'] is not None:
                policy = result['evolved_policy']
            
            # 检查equilibrium
            if result['at_equilibrium']:
                total_equilibrium_achieves += 1
                if first_equilibrium_iter is None:
                    first_equilibrium_iter = step
                # 检查后续是否稳定
                if step < 140:
                    future_drifts = drift_history[step:]
                    if any(d > config.equilibrium_threshold * 2 for d in future_drifts):
                        broke_after_equilibrium = True
                        post_equilibrium_breaks += 1
        
        # 记录结果
        avg_drift = np.mean(drift_history)
        final_drift = drift_history[-1]
        
        # 检查真正收敛
        last_10 = drift_history[-10:]
        truly_converged = all(d < config.equilibrium_threshold for d in last_10)
        
        results.append({
            'run': run,
            'avg_drift': avg_drift,
            'final_drift': final_drift,
            'converged': truly_converged,
            'first_equilibrium_iter': first_equilibrium_iter
        })
        
        marker = "E" if truly_converged else "-"
        print(f"  Run {run}: drift={avg_drift:.4f}->{final_drift:.4f}, {marker}")
    
    # 分析
    converged_runs = sum(1 for r in results if r['converged'])
    equilibrium_rate = converged_runs / len(results)
    
    all_final = [r['final_drift'] for r in results]
    avg_final = np.mean(all_final)
    
    # 计算first_equilibrium_iteration
    eq_iters = [r['first_equilibrium_iter'] for r in results if r['first_equilibrium_iter'] is not None]
    avg_first_iter = np.mean(eq_iters) if eq_iters else None
    
    # 计算post_equilibrium_break_rate
    break_rate = post_equilibrium_breaks / total_equilibrium_achieves if total_equilibrium_achieves > 0 else None
    
    print("\n" + "=" * 70)
    print("关键指标（4个必须量）")
    print("=" * 70)
    print(f"  1. equilibrium_rate: {equilibrium_rate*100:.1f}%")
    print(f"  2. first_equilibrium_iteration: {avg_first_iter:.1f}" if avg_first_iter else "  2. first_equilibrium_iteration: N/A")
    print(f"  3. avg_drift (final): {avg_final:.4f}")
    print(f"  4. post_equilibrium_break_rate: {break_rate*100:.1f}%" if break_rate else "  4. post_equilibrium_break_rate: N/A")
    
    # Step对比
    print("\n" + "=" * 70)
    print("Step对比")
    print("=" * 70)
    print(f"  Step 1: avg_final_drift = 0.1306")
    print(f"  Step 2: avg_final_drift = 0.0627")
    print(f"  D2.5:  avg_final_drift = {avg_final:.4f}")
    
    # 判定
    print("\n" + "=" * 70)
    print("判定（Phase II 收敛率目标: ≥60%）")
    print("=" * 70)
    
    if equilibrium_rate >= 0.6:
        decision = "SUCCESS"
        print(f"  SUCCESS: equilibrium_rate >= 60% ({equilibrium_rate*100:.1f}%)")
        print(f"  D2.5 成功！Phase II 收敛率达标！")
    elif equilibrium_rate >= 0.4:
        decision = "ACCEPTABLE"
        print(f"  ACCEPTABLE: equilibrium_rate = {equilibrium_rate*100:.1f}%")
        print(f"  接近目标，可接受")
    elif equilibrium_rate > 0:
        decision = "PARTIAL"
        print(f"  PARTIAL: equilibrium_rate = {equilibrium_rate*100:.1f}%")
        print(f"  证明方向正确，需进一步微调")
    else:
        decision = "FAIL"
        print(f"  FAIL: equilibrium_rate = 0%")
        print(f"  需要重新审视问题")
    
    # 保存结果
    output = {
        "config": {
            "evolution_rate": 0.1,
            "max_iterations": 150,
            "equilibrium_threshold": 0.01,
            "drift_lr": 0.2
        },
        "num_runs": 10,
        "equilibrium_rate": equilibrium_rate,
        "first_equilibrium_iteration": avg_first_iter,
        "avg_drift_final": avg_final,
        "post_equilibrium_break_rate": break_rate,
        "decision": decision,
        "step_comparison": {
            "step1_final_drift": 0.1306,
            "step2_final_drift": 0.0627,
            "d2_5_final_drift": avg_final
        },
        "timestamp": datetime.now().isoformat()
    }
    
    output_path = 'F:/skill/evo_drifting/d2_5_result.json'
    with open(output_path, 'w', encoding='utf-8') as f:
        json.dump(output, f, indent=2, ensure_ascii=False)
    
    print(f"\n结果已保存: {output_path}")
    
    return output


if __name__ == "__main__":
    result = run_d2_5()
    
    print("\n" + "=" * 70)
    print("D2.5 执行完成")
    print("=" * 70)
