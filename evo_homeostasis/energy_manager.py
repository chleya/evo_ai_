"""
Energy Manager - Track and optimize energy expenditure

Part of Evo-Homeostasis bio-inspired balance system.
"""

from dataclasses import dataclass
from typing import Optional, Dict, List
from datetime import datetime
import random


@dataclass
class EnergyStatus:
    """能量状态报告"""
    available: int
    consumed: int
    consumption_rate: float
    efficiency: float
    timestamp: str
    
    def to_dict(self) -> Dict:
        return {
            "available": self.available,
            "consumed": self.consumed,
            "consumption_rate": self.consumption_rate,
            "efficiency": self.efficiency,
            "timestamp": self.timestamp
        }


@dataclass
class EfficiencySuggestion:
    """效率优化建议"""
    priority: str  # high, medium, low
    description: str
    expected_savings: float
    action: str
    
    def to_dict(self) -> Dict:
        return {
            "priority": self.priority,
            "description": self.description,
            "expected_savings": f"{self.expected_savings:.1%}",
            "action": self.action
        }


class EnergyManager:
    """
    能量管理器 - 追踪和优化能量消耗
    
    核心职责:
    - 跟踪当前能量水平
    - 计算消耗率
    - 提供效率优化建议
    - 管理能量预算
    """
    
    def __init__(
        self,
        max_energy: int = 1000,
        efficiency_target: float = 0.7,
        recharge_rate: int = 10,
        initial_energy: Optional[int] = None
    ):
        """
        初始化能量管理器
        
        Args:
            max_energy: 最大能量预算
            efficiency_target: 目标效率 (0-1)
            recharge_rate: 每个周期的能量恢复率
            initial_energy: 初始能量水平
        """
        self.max_energy = max_energy
        self.efficiency_target = efficiency_target
        self.recharge_rate = recharge_rate
        
        # 能量状态
        self.current_energy = initial_energy if initial_energy else max_energy
        self.total_consumed = 0
        self.cycle_count = 0
        self.consumption_history: List[float] = []
        
        # 效率追踪
        self.efficiency_history: List[float] = []
        self.peak_consumption = 0
        self.low_energy_events = 0
        
    def consume(self, amount: int) -> bool:
        """
        消耗能量
        
        Args:
            amount: 消耗的能量值
            
        Returns:
            bool: 是否成功消耗
        """
        if amount <= 0:
            return False
            
        if self.current_energy >= amount:
            self.current_energy -= amount
            self.total_consumed += amount
            self.cycle_count += 1
            
            # 记录消耗率
            rate = amount / max(self.cycle_count, 1)
            self.consumption_history.append(rate)
            if len(self.consumption_history) > 100:
                self.consumption_history.pop(0)
                
            # 检查低能量事件
            if self.current_energy < self.max_energy * 0.2:
                self.low_energy_events += 1
                
            return True
        else:
            # 记录尝试消耗但能量不足
            self.low_energy_events += 1
            return False
            
    def recharge(self, amount: Optional[int] = None) -> int:
        """
        恢复能量
        
        Args:
            amount: 恢复的能量值 (None = 使用默认恢复率)
            
        Returns:
            int: 实际恢复的能量
        """
        recharge_amount = amount if amount else self.recharge_rate
        
        # 限制不超过最大能量
        actual_recharge = min(recharge_amount, self.max_energy - self.current_energy)
        self.current_energy += actual_recharge
        
        return actual_recharge
        
    def get_available(self) -> int:
        """获取可用能量"""
        return self.current_energy
        
    def get_status(self) -> EnergyStatus:
        """获取当前能量状态"""
        avg_consumption = self._calculate_avg_consumption()
        efficiency = self._calculate_efficiency()
        
        return EnergyStatus(
            available=self.current_energy,
            consumed=self.total_consumed,
            consumption_rate=avg_consumption,
            efficiency=efficiency,
            timestamp=datetime.now().isoformat()
        )
        
    def get_efficiency_suggestions(self) -> List[EfficiencySuggestion]:
        """
        获取效率优化建议
        
        Returns:
            List[EfficiencySuggestion]: 优化建议列表
        """
        suggestions = []
        efficiency = self._calculate_efficiency()
        
        # 基于当前效率生成建议
        if efficiency < self.efficiency_target * 0.5:
            suggestions.append(EfficiencySuggestion(
                priority="high",
                description="能量效率严重低于目标",
                expected_savings=0.3,
                action="reduce_mutation_rate"
            ))
        elif efficiency < self.efficiency_target * 0.8:
            suggestions.append(EfficiencySuggestion(
                priority="medium",
                description="能量效率略低于目标",
                expected_savings=0.15,
                action="optimize_pattern_selection"
            ))
            
        # 检查消耗趋势
        if len(self.consumption_history) >= 10:
            recent_avg = sum(self.consumption_history[-10:]) / 10
            older_avg = sum(self.consumption_history[:-10]) / max(len(self.consumption_history) - 10, 1)
            
            if recent_avg > older_avg * 1.2:
                suggestions.append(EfficiencySuggestion(
                    priority="medium",
                    description="消耗率正在上升",
                    expected_savings=0.1,
                    action="investigate_resource_usage"
                ))
                
        # 低能量事件建议
        if self.low_energy_events > 5:
            suggestions.append(EfficiencySuggestion(
                priority="high",
                description="频繁出现低能量状态",
                expected_savings=0.25,
                action="implement_energy_conservation"
            ))
            
        return suggestions
        
    def get_efficiency(self) -> float:
        """获取当前效率"""
        return self._calculate_efficiency()
        
    def reset(self) -> None:
        """重置能量管理器状态"""
        self.current_energy = self.max_energy
        self.total_consumed = 0
        self.cycle_count = 0
        self.consumption_history.clear()
        self.efficiency_history.clear()
        self.low_energy_events = 0
        
    def _calculate_avg_consumption(self) -> float:
        """计算平均消耗率"""
        if not self.consumption_history:
            return 0.0
        return sum(self.consumption_history) / len(self.consumption_history)
        
    def _calculate_efficiency(self) -> float:
        """
        计算能量效率
        效率 = 有效输出 / 总消耗
        """
        if self.total_consumed == 0:
            return 1.0
            
        # 简化的效率计算
        # 基于历史表现的加权平均
        if len(self.efficiency_history) >= 5:
            recent = self.efficiency_history[-5:]
            return sum(recent) / len(recent)
        elif self.efficiency_history:
            return sum(self.efficiency_history) / len(self.efficiency_history)
        else:
            # 默认效率
            return random.uniform(0.6, 0.8)
            
    def record_efficiency(self, efficiency: float) -> None:
        """
        记录一次效率测量
        
        Args:
            efficiency: 测量的效率值 (0-1)
        """
        self.efficiency_history.append(max(0.0, min(1.0, efficiency)))
        
        # 保持历史长度限制
        if len(self.efficiency_history) > 100:
            self.efficiency_history.pop(0)
            
    def get_stats(self) -> Dict:
        """获取统计信息"""
        return {
            "current_energy": self.current_energy,
            "max_energy": self.max_energy,
            "total_consumed": self.total_consumed,
            "cycle_count": self.cycle_count,
            "low_energy_events": self.low_energy_events,
            "avg_consumption_rate": self._calculate_avg_consumption(),
            "current_efficiency": self._calculate_efficiency(),
            "energy_remaining_pct": (self.current_energy / self.max_energy) * 100
        }
