"""
可复现性检测器
验证涌现行为在多次运行中一致出现
阈值: >=3 随机种子，>=2 初始能量分布
"""

import yaml
import numpy as np
from typing import Dict, Tuple, List, Any
from datetime import datetime
import logging
from collections import Counter

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class CrossRunConsistency:
    """可复现性检测器 - 验证跨运行一致性"""
    
    def __init__(self, config_path: str = "emergence_protocol.yaml"):
        self.config = self._load_config(config_path)
        self.thresholds = self.config['thresholds']['reproducibility']
        
    def _load_config(self, path: str) -> dict:
        """加载配置文件"""
        with open(path, 'r', encoding='utf-8') as f:
            return yaml.safe_load(f)
    
    def detect(self, multi_run_data: Dict) -> Dict:
        """
        检测可复现性
        
        Args:
            multi_run_data: 包含多次运行数据的字典:
                - runs: 每次运行的字典列表
                - random_seeds: 随机种子列表
                - initial_energy_distributions: 初始能量分布列表
                
        Returns:
            检测结果字典
        """
        runs = multi_run_data.get('runs', [])
        seeds = multi_run_data.get('random_seeds', [])
        energy_dists = multi_run_data.get('initial_energy_distributions', [])
        
        num_runs = len(runs)
        num_seeds = len(set(seeds)) if seeds else num_runs
        num_energy_dist = len(energy_dists) if energy_dists else num_runs
        
        # 条件1: >=3 随机种子
        min_seeds = self.thresholds['min_random_seeds']
        seeds_satisfied = num_seeds >= min_seeds
        
        # 条件2: >=2 初始能量分布
        min_energy_dist = self.thresholds['min_energy_distributions']
        energy_satisfied = num_energy_dist >= min_energy_dist
        
        # 计算涌现行为一致性
        if num_runs > 0:
            emergence_patterns = self._extract_emergence_patterns(runs)
            consistency_score = self._calculate_consistency(emergence_patterns)
            pattern_stability = self._check_pattern_stability(runs)
        else:
            consistency_score = 0.0
            pattern_stability = 0.0
        
        # 综合判定
        is_reproducible = seeds_satisfied and energy_satisfied and consistency_score >= self.thresholds['min_consistency']
        
        result = {
            'detector': 'CrossRunConsistency',
            'timestamp': datetime.now().isoformat(),
            'is_reproducible': is_reproducible,
            'metrics': {
                'num_runs': num_runs,
                'num_unique_seeds': num_seeds,
                'min_seeds_required': min_seeds,
                'seeds_satisfied': seeds_satisfied,
                'num_energy_distributions': num_energy_dist,
                'min_energy_required': min_energy_dist,
                'energy_satisfied': energy_satisfied,
                'consistency_score': consistency_score,
                'min_consistency_required': self.thresholds['min_consistency'],
                'pattern_stability': pattern_stability
            },
            'run_summary': self._summarize_runs(runs),
            'confidence': self._calculate_confidence(consistency_score, seeds_satisfied, energy_satisfied)
        }
        
        logger.info(f"[Reproducibility] 运行数={num_runs}, 种子数={num_seeds}, "
                   f"能量分布={num_energy_dist}, 一致性={consistency_score:.2f}, "
                   f"可复现={is_reproducible}")
        
        return result
    
    def _extract_emergence_patterns(self, runs: List[Dict]) -> List[List]:
        """提取每次运行中的涌现模式"""
        patterns = []
        for run in runs:
            # 从运行数据中提取关键行为模式
            behavior = run.get('behavior_sequence', [])
            if behavior:
                patterns.append(behavior)
        return patterns
    
    def _calculate_consistency(self, patterns: List[List]) -> float:
        """计算涌现模式一致性"""
        if len(patterns) < 2:
            return 0.0
        
        # 计算模式间的相似度
        if not patterns:
            return 0.0
        
        # 使用模式频率作为一致性度量
        all_patterns = []
        for pattern in patterns:
            # 将行为序列转换为可哈希的形式
            if isinstance(pattern, list):
                pattern_tuple = tuple(pattern)
                all_patterns.append(pattern_tuple)
        
        if not all_patterns:
            return 0.0
        
        # 计算最常见模式的出现频率
        counter = Counter(all_patterns)
        most_common_count = counter.most_common(1)[0][1]
        
        consistency = most_common_count / len(patterns)
        return consistency
    
    def _check_pattern_stability(self, runs: List[Dict]) -> float:
        """检查模式稳定性 - 随时间的变化"""
        if len(runs) < 2:
            return 1.0 if runs else 0.0
        
        # 比较连续运行的模式变化
        stability_scores = []
        for i in range(1, len(runs)):
            prev_behavior = runs[i-1].get('behavior_sequence', [])
            curr_behavior = runs[i].get('behavior_sequence', [])
            
            if prev_behavior and curr_behavior:
                # 计算相似度
                similarity = self._sequence_similarity(prev_behavior, curr_behavior)
                stability_scores.append(similarity)
        
        if stability_scores:
            return np.mean(stability_scores)
        return 0.0
    
    def _sequence_similarity(self, seq1: List, seq2: List) -> float:
        """计算序列相似度"""
        if not seq1 or not seq2:
            return 0.0
        
        min_len = min(len(seq1), len(seq2))
        matches = sum(1 for i in range(min_len) if seq1[i] == seq2[i])
        
        return matches / min_len
    
    def _summarize_runs(self, runs: List[Dict]) -> List[Dict]:
        """总结每次运行的关键指标"""
        summary = []
        for i, run in enumerate(runs):
            summary.append({
                'run_id': i,
                'seed': run.get('random_seed', None),
                'energy_initial': run.get('initial_energy', None),
                'emergence_detected': run.get('emergence_detected', False),
                'duration': run.get('duration', None),
                'key_metrics': run.get('key_metrics', {})
            })
        return summary
    
    def _calculate_confidence(self, consistency: float, seeds_ok: bool, energy_ok: bool) -> float:
        """计算置信度"""
        base = consistency
        
        # 满足额外条件增加置信度
        if seeds_ok:
            base += 0.1
        if energy_ok:
            base += 0.1
        
        return min(base, 1.0)


if __name__ == "__main__":
    # 测试检测器
    checker = CrossRunConsistency()
    
    test_data = {
        'runs': [
            {'random_seed': 42, 'initial_energy': [1.0, 0.5], 'behavior_sequence': [0, 1, 0, 1, 0], 'emergence_detected': True},
            {'random_seed': 123, 'initial_energy': [0.8, 0.6], 'behavior_sequence': [0, 1, 0, 1, 0], 'emergence_detected': True},
            {'random_seed': 456, 'initial_energy': [1.2, 0.4], 'behavior_sequence': [0, 1, 0, 1, 0], 'emergence_detected': True},
            {'random_seed': 789, 'initial_energy': [0.9, 0.55], 'behavior_sequence': [0, 1, 0, 1, 0], 'emergence_detected': True},
        ],
        'random_seeds': [42, 123, 456, 789],
        'initial_energy_distributions': [[1.0, 0.5], [0.8, 0.6], [1.2, 0.4], [0.9, 0.55]]
    }
    
    result = checker.detect(test_data)
    print(f"Test result: is_reproducible={result['is_reproducible']}")
    print(f"Metrics: {result['metrics']}")
    print()
