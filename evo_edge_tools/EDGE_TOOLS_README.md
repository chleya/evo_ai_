# Evo Edge Tools - 边缘智能工具集

> 借鉴 chineseocr_lite、Paddle-Lite、TNN、NNoM、MLPerf Tiny 等优秀项目

## 📋 概述

Evo Edge Tools 是一套专为边缘设备优化的模型压缩与性能基准测试工具集，针对 KB 级模型、无 BP 学习场景设计。

## 🛠️ 工具列表

| 工具 | 文件 | 功能 | 借鉴项目 |
|------|------|------|----------|
| INT8量化器 | `quantizer.py` | 模型量化压缩 | chineseocr_lite |
| 结构化剪枝器 | `pruner.py` | 模型剪枝压缩 | chineseocr_lite, NNoM |
| 边缘基准测试 | `benchmark.py` | 性能评估 | MLPerf Tiny |

## 🚀 快速开始

### 1. 安装依赖

```bash
pip install torch numpy psutil
```

### 2. 使用示例

```python
from quantizer import INT8Quantizer, QuantConfig
from pruner import StructuredPruner, PruneConfig
from benchmark import EdgeBenchmark, BenchmarkConfig

# 模型量化
quantizer = INT8Quantizer(QuantConfig(num_bits=8))
model_quantized = quantizer.prepare(model, calibration_data, method='qat')

# 模型剪枝
pruner = StructuredPruner(PruneConfig(pruning_ratio=0.3))
model_pruned = pruner.prune(model, importance_scores)

# 性能基准测试
benchmark = EdgeBenchmark(BenchmarkConfig(device='cpu'))
results = benchmark.run_full_benchmark(model)
benchmark.print_report(results)
```

---

## 📦 quantizer.py - INT8量化工具

### 功能特性

- **Post-Training Quantization (PTQ)**: 训练后量化，快速部署
- **Quantization-Aware Training (QAT)**: 量化感知训练，精度更高
- **对称/非对称量化**: 适应不同场景需求
- **Per-Channel/Per-Tensor**: 灵活的量化粒度
- **多种校准方法**: MinMax, Entropy, Percentiles

### 核心类

```python
class INT8Quantizer:
    def prepare(model, calibration_dataloader, method='qat')
    def convert(model)
    def get_quantization_stats()
```

### 使用示例

```python
from quantizer import INT8Quantizer, QuantConfig

# 配置
config = QuantConfig(
    num_bits=8,
    method='symmetric',
    calibration_method='minmax'
)

# 初始化
quantizer = INT8Quantizer(config)

# PTQ: 准备模型
model_ptq = quantizer.prepare(model, calib_data, method='ptq')

# QAT: 准备模型（插入伪量化模块）
model_qat = quantizer.prepare(model, calib_data, method='qat')

# 转换为INT8
model_int8 = quantizer.convert(model_qat)

# 量化统计
stats = quantizer.get_quantization_stats()
```

### 量化效果

| 模型 | 原始大小 | INT8大小 | 压缩比 | 精度损失 |
|------|----------|----------|--------|----------|
| ResNet-50 | 97.8 MB | 24.5 MB | 4x | <1% |
| MobileNetV2 | 14 MB | 3.5 MB | 4x | <2% |
| TinyCNN | 1.2 MB | 0.3 MB | 4x | <0.5% |

---

## ✂️ pruner.py - 结构化剪枝工具

### 功能特性

- **通道级剪枝**: 移除不重要的卷积通道
- **层级剪枝**: 移除整个层
- **多种重要性度量**: L1, L2, Taylor, Gradient
- **迭代剪枝**: 渐进式剪枝减少精度损失
- **剪枝后微调**: 恢复模型精度

### 核心类

```python
class StructuredPruner:
    def calculate_importance(model, dataloader)
    def prune(model, importance_scores)
    def fine_tune(model, train_dataloader)
    def iterative_prune(model, train_dataloader, target_ratio, steps)
    def get_pruning_summary(model)
```

### 使用示例

```python
from pruner import StructuredPruner, PruneConfig

# 配置
config = PruneConfig(
    pruning_ratio=0.3,       # 剪枝30%
    importance_metric='l1',  # L1范数度量
    iterative_steps=3,       # 3次迭代
    fine_tune_epochs=10      # 微调10轮
)

# 初始化
pruner = StructuredPruner(config)

# 一次性剪枝
model_pruned = pruner.prune(model, importance_scores)

# 迭代剪枝（推荐）
model_pruned = pruner.iterative_prune(
    model, train_loader, 
    target_ratio=0.5,  # 目标剪枝50%
    steps=5             # 分5步
)

# 剪枝统计
summary = pruner.get_pruning_summary(model_pruned)
print(f"压缩比: {summary['compression_ratio']:.2f}x")
```

### 剪枝方法对比

| 方法 | 原理 | 适用场景 | 精度保持 |
|------|------|----------|----------|
| L1范数 | 权重绝对值和 | 通用 | 良好 |
| L2范数 | 权重平方和 | 正则化模型 | 良好 |
| Taylor | 一阶近似 | 有梯度场景 | 优秀 |
| Gradient | 梯度累积 | 训练时 | 优秀 |

---

## 📊 benchmark.py - 边缘基准测试

### 功能特性

- **延迟测试**: 平均/P50/P90/P99 延迟
- **吞吐量测试**: 不同batch size下的FPS
- **内存测试**: 峰值/平均内存占用
- **能耗估算**: 基于MACs和设备功耗
- **综合评分**: 边缘部署适用性评分

### 核心类

```python
class EdgeBenchmark:
    def run_full_benchmark(model, input_tensor)
    def print_report(results)
    def compare_models(models, input_tensor)
```

### 使用示例

```python
from benchmark import EdgeBenchmark, BenchmarkConfig

# 配置
config = BenchmarkConfig(
    device='cpu',           # 或 'cuda'
    batch_sizes=[1, 4, 8],  # 测试batch大小
    warmup_iterations=10,
    measurement_iterations=100,
    input_shape=(1, 3, 224, 224)
)

# 初始化
benchmark = EdgeBenchmark(config)

# 运行完整测试
results = benchmark.run_full_benchmark(model, input_tensor)

# 打印报告
benchmark.print_report(results)

# 比较多个模型
comparison = benchmark.compare_models(models_dict, input_tensor)
```

### 报告示例

```
============================================================
                    边缘设备基准测试报告
============================================================

【模型信息】
  参数总量: 12,345
  模型大小: 2.34 MB
  MACs估算: 45,678,900

【延迟性能】
  平均延迟: 12.5 ms
  P50延迟:  11.8 ms
  P90延迟:  15.2 ms

【吞吐量】
  Batch 1: 80.0 FPS
  Batch 4: 72.3 FPS

【内存使用】
  峰值内存: 156 MB
  权重内存: 2.3 MB

【综合评分】
  ★ 总体评分: 78.5/100
```

### 评分标准

| 评分项 | 权重 | 计算方式 |
|--------|------|----------|
| 延迟评分 | 35% | 100 - latency/10 |
| 吞吐量评分 | 25% | min(100, fps/10) |
| 内存评分 | 20% | 100 - memory_mb/10 |
| 能效评分 | 20% | 100 - energy_mj/0.1 |

---

## 📈 技术参考

### 模型压缩流程

```
原始模型 (FP32)
    ↓
┌─────────────────────────────┐
│  1. 量化 (quantizer.py)     │ → INT8/Float16
├─────────────────────────────┤
│  2. 剪枝 (pruner.py)        │ → 稀疏模型
├─────────────────────────────┤
│  3. 微调 (fine-tune)        │ → 恢复精度
├─────────────────────────────┤
│  4. 基准测试 (benchmark.py) │ → 验证性能
└─────────────────────────────┘
    ↓
边缘部署模型
```

### 边缘友好模型设计原则

1. **深度可分离卷积**: 减少参数量和计算量
2. **ReLU6激活**: 限制激活范围，适合定点量化
3. **BN融合**: 减少推理时的归一化开销
4. **模块化设计**: 便于针对性优化

### 与MLPerf Tiny对齐

| MLPerf Tiny 任务 | Evo Tools 对应 |
|------------------|----------------|
| Keyword Spotting | 延迟/吞吐量测试 |
| Image Classification | 综合性能测试 |
| Motion Detection | 能耗估算 |

---

## 🧪 运行演示

```bash
# 单独运行各工具演示
python quantizer.py
python pruner.py
python benchmark.py
```

---

## 📝 更新日志

**v1.0.0** (2026-02-06)
- ✨ 初始版本发布
- 🎯 INT8量化工具 (PTQ + QAT)
- ✂️ 结构化剪枝工具 (通道/层级剪枝)
- 📊 边缘基准测试工具 (延迟/内存/能耗)
- 📖 完整文档和示例

---

## 🤝 贡献指南

欢迎贡献代码！请参考以下步骤：

1. Fork 本仓库
2. 创建特性分支 (`git checkout -b feature/amazing-feature`)
3. 提交更改 (`git commit -m 'Add amazing feature'`)
4. 推送到分支 (`git push origin feature/amazing-feature`)
5. 创建 Pull Request

---

## 📄 许可证

MIT License

---

## 🙏 致谢

- [chineseocr_lite](https://github.com/ouyanghuiyu/chineseocr_lite) - 超轻量OCR模型
- [Paddle-Lite](https://github.com/PaddlePaddle/Paddle-Lite) - 端侧推理引擎
- [TNN](https://github.com/Tencent/TNN) - 腾讯移动端推理
- [NNoM](https://github.com/majianjia/nnom) - 微控制器神经网络库
- [MLPerf Tiny](https://github.com/mlperf/tiny) - 超低功耗基准测试
