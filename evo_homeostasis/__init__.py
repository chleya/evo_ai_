"""
Evo-Homeostasis - Bio-Inspired Balance System

Energy management and homeostasis for autonomous Evo ecosystems.
"""

from evo_homeostasis.energy_manager import EnergyManager
from evo_homeostasis.homeostatic_regulator import HomeostaticRegulator
from evo_homeostasis.fatigue_detector import FatigueDetector
from evo_homeostasis.recovery_controller import RecoveryController
from evo_homeostasis.homeostasis_core import HomeostasisSystem

__version__ = "1.0.0"
__all__ = [
    "EnergyManager",
    "HomeostaticRegulator", 
    "FatigueDetector",
    "RecoveryController",
    "HomeostasisSystem",
    "create_homeostasis_system",
]

def create_homeostasis_system(
    energy_budget: int = 1000,
    max_load_threshold: float = 0.9,
    recovery_threshold: float = 0.8,
    target_load: float = 0.6,
    degradation_threshold: float = 0.2,
    recovery_timeout: int = 100,
    max_consecutive_recoveries: int = 3
) -> HomeostasisSystem:
    """
    创建完整的稳态调节系统。
    
    Args:
        energy_budget: 最大能量预算
        max_load_threshold: 最大负载阈值 (0-1)
        recovery_threshold: 触发恢复的阈值
        target_load: 目标负载水平
        degradation_threshold: 性能退化阈值
        recovery_timeout: 恢复超时时间
        max_consecutive_recoveries: 最大连续恢复次数
        
    Returns:
        HomeostasisSystem: 完整的稳态系统实例
    """
    # 初始化各组件
    energy_manager = EnergyManager(
        max_energy=energy_budget,
        efficiency_target=0.7,
        recharge_rate=energy_budget * 0.01
    )
    
    regulator = HomeostaticRegulator(
        target_load=target_load,
        load_tolerance=0.1,
        adjustment_rate=0.05
    )
    
    detector = FatigueDetector(
        degradation_threshold=degradation_threshold,
        consecutive_cycles=5,
        recovery_factor=0.1
    )
    
    controller = RecoveryController(
        recovery_timeout=recovery_timeout,
        max_consecutive_recoveries=max_consecutive_recoveries,
        graceful_degradation=True
    )
    
    return HomeostasisSystem(
        energy_manager=energy_manager,
        regulator=regulator,
        detector=detector,
        controller=controller,
        max_load_threshold=max_load_threshold,
        recovery_threshold=recovery_threshold
    )
