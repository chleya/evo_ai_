"""
适应性价值检测器
验证涌现行为带来系统性能提升
指标: 存活率/能量增长率/决策效率 提升验证
"""

import yaml
import numpy as np
from typing import Dict, Tuple, List
from datetime import datetime
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class AdaptiveValueEvaluator:
    """适应性价值检测器 - 评估涌现行为的适应性价值"""
    
    def __init__(self, config_path: str = "emergence_protocol.yaml"):
        self.config = self._load_config(config_path)
        self.thresholds = self.config['thresholds']['adaptive_value']
        
    def _load_config(self, path: str) -> dict:
        """加载配置文件"""
        with open(path, 'r', encoding='utf-8') as f:
            return yaml.safe_load(f)
    
    def detect(self, performance_data: Dict) -> Dict:
        """
        检测适应性价值
        
        Args:
            performance_data: 性能数据字典:
                - survival_rate: 存活率
                - energy_growth_rate: 能量增长率
                - decision_efficiency: 决策效率
                - baseline_comparison: 基线比较数据
                - with_emergence: 有涌现行为时的性能
                - without_emergence: 无涌现行为时的性能
                
        Returns:
            检测结果字典
        """
        # 提取性能指标
        survival_rate = performance_data.get('survival_rate', 0)
        energy_growth = performance_data.get('energy_growth_rate', 0)
        decision_eff = performance_data.get('decision_efficiency', 0)
        
        # 基线比较
        baseline = performance_data.get('baseline_comparison', {})
        with_emergence = performance_data.get('with_emergence', {})
        without_emergence = performance_data.get('without_emergence', {})
        
        # 计算各指标的提升
        survival_improvement = self._calculate_improvement(
            with_emergence.get('survival_rate', survival_rate),
            without_emergence.get('survival_rate', baseline.get('survival_rate', 0))
        )
        
        energy_improvement = self._calculate_improvement(
            with_emergence.get('energy_growth_rate', energy_growth),
            without_emergence.get('energy_growth_rate', baseline.get('energy_growth_rate', 0))
        )
        
        efficiency_improvement = self._calculate_improvement(
            with_emergence.get('decision_efficiency', decision_eff),
            without_emergence.get('decision_efficiency', baseline.get('decision_efficiency', 0))
        )
        
        # 阈值检查
        min_survival = self.thresholds['min_survival_improvement']
        min_energy = self.thresholds['min_energy_improvement']
        min_efficiency = self.thresholds['min_efficiency_improvement']
        
        survival_ok = survival_improvement >= min_survival
        energy_ok = energy_improvement >= min_energy
        efficiency_ok = efficiency_improvement >= min_efficiency
        
        # 综合适应性价值
        adaptive_value = self._calculate_adaptive_value(
            survival_improvement, energy_improvement, efficiency_improvement
        )
        
        # 满足所有条件才认为有适应性价值
        has_adaptive_value = survival_ok and energy_ok and efficiency_ok
        
        result = {
            'detector': 'AdaptiveValueEvaluator',
            'timestamp': datetime.now().isoformat(),
            'has_adaptive_value': has_adaptive_value,
            'metrics': {
                'survival_improvement': survival_improvement,
                'min_required': min_survival,
                'survival_ok': survival_ok,
                'energy_improvement': energy_improvement,
                'min_required': min_energy,
                'energy_ok': energy_ok,
                'efficiency_improvement': efficiency_improvement,
                'min_required': min_efficiency,
                'efficiency_ok': efficiency_ok,
                'adaptive_value_score': adaptive_value
            },
            'comparison': {
                'with_emergence': with_emergence,
                'without_emergence': without_emergence,
                'baseline': baseline
            },
            'confidence': self._calculate_confidence(adaptive_value)
        }
        
        logger.info(f"[AdaptiveValue] 存活提升={survival_improvement:.2%}, "
                   f"能量提升={energy_improvement:.2%}, "
                   f"效率提升={efficiency_improvement:.2%}, "
                   f"有价值={has_adaptive_value}")
        
        return result
    
    def _calculate_improvement(self, with_emergence: float, without_emergence: float) -> float:
        """计算性能提升比例"""
        if without_emergence <= 0:
            # 如果基线为负或零，看绝对改善
            if without_emergence == 0:
                return 1.0 if with_emergence > 0 else 0.0
            return 0.0
        
        improvement = (with_emergence - without_emergence) / abs(without_emergence)
        return max(0.0, improvement)  # 只计算正面改善
    
    def _calculate_adaptive_value(self, survival: float, energy: float, efficiency: float) -> float:
        """计算综合适应性价值分数"""
        # 加权平均
        weights = self.thresholds.get('weights', {'survival': 0.4, 'energy': 0.3, 'efficiency': 0.3})
        
        score = (weights['survival'] * survival + 
                weights['energy'] * energy + 
                weights['efficiency'] * efficiency)
        
        return min(score, 1.0)  # 封顶为1
    
    def _calculate_confidence(self, adaptive_value: float) -> float:
        """计算置信度"""
        return min(adaptive_value, 1.0)
    
    def validate_with_live_data(self, run_history: List[Dict]) -> Dict:
        """
        使用实时运行数据验证适应性价值
        
        Args:
            run_history: 运行历史列表
        """
        # 计算滚动平均
        recent_runs = run_history[-10:] if len(run_history) > 10 else run_history
        
        if not recent_runs:
            return {'valid': False, 'reason': 'No recent runs'}
        
        avg_survival = np.mean([r.get('survival_rate', 0) for r in recent_runs])
        avg_energy = np.mean([r.get('energy_growth_rate', 0) for r in recent_runs])
        avg_efficiency = np.mean([r.get('decision_efficiency', 0) for r in recent_runs])
        
        return {
            'valid': True,
            'recent_averages': {
                'survival_rate': avg_survival,
                'energy_growth_rate': avg_energy,
                'decision_efficiency': avg_efficiency
            }
        }


if __name__ == "__main__":
    # 测试检测器
    evaluator = AdaptiveValueEvaluator()
    
    test_data = {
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
        },
        'baseline_comparison': {
            'survival_rate': 0.70,
            'energy_growth_rate': 0.08,
            'decision_efficiency': 0.65
        }
    }
    
    result = evaluator.detect(test_data)
    print(f"Test result: has_adaptive_value={result['has_adaptive_value']}")
    print(f"Improvements: survival={result['metrics']['survival_improvement']:.2%}, "
          f"energy={result['metrics']['energy_improvement']:.2%}, "
          f"efficiency={result['metrics']['efficiency_improvement']:.2%}")
    print()
