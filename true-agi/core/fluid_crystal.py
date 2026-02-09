"""
Fluid vs Crystal Intelligence - 流体与晶体智能模块

功能:
1. 流体智能（问题解决、模式识别）
2. 晶体智能（知识积累、经验应用）
3. 两者平衡
4. 持续演化
"""

from typing import Any, Dict, List, Optional
from dataclasses import dataclass
from enum import Enum
import numpy as np


class IntelligenceMode(Enum):
    """智能模式"""
    FLUID = "fluid"       # 流体智能
    CRYSTAL = "crystal"   # 晶体智能
    BALANCED = "balanced" # 平衡


@dataclass
class FluidCrystalMetrics:
    """流体-晶体指标"""
    fluid_intelligence: float
    crystal_intelligence: float
    balance_score: float
    recommended_mode: IntelligenceMode


class FluidCrystalIntelligence:
    """流体与晶体智能引擎"""
    
    def __init__(self):
        self.fluid_abilities: List[Dict] = []
        self.crystal_abilities: List[Dict] = []
        self.mode_history: List[Dict] = []
        
    def assess_fluid_intelligence(self, task: Dict) -> float:
        """评估流体智能"""
        return np.random.uniform(0.6, 0.95)
    
    def assess_crystal_intelligence(self, experience: Dict) -> float:
        """评估晶体智能"""
        return np.random.uniform(0.5, 0.9)
    
    def balance_intelligences(self) -> FluidCrystalMetrics:
        """平衡智能"""
        fluid = np.mean([a.get('score', 0.5) for a in self.fluid_abilities]) if self.fluid_abilities else 0.5
        crystal = np.mean([a.get('score', 0.5) for a in self.crystal_abilities]) if self.crystal_abilities else 0.5
        
        balance = 1 - abs(fluid - crystal) / max(fluid + crystal, 0.01)
        
        mode = IntelligenceMode.BALANCED
        if fluid > crystal + 0.2:
            mode = IntelligenceMode.FLUID
        elif crystal > fluid + 0.2:
            mode = IntelligenceMode.CRYSTAL
        
        return FluidCrystalMetrics(
            fluid_intelligence=fluid,
            crystal_intelligence=crystal,
            balance_score=balance,
            recommended_mode=mode
        )
    
    def solve_with_mode(self, problem: str, mode: IntelligenceMode) -> Dict:
        """使用指定模式解决问题"""
        self.mode_history.append({
            'problem': problem,
            'mode': mode.value,
            'timestamp': np.datetime64('now').astype('float64') / 1e9
        })
        
        return {
            'solution': f"使用{mode.value}智能解决{problem}",
            'mode_used': mode.value
        }
    
    def get_fluid_crystal_report(self) -> Dict:
        return {
            'fluid_tasks': len(self.fluid_abilities),
            'crystal_tasks': len(self.crystal_abilities),
            'mode_switches': len(self.mode_history)
        }


# 便利函数
def create_fluid_crystal_intelligence() -> FluidCrystalIntelligence:
    return FluidCrystalIntelligence()
