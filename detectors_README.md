# No-Backprop 验证器

> 涌现行为检测与验证工具集

**一句话描述**: 无反向传播的涌现行为检测系统，包含统计显著性、适应性价值、不可约性等多维度验证。

## 核心检测器

- **StatisticalPatternDetector**: 统计显著性模式检测
- **AdaptiveValueEvaluator**: 适应性价值评估
- **IrreducibilityChecker**: 不可约性检测
- **CrossRunConsistency**: 跨运行一致性检测

## 快速开始

```python
from detectors import (
    StatisticalPatternDetector,
    AdaptiveValueEvaluator,
    IrreducibilityChecker,
    CrossRunConsistency
)

# 初始化检测器
stat_detector = StatisticalPatternDetector()
value_evaluator = AdaptiveValueEvaluator()
irreducibility_checker = IrreducibilityChecker()
consistency_checker = CrossRunConsistency()

# 运行检测
results = {
    'statistical': stat_detector.detect(run_data),
    'adaptive_value': value_evaluator.detect(performance_data),
    'irreducibility': irreducibility_checker.check(system_data),
    'consistency': consistency_checker.verify(run_history)
}

# 综合评估
emergence_detected = all([
    results['statistical']['is_significant'],
    results['adaptive_value']['has_adaptive_value'],
    results['irreducibility']['is_irreducible'],
    results['consistency']['is_consistent']
])
```

## 文件结构

```
detectors/
├── statistical_pattern_detector.py   # 统计显著性检测
├── adaptive_value_evaluator.py       # 适应性价值评估
├── irreducibility_checker.py         # 不可约性检测
├── cross_run_consistency.py          # 跨运行一致性检测
└── emergence_detector.py            # 综合涌现检测器
```

## 使用示例

### 统计显著性检测

```python
from statistical_pattern_detector import StatisticalPatternDetector

detector = StatisticalPatternDetector()

# 检测模式统计显著性
run_data = {
    'f_obs': 0.15,          # 观察到的模式频率
    'f_random': 0.03,      # 随机基线频率
    'T_pattern': 150,       # 模式持续时间
    'decision_cycles': 10    # 决策周期数
}

result = detector.detect(run_data)

print(f"显著性: {result['is_significant']}")
print(f"频率比: {result['metrics']['frequency_ratio']:.2f}")
print(f"置信度: {result['confidence']:.3f}")
```

### 适应性价值评估

```python
from adaptive_value_evaluator import AdaptiveValueEvaluator

evaluator = AdaptiveValueEvaluator()

# 评估适应性价值
performance_data = {
    'survival_rate': 0.95,
    'energy_growth_rate': 0.15,
    'decision_efficiency': 0.88,
    'with_emergence': {
        'survival_rate': 0.95,
        'energy_growth_rate': 0.15,
        'decision_efficiency': 0.88
    },
    'without_emergence': {
        'survival_rate': 0.70,
        'energy_growth_rate': 0.08,
        'decision_efficiency': 0.65
    }
}

result = evaluator.detect(performance_data)

print(f"有价值: {result['has_adaptive_value']}")
print(f"存活提升: {result['metrics']['survival_improvement']:.2%}")
print(f"效率提升: {result['metrics']['efficiency_improvement']:.2%}")
```

### 不可约性检测

```python
from irreducibility_checker import IrreducibilityChecker

checker = IrreducibilityChecker()

# 检测不可约性
system_data = {
    'subsystem_outputs': [0.85, 0.82, 0.88],  # 子系统输出
    'combined_output': 0.87,                  # 组合输出
    'interaction_matrix': [[1, 0.2], [0.3, 1]]  # 交互矩阵
}

result = checker.check(system_data)

print(f"不可约: {result['is_irreducible']}")
print(f"涌现增益: {result['metrics']['emergence_gain']:.3f}")
```

### 跨运行一致性检测

```python
from cross_run_consistency import CrossRunConsistency

checker = CrossRunConsistency()

# 检测跨运行一致性
run_history = [
    {'run_id': 1, 'pattern_freq': 0.15, 'success_rate': 0.82},
    {'run_id': 2, 'pattern_freq': 0.16, 'success_rate': 0.85},
    {'run_id': 3, 'pattern_freq': 0.14, 'success_rate': 0.83},
]

result = checker.verify(run_history)

print(f"一致: {result['is_consistent']}")
print(f"频率稳定性: {result['metrics']['frequency_stability']:.3f}")
```

### 综合涌现检测

```python
from emergence_detector import EmergenceDetector

detector = EmergenceDetector()

# 综合检测
data = {
    'run_data': {...},
    'performance_data': {...},
    'system_data': {...},
    'run_history': [...]
}

result = detector.detect_all(data)

print(f"涌现检测结果: {result['overall_detected']}")
print(f"置信度: {result['overall_confidence']:.3f}")
for detector_name, detector_result in result['detectors'].items():
    print(f"  - {detector_name}: {detector_result['passed']}")
```

## 配置

检测器使用 `emergence_protocol.yaml` 配置文件：

```yaml
thresholds:
  statistical:
    frequency_ratio: 3.0
    min_duration_multiplier: 10
  adaptive_value:
    min_survival_improvement: 0.1
    min_energy_improvement: 0.05
    min_efficiency_improvement: 0.1
    weights:
      survival: 0.4
      energy: 0.3
      efficiency: 0.3
  irreducibility:
    emergence_gain_threshold: 0.05
    synergy_threshold: 0.1
```

## 验证指标

| 检测器 | 关键指标 | 阈值 |
|--------|---------|------|
| 统计显著性 | 频率比 | ≥ 3.0 |
| 适应性价值 | 存活提升 | ≥ 10% |
| 不可约性 | 涌现增益 | ≥ 0.05 |
| 跨运行一致性 | 频率稳定性 | ≥ 0.8 |

## 依赖

- Python 3.10+
- PyYAML
- numpy

## License

MIT
