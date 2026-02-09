"""
统计显著性检测器
检测模式出现频率是否显著高于随机基线
阈值: f_obs >= 3 × f_random, T_pattern >= 10 × 决策周期
"""

import yaml
import numpy as np
from typing import Dict, Tuple, List
from datetime import datetime
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class StatisticalPatternDetector:
    """统计显著性模式检测器"""
    
    def __init__(self, config_path: str = "emergence_protocol.yaml"):
        self.config = self._load_config(config_path)
        self.thresholds = self.config['thresholds']['statistical']
        self.decision_cycle = self.config['system']['decision_cycle']
        
    def _load_config(self, path: str) -> dict:
        """加载配置文件"""
        with open(path, 'r', encoding='utf-8') as f:
            return yaml.safe_load(f)
    
    def detect(self, run_data: Dict) -> Dict:
        """
        检测统计显著性
        
        Args:
            run_data: 包含以下键的字典:
                - f_obs: 观察到的模式频率
                - f_random: 随机基线频率
                - T_pattern: 模式持续时间
                - decision_cycles: 决策周期数
                
        Returns:
            检测结果字典
        """
        f_obs = run_data.get('f_obs', 0)
        f_random = run_data.get('f_random', 0)
        T_pattern = run_data.get('T_pattern', 0)
        decision_cycles = run_data.get('decision_cycles', 0)
        
        # 条件1: f_obs >= 3 × f_random
        frequency_ratio = f_obs / f_random if f_random > 0 else 0
        freq_threshold = self.thresholds['frequency_ratio']
        freq_satisfied = frequency_ratio >= freq_threshold
        
        # 条件2: T_pattern >= 10 × 决策周期
        min_duration = self.thresholds['min_duration_multiplier'] * self.decision_cycle
        duration_satisfied = T_pattern >= min_duration
        
        # 综合判定
        is_significant = freq_satisfied and duration_satisfied
        
        result = {
            'detector': 'StatisticalPatternDetector',
            'timestamp': datetime.now().isoformat(),
            'is_significant': is_significant,
            'metrics': {
                'f_obs': f_obs,
                'f_random': f_random,
                'frequency_ratio': frequency_ratio,
                'threshold': freq_threshold,
                'freq_satisfied': freq_satisfied,
                'T_pattern': T_pattern,
                'min_duration': min_duration,
                'duration_satisfied': duration_satisfied
            },
            'confidence': self._calculate_confidence(frequency_ratio, T_pattern, min_duration)
        }
        
        logger.info(f"[Statistical] 频率比={frequency_ratio:.2f}, 持续时间={T_pattern}, "
                   f"显著性={is_significant}")
        
        return result
    
    def _calculate_confidence(self, freq_ratio: float, T_pattern: float, min_duration: float) -> float:
        """计算置信度"""
        if min_duration <= 0:
            return 0.0
        
        duration_score = min(T_pattern / min_duration, 2.0)  # 封顶为2
        freq_score = min(freq_ratio / 3.0, 2.0)  # 阈值是3
        
        return min((duration_score + freq_score) / 4.0, 1.0)


if __name__ == "__main__":
    # 测试检测器
    detector = StatisticalPatternDetector()
    
    test_cases = [
        {'f_obs': 0.15, 'f_random': 0.03, 'T_pattern': 150, 'decision_cycles': 10},
        {'f_obs': 0.05, 'f_random': 0.03, 'T_pattern': 50, 'decision_cycles': 10},
    ]
    
    for case in test_cases:
        result = detector.detect(case)
        print(f"Test case: {case}")
        print(f"Result: {result['is_significant']}")
        print()
