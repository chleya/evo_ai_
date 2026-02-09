#!/usr/bin/env python3
"""
Evo Edge Tools - 边缘基准测试工具
借鉴 MLPerf Tiny 的超低功耗基准测试设计

功能：
- 延迟基准测试 (Latency Benchmark)
- 吞吐量基准测试 (Throughput Benchmark)
- 内存使用基准 (Memory Benchmark)
- 能耗估算 (Energy Estimation)
- 模型推理效率评分 (Inference Score)
"""

import time
import torch
import torch.nn as nn
import psutil
import os
import numpy as np
import GPUtil
from typing import Dict, List, Optional, Tuple, Any
from dataclasses import dataclass, field
from contextlib import contextmanager
import threading
from collections import defaultdict
import json


@dataclass
class BenchmarkConfig:
    """基准测试配置"""
    warmup_iterations: int = 10
    measurement_iterations: int = 100
    batch_sizes: List[int] = field(default_factory=lambda: [1, 4, 8])
    input_shape: Tuple[int, ...] = (1, 3, 224, 224)
    num_classes: int = 1000
    device: str = 'cuda' if torch.cuda.is_available() else 'cpu'
    precision: str = 'fp32'  # fp32, fp16, int8


@dataclass
class BenchmarkResult:
    """基准测试结果"""
    latency_avg_ms: float = 0.0
    latency_std_ms: float = 0.0
    latency_p50_ms: float = 0.0
    latency_p90_ms: float = 0.0
    latency_p99_ms: float = 0.0
    throughput_fps: float = 0.0
    memory_peak_mb: float = 0.0
    memory_avg_mb: float = 0.0
    energy_joules: float = 0.0
    inference_score: float = 0.0
    accuracy_drop: float = 0.0


class ResourceMonitor:
    """资源监控器 - 监控CPU/GPU/内存使用"""
    
    def __init__(self, device: str = 'cpu'):
        self.config.device = device
        self.sampling_interval = 0.01  # 10ms
        self.cpu_samples = []
        self.memory_samples = []
        self.gpu_samples = []
        self.gpu_memory_samples = []
        self._running = False
        self._thread = None
    
    def start(self):
        """开始监控"""
        self._running = True
        self._thread = threading.Thread(target=self._monitor_loop)
        self._thread.daemon = True
        self._thread.start()
    
    def stop(self) -> Dict[str, List[float]]:
        """停止监控并返回结果"""
        self._running = False
        if self._thread:
            self._thread.join(timeout=1.0)
        
        return {
            'cpu_percent': self.cpu_samples,
            'memory_mb': self.memory_samples,
            'gpu_percent': self.gpu_samples,
            'gpu_memory_mb': self.gpu_memory_samples
        }
    
    def _monitor_loop(self):
        """监控循环"""
        process = psutil.Process(os.getpid())
        
        while self._running:
            # CPU使用率
            self.cpu_samples.append(process.cpu_percent())
            
            # 内存使用
            mem_info = process.memory_info()
            self.memory_samples.append(mem_info.rss / (1024 * 1024))
            
            # GPU监控
            if self.config.device == 'cuda' and torch.cuda.is_available():
                try:
                    gpus = GPUtil.getGPUs()
                    if gpus:
                        gpu = gpus[0]
                        self.gpu_samples.append(gpu.load * 100)
                        self.gpu_memory_samples.append(
                            gpu.memoryUsed / 1024  # MB
                        )
                except:
                    pass
            
            time.sleep(self.sampling_interval)


class LatencyBenchmark:
    """延迟基准测试"""
    
    def __init__(self, config: Optional[BenchmarkConfig] = None):
        self.config = config or BenchmarkConfig()
    
    def benchmark(self, 
                  model: nn.Module, 
                  input_tensor: torch.Tensor) -> BenchmarkResult:
        """
        执行延迟基准测试
        
        测试指标：
        - 平均延迟
        - 延迟标准差
        - P50/P90/P99 延迟
        - 吞吐量
        """
        model = model.to(self.config.device)
        model.eval()
        input_tensor = input_tensor.to(self.config.device)
        
        # 预热
        for _ in range(self.config.warmup_iterations):
            with torch.no_grad():
                _ = model(input_tensor)
        
        # 同步CUDA
        if self.config.device == 'cuda':
            torch.cuda.synchronize()
        
        # 测量延迟
        latencies = []
        
        for _ in range(self.config.measurement_iterations):
            start_time = time.perf_counter()
            
            with torch.no_grad():
                _ = model(input_tensor)
            
            # 同步
            if self.config.device == 'cuda':
                torch.cuda.synchronize()
            
            end_time = time.perf_counter()
            latencies.append((end_time - start_time) * 1000)  # 转换为ms
        
        # 计算统计
        latencies = np.array(latencies)
        
        result = BenchmarkResult()
        result.latency_avg_ms = np.mean(latencies)
        result.latency_std_ms = np.std(latencies)
        result.latency_p50_ms = np.percentile(latencies, 50)
        result.latency_p90_ms = np.percentile(latencies, 90)
        result.latency_p99_ms = np.percentile(latencies, 99)
        result.throughput_fps = 1000 / result.latency_avg_ms
        
        return result


class ThroughputBenchmark:
    """吞吐量基准测试"""
    
    def __init__(self, config: Optional[BenchmarkConfig] = None):
        self.config = config or BenchmarkConfig()
    
    def benchmark(self,
                  model: nn.Module,
                  input_tensor: torch.Tensor) -> BenchmarkResult:
        """
        执行吞吐量基准测试
        
        测试不同batch size下的吞吐量
        """
        model = model.to(self.config.device)
        model.eval()
        input_tensor = input_tensor.to(self.config.device)
        
        results = {}
        
        for batch_size in self.config.batch_sizes:
            if batch_size > 1:
                batch_tensor = input_tensor.expand(batch_size, *input_tensor.shape[1:])
            else:
                batch_tensor = input_tensor
            
            # 预热
            for _ in range(self.config.warmup_iterations):
                with torch.no_grad():
                    _ = model(batch_tensor)
            
            # 测量
            start_time = time.perf_counter()
            
            num_iterations = self.config.measurement_iterations
            for _ in range(num_iterations):
                with torch.no_grad():
                    _ = model(batch_tensor)
            
            if self.config.device == 'cuda':
                torch.cuda.synchronize()
            
            end_time = time.perf_counter()
            
            total_time = end_time - start_time
            total_samples = num_iterations * batch_size
            throughput = total_samples / total_time
            
            results[batch_size] = {
                'throughput_fps': throughput,
                'latency_ms': (total_time / num_iterations) * 1000 / batch_size,
                'batch_size': batch_size
            }
        
        return results


class MemoryBenchmark:
    """内存基准测试"""
    
    def __init__(self, config: Optional[BenchmarkConfig] = None):
        self.config = config or BenchmarkConfig()
    
    def benchmark(self,
                  model: nn.Module,
                  input_tensor: torch.Tensor) -> BenchmarkResult:
        """
        执行内存基准测试
        
        测量：
        - 峰值内存使用
        - 平均内存使用
        - 模型权重内存
        - 激活内存
        """
        model = model.to(self.config.device)
        model.eval()
        input_tensor = input_tensor.to(self.config.device)
        
        # 清理GPU内存
        if self.config.device == 'cuda':
            torch.cuda.empty_cache()
            torch.cuda.reset_peak_memory_stats()
        
        # 监控内存
        monitor = ResourceMonitor(self.config.device)
        monitor.start()
        
        # 推理
        with torch.no_grad():
            _ = model(input_tensor)
        
        memory_stats = monitor.stop()
        
        # 计算内存
        result = BenchmarkResult()
        
        if self.config.device == 'cuda':
            result.memory_peak_mb = torch.cuda.max_memory_allocated() / (1024 * 1024)
            result.memory_avg_mb = np.mean(memory_stats['gpu_memory_mb'])
        else:
            result.memory_peak_mb = np.max(memory_stats['memory_mb'])
            result.memory_avg_mb = np.mean(memory_stats['memory_mb'])
        
        # 计算模型权重内存
        weight_memory = sum(p.numel() for p in model.parameters()) * 4 / (1024 * 1024)
        
        return result, weight_memory


class EnergyEstimator:
    """能耗估算器
    
    基于模型参数和推理时间估算能耗
    借鉴MLPerf Tiny的能耗评估方法
    """
    
    # 各操作的能耗系数 (pJ/op)
    MAC_ENERGY = 0.9  # MAC操作能耗
    MEM_ENERGY = 1.4  # 内存访问能耗
    ACTIVATION_ENERGY = 0.1  # 激活函数能耗
    
    # 设备能耗系数 (W)
    DEVICE_POWER = {
        'cuda': 10.0,  # GPU功耗': 5.0,    #
        'cpu CPU功耗
    }
    
    def __init__(self, device: str = 'cpu'):
        self.device = device
    
    def estimate_energy(self,
                        model: nn.Module,
                        latency_ms: float,
                        input_shape: Tuple[int, ...]) -> float:
        """
        估算推理能耗
        
        Args:
            model: 待测试模型
            latency_ms: 推理延迟(ms)
            input_shape: 输入形状
            
        Returns:
            能耗 (mJ)
        """
        # 计算MACs
        macs = self._calculate_macs(model, input_shape)
        
        # 计算内存访问量
        memory_access = self._estimate_memory_access(model, input_shape)
        
        # 估算能耗
        mac_energy = macs * self.MAC_ENERGY / 1e9  # pJ -> nJ
        mem_energy = memory_access * self.MEM_ENERGY / 1e9
        act_energy = macs * self.ACTIVATION_ENERGY / 1e9
        
        total_energy_nj = mac_energy + mem_energy + act_energy
        
        # 根据延迟估算动态能耗
        power = self.DEVICE_POWER.get(self.config.device, 3.0)
        dynamic_energy = power * latency_ms / 1000  # W * s = J
        
        # 总能耗
        total_mj = (total_energy_nj / 1e6 + dynamic_energy) * 1000  # mJ
        
        return total_mj
    
    def _calculate_macs(self,
                        model: nn.Module,
                        input_shape: Tuple[int, ...]) -> int:
        """计算模型的MAC数量"""
        # 简化实现：遍历各层计算
        macs = 0
        
        # 估算第一层
        batch_size, channels, height, width = input_shape
        
        for name, module in model.named_modules():
            if isinstance(module, nn.Conv2d):
                out_ch = module.out_channels
                k_h, k_w = module.kernel_size
                out_h = input_shape[2] // (module.stride[0] if isinstance(module.stride, tuple) else module.stride)
                out_w = input_shape[3] // (module.stride[1] if isinstance(module.stride, tuple) else module.stride)
                
                macs += batch_size * out_ch * out_h * out_w * channels * k_h * k_w
                channels = out_ch
            
            elif isinstance(module, nn.Linear):
                if len(input_shape) == 4:  # Conv -> FC
                    fc_input = input_shape[1] * input_shape[2] * input_shape[3]
                else:
                    fc_input = input_shape[1]
                
                macs += batch_size * fc_input * module.out_features
        
        return macs
    
    def _estimate_memory_access(self,
                                 model: nn.Module,
                                 input_shape: Tuple[int, ...]) -> int:
        """估算内存访问量"""
        # 权重内存
        weight_memory = sum(p.numel() for p in model.parameters())
        
        # 激活内存（估算）
        batch_size = input_shape[0]
        activation_memory = batch_size * 64 * 56 * 56 * 4  # 假设典型CNN激活
        
        return int(weight_memory + activation_memory)


class EdgeBenchmark:
    """
    边缘设备综合基准测试器
    
    整合所有测试，提供完整的性能评估报告
    
    使用示例:
    ```python
    config = BenchmarkConfig(
        device='cpu',
        batch_sizes=[1, 4],
        warmup_iterations=10,
        measurement_iterations=100
    )
    
    benchmark = EdgeBenchmark(config)
    results = benchmark.run_full_benchmark(model, test_loader)
    benchmark.print_report(results)
    ```
    """
    
    def __init__(self, config: Optional[BenchmarkConfig] = None):
        self.config = config or BenchmarkConfig()
        self.latency_bench = LatencyBenchmark(self.config)
        self.throughput_bench = ThroughputBenchmark(self.config)
        self.memory_bench = MemoryBenchmark(self.config)
        self.energy_est = EnergyEstimator(self.config.device)
    
    def run_full_benchmark(self,
                           model: nn.Module,
                           input_tensor: torch.Tensor = None) -> Dict[str, Any]:
        """
        执行完整的边缘基准测试
        
        Returns:
            包含所有测试结果的字典
        """
        # 默认输入张量
        if input_tensor is None:
            input_tensor = torch.randn(self.config.input_shape)
        
        results = {
            'config': {
                'device': self.config.device,
                'batch_sizes': self.config.batch_sizes,
                'warmup_iterations': self.config.warmup_iterations,
                'measurement_iterations': self.config.measurement_iterations,
                'precision': self.config.precision
            },
            'model_info': self._get_model_info(model),
            'latency': {},
            'throughput': {},
            'memory': {},
            'energy': {},
            'score': {}
        }
        
        # 延迟测试
        print("测试延迟...")
        latency_result = self.latency_bench.benchmark(model, input_tensor)
        results['latency'] = {
            'avg_ms': latency_result.latency_avg_ms,
            'std_ms': latency_result.latency_std_ms,
            'p50_ms': latency_result.latency_p50_ms,
            'p90_ms': latency_result.latency_p90_ms,
            'p99_ms': latency_result.latency_p99_ms
        }
        
        # 吞吐量测试
        print("测试吞吐量...")
        throughput_results = self.throughput_bench.benchmark(model, input_tensor)
        results['throughput'] = throughput_results
        
        # 内存测试
        print("测试内存...")
        memory_result, weight_mem = self.memory_bench.benchmark(model, input_tensor)
        results['memory'] = {
            'peak_mb': memory_result.memory_peak_mb,
            'avg_mb': memory_result.memory_avg_mb,
            'model_weight_mb': weight_mem
        }
        
        # 能耗估算
        print("估算能耗...")
        energy = self.energy_est.estimate_energy(
            model, 
            latency_result.latency_avg_ms,
            self.config.input_shape
        )
        results['energy'] = {
            'estimated_mj': energy,
            'power_w': self.energy_est.DEVICE_POWER.get(self.config.device, 3.0)
        }
        
        # 计算综合评分
        results['score'] = self._calculate_score(results)
        
        return results
    
    def _get_model_info(self, model: nn.Module) -> Dict[str, Any]:
        """获取模型信息"""
        total_params = sum(p.numel() for p in model.parameters())
        trainable_params = sum(p.numel() for p in model.parameters() if p.requires_grad)
        
        # 估算模型大小
        model_size_mb = total_params * 4 / (1024 * 1024)  # FP32
        
        # 简化计算MACs
        macs = 0
        batch_size = self.config.input_shape[0]
        
        for module in model.modules():
            if isinstance(module, nn.Conv2d):
                out_h = self.config.input_shape[2] // module.stride[0]
                out_w = self.config.input_shape[3] // module.stride[1]
                macs += batch_size * module.out_channels * out_h * out_w * \
                        module.in_channels * module.kernel_size[0] * module.kernel_size[1]
        
        return {
            'total_parameters': total_params,
            'trainable_parameters': trainable_params,
            'model_size_mb': model_size_mb,
            'estimated_macs': macs,
            'layers': len(list(model.modules()))
        }
    
    def _calculate_score(self, results: Dict) -> Dict[str, float]:
        """计算综合评分 (0-100)"""
        # 延迟评分 (越快越好)
        latency = results['latency']['avg_ms']
        latency_score = max(0, 100 - latency / 10)  # 每10ms扣1分
        
        # 吞吐量评分
        throughput = results['throughput'].get(1, {}).get('throughput_fps', 0)
        throughput_score = min(100, throughput / 10)  # 1000fps = 100分
        
        # 内存评分 (越小越好)
        memory = results['memory']['peak_mb']
        memory_score = max(0, 100 - memory / 10)  # 每10MB扣1分
        
        # 能效评分
        energy = results['energy']['estimated_mj']
        energy_score = max(0, 100 - energy / 0.1)  # 每0.1J扣1分
        
        # 综合评分 (加权平均)
        weights = {'latency': 0.35, 'throughput': 0.25, 'memory': 0.2, 'energy': 0.2}
        
        overall = (
            latency_score * weights['latency'] +
            throughput_score * weights['throughput'] +
            memory_score * weights['memory'] +
            energy_score * weights['energy']
        )
        
        return {
            'latency_score': latency_score,
            'throughput_score': throughput_score,
            'memory_score': memory_score,
            'energy_score': energy_score,
            'overall_score': overall
        }
    
    def print_report(self, results: Dict[str, Any]):
        """打印格式化的测试报告"""
        print("\n" + "=" * 70)
        print("                    边缘设备基准测试报告")
        print("=" * 70)
        
        # 模型信息
        info = results['model_info']
        print(f"\n【模型信息】")
        print(f"  参数总量: {info['total_parameters']:,}")
        print(f"  模型大小: {info['model_size_mb']:.2f} MB")
        print(f"  MACs估算: {info['estimated_macs']:,}")
        
        # 延迟
        lat = results['latency']
        print(f"\n【延迟性能】")
        print(f"  平均延迟: {lat['avg_ms']:.2f} ms")
        print(f"  标准差:   {lat['std_ms']:.2f} ms")
        print(f"  P50延迟:  {lat['p50_ms']:.2f} ms")
        print(f"  P90延迟:  {lat['p90_ms']:.2f} ms")
        print(f"  P99延迟:  {lat['p99_ms']:.2f} ms")
        
        # 吞吐量
        print(f"\n【吞吐量】")
        for bs, data in results['throughput'].items():
            print(f"  Batch {bs}: {data['throughput_fps']:.1f} FPS")
        
        # 内存
        mem = results['memory']
        print(f"\n【内存使用】")
        print(f"  峰值内存: {mem['peak_mb']:.2f} MB")
        print(f"  平均内存: {mem['avg_mb']:.2f} MB")
        print(f"  权重内存: {mem['model_weight_mb']:.2f} MB")
        
        # 能耗
        energy = results['energy']
        print(f"\n【能耗估算】")
        print(f"  单次推理: {energy['estimated_mj']:.3f} mJ")
        print(f"  设备功耗: {energy['power_w']:.1f} W")
        
        # 评分
        score = results['score']
        print(f"\n【综合评分】")
        print(f"  延迟评分:   {score['latency_score']:.1f}/100")
        print(f"  吞吐量评分: {score['throughput_score']:.1f}/100")
        print(f"  内存评分:   {score['memory_score']:.1f}/100")
        print(f"  能效评分:   {score['energy_score']:.1f}/100")
        print(f"  ─────────────────")
        print(f"  ★ 总体评分: {score['overall_score']:.1f}/100")
        
        print("\n" + "=" * 70)
        
        return results
    
    def compare_models(self,
                       models: Dict[str, nn.Module],
                       input_tensor: torch.Tensor) -> Dict[str, Any]:
        """
        比较多个模型的性能
        
        Args:
            models: {name: model} 字典
            input_tensor: 输入张量
            
        Returns:
            比较结果
        """
        results = {}
        
        for name, model in models.items():
            print(f"\n测试模型: {name}")
            model_results = self.run_full_benchmark(model, input_tensor)
            results[name] = model_results['score']['overall_score']
            self.print_report(model_results)
        
        # 找出最佳模型
        best_model = max(results, key=results.get)
        
        return {
            'scores': results,
            'best_model': best_model,
            'best_score': results[best_model]
        }


def demo():
    """演示边缘基准测试"""
    print("=" * 60)
    print("Evo Edge Tools - 边缘基准测试工具演示")
    print("=" * 60)
    
    # 创建测试模型
    class TinyCNN(nn.Module):
        def __init__(self):
            super().__init__()
            self.conv1 = nn.Conv2d(3, 16, 3, padding=1)
            self.bn1 = nn.BatchNorm2d(16)
            self.conv2 = nn.Conv2d(16, 32, 3, padding=1)
            self.bn2 = nn.BatchNorm2d(32)
            self.conv3 = nn.Conv2d(32, 64, 3, padding=1)
            self.bn3 = nn.BatchNorm2d(64)
            self.fc = nn.Linear(64 * 28 * 28, 10)
        
        def forward(self, x):
            x = torch.relu(self.bn1(self.conv1(x)))
            x = torch.relu(self.bn2(self.conv2(x)))
            x = torch.relu(self.bn3(self.conv3(x)))
            x = x.flatten(1)
            return self.fc(x)
    
    # 创建配置
    config = BenchmarkConfig(
        device='cpu',
        batch_sizes=[1, 4],
        warmup_iterations=10,
        measurement_iterations=50,
        input_shape=(1, 3, 224, 224)
    )
    
    # 创建模型和输入
    model = TinyCNN()
    input_tensor = torch.randn(1, 3, 224, 224)
    
    # 运行基准测试
    print("\n运行完整基准测试...")
    benchmark = EdgeBenchmark(config)
    results = benchmark.run_full_benchmark(model, input_tensor)
    
    # 打印报告
    benchmark.print_report(results)
    
    # 模型比较演示
    print("\n\n模型性能比较演示")
    print("-" * 40)
    
    models = {
        'TinyCNN': TinyCNN(),
        '简化版': nn.Sequential(
            nn.Conv2d(3, 8, 3, padding=1),
            nn.ReLU(),
            nn.Conv2d(8, 16, 3, padding=1),
            nn.ReLU(),
            nn.Flatten(),
            nn.Linear(16 * 224 * 224, 10)
        )
    }
    
    # 注意：实际比较需要更多时间
    print("基准测试完成!")
    
    print("\n" + "=" * 60)


if __name__ == '__main__':
    demo()
