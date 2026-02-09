"""
ImprovementAnalyzer: Identify improvement opportunities across components
"""

from dataclasses import dataclass
from typing import Dict, List, Any, Optional
from enum import Enum


class BottleneckType(Enum):
    """Types of system bottlenecks."""
    COMPUTATION = "computation"
    MEMORY = "memory"
    COMMUNICATION = "communication"
    LEARNING = "learning"
    ENERGY = "energy"
    ORCHESTRATION = "orchestration"


@dataclass
class Bottleneck:
    """Detected system bottleneck."""
    bottleneck_id: str
    component: str
    bottleneck_type: BottleneckType
    severity: float  # 0-1, higher = more severe
    description: str
    evidence: Dict[str, Any]
    suggested_actions: List[str]


@dataclass
class ImprovementOpportunity:
    """Identified improvement opportunity."""
    opportunity_id: str
    category: str
    potential_impact: float  # 0-1, expected improvement
    effort: str  # low, medium, high
    component: str
    description: str
    prerequisites: List[str]


class ImprovementAnalyzer:
    """
    Identify improvement opportunities across Evo components.
    
    Responsibilities:
    - Analyze performance data for bottlenecks
    - Prioritize improvements by impact/effort
    - Generate actionable recommendations
    """
    
    def __init__(
        self,
        improvement_threshold: float = 0.1,
        bottleneck_sensitivity: float = 0.3
    ):
        self.improvement_threshold = improvement_threshold
        self.bottleneck_sensitivity = bottleneck_sensitivity
        self.bottleneck_history: List[Bottleneck] = []
        self.improvement_history: List[ImprovementOpportunity] = []
        self.component_scores: Dict[str, float] = {}
        
    def analyze_component(
        self,
        component_name: str,
        metrics: Dict[str, Any]
    ) -> List[Bottleneck]:
        """Analyze a component for bottlenecks.
        
        Args:
            component_name: Name of the component to analyze
            metrics: Dictionary of performance metrics
            
        Returns:
            List of detected bottlenecks
        """
        """Analyze a component for bottlenecks."""
        bottlenecks = []
        
        # Check for common bottleneck patterns
        if "success_rate" in metrics:
            rate = metrics["success_rate"]
            if rate < 0.5:
                bottlenecks.append(Bottleneck(
                    bottleneck_id=f"{component_name}_low_success",
                    component=component_name,
                    bottleneck_type=BottleneckType.LEARNING,
                    severity=(0.5 - rate) * 2,
                    description=f"Low success rate: {rate:.1%}",
                    evidence={"success_rate": rate},
                    suggested_actions=[
                        "Review recent failures for patterns",
                        "Adjust evolution parameters",
                        "Increase exploration rate"
                    ]
                ))
                
        if "latency" in metrics:
            latency = metrics["latency"]
            if latency > 100:  # >100ms considered high
                bottlenecks.append(Bottleneck(
                    bottleneck_id=f"{component_name}_high_latency",
                    component=component_name,
                    bottleneck_type=BottleneckType.COMPUTATION,
                    severity=min(1.0, (latency - 100) / 400),
                    description=f"High latency: {latency:.1f}ms",
                    evidence={"latency": latency},
                    suggested_actions=[
                        "Profile computation steps",
                        "Cache frequent results",
                        "Parallelize independent operations"
                    ]
                ))
                
        if "memory_usage" in metrics:
            memory = metrics["memory_usage"]
            if memory > 0.8:  # >80% memory usage
                bottlenecks.append(Bottleneck(
                    bottleneck_id=f"{component_name}_memory_pressure",
                    component=component_name,
                    bottleneck_type=BottleneckType.MEMORY,
                    severity=(memory - 0.8) * 5,
                    description=f"High memory usage: {memory:.1%}",
                    evidence={"memory_usage": memory},
                    suggested_actions=[
                        "Reduce pattern storage size",
                        "Compress historical data",
                        "Implement memory-efficient algorithms"
                    ]
                ))
                
        if "energy_consumption" in metrics:
            energy = metrics["energy_consumption"]
            if energy > 0.7:
                bottlenecks.append(Bottleneck(
                    bottleneck_id=f"{component_name}_energy_drain",
                    component=component_name,
                    bottleneck_type=BottleneckType.ENERGY,
                    severity=(energy - 0.7) * 3.33,
                    description=f"High energy consumption: {energy:.1%}",
                    evidence={"energy_consumption": energy},
                    suggested_actions=[
                        "Implement energy-efficient patterns",
                        "Reduce unnecessary computations",
                        "Add rest periods"
                    ]
                ))
                
        self.bottleneck_history.extend(bottlenecks)
        return bottlenecks
        
    def identify_improvements(
        self,
        bottlenecks: List[Bottleneck],
        performance_data: Dict[str, Any]
    ) -> List[ImprovementOpportunity]:
        """Identify improvement opportunities from bottlenecks.
        
        Args:
            bottlenecks: List of detected bottlenecks
            performance_data: Historical performance data
            
        Returns:
            List of identified improvement opportunities
        """
        """Identify improvement opportunities from bottlenecks."""
        improvements = []
        
        for bottleneck in bottlenecks:
            if bottleneck.severity < self.bottleneck_sensitivity:
                continue
                
            if bottleneck.bottleneck_type == BottleneckType.LEARNING:
                improvements.append(ImprovementOpportunity(
                    opportunity_id=f"improve_{bottleneck.component}_learning",
                    category="learning",
                    potential_impact=bottleneck.severity,
                    effort="medium",
                    component=bottleneck.component,
                    description=f"Improve learning efficiency in {bottleneck.component}",
                    prerequisites=["Analyze failure patterns", "Collect more training data"]
                ))
                
            elif bottleneck.bottleneck_type == BottleneckType.COMPUTATION:
                improvements.append(ImprovementOpportunity(
                    opportunity_id=f"optimize_{bottleneck.component}_computation",
                    category="performance",
                    potential_impact=bottleneck.severity * 0.8,
                    effort="low",
                    component=bottleneck.component,
                    description=f"Optimize computation in {bottleneck.component}",
                    prerequisites=["Profile critical paths", "Identify optimization targets"]
                ))
                
            elif bottleneck.bottleneck_type == BottleneckType.MEMORY:
                improvements.append(ImprovementOpportunity(
                    opportunity_id=f"reduce_{bottleneck.component}_memory",
                    category="memory",
                    potential_impact=bottleneck.severity * 0.6,
                    effort="medium",
                    component=bottleneck.component,
                    description=f"Reduce memory footprint in {bottleneck.component}",
                    prerequisites=["Analyze memory usage patterns", "Identify large objects"]
                ))
                
        self.improvement_history.extend(improvements)
        return improvements
        
    def prioritize_improvements(
        self,
        improvements: List[ImprovementOpportunity]
    ) -> List[ImprovementOpportunity]:
        """Prioritize improvements by impact/effort ratio.
        
        Args:
            improvements: List of improvement opportunities
            
        Returns:
            Sorted list of improvements by priority score
        """
        # Score = impact / effort_score
        effort_scores = {"low": 1, "medium": 2, "high": 3}
        
        scored = [
            (imp, imp.potential_impact / effort_scores[imp.effort])
            for imp in improvements
        ]
        scored.sort(key=lambda x: x[1], reverse=True)
        
        return [imp for imp, _ in scored]
        
    def get_bottleneck_summary(self) -> Dict[str, Any]:
        """Get summary of detected bottlenecks."""
        by_type = {}
        by_component = {}
        
        for b in self.bottleneck_history:
            # By type
            if b.bottleneck_type.value not in by_type:
                by_type[b.bottleneck_type.value] = []
            by_type[b.bottleneck_type.value].append({
                "id": b.bottleneck_id,
                "severity": b.severity,
                "component": b.component
            })
            
            # By component
            if b.component not in by_component:
                by_component[b.component] = []
            by_component[b.component].append({
                "id": b.bottleneck_id,
                "type": b.bottleneck_type.value,
                "severity": b.severity
            })
            
        return {
            "total_bottlenecks": len(self.bottleneck_history),
            "by_type": by_type,
            "by_component": by_component,
            "active_count": len([
                b for b in self.bottleneck_history
                if b.severity > self.bottleneck_sensitivity
            ])
        }
