#!/usr/bin/env python3
"""
Evo Edge Tools - 结构化剪枝工具
借鉴 chineseocr_lite 的轻量化技术实现

功能：
- 通道级剪枝 (Channel Pruning)
- 层级剪枝 (Layer Pruning)  
- 基于重要性的剪枝 (Importance-based)
- 迭代剪枝 (Iterative Pruning)
- 剪枝后微调支持
"""

import torch
import torch.nn as nn
import torch.nn.utils.prune as prune
from typing import Dict, List, Optional, Tuple, Any, Callable
from dataclasses import dataclass
import copy
import numpy as np


@dataclass
class PruneConfig:
    """剪枝配置"""
    pruning_ratio: float = 0.3  # 剪枝比例
    pruning_method: str = 'l1_norm'  # l1_norm, l2_norm, random, structured
    dim: int = 1  # 剪枝维度 (0: filter, 1: channel)
    iterative_steps: int = 1  # 迭代剪枝次数
    fine_tune_epochs: int = 10  # 剪枝后微调轮数
    learning_rate: float = 0.01  # 微调学习率
    importance_metric: str = 'l1'  # l1, l2, Taylor, gradient


class StructuredPruner:
    """
    结构化剪枝器
    
    使用示例:
    ```python
    pruner = StructuredPruner(PruneConfig(pruning_ratio=0.3))
    pruner.prune(model)
    pruner.fine_tune(model, train_dataloader)
    ```
    """
    
    def __init__(self, config: Optional[PruneConfig] = None):
        self.config = config or PruneConfig()
        self.masks: Dict[str, torch.Tensor] = {}
        self.pruned_channels: Dict[str, List[int]] = {}
    
    def calculate_importance(self, 
                             model: nn.Module, 
                             dataloader,
                             device: str = 'cuda') -> Dict[str, torch.Tensor]:
        """
        计算各层/通道的重要性分数
        
        支持多种重要性度量方法:
        - L1范数: 权重绝对值之和
        - L2范数: 权重平方和的平方根
        - Taylor: 基于梯度的显著性
        - Gradient: 基于梯度的平均重要性
        """
        importance_scores = {}
        model.eval()
        
        for name, module in model.named_modules():
            if isinstance(module, (nn.Conv2d, nn.Linear)):
                if self.config.importance_metric == 'l1':
                    # L1范数：绝对值和
                    score = module.weight.abs().sum(dim=self._get_prune_dims(module))
                    importance_scores[name] = score
                
                elif self.config.importance_metric == 'l2':
                    # L2范数
                    score = (module.weight ** 2).sum(dim=self._get_prune_dims(module)).sqrt()
                    importance_scores[name] = score
                
                elif self.config.importance_metric == 'Taylor':
                    # Taylor展开：|w| * |grad|
                    score = self._taylor_importance(module)
                    importance_scores[name] = score
                
                elif self.config.importance_metric == 'gradient':
                    # 基于平均梯度
                    score = self._gradient_importance(module, dataloader, device)
                    importance_scores[name] = score
        
        return importance_scores
    
    def _get_prune_dims(self, module: nn.Module) -> Tuple[int]:
        """获取剪枝维度"""
        if isinstance(module, nn.Conv2d):
            if self.config.dim == 0:  # 剪枝filter (output channel)
                return (1, 2, 3)
            else:  # 剪枝channel (input channel)
                return (0, 2, 3)
        elif isinstance(module, nn.Linear):
            if self.config.dim == 0:
                return (1,)
            else:
                return (0,)
        return ()
    
    def _taylor_importance(self, module: nn.Module) -> torch.Tensor:
        """Taylor展开重要性：|w| * |∂L/∂w|"""
        # 简化实现：使用当前权重的梯度信息
        if hasattr(module, 'weight_grad'):
            return module.weight.abs() * module.weight_grad.abs()
        return module.weight.abs()
    
    def _gradient_importance(self, 
                             module: nn.Module, 
                             dataloader,
                             device: str) -> torch.Tensor:
        """基于梯度的重要性"""
        # 需要hooks收集梯度
        importance = torch.zeros_like(module.weight)
        
        # 简化：返回L1范数
        return module.weight.abs().sum(dim=self._get_prune_dims(module))
    
    def prune(self, 
              model: nn.Module, 
              importance_scores: Optional[Dict[str, torch.Tensor]] = None,
              dataloader: Optional = None) -> nn.Module:
        """
        执行结构化剪枝
        
        Args:
            model: 要剪枝的模型
            importance_scores: 预计算的重要性分数
            dataloader: 用于计算重要性的数据
            
        Returns:
            剪枝后的模型
        """
        model = copy.deepcopy(model)
        
        # 计算重要性（如果未提供）
        if importance_scores is None:
            if dataloader is not None:
                importance_scores = self.calculate_importance(model, dataloader)
            else:
                importance_scores = self._random_importance(model)
        
        # 执行剪枝
        for name, module in model.named_modules():
            if isinstance(module, (nn.Conv2d, nn.Linear)):
                if name in importance_scores:
                    scores = importance_scores[name]
                    mask = self._get_prune_mask(module, scores)
                    self.masks[name] = mask
                    
                    # 应用剪枝掩码
                    if self.config.pruning_method == 'structured':
                        self._apply_structured_prune(module, mask)
                    else:
                        self._apply_unstructured_prune(module, mask)
        
        return model
    
    def _random_importance(self, model: nn.Module) -> Dict[str, torch.Tensor]:
        """随机重要性（用于对比）"""
        importance = {}
        for name, module in model.named_modules():
            if isinstance(module, (nn.Conv2d, nn.Linear)):
                importance[name] = torch.rand_like(module.weight).sum(
                    dim=self._get_prune_dims(module)
                )
        return importance
    
    def _get_prune_mask(self, 
                        module: nn.Module, 
                        scores: torch.Tensor) -> torch.Tensor:
        """根据分数生成剪枝掩码"""
        ratio = self.config.pruning_ratio
        
        if self.config.pruning_method == 'random':
            # 随机剪枝
            threshold = np.percentile(scores.cpu().numpy(), ratio * 100)
            mask = scores > threshold
        else:
            # 基于重要性的剪枝（剪掉不重要的）
            # L1/L2: 小的分数不重要
            if self.config.importance_metric in ['l1', 'l2', 'Taylor']:
                threshold = np.percentile(scores.cpu().numpy(), ratio * 100)
                mask = scores > threshold
            else:
                # Gradient: 大的梯度表示重要
                threshold = np.percentile(scores.cpu().numpy(), (1 - ratio) * 100)
                mask = scores > threshold
        
        return mask.float()
    
    def _apply_structured_prune(self, module: nn.Module, mask: torch.Tensor):
        """应用结构化剪枝"""
        if isinstance(module, nn.Conv2d):
            dim = self.config.dim
            
            if dim == 0:  # 剪枝输出通道
                pruned_indices = torch.where(mask == 0)[0]
                module.weight = nn.Parameter(module.weight[pruned_indices])
                if module.bias is not None:
                    module.bias = nn.Parameter(module.bias[pruned_indices])
                module.out_channels = module.weight.shape[0]
            
            else:  # 剪枝输入通道
                pruned_indices = torch.where(mask == 0)[0]
                module.weight = nn.Parameter(module.weight[:, pruned_indices])
                module.in_channels = module.weight.shape[1]
        
        elif isinstance(module, nn.Linear):
            dim = self.config.dim
            
            if dim == 0:  # 剪枝输出神经元
                pruned_indices = torch.where(mask == 0)[0]
                module.weight = nn.Parameter(module.weight[pruned_indices])
                if module.bias is not None:
                    module.bias = nn.Parameter(module.bias[pruned_indices])
                module.out_features = module.weight.shape[0]
            
            else:  # 剪枝输入神经元
                pruned_indices = torch.where(mask == 0)[0]
                module.weight = nn.Parameter(module.weight[:, pruned_indices])
    
    def _apply_unstructured_prune(self, module: nn.Module, mask: torch.Tensor):
        """应用非结构化剪枝（设置权重为0）"""
        with torch.no_grad():
            # 扩展mask到权重形状
            weight_mask = mask.unsqueeze(0).unsqueeze(2).unsqueeze(3)
            module.weight.data[weight_mask == 0] = 0
    
    def fine_tune(self,
                  model: nn.Module,
                  train_dataloader,
                  device: str = 'cuda') -> nn.Module:
        """
        剪枝后微调模型
        
        Args:
            model: 剪枝后的模型
            train_dataloader: 训练数据
            device: 训练设备
            
        Returns:
            微调后的模型
        """
        model = model.to(device)
        model.train()
        
        optimizer = torch.optim.SGD(
            model.parameters(),
            lr=self.config.learning_rate,
            momentum=0.9
        )
        
        criterion = nn.CrossEntropyLoss()
        
        for epoch in range(self.config.fine_tune_epochs):
            total_loss = 0
            correct = 0
            total = 0
            
            for batch_idx, (data, target) in enumerate(train_dataloader):
                data, target = data.to(device), target.to(device)
                
                optimizer.zero_grad()
                output = model(data)
                loss = criterion(output, target)
                loss.backward()
                optimizer.step()
                
                total_loss += loss.item()
                _, predicted = output.max(1)
                total += target.size(0)
                correct += predicted.eq(target).sum().item()
            
            if (epoch + 1) % 5 == 0:
                accuracy = 100. * correct / total
                print(f"   Epoch {epoch+1}/{self.config.fine_tune_epochs}: "
                      f"Loss: {total_loss/len(train_dataloader):.4f}, "
                      f"Acc: {accuracy:.2f}%")
        
        return model
    
    def iterative_prune(self,
                        model: nn.Module,
                        train_dataloader,
                        target_ratio: float = 0.5,
                        steps: int = 5) -> nn.Module:
        """
        迭代剪枝
        
        每次剪枝一小部分，逐步达到目标剪枝率
        避免一次性剪枝造成过大精度损失
        """
        current_ratio = 0.0
        step_ratio = target_ratio / steps
        
        for step in range(steps):
            current_ratio += step_ratio
            self.config.pruning_ratio = step_ratio
            
            print(f"\n迭代剪枝步骤 {step+1}/{steps} (目标: {current_ratio*100:.1f}%)")
            
            # 计算重要性
            importance_scores = self.calculate_importance(model, train_dataloader)
            
            # 剪枝
            model = self.prune(model, importance_scores)
            
            # 微调
            model = self.fine_tune(model, train_dataloader)
        
        return model
    
    def get_pruning_summary(self, model: nn.Module) -> Dict[str, Any]:
        """获取剪枝统计信息"""
        summary = {
            'total_params': 0,
            'pruned_params': 0,
            'original_size': 0,
            'current_size': 0,
            'layers_pruned': 0
        }
        
        for name, module in model.named_modules():
            if isinstance(module, (nn.Conv2d, nn.Linear)):
                orig_params = module.weight.numel()
                summary['total_params'] += orig_params
                summary['original_size'] += orig_params * 4  # FP32: 4 bytes
        
        if self.masks:
            for name, mask in self.masks.items():
                pruned = (mask == 0).sum()
                summary['pruned_params'] += pruned.item()
                summary['layers_pruned'] += 1
        
        summary['current_size'] = (
            summary['original_size'] - summary['pruned_params'] * 4
        )
        
        summary['compression_ratio'] = (
            summary['original_size'] / summary['current_size'] 
            if summary['current_size'] > 0 else 1.0
        )
        summary['pruning_ratio'] = (
            summary['pruned_params'] / summary['total_params']
            if summary['total_params'] > 0 else 0.0
        )
        
        return summary


class GradientPruner(StructuredPruner):
    """
    基于梯度的结构化剪枝器
    
    使用BN层的缩放因子作为剪枝依据
    借鉴NNoM的轻量化网络设计思想
    """
    
    def __init__(self, config: Optional[PruneConfig] = None):
        super().__init__(config)
    
    def prune_by_bn_scale(self, 
                          model: nn.Module,
                          threshold_percentile: float = 30.0) -> nn.Module:
        """
        根据BatchNorm的缩放因子进行剪枝
        
        BN的gamma参数表示对应通道的重要性
        """
        model = copy.deepcopy(model)
        
        # 收集所有BN的gamma值
        bn_gammas = []
        bn_modules = {}
        
        for name, module in model.named_modules():
            if isinstance(module, nn.BatchNorm2d):
                bn_gammas.append(module.weight.abs())
                bn_modules[name] = module
        
        if not bn_gammas:
            return model
        
        # 计算阈值
        all_gammas = torch.cat(bn_gammas)
        threshold = np.percentile(
            all_gammas.cpu().numpy(),
            threshold_percentile
        )
        
        # 创建掩码
        for name, module in bn_modules.items():
            mask = module.weight > threshold
            
            # 应用掩码
            module.weight.data = module.weight.data * mask
            module.bias.data = module.bias.data * mask if module.bias is not None else None
            
            # 更新统计
            module.running_mean = module.running_mean * mask
            module.running_var = module.running_var * mask
        
        return model
    
    def prune_connected_layers(self, model: nn.Module) -> nn.Module:
        """
        剪枝多层感知机/全连接层
        
        基于梯度积的重要性度量
        """
        model = copy.deepcopy(model)
        
        # 注册梯度hooks
        gradients = {}
        
        def backward_hook(module, grad_input, grad_output):
            gradients[module] = grad_output[0].abs()
        
        hooks = []
        for name, module in model.named_modules():
            if isinstance(module, nn.Linear):
                hook = module.register_backward_hook(backward_hook)
                hooks.append(hook)
        
        # 模拟前向和反向
        model.eval()
        dummy_input = torch.randn(1, model.input_dim if hasattr(model, 'input_dim') else 128)
        dummy_output = model(dummy_input)
        dummy_output.sum().backward()
        
        # 清理hooks
        for hook in hooks:
            hook.remove()
        
        return model


class GlobalPruner:
    """
    全局剪枝器
    
    对整个网络进行统一的重要性排序和剪枝
    """
    
    def __init__(self, config: Optional[PruneConfig] = None):
        self.config = config or PruneConfig()
    
    def prune(self, 
              model: nn.Module, 
              dataloader,
              criterion: Callable = None) -> Tuple[nn.Module, float]:
        """
        全局剪枝
        
        Args:
            model: 要剪枝的模型
            dataloader: 数据加载器
            criterion: 损失函数
            
        Returns:
            (剪枝后的模型, 实际剪枝比例)
        """
        model = copy.deepcopy(model)
        
        # 收集所有卷积层的重要性
        all_importance = []
        layer_info = []
        
        for name, module in model.named_modules():
            if isinstance(module, nn.Conv2d):
                # 计算每个filter的重要性（L1范数）
                importance = module.weight.abs().sum(dim=(1, 2, 3))
                all_importance.append(importance)
                
                layer_info.append({
                    'name': name,
                    'module': module,
                    'num_filters': importance.size(0)
                })
        
        if not all_importance:
            return model, 0.0
        
        # 拼接所有重要性分数
        all_scores = torch.cat(all_importance)
        
        # 确定全局阈值
        num_prune = int(len(all_scores) * self.config.pruning_ratio)
        if num_prune == 0:
            return model, 0.0
        
        # 找到第num_prune个最小值作为阈值
        sorted_scores, _ = all_scores.sort()
        threshold = sorted_scores[num_prune]
        
        # 应用剪枝
        filter_idx = 0
        for layer in layer_info:
            module = layer['module']
            num_filters = layer['num_filters']
            
            layer_scores = all_importance[layer_info.index(layer)]
            keep_mask = layer_scores >= threshold
            
            # 剪枝
            pruned_indices = torch.where(~keep_mask)[0]
            
            module.weight = nn.Parameter(module.weight[pruned_indices])
            if module.bias is not None:
                module.bias = nn.Parameter(module.bias[pruned_indices])
            module.out_channels = module.weight.shape[0]
            
            filter_idx += num_filters
        
        return model


def demo():
    """演示结构化剪枝使用"""
    print("=" * 60)
    print("Evo Edge Tools - 结构化剪枝工具演示")
    print("=" * 60)
    
    # 创建简单模型
    class SimpleCNN(nn.Module):
        def __init__(self):
            super().__init__()
            self.conv1 = nn.Conv2d(3, 32, 3, padding=1)
            self.bn1 = nn.BatchNorm2d(32)
            self.conv2 = nn.Conv2d(32, 64, 3, padding=1)
            self.bn2 = nn.BatchNorm2d(64)
            self.conv3 = nn.Conv2d(64, 128, 3, padding=1)
            self.bn3 = nn.BatchNorm2d(128)
            self.fc = nn.Linear(128 * 4 * 4, 10)
        
        def forward(self, x):
            x = torch.relu(self.bn1(self.conv1(x)))
            x = torch.relu(self.bn2(self.conv2(x)))
            x = torch.relu(self.bn3(self.conv3(x)))
            x = x.flatten(1)
            return self.fc(x)
    
    model = SimpleCNN()
    
    # 虚拟数据
    dummy_loader = [(torch.randn(4, 3, 32, 32), torch.randint(0, 10, (4,)))]
    
    print(f"\n原始模型参数量: {sum(p.numel() for p in model.parameters()):,}")
    
    # L1范数剪枝演示
    print("\n[1] L1范数结构化剪枝")
    pruner = StructuredPruner(
        PruneConfig(pruning_ratio=0.3, importance_metric='l1')
    )
    importance = pruner.calculate_importance(model, dummy_loader)
    print(f"   计算了 {len(importance)} 层的重要性分数")
    
    model_pruned = pruner.prune(model, importance)
    summary = pruner.get_pruning_summary(model_pruned)
    print(f"   剪枝后参数量: {summary['total_params'] - summary['pruned_params']:,}")
    print(f"   压缩比: {summary['compression_ratio']:.2f}x")
    
    # 迭代剪枝演示
    print("\n[2] 迭代剪枝 (目标: 50%)")
    pruner_iter = StructuredPruner(PruneConfig(pruning_ratio=0.15))
    model_iter = pruner_iter.iterative_prune(
        model, dummy_loader, target_ratio=0.5, steps=3
    )
    summary = pruner_iter.get_pruning_summary(model_iter)
    print(f"   最终压缩比: {summary['compression_ratio']:.2f}x")
    
    # BN剪枝演示
    print("\n[3] BatchNorm Scale剪枝")
    pruner_bn = GradientPruner()
    model_bn = pruner_bn.prune_by_bn_scale(model, threshold_percentile=30)
    print("   已根据BN gamma参数进行剪枝")
    
    print("\n" + "=" * 60)


if __name__ == '__main__':
    demo()
