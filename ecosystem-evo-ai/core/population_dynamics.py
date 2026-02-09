"""
Population Dynamics - 群体动力学

功能:
1. 跟踪群体数量变化
2. 模拟出生/死亡/迁移
3. 预测群体发展趋势
4. 维持群体多样性
"""

from typing import Any, Dict, List, Optional, Tuple
from dataclasses import dataclass, field
from enum import Enum
import numpy as np
from collections import defaultdict


class PopulationState(Enum):
    """群体状态"""
    GROWING = "growing"           # 增长
    STABLE = "stable"             # 稳定
    DECLINING = "declining"       # 下降
    CRITICAL = "critical"         # 危机


@dataclass
class Population:
    """群体"""
    species_id: str
    population_size: int
    birth_rate: float
    death_rate: float
    carrying_capacity: int
    genetic_diversity: float
    age_distribution: Dict[str, int]  # 年龄分布


@dataclass
class PopulationSnapshot:
    """群体快照"""
    species_id: str
    size: int
    growth_rate: float
    diversity: float
    timestamp: float


class PopulationDynamics:
    """
    群体动力学模拟器
    
    模拟群体生命周期:
    1. 出生和死亡
    2. 迁徙和扩散
    3. 环境适应
    4. 多样性维持
    """
    
    def __init__(self):
        self.populations: Dict[str, Population] = {}
        self.history: List[PopulationSnapshot] = []
        self.events: List[Dict] = []
        
    def add_population(self, species_id: str, initial_size: int,
                      birth_rate: float, death_rate: float,
                      carrying_capacity: int) -> Population:
        """
        添加新群体
        
        Args:
            species_id: 物种ID
            initial_size: 初始数量
            birth_rate: 出生率
            death_rate: 死亡率
            carrying_capacity: 环境容纳量
            
        Returns:
            创建的群体
        """
        population = Population(
            species_id=species_id,
            population_size=initial_size,
            birth_rate=birth_rate,
            death_rate=death_rate,
            carrying_capacity=carrying_capacity,
            genetic_diversity=np.random.uniform(0.6, 0.95),
            age_distribution={'young': int(initial_size * 0.4),
                             'adult': int(initial_size * 0.5),
                             'old': int(initial_size * 0.1)}
        )
        
        self.populations[species_id] = population
        return population
    
    def simulate_step(self, time_step: float = 1.0) -> Dict:
        """
        模拟一个时间步长
        
        Args:
            time_step: 时间步长
            
        Returns:
            模拟结果
        """
        changes = {}
        
        for species_id, pop in self.populations.items():
            #  Logistic增长模型
            current = pop.population_size
            r = pop.birth_rate - pop.death_rate
            K = pop.carrying_capacity
            
            # 计算变化
            delta = r * current * (1 - current / K) * time_step
            
            # 应用变化
            new_size = max(0, int(current + delta))
            pop.population_size = new_size
            
            # 更新年龄分布
            births = int(pop.birth_rate * current * time_step)
            deaths = int(pop.death_rate * current * time_step)
            
            pop.age_distribution['young'] += births
            pop.age_distribution['adult'] = max(0, pop.age_distribution['adult'] + births - deaths)
            pop.age_distribution['old'] = max(0, pop.age_distribution['old'] + int(births * 0.1))
            
            # 更新遗传多样性
            if new_size > 0:
                pop.genetic_diversity = np.clip(
                    pop.genetic_diversity + np.random.uniform(-0.02, 0.02),
                    0.3, 0.99
                )
            
            changes[species_id] = {
                'old_size': current,
                'new_size': new_size,
                'change': delta
            }
            
            # 记录快照
            self.history.append(PopulationSnapshot(
                species_id=species_id,
                size=new_size,
                growth_rate=delta / max(current, 1),
                diversity=pop.genetic_diversity,
                timestamp=np.datetime64('now').astype('float64') / 1e9
            ))
        
        return changes
    
    def check_population_state(self, species_id: str) -> PopulationState:
        """
        检查群体状态
        
        Args:
            species_id: 物种ID
            
        Returns:
            群体状态
        """
        if species_id not in self.populations:
            return PopulationState.STABLE
            
        pop = self.populations[species_id]
        growth_rate = pop.birth_rate - pop.death_rate
        
        if pop.population_size < pop.carrying_capacity * 0.1:
            return PopulationState.CRITICAL
        elif growth_rate > 0.1:
            return PopulationState.GROWING
        elif growth_rate < -0.1:
            return PopulationState.DECLINING
        else:
            return PopulationState.STABLE
    
    def introduce_individuals(self, species_id: str, count: int) -> bool:
        """
        引入新个体
        
        Args:
            species_id: 物种ID
            count: 引入数量
            
        Returns:
            是否成功
        """
        if species_id not in self.populations:
            return False
            
        pop = self.populations[species_id]
        pop.population_size += count
        pop.age_distribution['young'] += int(count * 0.6)
        
        self.events.append({
            'type': 'introduction',
            'species_id': species_id,
            'count': count,
            'timestamp': np.datetime64('now').astype('float64') / 1e9
        })
        
        return True
    
    def remove_individuals(self, species_id: str, count: int) -> bool:
        """
        移除个体
        
        Args:
            species_id: 物种ID
            count: 移除数量
            
        Returns:
            是否成功
        """
        if species_id not in self.populations:
            return False
            
        pop = self.populations[species_id]
        actual_removed = min(count, pop.population_size)
        pop.population_size -= actual_removed
        
        self.events.append({
            'type': 'removal',
            'species_id': species_id,
            'count': actual_removed,
            'timestamp': np.datetime64('now').astype('float64') / 1e9
        })
        
        return True
    
    def calculate_extinction_risk(self, species_id: str) -> float:
        """
        计算灭绝风险
        
        Args:
            species_id: 物种ID
            
        Returns:
            风险分数 [0, 1]
        """
        if species_id not in self.populations:
            return 0.0
            
        pop = self.populations[species_id]
        
        # 基于多个因素计算风险
        size_factor = 1.0 - (pop.population_size / pop.carrying_capacity)
        growth_factor = 0.5 - (pop.birth_rate - pop.death_rate)
        diversity_factor = 1.0 - pop.genetic_diversity
        
        risk = (size_factor * 0.3 + max(0, growth_factor) * 0.4 + diversity_factor * 0.3)
        
        return np.clip(risk, 0, 1)
    
    def get_population_statistics(self) -> Dict:
        """获取群体统计"""
        return {
            'total_populations': len(self.populations),
            'total_individuals': sum(p.population_size for p in self.populations.values()),
            'avg_growth_rate': np.mean([p.birth_rate - p.death_rate for p in self.populations.values()]) if self.populations else 0,
            'avg_diversity': np.mean([p.genetic_diversity for p in self.populations.values()]) if self.populations else 0,
            'critical_count': sum(1 for p in self.populations.values() 
                                 if self.check_population_state(p.species_id) == PopulationState.CRITICAL)
        }


# 便利函数
def create_population_dynamics() -> PopulationDynamics:
    """创建群体动力学模拟器"""
    return PopulationDynamics()
