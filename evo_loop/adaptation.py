"""
Adaptation Mechanisms (自适应机制)

实现演化过程中的自适应调整策略。
"""

import numpy as np
from typing import Dict, List, Optional, Callable, Any
from dataclasses import dataclass
from enum import Enum
import sys
sys.path.append('../..')
from base import EvoLoopBase


class AdaptationType(Enum):
    """自适应类型"""
    PARAMETER = "parameter"
    STRATEGY = "strategy"
    ARCHITECTURE = "architecture"
    HYPERPARAMETER = "hyperparameter"


@dataclass
class AdaptationRule:
    """自适应规则"""
    name: str
    trigger_condition: Callable
    adaptation_fn: Callable
    priority: int = 0
    enabled: bool = True


class AdaptationMechanism(EvoLoopBase):
    """
    自适应机制
    
    根据反馈动态调整演化策略和参数。
    
    特点：
    - 规则驱动的自适应
    - 支持多种自适应类型
    - 可配置的自适应策略
    """
    
    def __init__(self,
                 adaptation_rules: Optional[List[AdaptationRule]] = None):
        """
        初始化自适应机制
        
        Args:
            adaptation_rules: 自适应规则列表
        """
        super().__init__()
        self.rules = adaptation_rules or []
        self.current_parameters: Dict[str, Any] = {}
        self.adaptation_history = []
        self.performance_history = []
    
    def adapt(self, feedback) -> Dict:
        """
        执行自适应调整
        
        Args:
            feedback: 反馈数据
            
        Returns:
            调整结果
        """
        adjustments = {}
        
        # 记录性能
        self.performance_history.append(feedback.value)
        
        # 检查所有规则
        for rule in sorted(self.rules, key=lambda r: r.priority):
            if not rule.enabled:
                continue
            
            if rule.trigger_condition(feedback, self.current_parameters):
                adjustment = rule.adaptation_fn(
                    feedback, 
                    self.current_parameters
                )
                if adjustment:
                    adjustments[rule.name] = adjustment
                    self._apply_adjustment(adjustment)
        
        # 记录调整历史
        self.adaptation_history.append({
            'timestamp': feedback.timestamp,
            'feedback': feedback.value,
            'adjustments': adjustments
        })
        
        return adjustments
    
    def _apply_adjustment(self, adjustment: Dict):
        """应用调整"""
        for param, value in adjustment.items():
            self.current_parameters[param] = value
    
    def register_rule(self, rule: AdaptationRule):
        """注册自适应规则"""
        self.rules.append(rule)
    
    def remove_rule(self, rule_name: str):
        """移除规则"""
        self.rules = [r for r in self.rules if r.name != rule_name]
    
    def get_parameters(self) -> Dict:
        """获取当前参数"""
        return self.current_parameters.copy()
    
    def get_info(self) -> dict:
        return {
            'name': 'AdaptationMechanism',
            'num_rules': len(self.rules),
            'current_parameters': self.current_parameters,
            'num_adaptations': len(self.adaptation_history),
            'description': '自适应机制，动态调整演化参数'
        }


class ParameterAdapter(AdaptationMechanism):
    """
    参数自适应器
    
    根据性能反馈自动调整算法参数。
    """
    
    def __init__(self,
                 initial_params: Dict[str, float],
                 param_bounds: Optional[Dict[str, tuple]] = None,
                 learning_rate: float = 0.1):
        """
        初始化参数自适应器
        
        Args:
            initial_params: 初始参数
            param_bounds: 参数边界
            learning_rate: 学习率
        """
        super().__init__()
        self.current_parameters = initial_params.copy()
        self.param_bounds = param_bounds or {}
        self.learning_rate = learning_rate
        self.previous_performance = None
    
    def adapt(self, feedback) -> Dict:
        """根据性能调整参数"""
        adjustments = {}
        
        if self.previous_performance is not None:
            performance_change = feedback.value - self.previous_performance
            
            # 简单梯度下降
            for param in self.current_parameters:
                if param in self.param_bounds:
                    # 估算梯度（简化版）
                    gradient = performance_change * np.random.randn() * 0.1
                    
                    new_value = self.current_parameters[param] + gradient
                    
                    # 边界约束
                    low, high = self.param_bounds[param]
                    new_value = np.clip(new_value, low, high)
                    
                    if new_value != self.current_parameters[param]:
                        adjustments[param] = new_value
                        self.current_parameters[param] = new_value
        
        self.previous_performance = feedback.value
        
        return adjustments
    
    def get_info(self) -> dict:
        info = super().get_info()
        info['type'] = 'parameter_adapter'
        info['param_bounds'] = self.param_bounds
        return info


class StrategyAdapter(AdaptationMechanism):
    """
    策略自适应器
    
    根据性能趋势切换演化策略。
    """
    
    def __init__(self,
                 strategies: Dict[str, Dict],
                 strategy_selection_fn: Optional[Callable] = None):
        """
        初始化策略自适应器
        
        Args:
            strategies: 策略字典
            strategy_selection_fn: 策略选择函数
        """
        super().__init__()
        self.strategies = strategies
        self.current_strategy = None
        self.strategy_selection_fn = strategy_selection_fn
        self.strategy_history = []
        self.performance_by_strategy: Dict[str, List[float]] = {}
    
    def select_strategy(self, feedback) -> str:
        """选择最佳策略"""
        if self.strategy_selection_fn:
            return self.strategy_selection_fn(feedback, self.strategies)
        
        # 基于历史性能选择
        best_strategy = self.current_strategy
        best_avg_performance = -float('inf')
        
        for name, perf_list in self.performance_by_strategy.items():
            if len(perf_list) >= 3:
                avg_perf = np.mean(perf_list[-5:])
                if avg_perf > best_avg_performance:
                    best_avg_performance = avg_perf
                    best_strategy = name
        
        # 如果当前策略表现差，切换
        if self.current_strategy and self.current_strategy in self.performance_by_strategy:
            current_perfs = self.performance_by_strategy[self.current_strategy][-5:]
            if len(current_perfs) >= 3 and np.mean(current_perfs) < best_avg_performance * 0.9:
                best_strategy = self._get_best_recent_strategy()
        
        return best_strategy or list(self.strategies.keys())[0]
    
    def _get_best_recent_strategy(self) -> str:
        """获取最近表现最好的策略"""
        best = None
        best_avg = -float('inf')
        
        for name, perfs in self.performance_by_strategy.items():
            if len(perfs) >= 3:
                avg = np.mean(perfs[-5:])
                if avg > best_avg:
                    best_avg = avg
                    best = name
        
        return best
    
    def adapt(self, feedback) -> Dict:
        """自适应选择策略"""
        new_strategy = self.select_strategy(feedback)
        
        if new_strategy != self.current_strategy:
            self.strategy_history.append({
                'from': self.current_strategy,
                'to': new_strategy,
                'timestamp': feedback.timestamp,
                'performance': feedback.value
            })
            self.current_strategy = new_strategy
        
        # 记录性能
        if new_strategy not in self.performance_by_strategy:
            self.performance_by_strategy[new_strategy] = []
        self.performance_by_strategy[new_strategy].append(feedback.value)
        
        return {'strategy': new_strategy}
    
    def get_info(self) -> dict:
        info = super().get_info()
        info['type'] = 'strategy_adapter'
        info['current_strategy'] = self.current_strategy
        info['available_strategies'] = list(self.strategies.keys())
        return info


class HyperparameterTuner(AdaptationMechanism):
    """
    超参数调优器
    
    使用搜索和优化方法调整超参数。
    """
    
    def __init__(self,
                 hyperparameter_ranges: Dict[str, tuple],
                 optimization_method: str = 'random_search'):
        """
        初始化超参数调优器
        
        Args:
            hyperparameter_ranges: 超参数范围
            optimization_method: 优化方法
        """
        super().__init__()
        self.hyperparameter_ranges = hyperparameter_ranges
        self.optimization_method = optimization_method
        self.best_params = None
        self.best_performance = -float('inf')
        self.trial_history = []
        self.param_samples: List[Dict[str, float]] = []
    
    def suggest_parameters(self) -> Dict:
        """建议新的超参数"""
        if self.optimization_method == 'random_search':
            return self._random_search_suggest()
        elif self.optimization_method == 'grid_search':
            return self._grid_search_suggest()
        else:
            return self._random_search_suggest()
    
    def _random_search_suggest(self) -> Dict:
        """随机搜索建议"""
        params = {}
        for param, (low, high) in self.hyperparameter_ranges.items():
            params[param] = np.random.uniform(low, high)
        return params
    
    def _grid_search_suggest(self) -> Dict:
        """网格搜索建议"""
        # 简化版网格搜索
        if not self.param_samples:
            for param, (low, high) in self.hyperparameter_ranges.items():
                pass  # 完整实现需要更复杂的逻辑
        return self.param_samples[0] if self.param_samples else {}
    
    def adapt(self, feedback) -> Dict:
        """更新最佳超参数"""
        # 记录当前参数
        if self.current_parameters:
            self.trial_history.append({
                'parameters': self.current_parameters.copy(),
                'performance': feedback.value
            })
        
        # 更新最佳
        if feedback.value > self.best_performance:
            self.best_performance = feedback.value
            self.best_params = self.current_parameters.copy()
        
        # 建议新参数
        new_params = self.suggest_parameters()
        
        return {
            'suggested_params': new_params,
            'best_params': self.best_params,
            'best_performance': self.best_performance
        }
    
    def get_info(self) -> dict:
        info = super().get_info()
        info['type'] = 'hyperparameter_tuner'
        info['optimization_method'] = self.optimization_method
        info['best_performance'] = self.best_performance
        return info
