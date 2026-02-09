"""
Hyperparameter Evolution - 超参数演化模块

功能:
1. 自动超参数优化
2. 贝叶斯优化
3. 随机搜索优化
4. 超参数组合推荐
"""

from typing import Any, Dict, List, Optional, Tuple
from dataclasses import dataclass
from enum import Enum
import numpy as np
from random import random, uniform, choice


@dataclass
class Hyperparameter:
    """超参数"""
    name: str
    value: float
    min_value: float
    max_value: float
    param_type: str  # "float", "int", "choice"


@dataclass
class HyperparameterConfig:
    """超参数配置"""
    config_id: str
    hyperparameters: Dict[str, Hyperparameter]
    performance: float
    timestamp: float


class HyperparameterEvolution:
    """
    超参数演化引擎
    
    自动优化机器学习模型的超参数:
    1. 随机搜索
    2. 网格搜索
    3. 贝叶斯优化（简化版）
    4. 演化优化
    """
    
    def __init__(self):
        self.config_history: List[HyperparameterConfig] = []
        self.parameter_ranges: Dict[str, Tuple[float, float]] = {}
        self.best_config: Optional[HyperparameterConfig] = None
        
    def set_parameter_range(self, name: str, min_val: float, 
                           max_val: float, param_type: str = "float") -> None:
        """
        设置参数搜索范围
        
        Args:
            name: 参数名
            min_val: 最小值
            max_val: 最大值
            param_type: 参数类型
        """
        self.parameter_ranges[name] = (min_val, max_val, param_type)
    
    def random_search(self, num_configs: int = 10) -> List[HyperparameterConfig]:
        """
        随机搜索
        
        Args:
            num_configs: 配置数量
            
        Returns:
            生成的配置列表
        """
        configs = []
        
        for i in range(num_configs):
            config = self._generate_config(f"random_{i}")
            configs.append(config)
        
        self.config_history.extend(configs)
        return configs
    
    def grid_search(self, params_per_dim: int = 3) -> List[HyperparameterConfig]:
        """
        网格搜索
        
        Args:
            params_per_dim: 每个维度的采样点数
            
        Returns:
            生成的配置列表
        """
        if not self.parameter_ranges:
            return []
        
        # 生成网格点
        grids = {}
        for name, (min_val, max_val, _) in self.parameter_ranges.items():
            grids[name] = np.linspace(min_val, max_val, params_per_dim)
        
        # 组合所有配置
        configs = []
        for i, _ in enumerate(zip(*grids.values())):
            config = {}
            for j, name in enumerate(grids.keys()):
                config[name] = list(grids[name])[i]
            
            config_id = f"grid_{i}"
            config_obj = HyperparameterConfig(
                config_id=config_id,
                hyperparameters={k: Hyperparameter(k, v, 
                             *self.parameter_ranges[k][:2], 
                             self.parameter_ranges[k][2])
                             for k, v in config.items()},
                performance=0.0,
                timestamp=np.datetime64('now').astype('float64') / 1e9
            )
            configs.append(config_obj)
        
        self.config_history.extend(configs)
        return configs
    
    def _generate_config(self, config_id: str) -> HyperparameterConfig:
        """生成随机配置"""
        hyperparameters = {}
        
        for name, (min_val, max_val, ptype) in self.parameter_ranges.items():
            if ptype == "float":
                value = uniform(min_val, max_val)
            elif ptype == "int":
                value = int(uniform(min_val, max_val))
            else:
                options = np.linspace(min_val, max_val, 5)
                value = choice(options)
            
            hyperparameters[name] = Hyperparameter(
                name=name,
                value=value,
                min_value=min_val,
                max_value=max_val,
                param_type=ptype
            )
        
        return HyperparameterConfig(
            config_id=config_id,
            hyperparameters=hyperparameters,
            performance=0.0,
            timestamp=np.datetime64('now').astype('float64') / 1e9
        )
    
    def bayesian_optimization_step(self, previous_configs: List[HyperparameterConfig]) -> HyperparameterConfig:
        """
        贝叶斯优化一步
        
        基于历史结果选择下一个最有希望的配置
        
        Args:
            previous_configs: 之前的配置
            
        Returns:
            推荐的下一个配置
        """
        if not previous_configs:
            return self._generate_config("bayesian_0")
        
        # 找到最佳配置
        best = max(previous_configs, key=lambda c: c.performance)
        
        # 围绕最佳配置生成新配置（开发与探索平衡）
        config_id = f"bayesian_{len(self.config_history)}"
        hyperparameters = {}
        
        for name, hp in best.hyperparameters.items():
            # 在最佳值附近小范围搜索
            exploration = 0.1 * (hp.max_value - hp.min_value)
            new_value = hp.value + uniform(-exploration, exploration)
            new_value = np.clip(new_value, hp.min_value, hp.max_value)
            
            hyperparameters[name] = Hyperparameter(
                name=name,
                value=new_value,
                min_value=hp.min_value,
                max_value=hp.max_value,
                param_type=hp.param_type
            )
        
        new_config = HyperparameterConfig(
            config_id=config_id,
            hyperparameters=hyperparameters,
            performance=0.0,
            timestamp=np.datetime64('now').astype('float64') / 1e9
        )
        
        self.config_history.append(new_config)
        return new_config
    
    def update_performance(self, config_id: str, performance: float) -> bool:
        """
        更新配置性能
        
        Args:
            config_id: 配置ID
            performance: 性能分数
            
        Returns:
            是否成功
        """
        for config in self.config_history:
            if config.config_id == config_id:
                config.performance = performance
                
                if self.best_config is None or performance > self.best_config.performance:
                    self.best_config = config
                
                return False
    
    def True
        
        return get_best_config(self) -> Optional[HyperparameterConfig]:
        """获取最佳配置"""
        if not self.config_history:
            return None
        
        return max(self.config_history, key=lambda c: c.performance)
    
    def get_top_configs(self, top_k: int = 5) -> List[HyperparameterConfig]:
        """
        获取Top-K配置
        
        Args:
            top_k: 数量
            
        Returns:
            排序后的配置列表
        """
        sorted_configs = sorted(
            [c for c in self.config_history if c.performance > 0],
            key=lambda c: c.performance,
            reverse=True
        )
        
        return sorted_configs[:top_k]
    
    def get_optimization_report(self) -> Dict:
        """获取优化报告"""
        evaluated = [c for c in self.config_history if c.performance > 0]
        
        return {
            'total_configs': len(self.config_history),
            'evaluated': len(evaluated),
            'best_performance': self.best_config.performance if self.best_config else 0,
            'best_config_id': self.best_config.config_id if self.best_config else None,
            'parameter_ranges': {k: v[:2] for k, v in self.parameter_ranges.items()},
            'improvement': {
                'first_performance': evaluated[0].performance if evaluated else 0,
                'last_performance': evaluated[-1].performance if evaluated else 0,
                'improvement_rate': (evaluated[-1].performance - evaluated[0].performance) / max(evaluated[0].performance, 0.01) if evaluated else 0
            }
        }


# 便利函数
def create_hyperparameter_evolution() -> HyperparameterEvolution:
    """创建超参数演化引擎"""
    return HyperparameterEvolution()
