"""
Diversity Metrics - 多样性评估指标

功能:
1. 评估物种多样性
2. 评估遗传多样性
3. 评估功能多样性
4. 综合多样性指数
"""

from typing import Any, Dict, List, Optional
from dataclasses import dataclass
from enum import Enum
import numpy as np
from collections import Counter


class DiversityType(Enum):
    """多样性类型"""
    SPECIES = "species"           # 物种多样性
    GENETIC = "genetic"           # 遗传多样性
    FUNCTIONAL = "functional"     # 功能多样性
    ECOSYSTEM = "ecosystem"       # 生态系统多样性


@dataclass
class DiversityMetrics:
    """多样性指标"""
    diversity_type: DiversityType
    richness: float               # 丰富度
    evenness: float               # 均匀度
    shannon_index: float          # Shannon指数
    simpson_index: float          # Simpson指数
    overall_diversity: float      # 综合多样性


class DiversityMetricsCalculator:
    """
    多样性指标计算器
    
    计算多种多样性指标:
    1. 丰富度 - 物种数量
    2. 均匀度 - 个体分布均匀程度
    3. Shannon指数 - 信息熵
    4. Simpson指数 - 优势度
    """
    
    def __init__(self):
        self.calculation_history: List[DiversityMetrics] = []
        
    def calculate_richness(self, species_counts: Dict[str, int]) -> int:
        """
        计算丰富度（物种数）
        
        Args:
            species_counts: 物种数量字典
            
        Returns:
            物种数量
        """
        return len(species_counts)
    
    def calculate_evenness(self, species_counts: Dict[str, int]) -> float:
        """
        计算均匀度（Pielou指数）
        
        Args:
            species_counts: 物种数量字典
            
        Returns:
            均匀度 [0, 1]
        """
        total = sum(species_counts.values())
        if total == 0:
            return 0
            
        # Shannon熵
        shannon = 0
        for count in species_counts.values():
            p = count / total
            if p > 0:
                shannon -= p * np.log(p)
        
        # 最大熵
        max_shannon = np.log(len(species_counts))
        
        if max_shannon == 0:
            return 0
            
        return shannon / max_shannon
    
    def calculate_shannon_index(self, species_counts: Dict[str, int]) -> float:
        """
        计算Shannon指数
        
        Args:
            species_counts: 物种数量字典
            
        Returns:
            Shannon指数
        """
        total = sum(species_counts.values())
        if total == 0:
            return 0
            
        shannon = 0
        for count in species_counts.values():
            p = count / total
            if p > 0:
                shannon -= p * np.log(p)
        
        return shannon
    
    def calculate_simpson_index(self, species_counts: Dict[str, int]) -> float:
        """
        计算Simpson指数（1-D）
        
        Args:
            species_counts: 物种数量字典
            
        Returns:
            Simpson指数 (1-D)
        """
        total = sum(species_counts.values())
        if total == 0:
            return 0
            
        simpson = sum((count / total) ** 2 for count in species_counts.values())
        
        return 1 - simpson
    
    def calculate_diversity(self, species_counts: Dict[str, int],
                           diversity_type: DiversityType = DiversityType.SPECIES) -> DiversityMetrics:
        """
        综合计算多样性指标
        
        Args:
            species_counts: 物种数量字典
            diversity_type: 多样性类型
            
        Returns:
            多样性指标
        """
        richness = self.calculate_richness(species_counts)
        evenness = self.calculate_evenness(species_counts)
        shannon = self.calculate_shannon_index(species_counts)
        simpson = self.calculate_simpson_index(species_counts)
        
        # 综合多样性（加权平均）
        overall = (evenness * 0.3 + 
                  min(shannon / np.log(max(richness, 2)), 1) * 0.3 +
                  simpson * 0.4)
        
        metrics = DiversityMetrics(
            diversity_type=diversity_type,
            richness=richness,
            evenness=evenness,
            shannon_index=shannon,
            simpson_index=simpson,
            overall_diversity=overall
        )
        
        self.calculation_history.append(metrics)
        return metrics
    
    def compare_diversity(self, community1: Dict[str, int],
                         community2: Dict[str, int]) -> Dict:
        """
        比较两个群落的多样性
        
        Args:
            community1: 第一个群落
            community2: 第二个群落
            
        Returns:
            比较结果
        """
        metrics1 = self.calculate_diversity(community1)
        metrics2 = self.calculate_diversity(community2)
        
        return {
            'community1': {
                'richness': metrics1.richness,
                'shannon': metrics1.shannon_index,
                'simpson': metrics1.simpson_index,
                'overall': metrics1.overall_diversity
            },
            'community2': {
                'richness': metrics2.richness,
                'shannon': metrics2.shannon_index,
                'simpson': metrics2.simpson_index,
                'overall': metrics2.overall_diversity
            },
            'comparison': {
                'more_diverse': 'community1' if metrics1.overall_diversity > metrics2.overall_diversity else 'community2',
                'richness_difference': metrics1.richness - metrics2.richness,
                'shannon_difference': metrics1.shannon_index - metrics2.shannon_index
            }
        }
    
    def beta_diversity(self, community1: Dict[str, int],
                      community2: Dict[str, int]) -> float:
        """
        计算Beta多样性（群落间差异）
        
        Args:
            community1: 第一个群落
            community2: 第二个群落
            
        Returns:
            Beta多样性 [0, 1]
        """
        species1 = set(community1.keys())
        species2 = set(community2.keys())
        
        # Jaccard距离
        intersection = len(species1 & species2)
        union = len(species1 | species2)
        
        if union == 0:
            return 0
            
        jaccard = 1 - intersection / union
        
        return jaccard
    
    def get_diversity_summary(self) -> Dict:
        """获取多样性统计"""
        if not self.calculation_history:
            return {'total_calculations': 0}
        
        recent = self.calculation_history[-10:]
        
        return {
            'total_calculations': len(self.calculation_history),
            'avg_overall_diversity': np.mean([m.overall_diversity for m in recent]),
            'avg_richness': np.mean([m.richness for m in recent]),
            'avg_evenness': np.mean([m.evenness for m in recent]),
            'by_type': {
                dt.value: sum(1 for m in self.calculation_history if m.diversity_type == dt)
                for dt in DiversityType
            }
        }


# 便利函数
def create_diversity_calculator() -> DiversityMetricsCalculator:
    """创建多样性计算器"""
    return DiversityMetricsCalculator()
