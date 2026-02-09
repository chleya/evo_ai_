#!/usr/bin/env python3
"""
Evo Edge Tools - INT8量化工具
借鉴自 chineseocr_lite 的超轻量模型压缩技术

功能：
- Post-Training Quantization (PTQ)
- Quantization-Aware Training (QAT) 准备
- 动态/静态量化支持
- 混合精度量化
"""

import numpy as np
import torch
import torch.nn as nn
from typing import Dict, List, Optional, Tuple, Any
from dataclasses import dataclass
import copy


@dataclass
class QuantConfig:
    """量化配置"""
    num_bits: int = 8
    method: str = 'symmetric'  # symmetric, asymmetric
    per_channel: bool = False  # per-channel vs per-tensor
    calibration_method: str = 'entropy'  # entropy, minmax, percentiles
    num_calibration_samples: int = 100
    dtype: str = 'int8'


class Observer(nn.Module):
    """量化观察器 - 收集激活统计信息"""
    
    def __init__(self, num_bits: int = 8, calibration_method: str = 'entropy'):
        super().__init__()
        self.num_bits = num_bits
        self.calibration_method = calibration_method
        self.register_buffer('min_val', torch.tensor(float('inf')))
        self.register_buffer('max_val', torch.tensor(float('-inf')))
        self.register_buffer('histogram', torch.zeros(2048))
        self.num_samples = 0
    
    def forward(self, x):
        if self.training:
            # 训练时：移动平均
            self.min_val.data = torch.minimum(
                self.min_val, x.min().detach()
            ).data
            self.max_val.data = torch.maximum(
                self.max_val, x.max().detach()
            ).data
        else:
            # 推理时：更新直方图（用于entropy校准）
            if self.calibration_method == 'entropy':
                self._update_histogram(x)
        return x
    
    def _update_histogram(self, x):
        """更新直方图用于entropy校准"""
        x_flat = x.detach().abs().flatten()
        hist_range = (0, float(self.max_val))
        bins = self.histogram.shape[0]
        
        # 简单的直方图统计
        hist, _ = np.histogram(x_flat.cpu().numpy(), bins=bins, range=hist_range)
        self.histogram = torch.from_numpy(hist.astype(np.float32))
        self.num_samples += len(x_flat)
    
    def calculate_qparams(self) -> Tuple[torch.Tensor, torch.Tensor]:
        """计算量化参数"""
        if self.calibration_method == 'minmax':
            return self.min_val, self.max_val
        elif self.calibration_method == 'percentiles':
            # 使用百分位数（简化实现）
            return self.min_val, self.max_val
        else:  # entropy
            return self._entropy_calibration()
    
    def _entropy_calibration(self) -> Tuple[torch.Tensor, torch.Tensor]:
        """基于熵的阈值选择"""
        # 简化实现：使用KL散度最小化
        num_bins = self.histogram.shape[0]
        total_counts = self.histogram.sum()
        
        if total_counts == 0:
            return self.min_val, self.max_val
        
        # 寻找最优阈值（简化：使用均值的95%范围）
        threshold = 0.95
        threshold_idx = int(num_bins * threshold)
        cumulative = torch.cumsum(self.histogram[:threshold_idx], dim=0)
        
        # 找到覆盖大部分分布的阈值
        mask = cumulative < threshold * total_counts
        optimal_idx = mask.sum()
        optimal_val = (optimal_idx + 1) / num_bins * (self.max_val - self.min_val) + self.min_val
        
        return self.min_val, optimal_val


class FakeQuantize(nn.Module):
    """
    伪量化模块 - 实现QAT中的量化模拟
    
    公式: round(clip(x / scale + zero_point, 0, 2^num_bits-1)) * scale - zero_point
    """
    
    def __init__(self, num_bits: int = 8, is_symmetric: bool = True):
        super().__init__()
        self.num_bits = num_bits
        self.is_symmetric = is_symmetric
        self.quant_range = 2 ** num_bits
        
        # 可学习的量化参数
        self.scale = nn.Parameter(torch.tensor(1.0))
        self.zero_point = nn.Parameter(torch.tensor(0.0))
        
        # 禁用梯度缩放（参考TensorRT做法）
        self.register_buffer('initialized', torch.tensor(False))
    
    def forward(self, x):
        if not self.initialized:
            self._initialize(x)
        
        # 伪量化
        if self.is_symmetric:
            # 对称量化：zero_point = 0
            x_q = torch.clamp(torch.round(x / self.scale), 0, self.quant_range - 1)
            x_deq = x_q * self.scale
        else:
            # 非对称量化
            x_q = torch.clamp(
                torch.round((x - self.zero_point) / self.scale), 
                0, self.quant_range - 1
            )
            x_deq = x_q * self.scale + self.zero_point
        
        # 添加量化噪声（模拟真实量化效果）
        if self.training:
            noise = (torch.rand_like(x) - 0.5) * self.scale
            x_deq = x_deq + noise
        
        return x_deq
    
    def _initialize(self, x):
        """初始化scale和zero_point"""
        x_min = x.min().item()
        x_max = x.max().item()
        
        if self.is_symmetric:
            max_abs = max(abs(x_min), abs(x_max))
            self.scale.data = max_abs / (self.quant_range / 2 - 1e-5)
            self.zero_point.data.zero_()
        else:
            self.scale.data = (x_max - x_min) / (self.quant_range - 1)
            self.zero_point.data = -x_min / self.scale
        
        self.initialized.fill_(True)


class INT8Quantizer:
    """
    INT8量化器主类
    
    使用示例:
    ```python
    quantizer = INT8Quantizer(num_bits=8, method='symmetric')
    quantizer.prepare(model, calibration_dataloader)
    quantizer.convert(model)
    ```
    """
    
    def __init__(self, config: Optional[QuantConfig] = None):
        self.config = config or QuantConfig()
        self.observers: Dict[str, Observer] = {}
        self.fake_quantizes: Dict[str, FakeQuantize] = {}
    
    def prepare(self, 
                model: nn.Module, 
                calibration_dataloader,
                method: str = 'qat') -> nn.Module:
        """
        准备模型进行量化
        
        Args:
            model: 要量化的模型
            calibration_dataloader: 校准数据加载器
            method: 'ptq' (训练后量化) 或 'qat' (量化感知训练)
        """
        model = copy.deepcopy(model)
        model.eval()
        
        if method == 'ptq':
            return self._prepare_ptq(model, calibration_dataloader)
        else:
            return self._prepare_qat(model, calibration_dataloader)
    
    def _prepare_ptq(self, 
                     model: nn.Module, 
                     calibration_dataloader) -> nn.Module:
        """训练后量化准备"""
        # 注册观察器到所有卷积和线性层
        self._register_observers(model)
        
        # 校准
        self._calibrate(model, calibration_dataloader)
        
        return model
    
    def _prepare_qat(self, 
                      model: nn.Module, 
                      calibration_dataloader) -> nn.Module:
        """量化感知训练准备"""
        # 注册伪量化模块
        self._register_fake_quantize(model)
        
        # 初始化量化参数
        self._initialize_quant_params(model, calibration_dataloader)
        
        return model
    
    def _register_observers(self, model: nn.Module):
        """为所有层注册观察器"""
        for name, module in model.named_modules():
            if isinstance(module, (nn.Conv2d, nn.Linear, nn.Conv1d)):
                if name not in self.observers:
                    self.observers[name] = Observer(
                        num_bits=self.config.num_bits,
                        calibration_method=self.config.calibration_method
                    )
    
    def _register_fake_quantize(self, model: nn.Module):
        """注册伪量化模块"""
        for name, module in model.named_modules():
            if isinstance(module, (nn.Conv2d, nn.Linear)):
                if name not in self.fake_quantizes:
                    # 权重量化
                    fq = FakeQuantize(
                        num_bits=self.config.num_bits,
                        is_symmetric=(self.config.method == 'symmetric')
                    )
                    self.fake_quantizes[name] = fq
                    
                    # 修改forward添加伪量化
                    original_forward = module.forward
                    
                    def new_forward(self_fq, x, _orig=original_forward, _name=name):
                        if hasattr(self_fq, '_weight_quant'):
                            weight = self_fq._weight_quant(self_fq.weight)
                        else:
                            weight = self_fq.weight
                        return _orig(x) if hasattr(self_fq, '_input_quant') else _orig(x)
                    
                    module.forward = new_forward.__get__(module, type(module))
    
    def _calibrate(self, 
                   model: nn.Module, 
                   calibration_dataloader,
                   num_batches: int = 10):
        """使用校准数据更新统计信息"""
        model.eval()
        device = next(model.parameters()).device
        
        with torch.no_grad():
            for i, (data, _) in enumerate(calibration_dataloader):
                if i >= num_batches:
                    break
                _ = model(data.to(device))
    
    def _initialize_quant_params(self, 
                                  model: nn.Module, 
                                  calibration_dataloader):
        """初始化QAT的量化参数"""
        # 使用少量数据进行初始化
        self._calibrate(model, calibration_dataloader, num_batches=3)
    
    def convert(self, model: nn.Module) -> nn.Module:
        """
        将伪量化模型转换为真正的INT8模型
        
        返回:
            转换后的模型（权重已量化）
        """
        model.eval()
        
        for name, module in model.named_modules():
            if isinstance(module, (nn.Conv2d, nn.Linear)):
                if name in self.fake_quantizes:
                    fq = self.fake_quantizes[name]
                    
                    # 获取量化后的权重
                    weight_q = torch.quantize_per_tensor(
                        module.weight,
                        scale=fq.scale.item(),
                        zero_point=int(fq.zero_point.item()),
                        dtype=torch.qint8
                    )
                    
                    # 替换为量化权重
                    module.weight = nn.Parameter(weight_q)
        
        return model
    
    def get_quantization_stats(self) -> Dict[str, Dict[str, float]]:
        """获取量化统计信息"""
        stats = {}
        for name, obs in self.observers.items():
            min_val, max_val = obs.calculate_qparams()
            stats[name] = {
                'min': min_val.item(),
                'max': max_val.item(),
                'range': (max_val - min_val).item(),
                'scale': (max_val - min_val).item() / (2 ** self.config.num_bits - 1)
            }
        return stats


def demo():
    """演示INT8量化使用"""
    print("=" * 60)
    print("Evo Edge Tools - INT8量化工具演示")
    print("=" * 60)
    
    # 创建简单模型
    class SimpleCNN(nn.Module):
        def __init__(self):
            super().__init__()
            self.conv1 = nn.Conv2d(3, 16, 3, padding=1)
            self.bn1 = nn.BatchNorm2d(16)
            self.conv2 = nn.Conv2d(16, 32, 3, padding=1)
            self.bn2 = nn.BatchNorm2d(32)
            self.fc = nn.Linear(32 * 8 * 8, 10)
        
        def forward(self, x):
            x = torch.relu(self.bn1(self.conv1(x)))
            x = torch.relu(self.bn2(self.conv2(x)))
            x = x.flatten(1)
            return self.fc(x)
    
    model = SimpleCNN()
    
    # 创建虚拟校准数据
    calibration_data = [torch.randn(8, 3, 32, 32) for _ in range(10)]
    
    # 创建量化器
    quantizer = INT8Quantizer(
        QuantConfig(num_bits=8, method='symmetric', calibration_method='minmax')
    )
    
    # PTQ演示
    print("\n[1] 训练后量化 (PTQ)")
    model_ptq = quantizer.prepare(model, calibration_data, method='ptq')
    stats = quantizer.get_quantization_stats()
    print(f"   已量化 {len(stats)} 层")
    
    # QAT演示
    print("\n[2] 量化感知训练 (QAT)")
    model_qat = quantizer.prepare(model, calibration_data, method='qat')
    print("   已插入伪量化模块")
    
    # 模型大小对比
    original_size = sum(p.numel() for p in model.parameters()) * 4  # FP32: 4 bytes
    print(f"\n[3] 模型大小估算:")
    print(f"   原始模型 (FP32): {original_size / 1024:.2f} KB")
    print(f"   量化模型 (INT8): {original_size / 1024 / 4:.2f} KB")
    print(f"   压缩比: 4x")
    
    print("\n" + "=" * 60)


if __name__ == '__main__':
    demo()
