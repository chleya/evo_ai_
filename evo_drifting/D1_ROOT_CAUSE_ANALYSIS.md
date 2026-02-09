# D1: Evo-Drifting 收敛率根因分析

**基于真实E2E测试数据**

---

## 真实测试数据

| 指标 | 值 |
|------|-----|
| equilibrium_rate | 0.0% |
| avg_iterations | 50.0 |
| max_iterations | 50 |
| drift_lr | 0.1 |
| equilibrium_threshold | 0.01 |

---

## 根因分析

### 失败类型：D-3 (时间尺度错配)
**置信度**: 85%

### 证据

1. 平均迭代次数(50.0) = 最大迭代次数(50)
   → 系统达到最大迭代限制强制停止，而非自然收敛

2. drift_lr(0.1)可能过低
   → 每次迭代的漂移量太小，需要更多迭代才能检测到收敛

3. equilibrium_threshold(0.01)可能过高
   → 系统可能已经收敛，但阈值设置过于严格无法检测

---

## 修复策略

### 方案1：保守修复（推荐先试）

```python
config = {
    "drift_lr": 0.2,              # 从0.1 → 0.2 (2x)
    "equilibrium_threshold": 0.005,  # 从0.01 → 0.005 (2x宽松)
    "max_iterations": 100,        # 从50 → 100 (2x)
    "convergence_window": 5,
}
```

### 方案2：激进修复

```python
config = {
    "drift_lr": 0.3,
    "equilibrium_threshold": 0.001,
    "max_iterations": 200,
    "convergence_window": 10,
    "patience": 20,
}
```

### 方案3：自适应修复

```python
config = {
    "drift_lr": "adaptive",       # 自适应学习率
    "equilibrium_threshold": "adaptive",
    "max_iterations": 300,
    "convergence_window": "dynamic",
    "min_drift_for_adapt": 1e-4,
}
```

---

## 核心结论

**当前问题**: 系统在max_iterations内无法达到equilibrium_threshold

**根本原因**: 时间尺度不匹配
- drift_lr太小 → 每次漂移量不足
- max_iterations太短 → 没有足够时间收敛
- equilibrium_threshold太严格 → 即使收敛也无法检测

**修复方向**: 增加时间尺度（迭代次数）或放宽检测阈值

---

## 下一步

1. 应用保守修复配置
2. 运行E2E测试验证
3. 目标：收敛率从0% → ≥60%

---
*生成时间: 2026-02-06 19:07 GMT+8*
