"""
Convergent Thinking - 收敛思维模块

功能:
1. 评估和筛选想法
2. 选择最佳方案
3. 整合多个想法
"""

from typing import Any, Dict, List, Optional
from dataclasses import dataclass
from enum import Enum
import numpy as np
from dataclasses import dataclass


class EvaluationCriterion(Enum):
    """评估标准"""
    FEASIBILITY = "feasibility"         # 可行性
    EFFECTIVENESS = "effectiveness"     # 有效性
    NOVELTY = "novelty"                 # 新颖性
    COST = "cost"                       # 成本
    TIME = "time"                       # 时间
    RISK = "risk"                       # 风险
    IMPACT = "impact"                   # 影响


@dataclass
class IdeaEvaluation:
    """想法评估结果"""
    idea_id: str
    scores: Dict[EvaluationCriterion, float]
    total_score: float
    strengths: List[str]
    weaknesses: List[str]
    recommendation: str  # "accept", "revise", "reject"


@dataclass
class SelectionResult:
    """选择结果"""
    selected_ideas: List[str]
    rejected_ideas: List[str]
    revision_suggestions: Dict[str, str]


class ConvergentThinking:
    """
    收敛思维引擎
    
    将发散思维产生的众多想法进行筛选和评估:
    1. 多维度评估
    2. 加权评分
    3. 选择最佳方案
    """
    
    def __init__(self):
        self.evaluations: List[IdeaEvaluation] = []
        self.criteria_weights: Dict[EvaluationCriterion, float] = {
            EvaluationCriterion.FEASIBILITY: 0.25,
            EvaluationCriterion.EFFECTIVENESS: 0.25,
            EvaluationCriterion.NOVELTY: 0.15,
            EvaluationCriterion.COST: 0.1,
            EvaluationCriterion.TIME: 0.1,
            EvaluationCriterion.RISK: 0.1,
            EvaluationCriterion.IMPACT: 0.05
        }
        
    def set_criteria_weights(self, weights: Dict[EvaluationCriterion, float]) -> None:
        """设置评估标准权重"""
        self.criteria_weights.update(weights)
        
    def evaluate_idea(self, idea_id: str, idea_content: Any,
                     custom_scores: Dict[EvaluationCriterion, float] = None) -> IdeaEvaluation:
        """
        评估单个想法
        
        Args:
            idea_id: 想法ID
            idea_content: 想法内容
            custom_scores: 自定义评分（可选）
            
        Returns:
            评估结果
        """
        if custom_scores:
            scores = custom_scores
        else:
            # 自动评估
            scores = {}
            for criterion in EvaluationCriterion:
                scores[criterion] = np.random.uniform(0.4, 0.9)
                
        # 计算总分
        total_score = sum(
            scores.get(c, 0.5) * self.criteria_weights.get(c, 0)
            for c in EvaluationCriterion
        )
        
        # 分析优劣势
        strengths = [c.value for c, s in scores.items() if s > 0.7]
        weaknesses = [c.value for c, s in scores.items() if s < 0.5]
        
        # 给出建议
        if total_score > 0.7:
            recommendation = "accept"
        elif total_score > 0.4:
            recommendation = "revise"
        else:
            recommendation = "reject"
            
        evaluation = IdeaEvaluation(
            idea_id=idea_id,
            scores=scores,
            total_score=total_score,
            strengths=strengths,
            weaknesses=weaknesses,
            recommendation=recommendation
        )
        
        self.evaluations.append(evaluation)
        return evaluation
    
    def select_best_ideas(self, idea_ids: List[str], top_k: int = 3) -> SelectionResult:
        """
        选择最佳想法
        
        Args:
            idea_ids: 想法ID列表
            top_k: 选择数量
            
        Returns:
            选择结果
        """
        # 评估所有想法
        for idea_id in idea_ids:
            if not any(e.idea_id == idea_id for e in self.evaluations):
                self.evaluate_idea(idea_id, f"idea_{idea_id}")
        
        # 按总分排序
        sorted_evals = sorted(self.evaluations, 
                             key=lambda x: x.total_score, 
                             reverse=True)
        
        selected = [e.idea_id for e in sorted_evals[:top_k] 
                   if e.recommendation != "reject"]
        rejected = [e.idea_id for e in sorted_evals[top_k:] 
                   if e.recommendation == "reject"]
        
        revision_suggestions = {
            e.idea_id: f"需要改进: {', '.join(e.weaknesses)}"
            for e in sorted_evals
            if e.recommendation == "revise"
        }
        
        return SelectionResult(
            selected_ideas=selected,
            rejected_ideas=rejected,
            revision_suggestions=revision_suggestions
        )
    
    def integrate_ideas(self, idea_ids: List[str]) -> Dict:
        """
        整合多个想法
        
        Args:
            idea_ids: 要整合的想法ID
            
        Returns:
            整合后的方案
        """
        # 收集相关评估
        relevant_evals = [e for e in self.evaluations if e.idea_id in idea_ids]
        
        if not relevant_evals:
            return {'status': 'no_evaluations', 'integrated': None}
        
        # 找出共同优势
        all_strengths = []
        all_weaknesses = []
        
        for eval in relevant_evals:
            all_strengths.extend(eval.strengths)
            all_weaknesses.extend(eval.weaknesses)
        
        # 计算加权平均分
        avg_scores = {}
        for criterion in EvaluationCriterion:
            scores = [e.scores.get(criterion, 0) for e in relevant_evals]
            avg_scores[criterion.value] = np.mean(scores) if scores else 0
        
        return {
            'status': 'integrated',
            'source_ideas': idea_ids,
            'integrated_score': np.mean([e.total_score for e in relevant_evals]),
            'avg_scores': avg_scores,
            'combined_strengths': list(set(all_strengths)),
            'combined_weaknesses': list(set(all_weaknesses))
        }
    
    def rank_ideas(self, idea_ids: List[str]) -> List[Dict]:
        """
        排名想法
        
        Args:
            idea_ids: 想法ID列表
            
        Returns:
            排名列表
        """
        rankings = []
        
        for idea_id in idea_ids:
            eval = next((e for e in self.evaluations if e.idea_id == idea_id), None)
            if eval:
                rankings.append({
                    'idea_id': idea_id,
                    'total_score': eval.total_score,
                    'recommendation': eval.recommendation,
                    'strengths': eval.strengths
                })
        
        return sorted(rankings, key=lambda x: x['total_score'], reverse=True)
    
    def get_evaluation_summary(self) -> Dict:
        """获取评估摘要"""
        if not self.evaluations:
            return {'total_evaluated': 0}
            
        return {
            'total_evaluated': len(self.evaluations),
            'accepted': sum(1 for e in self.evaluations if e.recommendation == "accept"),
            'revised': sum(1 for e in self.evaluations if e.recommendation == "revise"),
            'rejected': sum(1 for e in self.evaluations if e.recommendation == "reject"),
            'avg_score': np.mean([e.total_score for e in self.evaluations])
        }


# 便利函数
def create_convergent_thinking() -> ConvergentThinking:
    """创建收敛思维引擎"""
    return ConvergentThinking()
