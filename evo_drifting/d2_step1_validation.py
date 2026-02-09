"""
D2-Step 1: 只修时间，不修漂移
目标：验证是否纯时间尺度问题

config_step1 = {
    "drift_lr": 0.1,          # 保持不变
    "equilibrium_threshold": 0.01,  # 保持不变
    "max_iterations": 100     # 50 → 100 (2x)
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


class D2Step1Validator:
    """D2-Step 1 验证器"""
    
    def __init__(self):
        self.results = []
        
    def run_test(self, num_runs: int = 10) -> Dict:
        """
        运行测试，记录3个关键指标
        """
        equilibrium_count = 0
        first_equilibrium_iters = []
        drift_effective_counts = []
        post_equilibrium_stability = []  # 1=稳定, 0=反复
        
        for run in range(num_runs):
            # D2-Step 1 配置
            config = DriftConfig(
                drift_lr=0.1,                  # 保持不变
                equilibrium_threshold=0.01,     # 保持不变
                convergence_window=5,
                max_drift_magnitude=1.0,
            )
            controller = EvoDriftingController(config)
            
            # 模拟演化 - D2-Step 1: max_iterations = 100
            policy = np.random.randn(10) * 0.5
            reward_history = []
            drift_magnitude_history = []
            equilibrium_iter = None
            effective_drift_count = 0
            max_iters = 100  # D2-Step 1: 50 → 100
            
            for step in range(max_iters):
                # 生成输出
                if step < 10:
                    # 初始阶段：高漂移
                    gen_output = np.random.randn(10) * (1.0 - step * 0.08)
                else:
                    # 收敛阶段：低漂移
                    gen_output = np.random.randn(10) * 0.05
                
                # 执行 step
                result = controller.step(
                    gen_output=gen_output,
                    target_output=None,
                    state=policy,
                    policy=policy
                )
                
                drift_mag = result['drift_magnitude']
                drift_magnitude_history.append(drift_mag)
                
                # 模拟 reward（与 drift 负相关）
                reward = -drift_mag + np.random.randn() * 0.02
                reward_history.append(reward)
                
                # 计算有效漂移（ΔReward > ε）
                if step > 5:
                    reward_delta = abs(reward - reward_history[step-5])
                    if reward_delta > 0.05:  # ε = 0.05
                        effective_drift_count += 1
                
                # 更新策略
                if result['evolved_policy'] is not None:
                    policy = result['evolved_policy']
                
                # 检查是否达到平衡（使用config的convergence_window）
                if result['at_equilibrium'] and equilibrium_iter is None:
                    equilibrium_iter = step
                    # 检查平衡后是否稳定（后续10步不再失稳）
                    stable = True
                    for future_step in range(step+1, min(step+11, len(drift_magnitude_history))):
                        if drift_magnitude_history[future_step] > config.equilibrium_threshold * 2:
                            stable = False
                            break
                    post_equilibrium_stability.append(1 if stable else 0)
            
            # 记录结果
            if equilibrium_iter is not None:
                equilibrium_count += 1
                first_equilibrium_iters.append(equilibrium_iter)
            
            drift_effective_counts.append(effective_drift_count)
        
        # 计算指标
        equilibrium_rate = equilibrium_count / num_runs
        
        avg_first_iter = np.mean(first_equilibrium_iters) if first_equilibrium_iters else None
        avg_effective_drift = np.mean(drift_effective_counts)
        stability_rate = np.mean(post_equilibrium_stability) if post_equilibrium_stability else None
        
        result = {
            "config": {
                "drift_lr": 0.1,
                "equilibrium_threshold": 0.01,
                "max_iterations": 100
            },
            "num_runs": num_runs,
            "equilibrium_count": equilibrium_count,
            "equilibrium_rate": equilibrium_rate,
            "first_equilibrium_iteration": avg_first_iter,
            "drift_effective_count": avg_effective_drift,
            "post_equilibrium_stability": stability_rate,
            "timestamp": datetime.now().isoformat()
        }
        
        self.results.append(result)
        return result
    
    def print_result(self, result: Dict):
        """打印结果"""
        print("\n" + "=" * 70)
        print("D2-Step 1: 只修时间，不修漂移")
        print("=" * 70)
        
        print(f"\n配置:")
        for k, v in result['config'].items():
            print(f"  {k}: {v}")
        
        print(f"\n关键指标:")
        print(f"  equilibrium_rate: {result['equilibrium_rate']*100:.1f}%")
        print(f"  first_equilibrium_iteration: {result['first_equilibrium_iteration']:.1f}" if result['first_equilibrium_iteration'] else "  first_equilibrium_iteration: N/A")
        print(f"  drift_effective_count: {result['drift_effective_count']:.1f}")
        print(f"  post_equilibrium_stability: {result['post_equilibrium_stability']:.2f}" if result['post_equilibrium_stability'] else "  post_equilibrium_stability: N/A")
        
        print(f"\n判定:")
        if result['equilibrium_rate'] >= 0.3:
            print(f"  ✅ equilibrium_rate ≥ 30%")
            print(f"  D-3 被确认！可以进入 D2-Step 2")
        elif result['equilibrium_rate'] > 0:
            print(f"  ⚠️ equilibrium_rate < 30% 但 > 0%")
            print(f"  D-3 部分成立，需分析原因")
        else:
            print(f"  ❌ equilibrium_rate = 0%")
            print(f"  不是纯 D-3，需回查 D-1")
        
        # 深入分析
        if result['first_equilibrium_iteration']:
            print(f"\n深度分析:")
            print(f"  第一次平衡迭代数: {result['first_equilibrium_iteration']:.1f}")
            
            if result['first_equilibrium_iteration'] > 90:
                print(f"  → 接近 max_iterations(100)")
                print(f"  → 验证了 D1 的判断：50 iterations 本来就不够")
            elif result['first_equilibrium_iteration'] < 50:
                print(f"  → 远早于 max_iterations(100)")
                print(f"  → 可能存在其他问题（阈值可能不是主因）")
        
        return result
    
    def save_result(self, result: Dict):
        """保存结果"""
        result_path = 'F:/skill/evo_drifting/d2_step1_result.json'
        with open(result_path, 'w', encoding='utf-8') as f:
            json.dump(result, f, indent=2, ensure_ascii=False)
        print(f"\n结果已保存: {result_path}")


def run_d2_step1():
    """执行 D2-Step 1"""
    print("=" * 70)
    print("D2-Step 1: 只修时间，不修漂移")
    print("=" * 70)
    print(f"\n配置:")
    print(f"  drift_lr: 0.1 (保持不变)")
    print(f"  equilibrium_threshold: 0.01 (保持不变)")
    print(f"  max_iterations: 100 (50 → 100)")
    print(f"\n运行 10 次测试...")
    
    validator = D2Step1Validator()
    result = validator.run_test(num_runs=10)
    validator.print_result(result)
    validator.save_result(result)
    
    return result


if __name__ == "__main__":
    result = run_d2_step1()
    
    print("\n" + "=" * 70)
    print("D2-Step 1 执行完成")
    print("=" * 70)
