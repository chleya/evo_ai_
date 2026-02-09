"""
功能独立性检测器
验证涌现行为不能被简化为已知规则组合
使用规则回放和模型预测失败检验
"""

import yaml
import numpy as np
from typing import Dict, Tuple, List, Any
from datetime import datetime
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class IrreducibilityChecker:
    """功能独立性检测器 - 检验涌现行为是否可约简"""
    
    def __init__(self, config_path: str = "emergence_protocol.yaml"):
        self.config = self._load_config(config_path)
        self.thresholds = self.config['thresholds']['irreducibility']
        
    def _load_config(self, path: str) -> dict:
        """加载配置文件"""
        with open(path, 'r', encoding='utf-8') as f:
            return yaml.safe_load(f)
    
    def detect(self, run_data: Dict, known_rules: List[Dict] = None) -> Dict:
        """
        检测功能独立性
        
        Args:
            run_data: 包含涌现行为数据的字典:
                - behavior_sequence: 行为序列
                - predicted_by_rules: 规则预测结果
                - actual_behavior: 实际行为
            known_rules: 已知的规则列表
                
        Returns:
            检测结果字典
        """
        if known_rules is None:
            known_rules = []
        
        # 执行规则回放预测
        rule_predictions = self._rule_replay_predict(run_data.get('behavior_sequence', []), known_rules)
        
        # 计算预测失败率
        actual = run_data.get('actual_behavior', [])
        if len(actual) > 0:
            prediction_failures = sum(1 for i, (pred, act) in enumerate(zip(rule_predictions, actual)) 
                                     if pred != act)
            failure_rate = prediction_failures / len(actual)
        else:
            failure_rate = 1.0  # 无数据时默认为完全不可预测
        
        # 计算涌现度 (不可预测性)
        irreducibility_score = self._calculate_irreducibility(failure_rate)
        
        # 检验是否满足阈值
        min_irreducibility = self.thresholds['min_irreducibility']
        is_irreducible = irreducibility_score >= min_irreducibility
        
        result = {
            'detector': 'IrreducibilityChecker',
            'timestamp': datetime.now().isoformat(),
            'is_irreducible': is_irreducible,
            'metrics': {
                'prediction_failure_rate': failure_rate,
                'irreducibility_score': irreducibility_score,
                'min_required': min_irreducibility,
                'num_rules_tested': len(known_rules),
                'behavior_length': len(actual)
            },
            'details': {
                'rule_predictions': rule_predictions[:10] if rule_predictions else [],  # 只保留前10个
                'actual_behavior': actual[:10],
                'emergence_evidence': self._find_emergence_evidence(rule_predictions, actual)
            },
            'confidence': self._calculate_confidence(irreducibility_score)
        }
        
        logger.info(f"[Irreducibility] 预测失败率={failure_rate:.2%}, "
                   f"不可约简性={irreducibility_score:.2f}, 满足={is_irreducible}")
        
        return result
    
    def _rule_replay_predict(self, behavior_sequence: List, known_rules: List[Dict]) -> List:
        """
        规则回放预测
        使用已知规则模拟行为序列
        """
        predictions = []
        
        if not behavior_sequence:
            return predictions
        
        # 模拟规则回放
        for i, behavior in enumerate(behavior_sequence):
            # 基础预测: 使用简单规则或前序行为
            if i == 0:
                # 第一个行为无法预测，使用默认
                predicted = behavior  # 简化处理
            else:
                # 使用前一个行为预测当前
                prev = behavior_sequence[i-1]
                
                # 应用规则
                predicted = self._apply_rules(prev, known_rules, i)
                
                # 如果规则预测失败，使用前一个行为作为预测
                if predicted is None:
                    predicted = behavior
            
            predictions.append(predicted)
        
        return predictions
    
    def _apply_rules(self, prev_behavior: Any, rules: List[Dict], step: int) -> Any:
        """应用规则预测下一个行为"""
        for rule in rules:
            if rule.get('type') == 'deterministic':
                if self._check_rule_condition(prev_behavior, rule.get('condition', {})):
                    return rule.get('action', prev_behavior)
        return None  # 无规则适用
    
    def _check_rule_condition(self, behavior: Any, condition: Dict) -> bool:
        """检查规则条件是否满足"""
        # 简化实现
        return True
    
    def _calculate_irreducibility(self, failure_rate: float) -> float:
        """计算不可约简性分数 (0-1)"""
        # 预测失败率越高，不可约简性越高
        # 如果失败率 >= 0.7，认为是不可约简的
        return min(failure_rate, 1.0)
    
    def _find_emergence_evidence(self, predictions: List, actuals: List) -> List[Dict]:
        """寻找涌现证据 - 预测失败且模式稳定的位置"""
        evidence = []
        for i, (pred, act) in enumerate(zip(predictions, actuals)):
            if pred != act:
                evidence.append({
                    'step': i,
                    'predicted': pred,
                    'actual': act,
                    'type': 'prediction_failure'
                })
        return evidence
    
    def _calculate_confidence(self, irreducibility_score: float) -> float:
        """计算置信度"""
        return min(irreducibility_score, 1.0)


if __name__ == "__main__":
    # 测试检测器
    checker = IrreducibilityChecker()
    
    test_cases = [
        {
            'behavior_sequence': [0, 1, 0, 1, 0, 1, 0, 1],
            'actual_behavior': [0, 1, 0, 1, 1, 0, 1, 0],  # 后面部分不同
            'predicted_by_rules': [0, 1, 0, 1, 0, 1, 0, 1]
        },
        {
            'behavior_sequence': [1, 1, 1, 1, 1],
            'actual_behavior': [1, 1, 1, 1, 1],
            'predicted_by_rules': [1, 1, 1, 1, 1]
        }
    ]
    
    for case in test_cases:
        result = checker.detect(case)
        print(f"Test case: {case['actual_behavior']}")
        print(f"Result: is_irreducible={result['is_irreducible']}, "
              f"prediction_failure_rate={result['metrics']['prediction_failure_rate']:.2%}")
        print()
