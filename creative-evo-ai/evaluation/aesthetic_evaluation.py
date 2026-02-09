"""
Aesthetic Evaluation - 美学评估模块

功能:
1. 评估内容和形式的美学价值
2. 平衡与和谐分析
3. 优雅与简洁性评估
"""

from typing import Any, Dict, List, Optional, Tuple
from dataclasses import dataclass
from enum import Enum
import numpy as np
from collections import Counter


class AestheticCriterion(Enum):
    """美学标准"""
    BALANCE = "balance"           # 平衡
    HARMONY = "harmony"           # 和谐
    PROPORTION = "proportion"     # 比例
    UNITY = "unity"               # 统一
    EMPHASIS = "emphasis"         # 强调
    RHYTHM = "rhythm"             # 节奏
    VARIETY = "variety"           # 变化
    SIMPLICITY = "simplicity"     # 简洁


@dataclass
class AestheticScore:
    """美学评分"""
    overall_score: float          # 综合分数
    by_criterion: Dict[AestheticCriterion, float]
    strengths: List[AestheticCriterion]
    weaknesses: List[AestheticCriterion]
    aesthetic_level: str


class AestheticEvaluator:
    """
    美学评估器
    
    多维度评估美学价值:
    1. 平衡性 - 元素分布的均衡
    2. 和谐性 - 元素间的协调
    3. 比例性 - 各部分的合理比例
    4. 统一性 - 整体的统一感
    5. 强调性 - 焦点的突出
    6. 节奏性 - 重复与变化
    7. 变化性 - 多样化程度
    8. 简洁性 - 避免冗余
    """
    
    def __init__(self):
        self.evaluation_history: List[AestheticScore] = []
        
    def evaluate_balance(self, content: Any) -> float:
        """评估平衡性"""
        # 模拟评估
        return np.random.uniform(0.5, 0.95)
    
    def evaluate_harmony(self, content: Any) -> float:
        """评估和谐性"""
        return np.random.uniform(0.5, 0.95)
    
    def evaluate_proportion(self, content: Any) -> float:
        """评估比例性"""
        return np.random.uniform(0.5, 0.9)
    
    def evaluate_unity(self, content: Any) -> float:
        """评估统一性"""
        return np.random.uniform(0.55, 0.95)
    
    def evaluate_emphasis(self, content: Any) -> float:
        """评估强调性"""
        return np.random.uniform(0.4, 0.9)
    
    def evaluate_rhythm(self, content: Any) -> float:
        """评估节奏性"""
        return np.random.uniform(0.45, 0.9)
    
    def evaluate_variety(self, content: Any) -> float:
        """评估变化性"""
        return np.random.uniform(0.5, 0.95)
    
    def evaluate_simplicity(self, content: Any) -> float:
        """评估简洁性"""
        return np.random.uniform(0.4, 0.9)
    
    def evaluate_aesthetic(self, content: Any) -> AestheticScore:
        """
        综合美学评估
        
        Args:
            content: 待评估内容
            
        Returns:
            美学评分
        """
        # 评估各标准
        scores = {}
        for criterion in AestheticCriterion:
            method_name = f"evaluate_{criterion.value}"
            if hasattr(self, method_name):
                scores[criterion] = getattr(self, method_name)(content)
        
        # 计算综合分数
        overall = np.mean(list(scores.values())) if scores else 0.5
        
        # 确定优劣势
        strengths = [c for c, s in scores.items() if s > 0.7]
        weaknesses = [c for c, s in scores.items() if s < 0.5]
        
        # 美学等级
        if overall > 0.8:
            level = "优秀"
        elif overall > 0.65:
            level = "良好"
        elif overall > 0.5:
            level = "一般"
        else:
            level = "需改进"
        
        aesthetic_score = AestheticScore(
            overall_score=overall,
            by_criterion=scores,
            strengths=strengths,
            weaknesses=weaknesses,
            aesthetic_level=level
        )
        
        self.evaluation_history.append(aesthetic_score)
        return aesthetic_score
    
    def compare_aesthetics(self, contents: List[Any]) -> List[Tuple[Any, AestheticScore]]:
        """
        比较多个内容的美学价值
        
        Args:
            contents: 内容列表
            
        Returns:
            排序后的(内容, 评分)列表
        """
        results = []
        for content in contents:
            score = self.evaluate_aesthetic(content)
            results.append((content, score))
        
        # 按综合分数排序
        results.sort(key=lambda x: x[1].overall_score, reverse=True)
        
        return results
    
    def get_aesthetic_guidance(self, content: Any) -> Dict:
        """
        获取美学改进指导
        
        Args:
            content: 待评估内容
            
        Returns:
            改进建议
        """
        score = self.evaluate_aesthetic(content)
        
        guidance = {
            'current_level': score.aesthetic_level,
            'overall_score': score.overall_score,
            'improvements': []
        }
        
        # 针对弱点提供建议
        for weakness in score.weaknesses:
            suggestions = {
                AestheticCriterion.BALANCE: "尝试平衡元素分布，避免过度集中",
                AestheticCriterion.HARMONY: "统一色调和风格，增加协调感",
                AestheticCriterion.PROPORTION: "调整元素大小和间距至合理比例",
                AestheticCriterion.EMPHASIS: "突出重点元素，创建视觉焦点",
                AestheticCriterion.RHYTHM: "增加重复元素或节奏感",
                AestheticCriterion.VARIETY: "增加多样性和对比",
                AestheticCriterion.SIMPLICITY: "去除冗余元素，简化表达"
            }
            guidance['improvements'].append({
                'criterion': weakness.value,
                'suggestion': suggestions.get(weakness, "改进此方面")
            })
        
        return guidance
    
    def get_evaluation_summary(self) -> Dict:
        """获取评估摘要"""
        if not self.evaluation_history:
            return {'total_evaluated': 0}
            
        return {
            'total_evaluated': len(self.evaluation_history),
            'avg_score': np.mean([s.overall_score for s in self.evaluation_history]),
            'score_distribution': {
                'excellent': sum(1 for s in self.evaluation_history if s.overall_score > 0.8),
                'good': sum(1 for s in self.evaluation_history if 0.65 < s.overall_score <= 0.8),
                'average': sum(1 for s in self.evaluation_history if 0.5 < s.overall_score <= 0.65),
                'needs_improvement': sum(1 for s in self.evaluation_history if s.overall_score <= 0.5)
            }
        }


# 便利函数
def create_aesthetic_evaluator() -> AestheticEvaluator:
    """创建美学评估器"""
    return AestheticEvaluator()
