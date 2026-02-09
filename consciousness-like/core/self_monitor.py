"""
Self Monitor - 自我监控模块

功能:
1. 监控内部状态
2. 追踪认知过程
3. 检测异常和错误
4. 维护自我模型
"""

from typing import Any, Dict, List, Optional, Callable
from dataclasses import dataclass, field
from enum import Enum
import numpy as np
from datetime import datetime


class MonitorStatus(Enum):
    """监控状态"""
    ACTIVE = "active"
    IDLE = "idle"
    ERROR = "error"
    CALIBRATING = "calibrating"


class AnomalyType(Enum):
    """异常类型"""
    PERFORMANCE_DEGRADATION = "performance_degradation"
    INCONSISTENT_BEHAVIOR = "inconsistent_behavior"
    RESOURCE_OVERLOAD = "resource_overload"
    UNKNOWN_ERROR = "unknown_error"


@dataclass
class InternalState:
    """内部状态"""
    cpu_usage: float = 0.0
    memory_usage: float = 0.0
    attention_load: float = 0.0
    emotional_valence: float = 0.0
    arousal_level: float = 0.5


@dataclass
class Anomaly:
    """异常记录"""
    anomaly_type: AnomalyType
    severity: float  # [0, 1]
    description: str
    timestamp: float
    context: Dict


@dataclass
class SelfMonitorConfig:
    """自我监控配置"""
    sampling_rate: float = 1.0  # Hz
    anomaly_threshold: float = 0.7
    calibration_interval: float = 300.0  # 秒
    enable_self_calibration: bool = True


class SelfMonitor:
    """
    自我监控器
    
    功能:
    1. 持续监控内部状态
    2. 检测认知过程中的异常
    3. 维护自我模型的一致性
    4. 提供自我调节反馈
    """
    
    def __init__(self, config: SelfMonitorConfig = None):
        self.config = config or SelfMonitorConfig()
        self.status = MonitorStatus.IDLE
        self.current_state = InternalState()
        self.anomaly_history: List[Anomaly] = []
        self.state_history: List[InternalState] = []
        self.self_model_updates: List[Dict] = []
        
    def start_monitoring(self) -> None:
        """开始监控"""
        self.status = MonitorStatus.ACTIVE
        
    def stop_monitoring(self) -> None:
        """停止监控"""
        self.status = MonitorStatus.IDLE
        
    def sample_state(self) -> InternalState:
        """采样当前状态"""
        # 模拟状态采样
        state = InternalState(
            cpu_usage=np.random.beta(2, 3),
            memory_usage=np.random.beta(2, 3),
            attention_load=np.random.beta(2, 3),
            emotional_valence=np.random.uniform(-1, 1),
            arousal_level=np.random.beta(2, 2)
        )
        
        self.current_state = state
        self.state_history.append(state)
        
        # 限制历史长度
        if len(self.state_history) > 1000:
            self.state_history = self.state_history[-1000:]
            
        return state
    
    def detect_anomaly(self, state: InternalState = None) -> Optional[Anomaly]:
        """
        检测异常
        
        Args:
            state: 要检测的状态，如果为None则使用当前状态
            
        Returns:
            检测到的异常，如果无异常则返回None
        """
        state = state or self.current_state
        
        # 检测资源过载
        if (state.cpu_usage > 0.9 or 
            state.memory_usage > 0.9 or 
            state.attention_load > 0.95):
            return Anomaly(
                anomaly_type=AnomalyType.RESOURCE_OVERLOAD,
                severity=min(state.cpu_usage, state.memory_usage, state.attention_load),
                description="资源使用率过高",
                timestamp=datetime.now().timestamp(),
                context={'state': state.__dict__}
            )
            
        # 检测性能下降 (通过比较历史平均)
        if len(self.state_history) > 10:
            avg_cpu = np.mean([s.cpu_usage for s in self.state_history[-10:]])
            if state.cpu_usage > avg_cpu * 1.5:
                return Anomaly(
                    anomaly_type=AnomalyType.PERFORMANCE_DEGRADATION,
                    severity=min((state.cpu_usage - avg_cpu) / avg_cpu, 1.0),
                    description="CPU使用率异常升高",
                    timestamp=datetime.now().timestamp(),
                    context={'current': state.cpu_usage, 'average': avg_cpu}
                )
                
        return None
    
    def update_self_model(self, updates: Dict) -> None:
        """更新自我模型"""
        self.self_model_updates.append({
            'updates': updates,
            'timestamp': datetime.now().timestamp()
        })
        
    def get_monitoring_report(self) -> Dict:
        """获取监控报告"""
        recent_states = self.state_history[-100:] if self.state_history else []
        
        return {
            'status': self.status.value,
            'current_state': self.current_state.__dict__,
            'state_count': len(self.state_history),
            'anomaly_count': len(self.anomaly_history),
            'recent_anomalies': [a.__dict__ for a in self.anomaly_history[-5:]],
            'avg_cpu_usage': np.mean([s.cpu_usage for s in recent_states]) if recent_states else 0,
            'avg_memory_usage': np.mean([s.memory_usage for s in recent_states]) if recent_states else 0,
            'model_updates': len(self.self_model_updates)
        }
    
    def calibrate(self) -> None:
        """校准监控系统"""
        self.status = MonitorStatus.CALIBRATING
        # 模拟校准过程
        self.status = MonitorStatus.ACTIVE


# 便利函数
def create_self_monitor(config: SelfMonitorConfig = None) -> SelfMonitor:
    """创建自我监控器实例"""
    return SelfMonitor(config=config)
