# Evo-Loop

## 概述
Evo-Loop模块实现执行闭环，将演化过程与执行反馈紧密结合。

## 核心功能
- 演化-执行循环
- 反馈整合
- 在线学习
- 自适应调整

## 目录结构
```
evo_loop/
├── README.md
├── __init__.py
├── base.py              # 闭环基类
├── execution.py         # 执行引擎
├── feedback.py          # 反馈处理
├── adaptation.py        # 自适应机制
├── convergence.py       # 收敛检测
├── result.py            # 结果管理
└── tests/
    ├── test_loop.py
    └── test_convergence.py
```

## 核心机制

### 1. 演化-执行循环
```
演化 → 生成 → 执行 → 评估 → 选择 → 演化
```

### 2. 反馈整合
- 即时反馈处理
- 历史反馈积累
- 趋势分析

### 3. 在线学习
- 实时适应
- 增量优化
- 动态调整

### 4. 收敛检测
- 适应度收敛
- 行为收敛
- 多样性检测

## 使用示例
```python
from evo_loop import EvoLoop

loop = EvoLoop(
    population_size=100,
    max_generations=1000,
    feedback_window=50
)

for generation in loop.run():
    individual = generation.create()
    result = individual.execute()
    feedback = loop.process_feedback(result)
    loop.adapt(feedback)
```

## 相关项目
- `evo_selection/` - 选择机制
- `evo_memory/` - 记忆系统
- `evo_drifting/` - MIT Drifting范式

---

## 文件清单
- [x] README.md
- [x] __init__.py
- [x] base.py
- [x] execution.py
- [x] feedback.py
- [x] adaptation.py
- [x] convergence.py
- [x] result.py
- [x] tests/test_loop.py
- [x] tests/test_convergence.py
