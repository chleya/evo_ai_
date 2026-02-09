# Evo-Selection

## 概述
Evo-Selection模块实现演化算法中的选择机制，负责从种群中选择优秀的个体进行繁殖。

## 核心功能
- 适应度比例选择
- 锦标赛选择
- 排名选择
- 拥挤距离选择
- 多目标选择

## 目录结构
```
evo_selection/
├── README.md
├── __init__.py
├── base.py              # 选择基类
├── fitness_selection.py # 适应度比例选择
├── tournament.py        # 锦标赛选择
├── rank_selection.py    # 排名选择
├── crowding.py          # 拥挤距离选择
├── nsga2.py             # NSGA-II选择
├── quality.py           # 质量评估
└── tests/
    ├── test_selection.py
    └── test_quality.py
```

## 选择算法

### 1. 适应度比例选择 (Roulette Wheel)
- 基于适应度的概率选择
- 优点：简单直观
- 缺点：容易陷入局部最优

### 2. 锦标赛选择 (Tournament)
- 随机选择k个个体进行竞争
- 优点：保持多样性
- 缺点：选择压力可调

### 3. 排名选择 (Rank-based)
- 根据适应度排名进行选择
- 优点：避免过早收敛
- 缺点：收敛速度较慢

### 4. 拥挤距离选择 (Crowding Distance)
- 在NSGA-II中使用
- 优点：保持种群多样性
- 缺点：计算复杂度较高

## 使用示例
```python
from evo_selection import TournamentSelection, NSGA2Selection

# 锦标赛选择
selector = TournamentSelection(tournament_size=3)
selected = selector.select(population, fitness_scores)

# NSGA-II多目标选择
selector = NSGA2Selection()
pareto_fronts = selector.select(population, objectives)
```

## 相关项目
- `evo_drifting/` - MIT Drifting范式
- `evo_meta/` - 元认知系统
- `evo_ai/` - 核心AI系统

---

## 文件清单
- [x] README.md
- [x] __init__.py
- [x] base.py
- [x] fitness_selection.py
- [x] tournament.py
- [x] rank_selection.py
- [x] crowding.py
- [x] nsga2.py
- [x] quality.py
- [x] tests/test_selection.py
- [x] tests/test_quality.py
