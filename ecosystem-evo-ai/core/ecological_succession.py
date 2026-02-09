"""
Ecological Succession - 生态演替模块

功能:
1. 模拟生态演替过程
2. 追踪群落变化
3. 预测演替阶段
4. 计算演替速度
"""

from typing import Any, Dict, List, Optional, Tuple
from dataclasses import dataclass
from enum import Enum
import numpy as np
from collections import defaultdict


class SuccessionStage(Enum):
    """演替阶段"""
    PIONEER = "pioneer"         # 先锋阶段
    INTERMEDIATE = "intermediate" # 中间阶段
    CLIMAX = "climax"           # 顶极阶段
    DISTURBANCE = "disturbance" # 干扰阶段


@dataclass
class CommunityState:
    """群落状态"""
    stage: SuccessionStage
    species_composition: Dict[str, int]  # 物种组成
    species_diversity: float             # 物种多样性
    biomass: float                       # 生物量
    complexity: float                    # 复杂度
    stability: float                     # 稳定性


@dataclass
class SuccessionEvent:
    """演替事件"""
    event_id: str
    from_stage: SuccessionStage
    to_stage: SuccessionStage
    trigger: str
    duration: float
    timestamp: float


class EcologicalSuccession:
    """
    生态演替模拟器
    
    模拟生态系统从先锋阶段到顶极阶段的演替:
    1. 先锋阶段 - 初始物种定殖
    2. 中间阶段 - 物种更替
    3. 顶极阶段 - 稳定群落
    """
    
    def __init__(self):
        self.community_history: List[CommunityState] = []
        self.species_pool: Dict[str, Dict] = {}  # 物种库
        self.events: List[SuccessionEvent] = []
        self.current_state: Optional[CommunityState] = None
        
    def initialize_community(self, pioneer_species: List[str]) -> CommunityState:
        """
        初始化群落（先锋阶段）
        
        Args:
            pioneer_species: 先锋物种列表
            
        Returns:
            初始群落状态
        """
        composition = {s: np.random.randint(10, 100) for s in pioneer_species}
        
        state = CommunityState(
            stage=SuccessionStage.PIONEER,
            species_composition=composition,
            species_diversity=len(pioneer_species),
            biomass=sum(composition.values()),
            complexity=0.2,
            stability=0.1
        )
        
        self.current_state = state
        self.community_history.append(state)
        
        # 注册物种
        for species in pioneer_species:
            if species not in self.species_pool:
                self.species_pool[species] = {
                    'tolerance': np.random.uniform(0.3, 0.6),
                    'competitive_ability': np.random.uniform(0.3, 0.6),
                    'successional_status': 'pioneer'
                }
        
        return state
    
    def simulate_step(self, time_step: float = 1.0) -> Tuple[CommunityState, List[str]]:
        """
        模拟演替一步
        
        Args:
            time_step: 时间步长
            
        Returns:
            (新状态, 变化事件列表)
        """
        if not self.current_state:
            return None, []
        
        state = self.current_state
        changes = []
        
        # 根据当前阶段模拟变化
        if state.stage == SuccessionStage.PIONEER:
            # 先锋阶段: 物种增加
            new_species = self._add_intermediate_species(state)
            if new_species:
                changes.append(f"新增中间物种: {new_species}")
                
            # 检查是否进入中间阶段
            if state.species_diversity > 5 and state.biomass > 500:
                self._transition_to(SuccessionStage.INTERMEDIATE)
                changes.append("演替进入中间阶段")
                
        elif state.stage == SuccessionStage.INTERMEDIATE:
            # 中间阶段: 竞争和更替
            self._species_turnover(state)
            changes.append("物种更替")
            
            # 检查是否进入顶极阶段
            if state.stability > 0.7 and state.complexity > 0.7:
                self._transition_to(SuccessionStage.CLIMAX)
                changes.append("演替达到顶极群落")
                
        elif state.stage == SuccessionStage.CLIMAX:
            # 顶极阶段: 稳定
            state.stability = min(1.0, state.stability + 0.01 * time_step)
            changes.append("顶极群落维持稳定")
        
        # 更新群落属性
        self._update_community_metrics(state)
        
        self.community_history.append(state)
        return state, changes
    
    def _add_intermediate_species(self, state: CommunityState) -> Optional[str]:
        """添加中间物种"""
        available_species = [s for s in self.species_pool 
                           if s not in state.species_composition]
        
        if not available_species:
            return None
            
        new_species = np.random.choice(available_species)
        
        state.species_composition[new_species] = np.random.randint(5, 50)
        state.species_diversity += 1
        self.species_pool[new_species]['successional_status'] = 'intermediate'
        
        return new_species
    
    def _species_turnover(self, state: CommunityState) -> None:
        """物种更替"""
        # 随机选择一些物种减少
        to_reduce = np.random.choice(
            list(state.species_composition.keys()),
            size=max(1, len(state.species_composition) // 4),
            replace=False
        )
        
        for species in to_reduce:
            state.species_composition[species] = max(1, 
                int(state.species_composition[species] * np.random.uniform(0.5, 0.9)))
        
        # 随机增加一些物种
        available = [s for s in self.species_pool 
                    if s not in state.species_composition]
        
        if available:
            new_species = np.random.choice(available)
            state.species_composition[new_species] = np.random.randint(5, 30)
    
    def _transition_to(self, new_stage: SuccessionStage) -> None:
        """阶段转换"""
        old_stage = self.current_state.stage
        
        self.current_state.stage = new_stage
        
        self.events.append(SuccessionEvent(
            event_id=f"event_{len(self.events)}",
            from_stage=old_stage,
            to_stage=new_stage,
            trigger="自然演替",
            duration=np.random.uniform(10, 100),
            timestamp=np.datetime64('now').astype('float64') / 1e9
        ))
    
    def _update_community_metrics(self, state: CommunityState) -> None:
        """更新群落指标"""
        # 计算生物量
        state.biomass = sum(state.species_composition.values())
        
        # 计算多样性 (Simpson指数简化版)
        total = state.biomass
        if total > 0:
            diversity = sum((count / total) ** 2 for count in state.species_composition.values())
            state.species_diversity = 1 - diversity
        else:
            state.species_diversity = 0
        
        # 计算复杂度 (基于物种数和连接数)
        state.complexity = min(1.0, 
            len(state.species_composition) / 20 + 
            state.species_diversity * 0.5)
        
        # 计算稳定性
        if state.stage == SuccessionStage.CLIMAX:
            state.stability = min(1.0, state.stability + 0.05)
        else:
            state.stability = min(1.0, state.stability + 0.02)
    
    def introduce_disturbance(self, disturbance_type: str = "fire") -> List[str]:
        """
        引入干扰
        
        模拟自然干扰（如火灾、病虫害）导致群落变化
        
        Args:
            disturbance_type: 干扰类型
            
        Returns:
            变化事件列表
        """
        if not self.current_state:
            return []
        
        changes = []
        
        # 减少部分物种
        reduction_factor = np.random.uniform(0.3, 0.7)
        
        for species in list(self.current_state.species_composition.keys()):
            if np.random.random() < 0.5:
                self.current_state.species_composition[species] = max(1,
                    int(self.current_state.species_composition[species] * reduction_factor))
        
        # 进入干扰阶段
        old_stage = self.current_state.stage
        self.current_state.stage = SuccessionStage.DISTURBANCE
        
        changes.append(f"发生{disturbance_type}干扰")
        
        self.events.append(SuccessionEvent(
            event_id=f"event_{len(self.events)}",
            from_stage=old_stage,
            to_stage=SuccessionStage.DISTURBANCE,
            trigger=disturbance_type,
            duration=1.0,
            timestamp=np.datetime64('now').astype('float64') / 1e9
        ))
        
        return changes
    
    def get_succession_status(self) -> Dict:
        """获取演替状态"""
        if not self.current_state:
            return {'status': 'not_started'}
        
        return {
            'current_stage': self.current_state.stage.value,
            'species_count': len(self.current_state.species_composition),
            'diversity': self.current_state.species_diversity,
            'biomass': self.current_state.biomass,
            'complexity': self.current_state.complexity,
            'stability': self.current_state.stability,
            'stage_history': [s.stage.value for s in self.community_history],
            'total_events': len(self.events)
        }


# 便利函数
def create_ecological_succession() -> EcologicalSuccession:
    """创建生态演替模拟器"""
    return EcologicalSuccession()
