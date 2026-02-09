"""
Divergent Thinking - 发散思维模块

功能:
1. 生成多种可能的解决方案
2. 探索创意空间
3. 产生新颖的想法
"""

from typing import Any, Dict, List, Optional, Set
from dataclasses import dataclass
from enum import Enum
import numpy as np
from random import randint, choice
from collections import deque


class DivergenceStrategy(Enum):
    """发散思维策略"""
    BRAINSTORM = "brainstorm"           # 头脑风暴
    MIND_MAP = "mind_map"               # 思维导图
    SCAMPER = "scamper"                 # SCAMPER创新法
    RANDOM_ASSOCIATION = "random_association"  # 随机联想
    ANALOGY_SEARCH = "analogy_search"   # 类比搜索


@dataclass
class DivergentIdea:
    """发散思维产生的想法"""
    idea_id: str
    content: Any
    novelty: float           # 新颖度
    relevance: float         # 相关性
    generation_method: str
    associations: List[str]


class DivergentThinking:
    """
    发散思维引擎
    
    通过多种策略产生大量创意想法:
    1. 不急于评判
    2. 鼓励自由联想
    3. 数量优先于质量
    """
    
    def __init__(self, max_ideas: int = 50):
        self.max_ideas = max_ideas
        self.ideas: List[DivergentIdea] = []
        self.association_graph: Dict[str, Set[str]] = {}
        
    def brainstorm(self, problem: Any, num_ideas: int = 10) -> List[DivergentIdea]:
        """
        头脑风暴 - 快速产生大量想法
        
        Args:
            problem: 问题描述
            num_ideas: 想法数量
            
        Returns:
            想法列表
        """
        ideas = []
        
        for i in range(num_ideas):
            idea = DivergentIdea(
                idea_id=f"brainstorm_{len(self.ideas)}",
                content=f"针对{problem}的第{i+1}个想法",
                novelty=np.random.uniform(0.5, 0.9),
                relevance=np.random.uniform(0.5, 0.8),
                generation_method="brainstorm",
                associations=[]
            )
            
            self.ideas.append(idea)
            ideas.append(idea)
            
        return ideas
    
    def mind_map(self, central_concept: Any, depth: int = 3) -> List[DivergentIdea]:
        """
        思维导图 - 从中心概念向外发散
        
        Args:
            central_concept: 中心概念
            depth: 深度
            
        Returns:
            想法列表
        """
        ideas = []
        
        def expand_concept(concept: str, current_depth: int):
            if current_depth > depth:
                return
                
            # 生成子概念
            for i in range(randint(2, 4)):
                sub_concept = f"{concept}->分支{i+1}"
                
                idea = DivergentIdea(
                    idea_id=f"mindmap_{len(self.ideas)}",
                    content=sub_concept,
                    novelty=np.random.uniform(0.4, 0.8),
                    relevance=np.random.uniform(0.6, 0.9),
                    generation_method="mind_map",
                    associations=[concept]
                )
                
                self.ideas.append(idea)
                ideas.append(idea)
                
                # 递归展开
                expand_concept(sub_concept, current_depth + 1)
        
        expand_concept(str(central_concept), 0)
        
        return ideas
    
    def random_association(self, seed: Any, num_associations: int = 8) -> List[DivergentIdea]:
        """
        随机联想 - 通过不相关的概念激发创意
        
        Args:
            seed: 种子概念
            num_associations: 联想数量
            
        Returns:
            想法列表
        """
        # 随机概念池
        random_concepts = [
            "自然界", "音乐", "艺术", "科技", "历史",
            "哲学", "数学", "生物学", "物理学", "文学"
        ]
        
        ideas = []
        
        for i in range(num_associations):
            random_concept = choice(random_concepts)
            
            idea = DivergentIdea(
                idea_id=f"association_{len(self.ideas)}",
                content=f"{seed} + {random_concept} = 创新组合",
                novelty=np.random.uniform(0.6, 0.95),
                relevance=np.random.uniform(0.4, 0.7),
                generation_method="random_association",
                associations=[str(seed), random_concept]
            )
            
            self.ideas.append(idea)
            ideas.append(idea)
            
        return ideas
    
    def apply_scamper(self, original: Any) -> List[DivergentIdea]:
        """
        SCAMPER创新法 - 通过检查清单激发创新
        
        S: Substitute (替代)
        C: Combine (合并)
        A: Adapt (改编)
        M: Modify (修改)
        P: Put to other uses (其他用途)
        E: Eliminate (消除)
        R: Reverse (反转)
        
        Args:
            original: 原始对象
            
        Returns:
            改进想法列表
        """
        scamper_operations = [
            ("替代", f"用更好的方式替代{original}的某部分"),
            ("合并", f"将{original}与其他元素合并"),
            ("改编", f"改编{original}以适应新场景"),
            ("修改", f"放大/缩小/修改{original}的特征"),
            ("其他用途", f"发现{original}的新用途"),
            ("消除", f"简化{original},消除不必要的部分"),
            ("反转", f"反转{original}的某些方面")
        ]
        
        ideas = []
        
        for operation, description in scamper_operations:
            idea = DivergentIdea(
                idea_id=f"scamper_{len(self.ideas)}",
                content=description,
                novelty=np.random.uniform(0.5, 0.85),
                relevance=np.random.uniform(0.6, 0.9),
                generation_method="scamper",
                associations=[operation]
            )
            
            self.ideas.append(idea)
            ideas.append(idea)
            
        return ideas
    
    def generate_ideas(self, problem: Any, strategy: DivergenceStrategy = DivergenceStrategy.BRAINSTORM,
                      num_ideas: int = 10) -> List[DivergentIdea]:
        """
        统一接口 - 生成发散思维想法
        
        Args:
            problem: 问题描述
            strategy: 发散策略
            num_ideas: 想法数量
            
        Returns:
            想法列表
        """
        if strategy == DivergenceStrategy.BRAINSTORM:
            return self.brainstorm(problem, num_ideas)
        elif strategy == DivergenceStrategy.MIND_MAP:
            return self.mind_map(problem, depth=3)
        elif strategy == DivergenceStrategy.RANDOM_ASSOCIATION:
            return self.random_association(problem, num_associations=num_ideas)
        elif strategy == DivergenceStrategy.SCAMPER:
            return self.apply_scamper(problem)
        else:
            return self.brainstorm(problem, num_ideas)
    
    def get_top_ideas(self, by: str = "novelty", top_k: int = 5) -> List[DivergentIdea]:
        """
        获取最佳想法
        
        Args:
            by: 排序标准 ('novelty' 或 'relevance')
            top_k: 数量
            
        Returns:
            排序后的想法列表
        """
        sorted_ideas = sorted(self.ideas, 
                             key=lambda x: getattr(x, by, 0), 
                             reverse=True)
        return sorted_ideas[:top_k]
    
    def get_idea_statistics(self) -> Dict:
        """获取想法统计"""
        if not self.ideas:
            return {'total_ideas': 0}
            
        return {
            'total_ideas': len(self.ideas),
            'avg_novelty': np.mean([i.novelty for i in self.ideas]),
            'avg_relevance': np.mean([i.relevance for i in self.ideas]),
            'by_method': {}
        }


# 便利函数
def create_divergent_thinking(max_ideas: int = 50) -> DivergentThinking:
    """创建发散思维引擎"""
    return DivergentThinking(max_ideas=max_ideas)
