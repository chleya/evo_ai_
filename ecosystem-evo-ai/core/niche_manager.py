"""
Niche Manager - 生态位管理器

功能:
1. 管理和分配生态位
2. 跟踪生态位占用
3. 监测生态位重叠
4. 支持生态位分化
"""

from typing import Any, Dict, List, Optional, Set, Tuple
from dataclasses import dataclass, field
from enum import Enum
import numpy as np
from collections import defaultdict


class NicheStatus(Enum):
    """生态位状态"""
    EMPTY = "empty"             # 空置
    OCCUPIED = "occupied"       # 已占用
    COMPETING = "competing"     # 竞争
    EVOLVING = "evolving"       # 演化中


@dataclass
class Niche:
    """生态位"""
    niche_id: str
    resources: Dict[str, float]    # 资源类型和数量
    capacity: float                # 容量
    current_occupants: List[str]   # 当前占用者
    niche_fitness: float           # 生态位适应度
    niche_type: str                # 生态位类型
    stability: float               # 稳定性


@dataclass
class NicheCompetition:
    """生态位竞争"""
    niche_id: str
    competitors: List[str]
    winner: Optional[str]
    competition_intensity: float


class NicheManager:
    """
    生态位管理器
    
    管理生态系统中各实体的生态位:
    1. 创建和分配生态位
    2. 跟踪生态位状态
    3. 处理生态位竞争
    4. 支持生态位分化
    """
    
    def __init__(self, world_size: float = 100.0):
        self.world_size = world_size
        self.niches: Dict[str, Niche] = {}
        self.occupant_to_niche: Dict[str, str] = {}
        self.competition_history: List[NicheCompetition] = []
        
    def create_niche(self, niche_id: str, resources: Dict[str, float],
                    capacity: float, niche_type: str = "general") -> Niche:
        """
        创建新生态位
        
        Args:
            niche_id: 生态位ID
            resources: 资源类型和数量
            capacity: 容量
            niche_type: 生态位类型
            
        Returns:
            创建的生态位
        """
        niche = Niche(
            niche_id=niche_id,
            resources=resources,
            capacity=capacity,
            current_occupants=[],
            niche_fitness=np.random.uniform(0.6, 0.95),
            niche_type=niche_type,
            stability=np.random.uniform(0.7, 0.95)
        )
        
        self.niches[niche_id] = niche
        return niche
    
    def occupy_niche(self, entity_id: str, niche_id: str) -> bool:
        """
        占用生态位
        
        Args:
            entity_id: 实体ID
            niche_id: 生态位ID
            
        Returns:
            是否成功占用
        """
        if niche_id not in self.niches:
            return False
            
        niche = self.niches[niche_id]
        
        # 检查容量
        if len(niche.current_occupants) >= niche.capacity:
            # 触发竞争
            self._resolve_competition(niche_id, entity_id)
            return entity_id in niche.current_occupants
        
        # 占用生态位
        if entity_id not in niche.current_occupants:
            niche.current_occupants.append(entity_id)
            self.occupant_to_niche[entity_id] = niche_id
            
        return True
    
    def vacate_niche(self, entity_id: str) -> bool:
        """
        离开生态位
        
        Args:
            entity_id: 实体ID
            
        Returns:
            是否成功离开
        """
        if entity_id not in self.occupant_to_niche:
            return False
            
        niche_id = self.occupant_to_niche[entity_id]
        
        if niche_id in self.niches:
            niche = self.niches[niche_id]
            if entity_id in niche.current_occupants:
                niche.current_occupants.remove(entity_id)
        
        del self.occupant_to_niche[entity_id]
        return True
    
    def find_suitable_niche(self, entity_id: str, requirements: Dict = None) -> Optional[str]:
        """
        寻找合适的生态位
        
        Args:
            entity_id: 实体ID
            requirements: 需求条件
            
        Returns:
            合适的生态位ID
        """
        suitable = []
        
        for niche_id, niche in self.niches.items():
            # 检查是否有空位
            if len(niche.current_occupants) >= niche.capacity:
                continue
                
            # 检查资源是否满足需求
            if requirements:
                for req_resource, req_amount in requirements.items():
                    if niche.resources.get(req_resource, 0) < req_amount:
                        break
                else:
                    suitable.append(niche_id)
            else:
                suitable.append(niche_id)
        
        if suitable:
            # 选择最佳匹配
            return suitable[np.random.randint(0, len(suitable))]
        
        return None
    
    def _resolve_competition(self, niche_id: str, new_entity: str) -> str:
        """
        解决生态位竞争
        
        Args:
            niche_id: 生态位ID
            new_entity: 新进入的实体
            
        Returns:
            获胜者ID
        """
        niche = self.niches[niche_id]
        competitors = niche.current_occupants + [new_entity]
        
        # 简化: 随机选择优胜者，但偏向已占用者
        weights = [0.4 if e == new_entity else 0.6 for e in competitors]
        weights = np.array(weights) / sum(weights)
        winner = np.random.choice(competitors, p=weights)
        
        if winner != new_entity:
            # 新实体竞争失败
            pass
        else:
            # 新实体获胜，替换一个现有占用者
            if niche.current_occupants:
                evicted = niche.current_occupants.pop()
                del self.occupant_to_niche[evicted]
            niche.current_occupants.append(new_entity)
            self.occupant_to_niche[new_entity] = niche_id
        
        competition = NicheCompetition(
            niche_id=niche_id,
            competitors=competitors,
            winner=winner,
            competition_intensity=len(competitors) / niche.capacity
        )
        
        self.competition_history.append(competition)
        return winner
    
    def calculate_niche_overlap(self, niche_id_1: str, niche_id_2: str) -> float:
        """
        计算两个生态位的重叠度
        
        Args:
            niche_id_1: 第一个生态位ID
            niche_id_2: 第二个生态位ID
            
        Returns:
            重叠度 [0, 1]
        """
        if niche_id_1 not in self.niches or niche_id_2 not in self.niches:
            return 0.0
            
        n1 = self.niches[niche_id_1]
        n2 = self.niches[niche_id_2]
        
        # 计算资源重叠
        all_resources = set(n1.resources.keys()) | set(n2.resources.keys())
        
        if not all_resources:
            return 0.0
            
        overlap = 0
        for resource in all_resources:
            r1 = n1.resources.get(resource, 0)
            r2 = n2.resources.get(resource, 0)
            min_r = min(r1, r2)
            max_r = max(r1, r2)
            if max_r > 0:
                overlap += min_r / max_r
                
        return overlap / len(all_resources)
    
    def evolve_niche(self, niche_id: str, changes: Dict) -> Niche:
        """
        演化生态位
        
        Args:
            niche_id: 生态位ID
            changes: 变化内容
            
        Returns:
            更新后的生态位
        """
        if niche_id not in self.niches:
            return None
            
        niche = self.niches[niche_id]
        
        # 应用变化
        if 'resources' in changes:
            for resource, amount in changes['resources'].items():
                niche.resources[resource] = niche.resources.get(resource, 0) + amount
        
        if 'capacity' in changes:
            niche.capacity = max(1, niche.capacity + changes['capacity'])
        
        niche.niche_fitness = np.clip(niche.niche_fitness + np.random.uniform(-0.1, 0.1), 0, 1)
        
        return niche
    
    def get_niche_statistics(self) -> Dict:
        """获取生态位统计"""
        return {
            'total_niches': len(self.niches),
            'occupied_niches': sum(1 for n in self.niches.values() if n.current_occupants),
            'empty_niches': sum(1 for n in self.niches.values() if not n.current_occupants),
            'total_entities': len(self.occupant_to_niche),
            'competition_events': len(self.competition_history),
            'avg_stability': np.mean([n.stability for n in self.niches.values()]) if self.niches else 0
        }


# 便利函数
def create_niche_manager(world_size: float = 100.0) -> NicheManager:
    """创建生态位管理器"""
    return NicheManager(world_size=world_size)
