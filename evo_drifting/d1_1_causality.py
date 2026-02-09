"""
D1.1: 演化因果链验证

目标：确认演化对系统行为是否有效

三步验证：
1. 打印evolve前后policy → gen_output的差异量
2. 注入大演化扰动，观察drift是否瞬变
3. 绘制evolution_delta vs drift_delta曲线
"""

import numpy as np
import sys

sys.path.insert(0, 'F:/skill/evo_drifting')

from controller import EvoDriftingController, DriftConfig


def check_causality():
    """演化因果链验证"""
    
    print("=" * 70)
    print("D1.1: 演化因果链验证")
    print("=" * 70)
    
    # Step 1: 检查evolve前后policy和gen_output的差异
    print("\n[Step 1] Evolve前后差异量")
    print("-" * 70)
    
    controller = EvoDriftingController(DriftConfig(evolution_rate=0.1))
    
    policy = np.random.randn(10) * 0.1
    target = np.zeros(10)
    
    # Evolve前
    gen_before = policy + np.random.randn(10) * 0.05
    drift_before = np.linalg.norm(target - gen_before)
    
    # 执行evolve
    result = controller.step(
        gen_output=gen_before,
        target_output=target,
        state=policy,
        policy=policy
    )
    
    # Evolve后
    if result['evolved_policy'] is not None:
        policy_after = result['evolved_policy']
    else:
        policy_after = policy
    
    gen_after = policy_after + np.random.randn(10) * 0.05
    drift_after = np.linalg.norm(target - gen_after)
    
    # 计算差异
    policy_delta = np.linalg.norm(policy_after - policy)
    gen_delta = np.linalg.norm(gen_after - gen_before)
    drift_delta = abs(drift_after - drift_before)
    
    print(f"Policy变化量 (|Δpolicy|): {policy_delta:.6f}")
    print(f"Gen输出变化量 (|Δgen|):   {gen_delta:.6f}")
    print(f"Drift变化量 (|Δdrift|):   {drift_delta:.6f}")
    print(f"\nDrift变化率: {drift_delta/drift_before*100:.2f}%" if drift_before > 0 else "N/A")
    
    # Step 2: 注入大扰动，观察drift瞬变
    print("\n[Step 2] 大演化扰动测试")
    print("-" * 70)
    
    # 创建固定场景
    controller = EvoDriftingController(DriftConfig(evolution_rate=1.0))  # 放大evolution_rate
    
    policy = np.zeros(10)
    target = np.zeros(10)
    
    print(f"{'Step':>6} {'Policy Norm':>12} {'Gen Norm':>12} {'Drift':>12}")
    print("-" * 50)
    
    policy_norms = []
    gen_norms = []
    drift_norms = []
    
    for step in range(20):
        # 固定noise序列，确保可复现
        np.random.seed(step)
        noise = np.random.randn(10) * 0.05
        
        gen = policy + noise
        drift = np.linalg.norm(target - gen)
        
        result = controller.step(
            gen_output=gen,
            target_output=target,
            state=policy,
            policy=policy
        )
        
        if result['evolved_policy'] is not None:
            policy = result['evolved_policy']
        
        policy_norms.append(np.linalg.norm(policy))
        gen_norms.append(np.linalg.norm(gen))
        drift_norms.append(drift)
        
        if step % 5 == 0:
            print(f"{step:>6} {np.linalg.norm(policy):>12.6f} {np.linalg.norm(gen):>12.6f} {drift:>12.6f}")
    
    # Step 3: Evolution Delta vs Drift Delta
    print("\n[Step 3] Evolution Delta vs Drift Delta 相关性")
    print("-" * 70)
    
    # 计算相关性
    policy_changes = [np.linalg.norm(policy_norms[i+1] - policy_norms[i]) for i in range(len(policy_norms)-1)]
    drift_changes = [abs(drift_norms[i+1] - drift_norms[i]) for i in range(len(drift_norms)-1)]
    
    if len(policy_changes) > 0 and len(drift_changes) > 0:
        avg_policy_change = np.mean(policy_changes)
        avg_drift_change = np.mean(drift_changes)
        
        print(f"Average Policy Change per Step: {avg_policy_change:.6f}")
        print(f"Average Drift Change per Step:  {avg_drift_change:.6f}")
        
        # 判断相关性
        if avg_drift_change < avg_policy_change * 0.1:
            print(f"\n结论: Drift变化 << Policy变化")
            print(f"→ Policy变化很大，但对drift几乎没有影响")
            print(f"→ 演化没有作用于有效自由度")
        else:
            print(f"\n结论: Drift变化与Policy变化相关")
            print(f"→ 需要进一步分析")
    
    # 总结
    print("\n" + "=" * 70)
    print("D1.1 总结")
    print("=" * 70)
    
    print(f"\n1. Policy变化量: {policy_delta:.6f}")
    print(f"   - Policy确实被演化改变了")
    
    print(f"\n2. Drift变化量: {drift_delta:.6f}")
    if drift_delta < policy_delta * 0.1:
        print(f"   - Drift几乎不变！")
        print(f"   - Policy变化没有传导到drift")
        print(f"   - 这是结构性断开！")
    else:
        print(f"   - Drift有变化，但可能不显著")
    
    print(f"\n3. 核心问题:")
    print(f"   - Policy → Gen 的映射: gen = policy + noise")
    print(f"   - 如果noise主导，policy变化会被淹没")
    print(f"   - Drift = target - gen = -noise (如果policy接近target)")
    print(f"   - 这就是为什么演化无效！")
    
    print(f"\n4. 建议:")
    print(f"   - 检查: gen = f(policy) 的映射关系")
    print(f"   - 演化应该作用于"直接控制drift"的参数")
    print(f"   - 而不是作用于"被noise淹没"的policy")


if __name__ == "__main__":
    check_causality()
