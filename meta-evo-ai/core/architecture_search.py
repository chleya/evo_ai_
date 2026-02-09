"""
Architecture Search - 架构搜索模块

功能:
1. 神经网络架构搜索
2. 模块连接优化
3. 搜索空间定义
4. 性能评估
"""

from typing import Any, Dict, List, Optional, Tuple
from dataclasses import dataclass
from enum import Enum
import numpy as np


class LayerType(Enum):
    """层类型"""
    DENSE = "dense"
    CONV2D = "conv2d"
    LSTM = "lstm"
    ATTENTION = "attention"
    POOLING = "pooling"
    DROPOUT = "dropout"
    BATCH_NORM = "batch_norm"


@dataclass
class Layer:
    """网络层"""
    layer_id: str
    layer_type: LayerType
    parameters: Dict[str, Any]
    input_shape: Optional[Tuple]
    output_shape: Optional[Tuple]


@dataclass
class Architecture:
    """网络架构"""
    architecture_id: str
    layers: List[Layer]
    performance: float
    complexity: float
    accuracy: float


class ArchitectureSearch:
    """
    架构搜索引擎
    
    自动搜索最优神经网络架构:
    1. 定义搜索空间
    2. 生成候选架构
    3. 评估和选择
    4. 进化优化
    """
    
    def __init__(self):
        self.search_space: Dict[LayerType, Dict] = {}
        self.architectures: List[Architecture] = []
        self.layer_templates: Dict[LayerType, List[Dict]] = {}
        
    def define_search_space(self, layer_type: LayerType, 
                           param_ranges: Dict[str, Tuple]) -> None:
        """
        定义层的搜索空间
        
        Args:
            layer_type: 层类型
            param_ranges: 参数范围
        """
        self.search_space[layer_type] = param_ranges
    
    def generate_random_architecture(self, min_layers: int = 3, 
                                    max_layers: int = 8) -> Architecture:
        """
        生成随机架构
        
        Args:
            min_layers: 最少层数
            max_layers: 最多层数
            
        Returns:
            生成的架构
        """
        num_layers = np.random.randint(min_layers, max_layers + 1)
        layers = []
        
        for i in range(num_layers):
            layer_type = choice(list(LayerType))
            
            params = {}
            if layer_type in self.search_space:
                for param_name, (min_val, max_val) in self.search_space[layer_type].items():
                    params[param_name] = np.random.uniform(min_val, max_val)
            else:
                # 默认参数
                if layer_type == LayerType.DENSE:
                    params = {'units': np.random.randint(32, 512), 'activation': 'relu'}
                elif layer_type == LayerType.CONV2D:
                    params = {'filters': np.random.randint(16, 128), 'kernel_size': 3}
                elif layer_type == LayerType.LSTM:
                    params = {'units': np.random.randint(32, 256), 'return_sequences': False}
                else:
                    params = {}
            
            layer = Layer(
                layer_id=f"layer_{i}",
                layer_type=layer_type,
                parameters=params,
                input_shape=None,
                output_shape=None
            )
            
            layers.append(layer)
        
        architecture = Architecture(
            architecture_id=f"arch_{len(self.architectures)}",
            layers=layers,
            performance=0.0,
            complexity=self._calculate_complexity(layers),
            accuracy=0.0
        )
        
        self.architectures.append(architecture)
        return architecture
    
    def _calculate_complexity(self, layers: List[Layer]) -> float:
        """计算架构复杂度"""
        complexity = 0
        
        for layer in layers:
            if layer.layer_type == LayerType.DENSE:
                units = layer.parameters.get('units', 64)
                complexity += units * 0.01
            elif layer.layer_type == LayerType.CONV2D:
                filters = layer.parameters.get('filters', 32)
                kernel = layer.parameters.get('kernel_size', 3)
                complexity += filters * kernel * kernel * 0.001
            elif layer.layer_type == LayerType.LSTM:
                units = layer.parameters.get('units', 64)
                complexity += units * units * 0.0001
        
        return complexity
    
    def mutate_architecture(self, architecture: Architecture, 
                           mutation_rate: float = 0.1) -> Architecture:
        """
        变异架构
        
        Args:
            architecture: 原始架构
            mutation_rate: 变异率
            
        Returns:
            变异后的架构
        """
        new_layers = []
        
        for layer in architecture.layers:
            if np.random.random() < mutation_rate:
                # 变异参数
                new_params = layer.parameters.copy()
                
                # 添加新参数或修改现有参数
                if layer.layer_type == LayerType.DENSE:
                    new_params['units'] = max(16, int(new_params.get('units', 64) * np.random.uniform(0.5, 1.5)))
                
                new_layer = Layer(
                    layer_id=f"{layer.layer_id}_mut",
                    layer_type=layer.layer_type,
                    parameters=new_params,
                    input_shape=layer.input_shape,
                    output_shape=layer.output_shape
                )
                new_layers.append(new_layer)
            else:
                new_layers.append(layer)
        
        # 可能的层添加或删除
        if np.random.random() < 0.2:
            if len(new_layers) < 10:
                # 添加新层
                new_layer_type = choice(list(LayerType))
                new_layer = Layer(
                    layer_id=f"added_layer",
                    layer_type=new_layer_type,
                    parameters={},
                    input_shape=None,
                    output_shape=None
                )
                insert_pos = np.random.randint(0, len(new_layers) + 1)
                new_layers.insert(insert_pos, new_layer)
            else:
                # 删除层
                if len(new_layers) > 2:
                    del_idx = np.random.randint(1, len(new_layers) - 1)
                    del new_layers[del_idx]
        
        new_arch = Architecture(
            architecture_id=f"arch_{len(self.architectures)}",
            layers=new_layers,
            performance=0.0,
            complexity=self._calculate_complexity(new_layers),
            accuracy=0.0
        )
        
        self.architectures.append(new_arch)
        return new_arch
    
    def crossover_architectures(self, arch1: Architecture, 
                               arch2: Architecture) -> Architecture:
        """
        交叉两个架构
        
        Args:
            arch1: 第一个架构
            arch2: 第二个架构
            
        Returns:
            交叉后的架构
        """
        # 单点交叉
        crossover_point = min(len(arch1.layers), len(arch2.layers)) // 2
        
        new_layers = arch1.layers[:crossover_point] + arch2.layers[crossover_point:]
        
        new_arch = Architecture(
            architecture_id=f"arch_{len(self.architectures)}",
            layers=new_layers,
            performance=0.0,
            complexity=self._calculate_complexity(new_layers),
            accuracy=0.0
        )
        
        self.architectures.append(new_arch)
        return new_arch
    
    def evaluate_architecture(self, architecture_id: str, 
                            accuracy: float, performance: float) -> bool:
        """
        评估架构
        
        Args:
            architecture_id: 架构ID
            accuracy: 准确率
            performance: 性能指标
            
        Returns:
            是否成功
        """
        for arch in self.architectures:
            if arch.architecture_id == architecture_id:
                arch.accuracy = accuracy
                arch.performance = performance
                return True
        return False
    
    def select_best_architectures(self, top_k: int = 5) -> List[Architecture]:
        """
        选择最佳架构
        
        Args:
            top_k: 选择数量
            
        Returns:
            最佳架构列表
        """
        evaluated = [a for a in self.architectures if a.accuracy > 0]
        
        if not evaluated:
            return self.architectures[:top_k]
        
        # 按准确率排序
        sorted_archs = sorted(evaluated, key=lambda a: a.accuracy, reverse=True)
        
        return sorted_archs[:top_k]
    
    def search(self, num_iterations: int = 10) -> Dict:
        """
        执行架构搜索
        
        Args:
            num_iterations: 迭代次数
            
        Returns:
            搜索结果
        """
        # 初始种群
        population = [self.generate_random_architecture() for _ in range(5)]
        
        for iteration in range(num_iterations):
            # 评估
            for arch in population:
                if arch.accuracy == 0:
                    # 模拟评估
                    arch.accuracy = np.random.uniform(0.5, 0.9)
            
            # 选择
            best = self.select_best_architectures(3)
            
            # 生成新个体
            new_population = best.copy()
            
            for _ in range(2):
                parent = choice(best)
                child = self.mutate_architecture(parent)
                new_population.append(child)
            
            # 交叉
            if len(new_population) >= 2:
                child = self.crossover_architectures(new_population[0], new_population[1])
                new_population.append(child)
            
            population = new_population[:5]
        
        # 返回最佳
        final_best = self.select_best_architectures(1)
        
        return {
            'iterations': num_iterations,
            'architectures_explored': len(self.architectures),
            'best_architecture': final_best[0].architecture_id if final_best else None,
            'best_accuracy': final_best[0].accuracy if final_best else 0
        }
    
    def get_architecture_statistics(self) -> Dict:
        """获取架构统计"""
        return {
            'total_architectures': len(self.architectures),
            'evaluated': sum(1 for a in self.architectures if a.accuracy > 0),
            'avg_accuracy': np.mean([a.accuracy for a in self.architectures if a.accuracy > 0]) if self.architectures else 0,
            'avg_complexity': np.mean([a.complexity for a in self.architectures]) if self.architectures else 0,
            'by_layer_count': {
                str(len(a.layers)): sum(1 for arch in self.architectures if len(arch.layers) == len(a.layers))
                for a in self.architectures
            }
        }


# 便利函数
def create_architecture_search() -> ArchitectureSearch:
    """创建架构搜索引擎"""
    return ArchitectureSearch()
