# Bio-SEL (Self-Evolving Learning)

## 概述
Bio-SEL项目实现了受生物演化启发的自演化学习系统，融合了选择、演化和学习三大机制。

## 核心研究问题
1. 如何在AI系统中模拟自然选择？
2. 自演化机制如何提升学习效率？
3. 演化和学习如何协同作用？

## 目录结构
```
bio-sel/
├── README.md
├── theory/              # 理论框架
│   ├── sel_theory.py
│   ├── evolution_mechanism.py
│   └── integration.md
├── selection/          # 选择机制
│   ├── fitness_selection.py
│   ├── novelty_selection.py
│   └── multi_objective.py
├── evolution/          # 演化机制
│   ├── genetic_operators.py
│   ├── population.py
│   └── evolutionary_dynamics.py
├── learning/           # 学习机制
│   ├── hebbian.py
│   ├── reinforcement.py
│   └── meta_learning.py
├── experiments/        # 实验
│   ├── p0_mechanism.py
│   ├── p1_hebbian.py
│   ├── p2_neuromodulation.py
│   ├── p3_consolidation.py
│   └── p4_integration.py
└── results/            # 结果
    ├── analysis.py
    └── visualization.py
```

## 理论基础

### SEL理论
- Selection（选择）
- Evolution（演化）
- Learning（学习）

### 整合模型
```
个体 → 环境交互 → 选择压力 → 适应 → 演化 → 学习改进
```

### 演化机制
- 种群多样性维护
- 适应度驱动选择
- 遗传变异

## 核心机制

### 选择机制
- 适应度比例选择
- 新颖性选择
- 多目标选择

### 演化机制
- 遗传交叉
- 随机变异
- 种群更新

### 学习机制
- Hebbian学习
- 强化学习
- 元学习

## 实验阶段

### P0: 机制分析
- 识别5种核心生物学机制
- 机制有效性验证
- 机制相互作用分析

### P1: Hebbian学习
- 基础Hebbian规则
- 简单任务性能
- 收敛性分析

### P2: 神经调制
- 多巴胺调制
- 奖励预测
- 行为调节

### P3: 记忆巩固
- 短期记忆
- 长期巩固
- 遗忘机制

### P4: 整合验证
- 完整SEL系统
- 综合性能评估
- 边界条件测试

## 相关项目
- `bio-evo-cognitive-agi/` - Bio-Evo认知AGI
- `evo-selection/` - 选择机制
- `evo-evolution/` - 演化机制

---

## 文件清单
- [x] README.md
- [x] theory/sel_theory.py
- [x] theory/evolution_mechanism.py
- [x] theory/integration.md
- [x] selection/fitness_selection.py
- [x] selection/novelty_selection.py
- [x] selection/multi_objective.py
- [x] evolution/genetic_operators.py
- [x] evolution/population.py
- [x] evolution/evolutionary_dynamics.py
- [x] learning/hebbian.py
- [x] learning/reinforcement.py
- [x] learning/meta_learning.py
- [x] experiments/p0_mechanism.py
- [x] experiments/p1_hebbian.py
- [x] experiments/p2_neuromodulation.py
- [x] experiments/p3_consolidation.py
- [x] experiments/p4_integration.py
- [x] results/analysis.py
- [x] results/visualization.py
