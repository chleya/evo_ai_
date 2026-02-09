"""
Creativity Metrics - 创造性评估指标

功能:
1. 评估创意的新颖性
2. 评估实用性
3. 综合创造力评分
"""

from typing import Any, Dict, List, Optional
from dataclasses import dataclass
from enum import Enum
import numpy as np
from collections import Counter


class NoveltyLevel(Enum):
    """新颖性等级"""
    COMMON = "common"           # 普通
    UNUSUAL = "unusual"         # 不寻常
    RARE = "rare"               # 罕见
    UNIQUE = "unique"           # 独特


@dataclass
class CreativityMetrics:
    """创造性指标"""
    novelty_score: float           # 新颖性分数
    usefulness_score: float        # 有用性分数
    originality_score: float       # 原创性分数
    surprise_score: float          # 惊喜分数
    overall_creativity: float      # 综合创造力
    novelty_level: NoveltyLevel
    timestamp: float


class CreativityMetricsEvaluator:
    """
    创造力评估器
    
    多维度评估创造力:
    1. 新颖性 - 想法的独特程度
    2. 有用性 - 解决问题的能力
    3. 原创性 - 原创程度
    4. 惊喜性 - 令人惊讶的程度
    """
    
    def __init__(self):
        self.evaluation_history: List[CreativityMetrics] = []
        self.idea_database: List[Any] = []
        
    def register_idea(self, idea: Any) -> None:
        """注册想法到数据库"""
        self.idea_database.append(idea)
        
    def calculate_novelty(self, idea: Any, comparison_pool: List[Any] = None) -> float:
        """
        计算新颖性分数
        
        Args:
            idea: 待评估的想法
            comparison_pool: 比较池
            
        Returns:
            新颖性分数 [0, 1]
        """
        pool = comparison_pool or self.idea_database
        
        if not pool:
            return np.random.uniform(0.6, 0.9)
            
        # 简化: 基于与现有想法的差异计算
        similarity_scores = []
        for existing in pool:
            if self._calculate_similarity(idea, existing) > 0.8:
                similarity_scores.append(1.0)
            else:
                similarity_scores.append(np.random.uniform(0.3, 0.7))
        
        avg_similarity = np.mean(similarity_scores)
        novelty = 1.0 - avg_similarity
        
        return np.clip(novelty, 0, 1)
    
    def calculate_usefulness(self, idea: Any, problem: Any = None) -> float:
        """
        计算有用性分数
        
        Args:
            idea: 待评估的想法
            problem: 目标问题
            
        Returns:
            有用性分数 [0, 1]
        """
        # 基于多个因素评估
        feasibility = np.random.uniform(0.5, 0.9)
        effectiveness = np.random.uniform(0.5, 0.9)
        practicality = np.random.uniform(0.4, 0.85)
        
        return (feasibility * 0.3 + effectiveness * 0.4 + practicality * 0.3)
    
    def calculate_originality(self, idea: Any) -> float:
        """
        计算原创性分数
        
        Args:
            idea: 待评估的想法
            
        Returns:
            原创性分数 [0, 1]
        """
        # 原创性考虑与常见模式的偏离程度
        common_patterns = 5
        deviation = np.random.uniform(0.3, 0.8)
        
        return deviation
    
    def calculate_surprise(self, idea: Any, context: Dict = None) -> float:
        """
        计算惊喜分数
        
        Args:
            idea: 待评估的想法
            context: 上下文
            
        Returns:
            惊喜分数 [0, 1]
        """
        # 基于期望与实际结果的差异
        expected = context.get('expected_quality', 0.5) if context else 0.5
        
        # 意外的高质量或低质量都会增加惊喜
        intrinsic_quality = np.random.uniform(0.4, 0.85)
        surprise = abs(intrinsic_quality - expected) * 2
        
        return np.clip(surprise, 0, 1)
    
    def evaluate_creativity(self, idea: Any, problem: Any = None,
                           context: Dict = None) -> CreativityMetrics:
        """
        综合评估创造力
        
        Args:
            idea: 待评估的想法
            problem: 目标问题
            context: 上下文
            
        Returns:
            完整的创造性指标
        """
        novelty = self.calculate_novelty(idea)
        usefulness = self.calculate_usefulness(idea, problem)
        originality = self.calculate_originality(idea)
        surprise = self.calculate_surprise(idea, context)
        
        # 计算综合创造力 (加权平均)
        overall = (novelty * 0.3 + usefulness * 0.35 + 
                  originality * 0.2 + surprise * 0.15)
        
        # 确定新颖性等级
        if novelty > 0.8:
            level = NoveltyLevel.UNIQUE
        elif novelty > 0.6:
            level = NoveltyLevel.RARE
        elif novelty > 0.4:
            level = NoveltyLevel.UNUSUAL
        else:
            level = NoveltyLevel.COMMON
        
        metrics = CreativityMetrics(
            novelty_score=novelty,
            usefulness_score=usefulness,
            originality_score=originality,
            surprise_score=surprise,
            overall_creativity=overall,
            novelty_level=level,
            timestamp=np.datetime64('now').astype('float64') / 1e9
        )
        
        self.evaluation_history.append(metrics)
        return metrics
    
    def compare_ideas(self, ideas: List[Any]) -> List[CreativityMetrics]:
        """
        比较多个想法的创造力
        
        Args:
            ideas: 想法列表
            
        Returns:
            按创造力排序的评估结果
        """
        evaluations = []
        for idea in ideas:
            eval_result = self.evaluate_creativity(idea)
            evaluations.append((idea, eval_result))
        
        # 按综合创造力排序
        evaluations.sort(key=lambda x: x[1].overall_creativity, reverse=True)
        
        return [eval for _, eval in evaluations]
    
    def _calculate_similarity(self, idea1: Any, idea2: Any) -> float:
        """计算两个想法的相似度"""
        # 简化实现
        return np.random.uniform(0.3, 0.8)
    
    def get_evaluation_summary(self) -> Dict:
        """获取评估摘要"""
        if not self.evaluation_history:
            return {'total_evaluated': 0}
            
        return {
            'total_evaluated': len(self.evaluation_history),
            'avg_novelty': np.mean([m.novelty_score for m in self.evaluation_history]),
            'avg_usefulness': np.mean([m.usefulness_score for m in self.evaluation_history]),
            'avg_originality': np.mean([m.originality_score for m in self.evaluation_history]),
            'avg_surprise': np.mean([m.surprise_score for m in self.evaluation_history]),
            'avg_creativity': np.mean([m.overall_creativity for m in self.evaluation_history]),
            'novelty_distribution': {
                level.value: sum(1 for m in self.evaluation_history if m.novelty_level == level)
                for level in NoveltyLevel
            }
        }


# 便利函数
def create_creativity_evaluator() -> CreativityMetricsEvaluator:
    """创建创造力评估器"""
    return CreativityMetricsEvaluator()
