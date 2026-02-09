"""
D2-Step 1修正：闭环测试

问题发现：step方法是开环的
- evolve_strategy演化policy
- 但下一次step，新的gen_output是独立传入的
- 演化后的policy没有用来生成输出

需要用闭环测试来验证：演化是否真的能减少drift
"""

import numpy as np
import json
from datetime import datetime
import sys

sys.path.insert(0, 'F:/skill/evo_drifting')

from controller import EvoDriftingController, DriftConfig


def run_closed_loop_test():
    """
    闭环测试：用演化后的policy生成下一次gen_output
    
    这样才能验证：evolution_rate是否足以减少drift
    """
    
    print("=" * 70)
    print("D2-Step 1: 闭环测试（验证演化是否能减少drift）")
    print("=" * 70)
    
    results = []
    
    for run in range(10):
        config = DriftConfig(
            drift_lr=0.1,
            evolution_rate=0.01,  # 这是关键参数
            equilibrium_threshold=0.01,
            convergence_window=5,
            max_drift_magnitude=1.0,
        )
        controller = EvoDriftingController(config)
        
        # 初始policy
        policy = np.random.randn(10) * 0.5
        
        # 初始target（期望的平衡状态）
        target_output = np.zeros(10)
        
        drift_history = []
        
        for step in range(100):
            # 模拟真实Evo-AI场景
            # policy应该影响gen_output
            # gen_output = f(policy) + noise
            
            # 关键：policy应该产生接近target的输出
            # drift = target - gen_output
            # 如果policy足够好，drift应该减小
            
            # 模拟：policy + noise = gen_output
            noise = np.random.randn(10) * 0.05
            gen_output = policy + noise  # policy应该逼近target
            
            # 计算drift
            drift_vector = target_output - gen_output
            drift_mag = np.linalg.norm(drift_vector)
            drift_history.append(drift_mag)
            
            # 执行step
            result = controller.step(
                gen_output=gen_output,
                target_output=target_output,
                state=policy,
                policy=policy
            )
            
            # 使用演化后的policy（闭环）
            if result['evolved_policy'] is not None:
                policy = result['evolved_policy']
        
        # 分析结果
        avg_drift = np.mean(drift_history)
        final_drift = drift_history[-1]
        
        # 检查是否收敛
        # 收敛：最后10步的drift都小于threshold
        last_10 = drift_history[-10:]
        converged = all(d < config.equilibrium_threshold for d in last_10)
        
        results.append({
            'run': run,
            'avg_drift': avg_drift,
            'final_drift': final_drift,
            'converged': converged,
            'equilibrium_count': controller._equilibrium_count
        })
        
        status = "CONVERGED" if converged else "NOT_CONVERGED"
        print(f"  Run {run}: avg_drift={avg_drift:.4f}, final={final_drift:.4f}, {status}")
    
    # 统计
    converged_runs = sum(1 for r in results if r['converged'])
    equilibrium_rate = converged_runs / len(results)
    
    print("\n" + "=" * 70)
    print("结果分析")
    print("=" * 70)
    print(f"  equilibrium_rate: {equilibrium_rate*100:.1f}%")
    
    # 分析drift趋势
    all_final_drifts = [r['final_drift'] for r in results]
    print(f"  avg_final_drift: {np.mean(all_final_drifts):.4f}")
    
    # 判断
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
        print(f"  不是纯 D-3，可能存在更深层问题")
    
    # 分析drift无法减少的原因
    if equilibrium_rate == 0:
        print("\n" + "=" * 70)
        print("Drift无法减少的原因分析")
        print("=" * 70)
        print(f"  evolution_rate: {config.evolution_rate}")
        print(f"  drift_lr: {config.drift_lr}")
        print(f"  avg_final_drift: {np.mean(all_final_drifts):.4f}")
        
        # 如果final_drift还是很高，说明演化没有有效减少drift
        if np.mean(all_final_drifts) > 0.05:
            print(f"\n  可能原因：")
            print(f"  1. evolution_rate (0.01) 太小，每次演化步长不足")
            print(f"  2. 或者 policy 到 gen_output 的映射不是线性的")
            print(f"  3. 或者系统本身就不收敛（结构性问题）")
    
    # 保存结果
    output = {
        "config": {
            "drift_lr": 0.1,
            "evolution_rate": 0.01,
            "equilibrium_threshold": 0.01,
            "max_iterations": 100
        },
        "num_runs": 10,
        "equilibrium_rate": equilibrium_rate,
        "decision": decision,
        "avg_final_drift": np.mean(all_final_drifts),
        "timestamp": datetime.now().isoformat()
    }
    
    output_path = 'F:/skill/evo_drifting/d2_step1_result.json'
    with open(output_path, 'w', encoding='utf-8') as f:
        json.dump(output, f, indent=2, ensure_ascii=False)
    
    print(f"\n结果已保存: {output_path}")
    
    return output


if __name__ == "__main__":
    result = run_closed_loop_test()
    
    print("\n" + "=" * 70)
    print("D2-Step 1 (闭环测试) 执行完成")
    print("=" * 70)
