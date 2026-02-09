"""
MetaObserver: Monitor system-level behavior patterns
"""

from dataclasses import dataclass, field
from typing import Dict, List, Any, Optional
from datetime import datetime
from collections import deque
import json


@dataclass
class SystemMetrics:
    """System-level metrics snapshot."""
    timestamp: datetime
    component: str
    metric_name: str
    value: float
    unit: str = "ratio"
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class BehaviorPattern:
    """Detected behavior pattern."""
    pattern_id: str
    pattern_type: str
    frequency: float
    average_value: float
    trend: str  # increasing, decreasing, stable
    confidence: float
    first_seen: datetime
    last_seen: datetime


class MetaObserver:
    """
    Monitor system-level behavior patterns across Evo components.
    
    Responsibilities:
    - Collect metrics from all Evo components
    - Detect recurring patterns
    - Track trends and anomalies
    - Provide real-time system visibility
    """
    
    def __init__(
        self,
        observation_window: int = 100,
        metric_interval: int = 10
    ):
        self.observation_window = observation_window
        self.metric_interval = metric_interval
        self.metrics_history: deque = deque(maxlen=observation_window)
        self.behavior_patterns: Dict[str, BehaviorPattern] = {}
        self.component_metrics: Dict[str, Dict[str, List[float]]] = {}
        self.cycle_count = 0
        
    def record_metric(
        self,
        component: str,
        metric_name: str,
        value: float,
        unit: str = "ratio",
        metadata: Dict[str, Any] = None
    ):
        """Record a single metric from a component."""
        metric = SystemMetrics(
            timestamp=datetime.now(),
            component=component,
            metric_name=metric_name,
            value=value,
            unit=unit,
            metadata=metadata or {}
        )
        self.metrics_history.append(metric)
        
        # Track per-component metrics
        if component not in self.component_metrics:
            self.component_metrics[component] = {}
        if metric_name not in self.component_metrics[component]:
            self.component_metrics[component][metric_name] = []
        self.component_metrics[component][metric_name].append(value)
        
        # Update behavior patterns
        self._update_patterns(component, metric_name, value)
        
    def _update_patterns(
        self,
        component: str,
        metric_name: str,
        value: float
    ) -> None:
        """Update behavior patterns based on new metric value.
        
        Args:
            component: The Evo component name
            metric_name: Name of the metric being tracked
            value: The new metric value
        """
        """Update behavior patterns based on new metric."""
        pattern_key = f"{component}:{metric_name}"
        
        if pattern_key in self.behavior_patterns:
            pattern = self.behavior_patterns[pattern_key]
            pattern.last_seen = datetime.now()
            pattern.average_value = (
                pattern.average_value * 0.7 + value * 0.3
            )
            pattern.frequency = min(1.0, pattern.frequency + 0.05)
            
            # Calculate trend
            history = self.component_metrics[component].get(metric_name, [])
            if len(history) >= 5:
                recent_avg = sum(history[-5:]) / 5
                older_avg = sum(history[-10:-5]) / 5 if len(history) >= 10 else recent_avg
                if recent_avg > older_avg * 1.1:
                    pattern.trend = "increasing"
                elif recent_avg < older_avg * 0.9:
                    pattern.trend = "decreasing"
                else:
                    pattern.trend = "stable"
                    
        else:
            pattern = BehaviorPattern(
                pattern_id=pattern_key,
                pattern_type=f"{component}_{metric_name}",
                frequency=0.3,
                average_value=value,
                trend="stable",
                confidence=0.5,
                first_seen=datetime.now(),
                last_seen=datetime.now()
            )
            self.behavior_patterns[pattern_key] = pattern
            
    def get_component_status(self, component: str) -> Dict[str, Any]:
        """Get current status of a component.
        
        Args:
            component: The component name to check
            
        Returns:
            Dictionary containing status and metrics information
        """
        if component not in self.component_metrics:
            return {"status": "unknown", "metrics": {}}
            
        metrics = self.component_metrics[component]
        status = {"status": "healthy", "metrics": {}}
        
        for metric_name, values in metrics.items():
            if not values:
                status["metrics"][metric_name] = {
                    "average": 0.0,
                    "latest": 0.0,
                    "min": 0.0,
                    "max": 0.0,
                    "count": 0
                }
                continue
                
            recent_values = values[-10:]
            avg = sum(recent_values) / len(recent_values)
            latest = recent_values[-1]
            
            status["metrics"][metric_name] = {
                "average": avg,
                "latest": latest,
                "min": min(recent_values),
                "max": max(recent_values),
                "count": len(values)
            }
            
        return status
        
    def get_all_patterns(self) -> List[BehaviorPattern]:
        """Get all detected behavior patterns."""
        return list(self.behavior_patterns.values())
        
    def get_summary(self) -> Dict[str, Any]:
        """Get summary of system observations."""
        return {
            "total_metrics_recorded": len(self.metrics_history),
            "unique_patterns": len(self.behavior_patterns),
            "components_tracked": list(self.component_metrics.keys()),
            "cycle_count": self.cycle_count,
            "patterns": [
                {
                    "id": p.pattern_id,
                    "type": p.pattern_type,
                    "trend": p.trend,
                    "confidence": p.confidence
                }
                for p in self.behavior_patterns.values()
            ]
        }
