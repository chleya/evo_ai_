# Evo-Memory Phase 1: 演化记忆模块

> 模式存储与匹配系统

**一句话描述**: 基于历史经验的模式存储与智能匹配系统，支持策略复用与权重演化。

## 核心功能

- **PatternStorage**: 模式存储层，管理成功/失败模式
- **PatternMatcher**: 模式匹配器，计算状态相似度
- **StrategyReuser**: 策略复用层，决定何时复用历史策略

## 快速开始

```python
from evo_memory import PatternStorage, PatternMatcher, StrategyReuser

# 初始化组件
storage = PatternStorage(max_patterns=50)
matcher = PatternMatcher(
    similarity_threshold=0.6,
    min_success_rate=0.3
)
reuser = StrategyReuser(
    storage, matcher,
    reuse_probability=0.7,
    exploration_rate=0.2
)

# 存储成功模式
pattern_id = storage.store_pattern(
    pattern_type='task_selection',
    pattern_features={'task_value': 0.8, 'energy_cost': 10},
    success=True,
    energy_gain=5.0
)

# 查找相似模式
current_state = {'task_value': 0.75, 'energy_cost': 11}
matches = matcher.find_similar_patterns(current_state, storage.get_patterns_by_type('task_selection'))

# 决定是否复用
should_reuse, best = matcher.should_reuse(matches)
if should_reuse:
    result, action = reuser._execute_reuse(current_state, best, 'task_selection')
```

## 文件结构

```
evo_memory/
├── __init__.py           # 模块入口
├── pattern_storage.py    # 模式存储层
├── pattern_matcher.py    # 模式匹配器
├── strategy_reuser.py    # 策略复用层
└── test_mvp.py          # MVP 测试
```

## 使用示例

### 模式存储

```python
from evo_memory import PatternStorage

storage = PatternStorage(max_patterns=30)

# 存储成功模式
storage.store_pattern(
    pattern_type='task_selection',
    pattern_features={'task_value': 0.7, 'energy_cost': 12},
    success=True,
    energy_gain=4.5,
    metadata={'context': 'high_value_task'}
)

# 存储失败模式
storage.store_pattern(
    pattern_type='task_selection',
    pattern_features={'task_value': 0.2, 'energy_cost': 5},
    success=False,
    energy_gain=-1.0
)

# 获取统计数据
print(storage.get_stats())
```

### 模式匹配

```python
from evo_memory import PatternMatcher

matcher = PatternMatcher(
    similarity_threshold=0.5,
    min_success_rate=0.3,
    use_weighted_similarity=True
)

# 设置特征权重
matcher.set_feature_weight('task_value', 0.4)
matcher.set_feature_weight('energy_cost', 0.3)

# 查找匹配
current_state = {'task_value': 0.65, 'energy_cost': 11}
patterns = storage.get_patterns_by_type('task_selection')
matches = matcher.find_similar_patterns(current_state, patterns, max_results=5)

for m in matches:
    print(f"模式: {m.pattern_id}")
    print(f"  相似度: {m.similarity:.3f}")
    print(f"  成功率: {m.success_rate:.1%}")
    print(f"  置信度: {m.confidence:.3f}")
```

### 完整流程

```python
# 决策循环
for cycle in range(100):
    # 获取当前状态
    state = get_current_state()
    
    # 决定策略
    result, action = reuser.decide_and_execute(state, 'task_selection')
    
    # 执行行动
    success = execute_action(action)
    energy_change = get_energy_change()
    
    # 记录结果
    reuser.record_outcome(result, success, energy_change)
    
    # 存储新模式（如果需要）
    if should_store_new_pattern(state, success):
        storage.store_pattern(
            pattern_type='task_selection',
            pattern_features=extract_features(state),
            success=success,
            energy_gain=energy_change
        )
```

## 验证结果

| 指标 | 值 |
|------|-----|
| 模式存储数 | 30 |
| 复用率 | 34% |
| 复用成功率 | 79.4% |
| 平均置信度 | 0.669 |
| 匹配率 | 100% |

## 依赖

- Python 3.10+
- 无外部依赖（标准库实现）

## License

MIT
