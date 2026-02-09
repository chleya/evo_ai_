"""
Food Chain - 食物链模块

功能:
1. 模拟捕食关系
2. 计算能量传递效率
3. 追踪营养级
4. 处理食物网结构
"""

from typing import Any, Dict, List, Optional, Set
from dataclasses import dataclass
from enum import Enum
import numpy as np
from collections import defaultdict, deque


class TrophicLevel(Enum):
    """营养级"""
    PRODUCER = "producer"       # 生产者
    PRIMARY_CONSUMER = "primary"    # 初级消费者
    SECONDARY_CONSUMER = "secondary" # 次级消费者
    TERTIARY_CONSUMER = "tertiary"   # 顶级消费者
    DECOMPOSER = "decomposer"   # 分解者


@dataclass
class PredatorPreyRelation:
    """捕食关系"""
    relation_id: str
    predator_id: str
    prey_id: str
    predation_rate: float      # 捕食率
    energy_transfer: float     # 能量传递效率
    hunting_success: float     # 狩猎成功率


@dataclass
class TrophicInfo:
    """营养级信息"""
    species_id: str
    trophic_level: TrophicLevel
    energy_input: float
    energy_output: float
    efficiency: float


class FoodChain:
    """
    食物链模拟器
    
    管理生态系统中的营养关系:
    1. 捕食关系
    2. 能量流动
    3. 营养级计算
    4. 食物网结构
    """
    
    def __init__(self):
        self.food_web: Dict[str, Dict[str, float]] = defaultdict(lambda: defaultdict(float))
        self.relations: List[PredatorPreyRelation] = []
        self.trophic_info: Dict[str, TrophicInfo] = {}
        
    def add_species(self, species_id: str, trophic_level: TrophicLevel) -> None:
        """
        添加物种
        
        Args:
            species_id: 物种ID
            trophic_level: 营养级
        """
        self.trophic_info[species_id] = TrophicInfo(
            species_id=species_id,
            trophic_level=trophic_level,
            energy_input=0,
            energy_output=0,
            efficiency=0.1  # 默认10%效率
        )
    
    def add_predation(self, predator_id: str, prey_id: str,
                     predation_rate: float = 0.1) -> PredatorPreyRelation:
        """
        添加捕食关系
        
        Args:
            predator_id: 捕食者ID
            prey_id: 猎物ID
            predation_rate: 捕食率
            
        Returns:
            创建的关系
        """
        relation = PredatorPreyRelation(
            relation_id=f"predation_{len(self.relations)}",
            predator_id=predator_id,
            prey_id=prey_id,
            predation_rate=predation_rate,
            energy_transfer=0.1,  # 10%能量传递
            hunting_success=np.random.uniform(0.3, 0.7)
        )
        
        self.relations.append(relation)
        self.food_web[predator_id][prey_id] = predation_rate
        
        return relation
    
    def simulate_step(self, species_populations: Dict[str, int], 
                     time_step: float = 1.0) -> Dict:
        """
        模拟食物链动态
        
        Args:
            species_populations: 物种数量
            time_step: 时间步长
            
        Returns:
            模拟结果
        """
        results = {}
        
        # 计算每个物种的能量流动
        for species_id, info in self.trophic_info.items():
            population = species_populations.get(species_id, 0)
            
            if info.trophic_level == TrophicLevel.PRODUCER:
                # 生产者: 从阳光获取能量
                info.energy_input = population * 100 * time_step
            else:
                # 消费者: 从被捕食者获取能量
                energy_input = 0
                for prey_id, predation_rate in self.food_web[species_id].items():
                    prey_population = species_populations.get(prey_id, 0)
                    prey_info = self.trophic_info.get(prey_id)
                    if prey_info:
                        energy_input += (prey_population * predation_rate * 
                                        prey_info.energy_output * 0.1 * time_step)
                
                info.energy_input = energy_input
            
            # 计算能量输出
            info.energy_output = info.energy_input * info.efficiency
            
            results[species_id] = {
                'energy_input': info.energy_input,
                'energy_output': info.energy_output,
                'population': population
            }
        
        return results
    
    def calculate_energy_transfer(self, predator_id: str, prey_id: str) -> float:
        """
        计算能量传递
        
        Args:
            predator_id: 捕食者ID
            prey_id: 猎物ID
            
        Returns:
            能量传递量
        """
        for relation in self.relations:
            if relation.predator_id == predator_id and relation.prey_id == prey_id:
                return relation.energy_transfer * 100  # 百分比
        
        return 10.0  # 默认10%
    
    def get_food_web(self) -> Dict:
        """获取食物网结构"""
        web = {}
        for predator, preys in self.food_web.items():
            web[predator] = {
                'prey': list(preys.keys()),
                'prey_counts': dict(preys)
            }
        return web
    
    def get_trophic_level(self, species_id: str) -> TrophicLevel:
        """获取物种营养级"""
        if species_id in self.trophic_info:
            return self.trophic_info[species_id].trophic_level
        return TrophicLevel.PRODUCER
    
    def calculate_biomass_ pyramid(self, species_populations: Dict[str, int]) -> Dict:
        """
        计算生物量金字塔
        
        Args:
            species_populations: 物种数量
            
        Returns:
            各营养级生物量
        """
        biomass = {
            TrophicLevel.PRODUCER: 0,
            TrophicLevel.PRIMARY_CONSUMER: 0,
            TrophicLevel.SECONDARY_CONSUMER: 0,
            TrophicLevel.TERTIARY_CONSUMER: 0
        }
        
        for species_id, population in species_populations.items():
            if species_id in self.trophic_info:
                level = self.trophic_info[species_id].trophic_level
                if level in biomass:
                    biomass[level] += population
        
        return biomass
    
    def detect_keystone_species(self, species_populations: Dict[str, int]) -> List[str]:
        """
        识别关键物种
        
        关键物种是指对生态系统影响巨大的物种
        
        Args:
            species_populations: 物种数量
            
        Returns:
            关键物种列表
        """
        keystone = []
        
        # 计算每个物种的影响
        for species_id in self.trophic_info:
            # 被更多物种捕食的物种更重要
            prey_count = sum(1 for predator in self.food_web 
                           if species_id in self.food_web[predator])
            
            # 捕食更多物种的物种更重要
            predator_count = len(self.food_web.get(species_id, {}))
            
            # 综合评分
            impact = prey_count * 0.6 + predator_count * 0.4
            
            if impact > 1.5:
                keystone.append(species_id)
        
        return keystone
    
    def get_food_chain_statistics(self) -> Dict:
        """获取食物链统计"""
        return {
            'total_species': len(self.trophic_info),
            'predation_relations': len(self.relations),
            'food_web_density': len(self.relations) / max(len(self.trophic_info) ** 2, 1),
            'by_trophic_level': {
                level.value: sum(1 for s, i in self.trophic_info.items() 
                               if i.trophic_level == level)
                for level in TrophicLevel
            }
        }


# 便利函数
def create_food_chain() -> FoodChain:
    """创建食物链模拟器"""
    return FoodChain()
