# Evo-DFA 精度提升计划

**日期**: 2026-02-06  
**当前状态**: 80-95% → **目标**: ≥95%

---

## 当前性能基准

| 网络深度 | 当前精度 | 目标精度 | 差距 |
|----------|----------|----------|------|
| 2层 | >95% | ≥95% | ✅ 已达标 |
| 4层 | >90% | ≥95% | -5% |
| 8层 | >80% | ≥95% | -15% |

---

## 精度损失原因分析

### 主要因素

| 因素 | 影响 | 层级 |
|------|------|------|
| 梯度信号衰减 | DFA反馈在深层衰减 | 8层+ |
| 随机反馈权重 | B矩阵是随机的，不最优 | 全部 |
| 学习率不匹配 | 前向/反馈需要不同LR | 全部 |
| 激活函数选择 | ReLU在深层效果差 | 8层+ |

### 根本原因

```
深层网络精度损失链:
1. 输出层误差 e = y - ŷ
2. B₁ @ e → ∂L/∂W₁ (信号衰减)
3. B₂ @ e → ∂L/∂W₂ (信号再衰减)
4. ...
n. 深层梯度微弱 → 收敛慢/精度低
```

---

## 修复策略

### 策略1: 学习率优化 (快速修复)

```python
# 当前配置
current_config = {
    "lr": 0.01,
    "feedback_lr": 0.001,  # 反馈权重学习率太低
    "momentum": 0.0,
}

# 优化配置
optimized_config = {
    "lr": 0.02,           # 2x前向权重学习率
    "feedback_lr": 0.005, # 5x反馈权重学习率
    "momentum": 0.9,       # 添加动量加速
    "layer_lrs": {        # 层特定学习率
        0: 0.03,          # 第一层需要更高LR
        1: 0.02,
        2: 0.015,
    }
}
```

**预期提升**: +3-5%

### 策略2: 反馈权重初始化 (中速修复)

```python
# 问题：当前使用标准随机初始化
# 方案：使用正交初始化或缩放初始化

def improved_feedback_init(feedback_weight, std=0.1):
    """缩放反馈权重以保持信号强度"""
    with torch.no_grad():
        # 正交初始化
        torch.nn.init.orthogonal_(feedback_weight)
        # 缩放到合适范围
        feedback_weight.mul_(std)
    return feedback_weight
```

**预期提升**: +5-8%

### 策略3: 残差连接 (深度修复)

```python
# 为8+层网络添加残差连接

class ResidualDFALayer(nn.Module):
    def __init__(self, in_features, out_features, feedback_size=None):
        super().__init__()
        self.linear = nn.Linear(in_features, out_features)
        self.shortcut = nn.Identity() if in_features == out_features else nn.Linear(in_features, out_features)
    
    def forward(self, x, targets=None):
        return self.linear(x) + self.shortcut(x)  # 残差
```

**预期提升**: +8-12% (8层网络)

### 策略4: 多尺度反馈 (高级修复)

```python
# 同时使用多个反馈矩阵

class MultiScaleDFA(nn.Module):
    def __init__(self, layer_sizes, feedback_scales=[1, 2, 4]):
        super().__init__()
        self.feedbacks = nn.ModuleList([
            nn.Linear(layer_sizes[-1], layer_sizes[i], bias=False)
            for i in range(len(layer_sizes)-1)
        ])
        self.feedback_scales = feedback_scales
    
    def forward(self, x, targets=None):
        error = targets - x[-1]
        grads = []
        for f, scale in zip(self.feedbacks, self.feedback_scales):
            grads.append(f(error) * scale)
        return grads
```

**预期提升**: +10-15% (深层网络)

---

## 实施路线图

### 阶段1: 快速优化 (30分钟)
目标: 4层网络达到≥95%

| 修复 | 方法 | 预期 |
|------|------|------|
| LR优化 | 增大lr + momentum | +3% |
| 反馈LR | 5x反馈权重LR | +2% |
| **合计** | - | **+5%** |

### 阶段2: 深度优化 (1小时)
目标: 8层网络达到≥90%

| 修复 | 方法 | 预期 |
|------|------|------|
| 残差连接 | 添加skip connections | +8% |
| 反馈初始化 | 缩放正交初始化 | +5% |
| **合计** | - | **+13%** |

### 阶段3: 高级优化 (2小时)
目标: 8层网络达到≥95%

| 修复 | 方法 | 预期 |
|------|------|------|
| 多尺度反馈 | 3个反馈矩阵 | +10% |
| 课程学习 | 渐进深度训练 | +5% |
| **合计** | - | **+15%** |

---

## 验证计划

### 测试配置

```python
test_config = {
    "layer_configs": [
        [784, 512, 10],      # 2层
        [784, 512, 256, 10], # 4层
        [784, 512, 256, 128, 10], # 8层
    ],
    "target_rates": {
        "2层": 0.95,
        "4层": 0.95,
        "8层": 0.95,
    },
    "epochs": 100,
    "batch_size": 64
}
```

### 验证指标

| 指标 | 阈值 |
|------|------|
| 2层精度 | ≥95% |
| 4层精度 | ≥95% |
| 8层精度 | ≥95% |
| 收敛速度 | ≤50 epochs |

---

## 预期结果

### 修复后性能

| 网络深度 | 当前 | 阶段1 | 阶段2 | 阶段3 |
|----------|------|-------|-------|-------|
| 2层 | >95% | >95% | >95% | >95% |
| 4层 | >90% | >95% | >95% | >95% |
| 8层 | >80% | - | >90% | >95% |

### Phase II影响

| 任务 | 依赖DFA精度 |
|------|------------|
| Evo-Drifting | 部分依赖 |
| Multi-agent | 高依赖 |
| 综合系统 | 高依赖 |

---

## 下一步

是否执行Evo-DFA精度提升？

1. **执行**: 运行阶段1快速优化
2. **修改**: 根据结果调整策略
3. **验证**: 测试所有层配置

*计划生成时间: 2026-02-06 20:05 GMT+8*
