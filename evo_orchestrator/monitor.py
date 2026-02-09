"""
Status Monitor (状态监控)

监控和报告系统状态。
"""

from typing import Dict, List, Optional, Any
from dataclasses import dataclass, field
from enum import Enum
import time
import threading
from collections import deque
import sys
sys.path.append('../..')


class AlertLevel(Enum):
    """告警级别"""
    INFO = "info"
    WARNING = "warning"
    ERROR = "error"
    CRITICAL = "critical"


@dataclass
class Alert:
    """告警"""
    alert_id: str
    level: AlertLevel
    message: str
    source: str
    timestamp: float
    resolved: bool = False
    
    def __init__(self,
                 level: AlertLevel,
                 message: str,
                 source: str):
        self.alert_id = f"alert_{int(time.time())}_{id(self)}"
        self.level = level
        self.message = message
        self.source = source
        self.timestamp = time.time()
        self.resolved = False


@dataclass
class MetricsSnapshot:
    """指标快照"""
    timestamp: float
    metrics: Dict[str, float]
    labels: Dict[str, str] = field(default_factory=dict)


class StatusMonitor:
    """
    状态监控器
    
    监控和报告系统状态和性能指标。
    
    特点：
    - 实时监控
    - 告警管理
    - 指标收集
    """
    
    def __init__(self,
                 check_interval: float = 1.0,
                 history_size: int = 1000,
                 alert_threshold: Dict[str, tuple] = None):
        """
        初始化监控器
        
        Args:
            check_interval: 检查间隔
            history_size: 历史记录大小
            alert_threshold: 告警阈值
        """
        self.check_interval = check_interval
        self.history_size = history_size
        self.alert_threshold = alert_threshold or {}
        
        self.metrics_history: Dict[str, deque] = {}
        self.alerts: List[Alert] = []
        self.active_monitors: Dict[str, Any] = {}
        self.status_history: List[Dict] = []
        
        self._running = False
        self._monitor_thread = None
    
    def start(self):
        """启动监控"""
        self._running = True
        self._monitor_thread = threading.Thread(target=self._monitor_loop)
        self._monitor_thread.start()
    
    def stop(self):
        """停止监控"""
        self._running = False
        if self._monitor_thread:
            self._monitor_thread.join()
    
    def _monitor_loop(self):
        """监控循环"""
        while self._running:
            self._collect_metrics()
            self._check_thresholds()
            time.sleep(self.check_interval)
    
    def _collect_metrics(self):
        """收集指标"""
        for monitor_name, monitor_func in self.active_monitors.items():
            try:
                metrics = monitor_func()
                
                if monitor_name not in self.metrics_history:
                    self.metrics_history[monitor_name] = deque(maxlen=self.history_size)
                
                self.metrics_history[monitor_name].append(MetricsSnapshot(
                    timestamp=time.time(),
                    metrics=metrics
                ))
            except Exception:
                pass
    
    def _check_thresholds(self):
        """检查阈值"""
        for metric_name, (threshold, level) in self.alert_threshold.items():
            for monitor_name, history in self.metrics_history.items():
                if not history:
                    continue
                
                latest = history[-1]
                if metric_name in latest.metrics:
                    value = latest.metrics[metric_name]
                    
                    if self._check_threshold(value, threshold):
                        self._create_alert(
                            level or AlertLevel.WARNING,
                            f"{metric_name} = {value} (threshold: {threshold})",
                            monitor_name
                        )
    
    def _check_threshold(self, value: float, threshold: tuple) -> bool:
        """检查阈值"""
        op, threshold_value = threshold
        if op == '>':
            return value > threshold_value
        elif op == '<':
            return value < threshold_value
        elif op == '>=':
            return value >= threshold_value
        elif op == '<=':
            return value <= threshold_value
        elif op == '==':
            return value == threshold_value
        return False
    
    def register_monitor(self, name: str, monitor_func: callable):
        """注册监控器"""
        self.active_monitors[name] = monitor_func
        self.metrics_history[name] = deque(maxlen=self.history_size)
    
    def _create_alert(self,
                      level: AlertLevel,
                      message: str,
                      source: str):
        """创建告警"""
        # 避免重复告警
        for alert in self.alerts:
            if not alert.resolved and alert.source == source and alert.message == message:
                return
        
        alert = Alert(level, message, source)
        self.alerts.append(alert)
        
        # 限制告警数量
        if len(self.alerts) > 100:
            self.alerts = self.alerts[-100:]
    
    def resolve_alert(self, alert_id: str):
        """解决告警"""
        for alert in self.alerts:
            if alert.alert_id == alert_id:
                alert.resolved = True
    
    def get_metrics(self,
                    monitor_name: str,
                    duration: Optional[float] = None) -> List[MetricsSnapshot]:
        """获取指标历史"""
        if monitor_name not in self.metrics_history:
            return []
        
        history = list(self.metrics_history[monitor_name])
        
        if duration:
            cutoff = time.time() - duration
            history = [m for m in history if m.timestamp > cutoff]
        
        return history
    
    def get_status(self) -> Dict:
        """获取状态"""
        return {
            'running': self._running,
            'active_monitors': len(self.active_monitors),
            'alerts_active': sum(1 for a in self.alerts if not a.resolved),
            'alerts_critical': sum(1 for a in self.alerts 
                                  if a.level == AlertLevel.CRITICAL and not a.resolved),
            'metrics_collected': len(self.metrics_history)
        }
    
    def get_info(self) -> dict:
        return {
            'name': 'StatusMonitor',
            'check_interval': self.check_interval,
            'active_monitors': len(self.active_monitors),
            'active_alerts': sum(1 for a in self.alerts if not a.resolved),
            'description': '状态监控器，监控系统状态和性能'
        }


class PerformanceMonitor(StatusMonitor):
    """性能监控器"""
    
    def __init__(self):
        super().__init__()
        self.cpu_history = deque(maxlen=100)
        self.memory_history = deque(maxlen=100)
    
    def register_performance_monitor(self):
        """注册性能监控"""
        import psutil
        
        def get_performance():
            return {
                'cpu_percent': psutil.cpu_percent(),
                'memory_percent': psutil.virtual_memory().percent,
                'disk_usage': psutil.disk_usage('/').percent
            }
        
        self.register_monitor('performance', get_performance)
    
    def get_performance_stats(self) -> Dict:
        """获取性能统计"""
        cpu = [m.metrics.get('cpu_percent', 0) for m in self.get_metrics('performance')]
        memory = [m.metrics.get('memory_percent', 0) for m in self.get_metrics('performance')]
        
        return {
            'cpu_mean': sum(cpu) / len(cpu) if cpu else 0,
            'cpu_max': max(cpu) if cpu else 0,
            'memory_mean': sum(memory) / len(memory) if memory else 0,
            'memory_max': max(memory) if memory else 0
        }
    
    def get_info(self) -> dict:
        info = super().get_info()
        info['type'] = 'performance'
        return info


class HealthMonitor(StatusMonitor):
    """健康监控器"""
    
    def __init__(self):
        super().__init__()
        self.components: Dict[str, Dict] = {}
    
    def register_component(self,
                           name: str,
                           health_check: callable,
                           critical: bool = False):
        """注册组件"""
        self.components[name] = {
            'health_check': health_check,
            'critical': critical,
            'status': 'unknown',
            'last_check': 0
        }
    
    def _check_component_health(self, name: str) -> bool:
        """检查组件健康"""
        if name not in self.components:
            return False
        
        component = self.components[name]
        try:
            healthy = component['health_check']()
            component['status'] = 'healthy' if healthy else 'unhealthy'
            component['last_check'] = time.time()
            return healthy
        except Exception:
            component['status'] = 'error'
            component['last_check'] = time.time()
            return False
    
    def check_all(self) -> Dict:
        """检查所有组件"""
        results = {}
        
        for name in self.components:
            healthy = self._check_component_health(name)
            results[name] = {
                'healthy': healthy,
                'status': self.components[name]['status'],
                'critical': self.components[name]['critical']
            }
        
        # 如果有严重组件不健康，创建告警
        for name, result in results.items():
            if not result['healthy'] and result['critical']:
                self._create_alert(
                    AlertLevel.CRITICAL,
                    f"Critical component {name} is unhealthy",
                    'health_monitor'
                )
        
        return results
    
    def get_health_status(self) -> Dict:
        """获取健康状态"""
        results = self.check_all()
        
        all_healthy = all(r['healthy'] for r in results.values())
        
        return {
            'healthy': all_healthy,
            'components': results,
            'healthy_count': sum(1 for r in results.values() if r['healthy']),
            'total_count': len(results)
        }
    
    def get_info(self) -> dict:
        info = super().get_info()
        info['type'] = 'health'
        info['components_registered'] = len(self.components)
        return info
