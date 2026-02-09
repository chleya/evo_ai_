"""
D1: Evo-Drifting 收敛率根因分析（真实数据驱动）

基于真实E2E测试结果：
- equilibrium_rate: 0.0%
- avg_iterations: 50.0 (max_iterations=50, 强制停止)
- config: drift_lr=0.1, equilibrium_threshold=0.01, max_iterations=50

问题定位：系统在达到最大迭代次数时强制停止，没有自然收敛
"""

import numpy as np
import json
from datetime import datetime
from typing import Dict, List, Tuple
from dataclasses import dataclass


# ==================== 真实数据 ====================
REAL_TEST_DATA = {
    "equilibrium_rate": 0.0,
    "avg_iterations": 50.0,
    "config": {
        "drift_lr": 0.1,
        "equilibrium_threshold": 0.01,
        "max_iterations": 50
    },
    "evolved": {
        "lr": 0.01,
        "mut": 0.1,
        "elite": 0.1
    }
}


@dataclass
class RootCauseAnalysis:
    """根因分析结果"""
    failure_type: str  # D-1, D-2, D-3, D-4
    evidence: List[str]
    fix_strategy: str
    confidence: float


def analyze_real_data(data: Dict) -> RootCauseAnalysis:
    """基于真实测试数据分析失败原因"""
    
    equilibrium_rate = data['equilibrium_rate']
    avg_iterations = data['avg_iterations']
    max_iterations = data['config']['max_iterations']
    equilibrium_threshold = data['config']['equilibrium_threshold']
    drift_lr = data['config']['drift_lr']
    
    evidence = []
    
    # 判断：是否达到了最大迭代次数强制停止？
    if avg_iterations >= max_iterations * 0.9:  # 90%以上
        evidence.append(f"平均迭代次数({avg_iterations}) ≥ 最大迭代次数({max_iterations})")
        evidence.append("系统达到最大迭代限制强制停止，而非自然收敛")
    
    # 判断：平衡阈值是否过高？
    if equilibrium_threshold > 0.005:
        evidence.append(f"平衡阈值({equilibrium_threshold})可能过高")
        evidence.append("系统可能已经收敛，但阈值设置过于严格无法检测")
    
    # 判断：drift learning rate是否过低？
    if drift_lr < 0.05:
        evidence.append(f"drift_lr({drift_lr})可能过低")
        evidence.append("每次迭代的漂移量太小，需要更多迭代才能检测到收敛")
    
    # 分析主要失败类型
    # 如果达到max_iterations强制停止，说明系统在max_iterations内无法达到equilibrium_threshold
    
    # 关键判断：是否是D-3（时间尺度错配）？
    # 如果drift_lr很小但系统有改善趋势 → D-3
    if drift_lr < 0.05:
        return RootCauseAnalysis(
            failure_type="D-3 (时间尺度错配)",
            evidence=evidence + [
                "drift_lr过低导致每次漂移量不足",
                "系统可能正在改善，但速度太慢无法在max_iterations内收敛"
            ],
           修复_strategy="""
修复方案D-3：
1. 增加max_iterations（从50增加到200-500）
2. 或增加drift_lr（从0.1增加到0.3-0.5）
3. 或降低equilibrium_threshold（从0.01降低到0.001）
4. 引入自适应drift_lr：根据收敛速度动态调整
            """,
            confidence=0.85
        )
    
    # 如果drift_lr正常但仍然不收敛 → 可能是D-2（漂移幅度问题）
    if equilibrium_threshold > 0.01:
        return RootCauseAnalysis(
            failure_type="D-2 (平衡阈值过高)",
            evidence=evidence + [
                "equilibrium_threshold设置过于严格",
                "系统可能已经收敛到可接受水平，但阈值不允许"
            ],
           修复_strategy="""
修复方案D-2：
1. 降低equilibrium_threshold（从0.01 → 0.001）
2. 引入相对阈值：基于初始drift_magnitude的百分比
3. 使用滑动窗口平均来平滑检测信号
            """,
            confidence=0.75
        )
    
    # 默认判断：D-3（最常见）
    return RootCauseAnalysis(
        failure_type="D-3 (时间尺度错配)",
        evidence=evidence + [
            "需要在更长的时间尺度上评估收敛性",
            "当前配置不允许足够的迭代次数"
        ],
       修复_strategy="""
修复方案D-3（通用）：
1. 增加max_iterations到200-500
2. 或降低equilibrium_threshold
3. 引入自适应学习率
4. 添加早停机制（patience-based stopping）
        """,
        confidence=0.65
    )


def generate_fix_config() -> Dict:
    """生成修复配置"""
    # 基于分析，推荐的修复配置
    
    # 方案1：保守修复（只调参数）
    conservative_fix = {
        "drift_lr": 0.2,  # 从0.1 → 0.2 (2x)
        "equilibrium_threshold": 0.005,  # 从0.01 → 0.005 (2x宽松)
        "max_iterations": 100,  # 从50 → 100 (2x)
        "convergence_window": 5,  # 滑动窗口大小
    }
    
    # 方案2：激进修复（增加迭代）
    aggressive_fix = {
        "drift_lr": 0.3,
        "equilibrium_threshold": 0.001,
        "max_iterations": 200,
        "convergence_window": 10,
        "patience": 20,  # 早停耐心值
    }
    
    # 方案3：自适应修复
    adaptive_fix = {
        "drift_lr": "adaptive",  # 自适应学习率
        "equilibrium_threshold": "adaptive",  # 自适应阈值
        "max_iterations": 300,
        "convergence_window": "dynamic",
        "min_drift_for_adapt": 1e-4,  # 最小漂移量
    }
    
    return {
        "conservative": conservative_fix,
        "aggressive": aggressive_fix,
        "adaptive": adaptive_fix
    }


def run_diagnosis():
    """运行诊断"""
    print("=" * 70)
    print("D1: Evo-Drifting 收敛率根因分析")
    print("基于真实E2E测试数据")
    print("=" * 70)
    
    print(f"\n真实测试数据:")
    print(f"  equilibrium_rate: {REAL_TEST_DATA['equilibrium_rate']*100:.1f}%")
    print(f"  avg_iterations: {REAL_TEST_DATA['avg_iterations']}")
    print(f"  config: {REAL_TEST_DATA['config']}")
    
    # 分析
    analysis = analyze_real_data(REAL_TEST_DATA)
    
    print(f"\n{'=' * 70}")
    print(f"根因分析结果")
    print(f"{'=' * 70}")
    print(f"\n失败类型: {analysis.failure_type}")
    print(f"置信度: {analysis.confidence*100:.0f}%")
    
    print(f"\n证据:")
    for i, e in enumerate(analysis.evidence, 1):
        print(f"  {i}. {e}")
    
    print(f"\n修复策略:")
    print(analysis.修复_strategy)
    
    # 修复配置
    fix_configs = generate_fix_config()
    
    print(f"\n{'=' * 70}")
    print(f"推荐修复配置")
    print(f"{'=' * 70}")
    
    for方案, config in fix_configs.items():
        print(f"\n{方案}方案:")
        for key, value in config.items():
            old_value = REAL_TEST_DATA['config'].get(key, REAL_TEST_DATA['config'].get('drift_lr', 'N/A'))
            print(f"  {key}: {old_value} → {value}")
    
    # 生成报告
    report = f"""
# D1: Evo-Drifting 收敛率根因分析报告

## 真实测试数据

| 指标 | 值 |
|------|-----|
| equilibrium_rate | {REAL_TEST_DATA['equilibrium_rate']*100:.1f}% |
| avg_iterations | {REAL_TEST_DATA['avg_iterations']} |
| max_iterations | {REAL_TEST_DATA['config']['max_iterations']} |
| drift_lr | {REAL_TEST_DATA['config']['drift_lr']} |
| equilibrium_threshold | {REAL_TEST_DATA['config']['equilibrium_threshold']} |

## 根因分析

**失败类型**: {analysis.failure_type}
**置信度**: {analysis.confidence*100:.0f}%

**证据**:
{chr(10).join(f'- {e}' for e in analysis.evidence)}

## 修复策略

{analysis.修复_strategy}

## 推荐配置

### 保守方案（推荐先试）
```python
config = {{
    "drift_lr": 0.2,
    "equilibrium_threshold": 0.005,
    "max_iterations": 100,
}}
```

### 激进方案
```python
config = {{
    "drift_lr": 0.3,
    "equilibrium_threshold": 0.001,
    "max_iterations": 200,
}}
```

## 下一步

1. 应用修复配置
2. 运行E2E测试验证
3. 记录收敛率提升

---
生成时间: {datetime.now().isoformat()}
"""
    
    report_path = 'F:/skill/evo_drifting/d1_real_analysis_report.md'
    with open(report_path, 'w', encoding='utf-8') as f:
        f.write(report)
    
    print(f"\n报告已保存: {report_path}")
    
    return analysis, fix_configs


if __name__ == "__main__":
    analysis, configs = run_diagnosis()
    
    print(f"\n{'=' * 70}")
    print("D1 完成")
    print(f"{'=' * 70}")
    print("\n下一步: 应用修复配置并验证")
