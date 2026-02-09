"""
StrategyAdvisor: Recommend evolution priorities based on bottlenecks
"""

from typing import Dict, List, Any, Optional
from dataclasses import dataclass
from .analyzer import ImprovementAnalyzer, ImprovementOpportunity, Bottleneck


@dataclass
class StrategicRecommendation:
    """Strategic recommendation for system improvement."""
    recommendation_id: str
    priority: int  # 1 = highest
    title: str
    description: str
    expected_outcome: str
    risk_level: str  # low, medium, high
    dependencies: List[str]
    component: str
    action_type: str  # "evolution", "optimization", "experiment"


class StrategyAdvisor:
    """
    Recommend evolution priorities based on bottleneck analysis.
    
    Responsibilities:
    - Translate bottlenecks into strategic recommendations
    - Prioritize by system-wide impact
    - Consider dependencies and risks
    - Generate actionable evolution plans
    """
    
    def __init__(self, analyzer: ImprovementAnalyzer):
        self.analyzer = analyzer
        self.recommendation_history: List[StrategicRecommendation] = []
        self.component_priority_scores: Dict[str, float] = {}
        
    def generate_recommendations(
        self,
        bottlenecks: List[Bottleneck],
        performance_data: Dict[str, Any],
        system_goals: List[str] = None
    ) -> List[StrategicRecommendation]:
        """Generate strategic recommendations from bottleneck analysis.
        
        Args:
            bottlenecks: List of detected bottlenecks
            performance_data: Historical performance data
            system_goals: Optional list of system goals to consider
            
        Returns:
            List of strategic recommendations sorted by priority
        """
        """Generate strategic recommendations from bottleneck analysis."""
        recommendations = []
        system_goals = system_goals or ["improve_success_rate", "reduce_latency"]
        
        # Identify top bottlenecks
        sorted_bottlenecks = sorted(
            bottlenecks,
            key=lambda b: b.severity,
            reverse=True
        )[:5]  # Top 5 bottlenecks
        
        priority = 1
        for bottleneck in sorted_bottlenecks:
            rec = self._bottleneck_to_recommendation(
                bottleneck, priority, system_goals
            )
            recommendations.append(rec)
            priority += 1
            
        # Add proactive recommendations based on patterns
        proactive_recs = self._generate_proactive_recommendations(
            bottlenecks, performance_data
        )
        recommendations.extend(proactive_recs)
        
        self.recommendation_history.extend(recommendations)
        return recommendations
        
    def _bottleneck_to_recommendation(
        self,
        bottleneck: Bottleneck,
        priority: int,
        goals: List[str]
    ) -> StrategicRecommendation:
        """Convert a bottleneck to a strategic recommendation.
        
        Args:
            bottleneck: The bottleneck to convert
            priority: Priority rank for the recommendation
            goals: List of system goals to align with
            
        Returns:
            StrategicRecommendation object
        """
        
        action_mapping = {
            "learning": {
                "action_type": "evolution",
                "title_template": "Evolve {component} learning parameters",
                "risk": "medium"
            },
            "computation": {
                "action_type": "optimization",
                "title_template": "Optimize {component} computation",
                "risk": "low"
            },
            "memory": {
                "action_type": "optimization",
                "title_template": "Reduce {component} memory usage",
                "risk": "low"
            },
            "energy": {
                "action_type": "experiment",
                "title_template": "Implement energy efficiency in {component}",
                "risk": "medium"
            },
            "communication": {
                "action_type": "optimization",
                "title_template": "Improve {component} communication",
                "risk": "medium"
            },
            "orchestration": {
                "action_type": "evolution",
                "title_template": "Reconfigure {component} orchestration",
                "risk": "high"
            }
        }
        
        mapping = action_mapping.get(
            bottleneck.bottleneck_type.value,
            action_mapping["computation"]
        )
        
        title = mapping["title_template"].format(
            component=bottleneck.component.capitalize()
        )
        
        return StrategicRecommendation(
            recommendation_id=f"rec_{bottleneck.bottleneck_id}",
            priority=priority,
            title=title,
            description=bottleneck.description,
            expected_outcome=f"Reduce bottleneck severity from {bottleneck.severity:.2f} to <{self.analyzer.bottleneck_sensitivity}",
            risk_level=mapping["risk"],
            dependencies=bottleneck.suggested_actions,
            component=bottleneck.component,
            action_type=mapping["action_type"]
        )
        
    def _generate_proactive_recommendations(
        self,
        bottlenecks: List[Bottleneck],
        performance_data: Dict[str, Any]
    ) -> List[StrategicRecommendation]:
        """Generate proactive recommendations based on emerging patterns.
        
        Args:
            bottlenecks: List of detected bottlenecks
            performance_data: Historical performance data
            
        Returns:
            List of proactive strategic recommendations
        """
        proactive = []
        
        # Check for emerging patterns
        bottleneck_types = [b.bottleneck_type.value for b in bottlenecks]
        
        if "learning" in bottleneck_types and "computation" not in bottleneck_types:
            proactive.append(StrategicRecommendation(
                recommendation_id="rec_proactive_learning_v2",
                priority=len(bottlenecks) + 1,
                title="Prepare Evo-AI for Phase 5 (Multi-Agent Evolution)",
                description="Current learning bottlenecks suggest readiness for advanced evolution",
                expected_outcome="Enable multi-agent coordination evolution",
                risk_level="medium",
                dependencies=["Complete Evo-Meta Phase 1", "Verify Evo-Outcome integration"],
                component="Evo-AI",
                action_type="evolution"
            ))
            
        if len(bottlenecks) >= 3:
            proactive.append(StrategicRecommendation(
                recommendation_id="rec_proactive_orchestration",
                priority=len(bottlenecks) + 2,
                title="Prioritize Evo-Orchestrator implementation",
                description="Multiple component bottlenecks indicate need for better orchestration",
                expected_outcome="Reduce inter-component friction by 50%",
                risk_level="medium",
                dependencies=["Define component APIs", "Implement event bus"],
                component="Evo-Orchestrator",
                action_type="evolution"
            ))
            
        return proactive
        
    def get_evolution_roadmap(
        self,
        recommendations: List[StrategicRecommendation],
        time_horizon: str = "short"
    ) -> Dict[str, Any]:
        """Generate a short/medium-term evolution roadmap."""
        horizons = {
            "short": 5,
            "medium": 15,
            "long": 30
        }
        limit = horizons.get(time_horizon, 5)
        
        sorted_recs = sorted(recommendations, key=lambda r: r.priority)
        roadmap_items = []
        
        for i, rec in enumerate(sorted_recs[:limit]):
            roadmap_items.append({
                "phase": i + 1,
                "recommendation": rec.title,
                "component": rec.component,
                "action_type": rec.action_type,
                "risk": rec.risk_level,
                "estimated_impact": f"+{rec.priority * 5}% system efficiency"  # Simplified
            })
            
        return {
            "time_horizon": time_horizon,
            "total_phases": len(roadmap_items),
            "roadmap": roadmap_items,
            "primary_focus": sorted_recs[0].component if sorted_recs else "unknown"
        }
        
    def get_recommendation_summary(self) -> Dict[str, Any]:
        """Get summary of all recommendations.
        
        Returns:
            Dictionary containing recommendation statistics
        """
        by_action_type: Dict[str, int] = {}
        by_risk_level: Dict[str, int] = {}
        by_component: Dict[str, int] = {}
        
        for rec in self.recommendation_history:
            by_action_type[rec.action_type] = by_action_type.get(rec.action_type, 0) + 1
            by_risk_level[rec.risk_level] = by_risk_level.get(rec.risk_level, 0) + 1
            by_component[rec.component] = by_component.get(rec.component, 0) + 1
        
        return {
            "total_recommendations": len(self.recommendation_history),
            "by_action_type": by_action_type,
            "by_risk_level": by_risk_level,
            "by_component": by_component
        }
