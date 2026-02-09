"""
D-Check 3: 关闭演化，看drift的基线

问题：avg_drift停在~0.06，是任务下界还是演化失败？
"""

import numpy as np
import sys

sys.path.insert(0, 'F:/skill/evo_drifting')

from controller import EvoDriftingController, DriftConfig


def check_baseline():
    """关闭演化，看drift停在哪"""
    
    print("=" * 70)
    print("D-Check 3: 关闭演化，检查drift基线")
    print("=" * 70)
    
    # 两种测试
    
    # 测试1：policy固定，看gen_output的drift
    print("\n测试1: policy固定，查看drift来源")
    print("-" * 50)
    
    fixed_policy = np.zeros(10)  # 假设这是"最优policy"
    drift_without_evolution = []
    
    for run in range(5):
        controller = EvoDriftingController(DriftConfig(
            evolution_rate=0,  # 关闭演化
        ))
        
        total_drift = 0
        for step in range(100):
            target = np.zeros(10)
            noise = np.random.randn(10) * 0.05  # 基线噪声
            gen = fixed_policy + noise
            drift = target - gen
            total_drift += np.linalg.norm(drift)
        
        avg = total_drift / 100
        drift_without_evolution.append(avg)
        print(f"  Run {run}: avg_drift = {avg:.4f}")
    
    # 测试2：使用controller.step，但不应用evolved_policy
    print("\n测试2: 调用step但不应用演化")
    print("-" * 50)
    
    drift_without_apply = []
    
    for run in range(5):
        controller = EvoDriftingController(DriftConfig(
            evolution_rate=0.01,
        ))
        
        policy = np.random.randn(10) * 0.1
        total_drift = 0
        
        for step in range(100):
            target = np.zeros(10)
            # 模拟：gen = policy + noise
            noise = np.random.randn(10) * 0.05
            gen = policy + noise
            drift = target - gen
            total_drift += np.linalg.norm(drift)
            
            # 调用step但不应用evolved_policy
            result = controller.step(
                gen_output=gen,
                target_output=target,
                state=policy,
                policy=policy
            )
            # **关键：不更新policy**
            # policy = result['evolved_policy']  # ← 这行被注释了
        
        avg = total_drift / 100
        drift_without_apply.append(avg)
        print(f"  Run {run}: avg_drift = {avg:.4f}")
    
    # 测试3：应用演化（对比）
    print("\n测试3: 应用演化（对比）")
    print("-" * 50)
    
    drift_with_apply = []
    
    for run in range(5):
        controller = EvoDriftingController(DriftConfig(
            evolution_rate=0.1,  # 放大
        ))
        
        policy = np.random.randn(10) * 0.1
        total_drift = 0
        
        for step in range(100):
            target = np.zeros(10)
            noise = np.random.randn(10) * 0.05
            gen = policy + noise
            drift = target - gen
            total_drift += np.linalg.norm(drift)
            
            result = controller.step(
                gen_output=gen,
                target_output=target,
                state=policy,
                policy=policy
            )
            # 关键：应用演化
            if result['evolved_policy'] is not None:
                policy = result['evolved_policy']
        
        avg = total_drift / 100
        drift_with_apply.append(avg)
        print(f"  Run {run}: avg_drift = {avg:.4f}")
    
    # 总结
    print("\n" + "=" * 70)
    print("总结")
    print("=" * 70)
    
    avg_no_evo = np.mean(drift_without_evolution)
    avg_no_apply = np.mean(drift_without_apply)
    avg_with_apply = np.mean(drift_with_apply)
    
    print(f"\n无演化（policy固定）: {avg_no_evo:.4f}")
    print(f"调用step但不应用:    {avg_no_apply:.4f}")
    print(f"应用演化:           {avg_with_apply:.4f}")
    
    print(f"\n关键问题：")
    if avg_no_apply > avg_with_apply * 1.1:
        print("  → 应用演化确实有效！")
    else:
        print("  → 应用演化几乎没有改善！")
    
    if avg_no_evo > 0.05:
        print(f"\n  基线drift = {avg_no_evo:.4f}")
        print(f"  → 存在不可压缩残差（噪声/离散化）")
        print(f"  → 0.05 可能是任务下界")


if __name__ == "__main__":
    check_baseline()
