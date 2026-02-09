"""
Homeostasis Core - Integrated system balance

Part of Evo-Homeostasis bio-inspired balance system.
"""

from dataclasses import dataclass
from typing import Dict, List, Optional, Any
from datetime import datetime
import json


@dataclass
class HomeostasisStatus:
    """系统稳态状态"""
    energy_level: float
    max_energy: float
    energy_remaining_pct: float
    current_load: float
    target_load: float
    load_balance_status: str
    fatigue_level: float
    is_fatigued: bool
    health_score: float
    needs_recovery: bool
    active_alerts: List[str]
    timestamp: str
    
    def to_dict(self) -> Dict:
        return {
            "energy_level": round(self.energy_level, 2),
            "max_energy": self.max_energy,
            "energy_remaining_pct": round(self.energy_remaining_pct, 2),
            "current_load": round(self.current_load, 3),
            "target_load": round(self.target_load, 3),
            "load_balance_status": self.load_balance_status,
            "fatigue_level": round(self.fatigue_level, 3),
            "is_fatigued": self.is_fatigued,
            "health_score": round(self.health_score, 3),
            "needs_recovery": self.needs_recovery,
            "active_alerts": self.active_alerts,
            "timestamp": self.timestamp
        }
    
    def to_json(self) -> str:
        return json.dumps(self.to_dict(), indent=2, ensure_ascii=False)


class HomeostasisSystem:
    """
    完整的稳态调节系统
    
    整合所有组件，提供统一的稳态管理接口。
    
    核心职责:
    - 协调所有稳态组件
    - 提供统一的状态视图
    - 触发系统级恢复
    - 生成健康报告
    """
    
    def __init__(
        self,
        energy_manager: 'EnergyManager',
        regulator: 'HomeostaticRegulator',
        detector: 'FatigueDetector',
        controller: 'RecoveryController',
        max_load_threshold: float = 0.9,
        recovery_threshold: float = 0.8
    ):
        """
        初始化完整稳态系统
        
        Args:
            energy_manager: 能量管理器
            regulator: 稳态调节器
            detector: 疲劳检测器
            controller: 恢复控制器
            max_load_threshold: 最大负载阈值
            recovery_threshold: 恢复阈值
        """
        self.energy_manager = energy_manager
        self.regulator = regulator
        self.detector = detector
        self.controller = controller
        
        self.max_load_threshold = max_load_threshold
        self.recovery_threshold = recovery_threshold
        
        # 系统状态
        self.cycle_count = 0
        self.start_time = datetime.now()
        self.is_active = True
        
    def update_energy(self, amount: int) -> bool:
        """
        更新能量状态
        
        Args:
            amount: 能量变化量 (负值 = 消耗)
            
        Returns:
            bool: 是否成功
        """
        if amount < 0:
            return self.energy_manager.consume(-amount)
        else:
            self.energy_manager.recharge(amount)
            return True
            
    def update_load(self, load: float) -> None:
        """
        更新负载状态
        
        Args:
            load: 当前负载 (0-1)
        """
        # 获取调节建议
        adjustment = self.regulator.get_adjustment(
            current_load=load,
            performance_metrics={}
        )
        
        # 应用调节
        self.regulator.apply_adjustment(adjustment)
        
    def check_fatigue(
        self,
        current_metrics: Dict[str, float],
        historical_metrics: Optional[Dict[str, float]] = None
    ) -> 'FatigueState':
        """
        检查系统疲劳状态
        
        Args:
            current_metrics: 当前性能指标
            historical_metrics: 历史基准
            
        Returns:
            FatigueState: 疲劳状态
        """
        return self.detector.detect_fatigue(current_metrics, historical_metrics)
        
    def needs_recovery(self) -> bool:
        """Determine if recovery is needed"""
        # Check energy
        energy_status = self.energy_manager.get_status()
        if energy_status.available < self.energy_manager.max_energy * 0.1:
            return True
            
        # Check load
        balance_status = self.regulator.get_balance_status()
        if balance_status.current_load > self.max_load_threshold:
            return True
            
        # Check fatigue
        if self.detector.should_recover():
            return True
            
        # Check active recovery
        if self.controller.should_recover():
            return True
            
        return False
        
    def trigger_recovery(self, reason: str = "system_check") -> 'RecoverySession':
        """
        触发系统恢复
        
        Args:
            reason: 恢复原因
            
        Returns:
            RecoverySession: 恢复会话
        """
        current_state = {
            "energy": self.energy_manager.get_available(),
            "load": self.regulator.get_balance_status().current_load,
            "fatigue": self.detector.current_fatigue
        }
        
        return self.controller.start_recovery(reason, current_state)
        
    def get_status(self) -> HomeostasisStatus:
        """
        获取完整系统状态
        
        Returns:
            HomeostasisStatus: 系统稳态状态
        """
        energy_status = self.energy_manager.get_status()
        balance_status = self.regulator.get_balance_status()
        fatigue_status = self.detector.get_fatigue_status()
        recovery_status = self.controller.get_recovery_status()
        
        # 计算健康评分
        health_score = self._calculate_health_score(
            energy_status,
            balance_status,
            fatigue_status,
            recovery_status
        )
        
        # 生成警报
        alerts = self._generate_alerts(
            energy_status,
            balance_status,
            fatigue_status,
            recovery_status
        )
        
        return HomeostasisStatus(
            energy_level=energy_status.available,
            max_energy=self.energy_manager.max_energy,
            energy_remaining_pct=(energy_status.available / self.energy_manager.max_energy) * 100,
            current_load=balance_status.current_load,
            target_load=balance_status.target_load,
            load_balance_status="balanced" if balance_status.is_balanced else "imbalanced",
            fatigue_level=fatigue_status.get("current_fatigue", 0),
            is_fatigued=fatigue_status.get("is_fatigued", False),
            health_score=health_score,
            needs_recovery=self.needs_recovery(),
            active_alerts=alerts,
            timestamp=datetime.now().isoformat()
        )
        
    def get_efficiency_suggestions(self) -> List[Dict]:
        """
        获取效率优化建议
        
        Returns:
            List[Dict]: 建议列表
        """
        suggestions = []
        
        # 能量建议
        energy_suggestions = self.energy_manager.get_efficiency_suggestions()
        for s in energy_suggestions:
            suggestions.append({
                "source": "energy_manager",
                **s.to_dict()
            })
            
        # 负载平衡建议
        balance = self.regulator.get_balance_status()
        if balance.adjustment_needed:
            suggestions.append({
                "source": "homeostatic_regulator",
                "priority": "medium",
                "description": balance.recommendations[0] if balance.recommendations else "需要负载调节",
                "action": "adjust_load"
            })
            
        return suggestions
        
    def run_cycle(self, cycle_data: Optional[Dict] = None) -> Dict:
        """
        运行一个完整的稳态检查周期
        
        Args:
            cycle_data: 周期数据 (可选)
            
        Returns:
            Dict: 周期执行结果
        """
        self.cycle_count += 1
        
        result = {
            "cycle": self.cycle_count,
            "status": self.get_status().to_dict(),
            "actions_taken": [],
            "recommendations": []
        }
        
        # 检查是否需要恢复
        if self.needs_recovery():
            session = self.trigger_recovery()
            result["actions_taken"].append({
                "type": "recovery_started",
                "session_id": session.id,
                "reason": session.reason
            })
            
        # 获取效率建议
        suggestions = self.get_efficiency_suggestions()
        result["recommendations"] = suggestions
        
        return result
        
    def reset(self) -> None:
        """重置整个系统"""
        self.energy_manager.reset()
        self.regulator.reset()
        self.detector.reset()
        self.controller.reset()
        self.cycle_count = 0
        
    def get_full_stats(self) -> Dict:
        """
        获取完整统计信息
        
        Returns:
            Dict: 完整统计
        """
        return {
            "system": {
                "cycle_count": self.cycle_count,
                "is_active": self.is_active,
                "uptime_seconds": (datetime.now() - self.start_time).total_seconds()
            },
            "energy": self.energy_manager.get_stats(),
            "regulator": self.regulator.get_stats(),
            "detector": self.detector.get_stats(),
            "recovery": self.controller.get_stats()
        }
        
    def _calculate_health_score(
        self,
        energy: 'EnergyStatus',
        balance: 'BalanceStatus',
        fatigue: Dict,
        recovery: Dict
    ) -> float:
        """计算系统健康评分"""
        # 能量权重 30%
        energy_score = energy.available / self.energy_manager.max_energy
        
        # 负载平衡权重 25%
        balance_score = 1.0 - min(1.0, abs(balance.deviation) / 0.5)
        
        # 疲劳权重 25%
        fatigue_score = 1.0 - fatigue.get("current_fatigue", 0)
        
        # 恢复状态权重 20%
        if recovery.get("active_recovery"):
            recovery_score = 0.3
        else:
            recovery_score = 1.0
            
        # 加权平均
        health = (
            energy_score * 0.30 +
            balance_score * 0.25 +
            fatigue_score * 0.25 +
            recovery_score * 0.20
        )
        
        return max(0.0, min(1.0, health))
        
    def _generate_alerts(
        self,
        energy: 'EnergyStatus',
        balance: 'BalanceStatus',
        fatigue: Dict,
        recovery: Dict
    ) -> List[str]:
        """生成系统警报"""
        alerts = []
        
        # 能量警报
        if energy.available < self.energy_manager.max_energy * 0.2:
            alerts.append("能量不足警告")
        elif energy.available < self.energy_manager.max_energy * 0.1:
            alerts.append("能量严重不足 - 需要立即恢复")
            
        # 负载警报
        if balance.current_load > 0.9:
            alerts.append("系统负载过高")
        elif balance.current_load > 0.8:
            alerts.append("负载接近阈值")
            
        # 疲劳警报
        if fatigue.get("is_fatigued"):
            if fatigue.get("severity") in ["critical", "high"]:
                alerts.append("系统疲劳严重")
            else:
                alerts.append("系统出现疲劳迹象")
                
        # 恢复警报
        if recovery.get("active_recovery"):
            alerts.append("系统正在恢复中")
        if recovery.get("consecutive_recoveries", 0) >= 2:
            alerts.append("连续恢复事件")
            
        return alerts
