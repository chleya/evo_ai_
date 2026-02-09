# Evo-AI Phase 3: 自动化持续演化框架

> Multi-Agent Collaboration Skill Implementation

**一句话描述**: 基于遗传算法的自动化 Agent 参数演化系统，支持 50 代持续演化验证。

## 核心功能

- **EvolutionEngine**: 演化引擎，支持基因组变异、交叉操作
- **EvaluationPipeline**: 评估流水线，批量评估个体适应度
- **SelectionStrategy**: 多种选择策略（锦标赛、轮盘赌、精英保留）
- **EvolutionLoop**: 主循环，支持收敛检测和自动停止

## 快速开始

```python
from evo_ai_phase03 import create_phase03_system

# 创建系统
engine, pipeline, loop = create_phase03_system(
    num_agents=8,
    max_generations=50,
    population_size=20
)

# 运行演化
result = loop.run()

# 查看结果
print(f"最终适应度: {result['summary']['final_avg_fitness']:.4f}")
print(f"演化提升: {result['summary']['improvement_rate']}")
```

## 文件结构

```
evo_ai_phase03.py
├── Individual           # 演化个体数据结构
├── GenerationResult     # 代演化结果
├── SelectionStrategy    # 选择策略抽象基类
│   ├── TournamentSelection    # 锦标赛选择
│   ├── RouletteWheelSelection # 轮盘赌选择
│   └── ElitismSelection       # 精英保留选择
├── EvaluationPipeline   # 评估流水线
├── EvolutionEngine      # 演化引擎
├── EvolutionLoop        # 演化主循环
└── create_phase03_system() # 便捷创建函数
```

## 使用示例

### 自定义基因组模板

```python
genome_schema = {
    'energy_efficiency_threshold': {
        'type': 'float', 'min': 0.01, 'max': 0.2, 'mutation_range': 0.1
    },
    'value_threshold': {
        'type': 'float', 'min': 0.3, 'max': 0.7, 'mutation_range': 0.1
    },
    'exploration_rate': {
        'type': 'float', 'min': 0.0, 'max': 0.3, 'mutation_range': 0.3
    }
}

engine, pipeline, loop = create_phase03_system(
    genome_schema=genome_schema,
    max_generations=100,
    population_size=30
)
```

### 运行并保存结果

```python
result = loop.run()

# 保存到文件
import json
with open('results/phase03_result.json', 'w') as f:
    json.dump(result, f, indent=2)
```

## 验证结果

| 指标 | 值 |
|------|-----|
| 实际代数 | 51 |
| 种群大小 | 20 |
| 最终平均适应度 | 0.499 |
| 最优适应度 | 0.599 |
| 演化提升率 | 60.48% |

## 依赖

- Python 3.10+
- 无外部依赖（标准库实现）

## License

MIT
