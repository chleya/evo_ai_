"""
Fatigue Detector - Detect performance degradation

Part of Evo-Homeostasis bio-inspired balance system.
"""

from dataclasses import dataclass
from typing import Dict, List, Optional, Tuple
from datetime import datetime
import math


@dataclass
class FatigueState:
    """疲劳状态报告"""
    level: float  # 疲劳等级 (0-1)
    is_fatigued: bool
    trend: str  # increasing, stable, decreasing
    recommendations: List[str]
    affected_areas: List[str]
    severity: str  # low, medium, high, critical
    
    def to_dict(self) -> Dict:
        return {
            "level": round(self.level, 3),
            "is_fatigued": self.is_fatigued,
            "trend": self.trend,
            "recommendations": self.recommendations,
            "affected_areas": self.affected_areas,
            "severity": self.severity
        }


@dataclass
class DegradationMetrics:
    """性能退化指标"""
    latency_increase: float
    error_rate_increase: float
    throughput_decrease: float
    resource_usage_increase: float
    overall_score: float
    
    def to_dict(self) -> Dict:
        return {
            "latency_increase": round(self.latency_increase, 3),
            "error_rate_increase": round(self.error_rate_increase, 3),
            "throughput_decrease": round(self.throughput_decrease, 3),
            "resource_usage_increase": round(self.resource_usage_increase, 3),
            "overall_score": round(self.overall_score, 3)
        }


class FatigueDetector:
    """
    疲劳检测器 - 检测系统性能退化
    
    核心职责:
    - 监控系统性能指标
    - 与历史基线比较
    - 检测性能退化
    - 提供恢复建议
    """
    
    def __init__(
        self,
        degradation_threshold: float = 0.2,
        consecutive_cycles: int = 5,
        recovery_factor: float = 0.1,
        baseline_window: int = 20
    ):
        """
        初始化疲劳检测器
        
        Args:
            degradation_threshold: 退化阈值 (0-1)
            consecutive_cycles: 连续退化检测周期数
            recovery_factor: 恢复因子
            baseline_window: 基线历史窗口大小
        """
        self.degradation_threshold = degradation_threshold
        self.consecutive_cycles = consecutive_cycles
        self.recovery_factor = recovery_factor
        self.baseline_window = baseline_window
        
        # 性能历史
        self.performance_history: List[Dict] = []
        self.degradation_sequence: int = 0
        self.recovery_sequence: int = 0
        
        # 疲劳状态
        self.current_fatigue = 0.0
        self.fatigue_history: List[float] = []
        
    def detect_fatigue(
        self,
        current_metrics: Dict[str, float],
        historical_metrics: Optional[Dict[str, float]] = None
    ) -> FatigueState:
        """
        检测系统疲劳状态
        
        Args:
            current_metrics: 当前性能指标
                - latency: 延迟 (ms)
                - error_rate: 错误率 (0-1)
                - throughput: 吞吐量
                - memory_usage: 内存使用率 (0-1)
                - cpu_usage: CPU使用率 (0-1)
            historical_metrics: 历史基准指标
            
        Returns:
            FatigueState: 疲劳状态报告
        """
        # 记录当前指标
        self.performance_history.append(current_metrics.copy())
        if len(self.performance_history) > self.baseline_window:
            self.performance_history.pop(0)
            
        # 计算退化指标
        degradation = self._calculate_degradation(
            current_metrics,
            historical_metrics
        )
        
        # 更新疲劳水平
        self._update_fatigue(degradation)
        
        # 生成建议
        recommendations = self._generate_recommendations(degradation)
        
        # 确定影响区域
        affected_areas = self._identify_affected_areas(current_metrics, degradation)
        
        # Determine severity
        severity = self._determine_severity(degradation.overall_score)
        
        return FatigueState(
            level=self.current_fatigue,
            is_fatigued=self.current_fatigue >= self.degradation_threshold,
            trend=self._get_trend(),
            recommendations=recommendations,
            affected_areas=affected_areas,
            severity=severity
        )
        
    def record_recovery_start(self) -> None:
        """记录恢复开始"""
        self.recovery_sequence += 1
        self.degradation_sequence = 0
        
    def should_recover(self) -> bool:
        """Determine if recovery state should be entered"""
        return (
            self.current_fatigue >= self.degradation_threshold or
            self.degradation_sequence >= self.consecutive_cycles
        )
        
    def reset(self) -> None:
        """Reset detector state"""
        self.performance_history.clear()
        self.fatigue_history.clear()
        self.degradation_sequence = 0
        self.recovery_sequence = 0
        self.current_fatigue = 0.0
        
    def get_fatigue_status(self) -> Dict:
        """Get fatigue status"""
        return {
            "current_fatigue": self.current_fatigue,
            "is_fatigued": self.current_fatigue >= self.degradation_threshold,
            "degradation_sequence": self.degradation_sequence,
            "recovery_sequence": self.recovery_sequence,
            "threshold": self.degradation_threshold
        }
        
    def _calculate_degradation(
        self,
        current: Dict[str, float],
        historical: Optional[Dict[str, float]]
    ) -> DegradationMetrics:
        """Calculate performance degradation metrics"""
        # Use historical average as baseline
        if historical is None:
            historical = self._calculate_baseline()
            
        # Calculate each degradation
        latency_increase = self._calculate_increase(
            current.get('latency', 100),
            historical.get('latency', 100)
        )
        
        error_rate_increase = self._calculate_increase(
            current.get('error_rate', 0.01),
            historical.get('error_rate', 0.01)
        )
        
        throughput_decrease = self._calculate_decrease(
            current.get('throughput', 100),
            historical.get('throughput', 100)
        )
        
        resource_increase = self._calculate_increase(
            current.get('memory_usage', 0.5),
            historical.get('memory_usage', 0.5)
        )
        
        # Composite score
        overall = (
            latency_increase * 0.3 +
            error_rate_increase * 0.35 +
            throughput_decrease * 0.2 +
            resource_increase * 0.15
        )
        
        return DegradationMetrics(
            latency_increase=latency_increase,
            error_rate_increase=error_rate_increase,
            throughput_decrease=throughput_decrease,
            resource_usage_increase=resource_increase,
            overall_score=overall
        )
        
    def _update_fatigue(self, degradation: DegradationMetrics) -> None:
        """Update current fatigue level"""
        # Fatigue is primarily caused by performance degradation
        fatigue_increase = degradation.overall_score * self.recovery_factor
        
        # Detect degradation trend
        if degradation.overall_score > self.degradation_threshold:
            self.degradation_sequence += 1
            self.current_fatigue = min(1.0, self.current_fatigue + fatigue_increase)
        else:
            # Recovering
            self.recovery_sequence += 1
            self.current_fatigue = max(0.0, self.current_fatigue - fatigue_increase * 0.5)
            
        # Cap fatigue based on immediate degradation
        if degradation.overall_score > 0.5:
            self.current_fatigue = max(self.current_fatigue, 0.3)
        elif degradation.overall_score > 0.3:
            self.current_fatigue = max(self.current_fatigue, 0.2)
            
        # Record fatigue history
        self.fatigue_history.append(self.current_fatigue)
        if len(self.fatigue_history) > 50:
            self.fatigue_history.pop(0)
            
    def _calculate_baseline(self) -> Dict[str, float]:
        """Calculate historical baseline"""
        if not self.performance_history:
            return {
                'latency': 100,
                'error_rate': 0.01,
                'throughput': 100,
                'memory_usage': 0.5
            }
            
        # Use average of recent metrics
        recent = self.performance_history[-min(10, len(self.performance_history)):]
        
        return {
            'latency': sum(p.get('latency', 100) for p in recent) / len(recent),
            'error_rate': sum(p.get('error_rate', 0.01) for p in recent) / len(recent),
            'throughput': sum(p.get('throughput', 100) for p in recent) / len(recent),
            'memory_usage': sum(p.get('memory_usage', 0.5) for p in recent) / len(recent)
        }
        
    def _calculate_increase(self, current: float, baseline: float) -> float:
        """Calculate increase ratio"""
        if baseline == 0:
            return 0.0
        return max(0.0, (current - baseline) / baseline)
        
    def _calculate_decrease(self, current: float, baseline: float) -> float:
        """Calculate decrease ratio"""
        if baseline == 0:
            return 0.0
        return max(0.0, (baseline - current) / baseline)
        
    def _generate_recommendations(self, degradation: DegradationMetrics) -> List[str]:
        """Generate recovery recommendations"""
        recommendations = []
        
        if degradation.latency_increase > 0.3:
            recommendations.append("Optimize processing to reduce latency")
            recommendations.append("Consider increasing parallel processing capacity")
            
        if degradation.error_rate_increase > 0.2:
            recommendations.append("Check and fix error sources")
            recommendations.append("Add error handling and retry mechanisms")
            
        if degradation.throughput_decrease > 0.2:
            recommendations.append("Optimize resource allocation")
            recommendations.append("Consider scaling or load balancing")
            
        if degradation.resource_usage_increase > 0.3:
            recommendations.append("Clean up and release unnecessary resources")
            recommendations.append("Optimize memory usage")
            
        if degradation.overall_score > 0.4:
            recommendations.append("Enter recovery mode recommended")
            
        if not recommendations:
            recommendations.append("System running normally, no special action needed")
            
        return recommendations
        
    def _identify_affected_areas(
        self,
        current: Dict,
        degradation: DegradationMetrics
    ) -> List[str]:
        """Identify affected areas"""
        areas = []
        
        if degradation.latency_increase > 0.2:
            areas.append("Response Time")
            
        if degradation.error_rate_increase > 0.15:
            areas.append("Stability")
            
        if degradation.throughput_decrease > 0.15:
            areas.append("Throughput")
            
        if degradation.resource_usage_increase > 0.2:
            areas.append("Resource Utilization")
            
        if current.get('memory_usage', 0) > 0.9:
            areas.append("Memory Pressure")
            
        if current.get('cpu_usage', 0) > 0.9:
            areas.append("CPU Pressure")
            
        return areas if areas else ["No significant impact"]
        
    def _determine_severity(self, score: float) -> str:
        """Determine severity level"""
        if score >= 0.7:
            return "critical"
        elif score >= 0.5:
            return "high"
        elif score >= 0.3:
            return "medium"
        else:
            return "low"
            
    def _get_trend(self) -> str:
        """Get fatigue trend"""
        if len(self.fatigue_history) < 3:
            return "stable"
            
        recent = self.fatigue_history[-5:]
        first, last = recent[0], recent[-1]
        
        if last > first * 1.2:
            return "increasing"
        elif last < first * 0.8:
            return "decreasing"
        else:
            return "stable"
            
    def get_stats(self) -> Dict:
        """Get statistics"""
        return {
            "current_fatigue": self.current_fatigue,
            "degradation_sequence": self.degradation_sequence,
            "recovery_sequence": self.recovery_sequence,
            "is_fatigued": self.current_fatigue >= self.degradation_threshold,
            "trend": self._get_trend(),
            "severity": self._determine_severity(self.current_fatigue),
            "consecutive_degradation": self.degradation_sequence
        }
