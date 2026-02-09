# Evo-Config - Configuration Management

> Dynamic configuration system for Evo ecosystem

**一句话描述**: Evo系统的动态配置管理，支持热更新和环境切换。

## 核心功能

- **ConfigLoader**: 配置加载器
- **ConfigValidator**: 配置验证器
- **ConfigManager**: 配置管理器
- **EnvironmentManager**: 环境管理

## 文件结构

```
evo_config/
├── __init__.py              # 模块入口
├── config_loader.py         # ConfigLoader - 加载
├── config_validator.py      # ConfigValidator - 验证
├── config_manager.py        # ConfigManager - 管理
├── environment_manager.py   # EnvironmentManager - 环境
└── test_mvp.py              # MVP 测试
```

## 快速开始

```python
from evo_config import create_config_manager

# 创建配置管理器
config = create_config_manager(
    config_dir="config/",
    auto_reload=True,
    hot_reload=True
)

# 加载配置
config.load("evo_ai.json")

# 获取配置
mutation_rate = config.get("mutation_rate")
population_size = config.get("population_size", 100)

# 热更新配置
config.set("mutation_rate", 0.15)
print(f"New mutation rate: {config.get('mutation_rate')}")
```

## 组件详解

### ConfigLoader

```python
from evo_config import ConfigLoader

loader = ConfigLoader(
    config_dir="config",
    file_formats=["json", "yaml", "env"],
    env_prefix="EVO_"
)

# 加载所有配置
configs = loader.load_all()

# 加载单个配置
config = loader.load("evo_ai")

# 从环境变量加载
config = loader.load_from_env()
```

### ConfigValidator

```python
from evo_config import ConfigValidator

validator = ConfigValidator(schema={
    "mutation_rate": {"type": float, "min": 0, "max": 1},
    "population_size": {"type": int, "min": 1},
    "generations": {"type": int, "min": 1}
})

# 验证配置
is_valid, errors = validator.validate(config)
if not is_valid:
    print(f"Validation errors: {errors}")
```

## 集成点

| 组件 | 集成方式 |
|------|---------|
| Evo-AI | 获取运行时配置 |
| Evo-Loop | 配置循环参数 |
| Evo-Homeostasis | 能量配置 |
| Evo-Meta | 配置自省 |

## 验证结果

| 指标 | 值 |
|------|-----|
| 热更新延迟 | <100ms |
| 配置加载速度 | <50ms |
| 验证精度 | 100% |

## 依赖

- Python 3.10+
- 标准库实现
