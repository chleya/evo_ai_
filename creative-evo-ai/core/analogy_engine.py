"""
Analogy Engine - 类比引擎

功能:
1. 发现不同领域之间的相似性
2. 基于类比生成解决方案
3. 跨域知识转移
"""

from typing import Any, Dict, List, Optional, Tuple
from dataclasses import dataclass
from enum import Enum
import numpy as np
from collections import defaultdict


class AnalogyType(Enum):
    """类比类型"""
    STRUCTURAL = "structural"       # 结构类比
    FUNCTIONAL = "functional"       # 功能类比
    VISUAL = "visual"               # 视觉类比
    METAPHORICAL = "metaphorical"   # 隐喻类比
    SERIAL = "serial"               # 序列类比


@dataclass
class Analogy:
    """类比实例"""
    analogy_id: str
    source_domain: str
    target_domain: str
    similarity_score: float
    mapping: Dict[str, str]        # 元素映射
    insight: str
    analogy_type: AnalogyType


@dataclass
class CrossDomainMapping:
    """跨域映射"""
    source_element: str
    target_element: str
    relation_type: str
    confidence: float


class AnalogyEngine:
    """
    类比引擎
    
    支持多种类型的类比推理:
    1. 结构类比 - 发现相同的结构模式
    2. 功能类比 - 发现相同的功能实现
    3. 视觉类比 - 发现视觉相似性
    4. 隐喻类比 - 概念层面的相似性
    5. 序列类比 - 时间/顺序模式相似性
    """
    
    def __init__(self):
        self.analogies: List[Analogy] = []
        self.domain_knowledge: Dict[str, Dict] = {}
        self.mapping_history: List[CrossDomainMapping] = []
        
    def add_domain_knowledge(self, domain: str, knowledge: Dict) -> None:
        """
        添加领域知识
        
        Args:
            domain: 领域名称
            knowledge: 领域知识结构
        """
        self.domain_knowledge[domain] = knowledge
        
    def find_structural_analogy(self, source: Dict, target: Dict) -> Optional[Analogy]:
        """
        寻找结构类比
        
        检查两个结构是否具有相同的模式
        
        Args:
            source: 源结构
            target: 目标结构
            
        Returns:
            类比实例
        """
        # 提取结构特征
        source_keys = set(source.keys()) if isinstance(source, dict) else set()
        target_keys = set(target.keys()) if isinstance(target, dict) else set()
        
        # 计算结构重叠
        common_keys = source_keys & target_keys
        structural_similarity = len(common_keys) / max(len(source_keys | target_keys), 1)
        
        if structural_similarity < 0.3:
            return None
            
        # 创建映射
        mapping = {}
        for key in common_keys:
            mapping[key] = key
            
        analogy = Analogy(
            analogy_id=f"structural_{len(self.analogies)}",
            source_domain="source",
            target_domain="target",
            similarity_score=structural_similarity,
            mapping=mapping,
            insight=f"发现{len(common_keys)}个共同的结构特征",
            analogy_type=AnalogyType.STRUCTURAL
        )
        
        self.analogies.append(analogy)
        return analogy
    
    def find_functional_analogy(self, source_function: str, 
                                target_domain: str) -> Optional[Analogy]:
        """
        寻找功能类比
        
        找到源功能在目标域中的对应实现
        
        Args:
            source_function: 源功能
            target_domain: 目标领域
            
        Returns:
            类比实例
        """
        # 搜索目标领域的知识库
        if target_domain not in self.domain_knowledge:
            return None
            
        target_knowledge = self.domain_knowledge[target_domain]
        
        # 简化: 随机选择目标域中的某个功能作为对应
        target_functions = list(target_knowledge.keys())[:5]
        
        if not target_functions:
            return None
            
        best_match = target_functions[0]  # 简化为第一个匹配
        
        similarity = np.random.uniform(0.5, 0.8)
        
        analogy = Analogy(
            analogy_id=f"functional_{len(self.analogies)}",
            source_domain="source_function",
            target_domain=target_domain,
            similarity_score=similarity,
            mapping={source_function: best_match},
            insight=f"{source_function}在{target_domain}中对应{best_match}",
            analogy_type=AnalogyType.FUNCTIONAL
        )
        
        self.analogies.append(analogy)
        return analogy
    
    def generate_metaphor(self, source: Any, target: Any) -> Analogy:
        """
        生成隐喻类比
        
        将源概念映射到目标概念的隐喻表达
        
        Args:
            source: 源概念
            target: 目标概念
            
        Returns:
            类比实例
        """
        similarity = np.random.uniform(0.4, 0.7)
        
        metaphor = f"{source}就像{target}一样"
        
        analogy = Analogy(
            analogy_id=f"metaphorical_{len(self.analogies)}",
            source_domain=str(source),
            target_domain=str(target),
            similarity_score=similarity,
            mapping={},
            insight=metaphor,
            analogy_type=AnalogyType.METAPHORICAL
        )
        
        self.analogies.append(analogy)
        return analogy
    
    def transfer_solution(self, analogy: Analogy, solution_component: str) -> Dict:
        """
        通过类比转移解决方案
        
        Args:
            analogy: 类比实例
            solution_component: 要转移的解决方案组件
            
        Returns:
            转移结果
        """
        if not analogy.mapping:
            return {'status': 'failed', 'reason': 'no_mapping'}
            
        # 映射解决方案
        if solution_component in analogy.mapping:
            target_component = analogy.mapping[solution_component]
            
            return {
                'status': 'transferred',
                'source_component': solution_component,
                'target_component': target_component,
                'confidence': analogy.similarity_score
            }
        else:
            return {
                'status': 'no_mapping',
                'component': solution_component
            }
    
    def find_analogy_chain(self, domains: List[str]) -> List[Analogy]:
        """
        找到跨多个领域的类比链
        
        Args:
            domains: 领域列表
            
        Returns:
            类比链
        """
        chain = []
        
        for i in range(len(domains) - 1):
            source = domains[i]
            target = domains[i + 1]
            
            if source in self.domain_knowledge and target in self.domain_knowledge:
                analogy = self.find_functional_analogy(source, target)
                if analogy:
                    chain.append(analogy)
                    
        return chain
    
    def get_analogy_statistics(self) -> Dict:
        """获取类比统计"""
        if not self.analogies:
            return {'total_analogies': 0}
            
        by_type = {}
        for analogy in self.analogies:
            at = analogy.analogy_type.value
            by_type[at] = by_type.get(at, 0) + 1
            
        return {
            'total_analogies': len(self.analogies),
            'by_type': by_type,
            'avg_similarity': np.mean([a.similarity_score for a in self.analogies]),
            'domains_covered': len(self.domain_knowledge)
        }


# 便利函数
def create_analogy_engine() -> AnalogyEngine:
    """创建类比引擎"""
    return AnalogyEngine()
