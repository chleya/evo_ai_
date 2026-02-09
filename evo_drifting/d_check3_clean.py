"""
D-Check 3修正版：真正检查演化是否有效

问题：
- 测试1: policy固定，看drift基线
- 测试2: 不应用演化（但调用step）
- 测试3: 应用演化

期望：
- 测试1 ≈ 测试2（如果step调用不影响）
- 测试3 < 测试1（如果演化有效）
"""

import numpy as np
import sys

sys.path.insert(0, 'F:/skill/evo_drifting')

from controller import EvoDriftingController, DriftConfig


def clean_check():
    """干净的三对比测试"""
    
    print("=" * 70)
    print("D-Check 3: 干净的三对比测试")
    print("=" * 70)
    
    results = {
        'fixed_policy': [],
        'no_apply': [],
        'with_apply': []
    }
    
    # 测试1: policy固定，看drift基线
    print("\n测试1: policy固定（基线）")
    print("-" * 50)
    
    for run in range(5):
        total_drift = 0
        for step in range(100):
            target = np.zeros(10)
            # 固定policy = zeros
            gen = np.zeros(10) + np.random.randn(10) * 0.05
            drift = np.linalg.norm(target - gen)
            total_drift += drift
        avg = total_drift / 100
        results['fixed_policy'].append(avg)
        print(f"  Run {run}: {avg:.4f}")
    
    # 测试2: policy固定，但调用controller.step()
    print("\n测试2: policy固定 + 调用step()但不应用")
    print("-" * 50)
    
    for run in range(5):
        controller = EvoDriftingController(DriftConfig(evolution_rate=0))
        policy = np.zeros(10)  # 固定zeros
        total_drift = 0
        
        for step in range(100):
            target = np.zeros(10)
            # gen只来自policy，不来自演化
            gen = policy + np.random.randn(10) * 0.05
            
            # 调用step但不更新policy
            result = controller.step(
                gen_output=gen,
                target_output=target,
                state=policy,
                policy=policy
            )
            # 不更新policy
            
            drift = np.linalg.norm(target - gen)
            total_drift += drift
        
        avg = total_drift / 100
        results['no_apply'].append(avg)
        print(f"  Run {run}: {avg:.4f}")
    
    # 测试3: 应用演化
    print("\n测试3: 应用演化")
    print("-" * 50)
    
    for run in range(5):
        controller = EvoDriftingController(DriftConfig(evolution_rate=0.1))
        policy = np.zeros(10)  # 初始zeros
        total_drift = 0
        
        for step in range(100):
            target = np.zeros(10)
            # gen来自当前policy
            gen = policy + np.random.randn(10) * 0.05
            
            result = controller.step(
                gen_output=gen,
                target_output=target,
                state=policy,
                policy=policy
            )
            
            # 关键：应用演化
            if result['evolved_policy'] is not None:
                policy = result['evolved_policy']
            
            drift = np.linalg.norm(target - gen)
            total_drift += drift
        
        avg = total_drift / 100
        results['with_apply'].append(avg)
        print(f"  Run {run}: {avg:.4f}")
    
    # 分析
    print("\n" + "=" * 70)
    print("结果分析")
    print("=" * 70)
    
    avg_fixed = np.mean(results['fixed_policy'])
    avg_no_apply = np.mean(results['no_apply'])
    avg_with = np.mean(results['with_apply'])
    
    print(f"\n测试1 (固定policy基线): {avg_fixed:.4f}")
    print(f"测试2 (调用step不应用): {avg_no_apply:.4f}")
    print(f"测试3 (应用演化):       {avg_with:.4f}")
    
    print(f"\n关键问题1：演化是否有效？")
    if avg_with < avg_fixed:
        print(f"  YES! 演化减少了 {((avg_fixed - avg_with)/avg_fixed*100):.1f}% 的drift")
    else:
        print(f"  NO! 演化没有减少drift")
        print(f"  或drift增加 {((avg_with - avg_fixed)/avg_fixed*100):.1f}%")
    
    print(f"\n关键问题2：drift基线是多少？")
    print(f"  基线drift ≈ {avg_fixed:.4f}")
    print(f"  这就是"不可压缩残差"")
    
    print(f"\n结论:")
    print(f"  1. 存在不可压缩残差 ≈ {avg_fixed:.4f}")
    if avg_with < avg_fixed:
        print(f"  2. 演化有效，减少了drift")
        print(f"  3. 问题：为什么equilibrium_rate还是0%？")
    else:
        print(f"  2. 演化无效")
        print(f"  3. 这是结构性问题，不是参数问题")


if __name__ == "__main__":
    clean_check()
