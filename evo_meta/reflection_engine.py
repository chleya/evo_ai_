"""
ReflectionEngine: Generate insights from system performance data
"""

from typing import Dict, List, Any, Optional, Callable
from dataclasses import dataclass
from datetime import datetime, timedelta
from .observer import MetaObserver
from .analyzer import ImprovementAnalyzer, Bottleneck
from .advisor import StrategyAdvisor, StrategicRecommendation


@dataclass
class ReflectionInsight:
    """Generated insight from reflection."""
    insight_id: str
    timestamp: datetime
    category: str  # "bottleneck", "opportunity", "pattern", "prediction"
    title: str
    description: str
    confidence: float  # 0-1
    severity: Optional[float]  # 0-1, for issues
    suggested_actions: List[str]
    component: str
    expires_at: Optional[datetime] = None


@dataclass
class ReflectionSession:
    """Result of a reflection session."""
    session_id: str
    timestamp: datetime
    duration_ms: int
    insights_generated: int
    recommendations: List[StrategicRecommendation]
    system_state_summary: Dict[str, Any]
    reflection_notes: str


class ReflectionEngine:
    """
    Main engine for meta-cognitive reflection on Evo system.
    
    Responsibilities:
    - Coordinate observation, analysis, and advice
    - Generate actionable insights
    - Track reflection history and patterns
    - Trigger automatic reflection cycles
    """
    
    def __init__(
        self,
        observer: MetaObserver,
        analyzer: ImprovementAnalyzer,
        advisor: StrategyAdvisor,
        reflection_interval: int = 50
    ):
        self.observer = observer
        self.analyzer = analyzer
        self.advisor = advisor
        self.reflection_interval = reflection_interval
        self.insights: List[ReflectionInsight] = []
        self.sessions: List[ReflectionSession] = []
        self.cycle_count = 0
        self.last_reflection_time: Optional[datetime] = None
        self.reflection_callbacks: List[Callable] = []
        
    def reflect(
        self,
        trigger: str = "manual",
        custom_metrics: Dict[str, Any] = None
    ) -> ReflectionSession:
        """
        Perform a full reflection cycle.
        
        Args:
            trigger: What triggered this reflection ("manual", "scheduled", "alert")
            custom_metrics: Additional metrics to consider
            
        Returns:
            ReflectionSession with insights and recommendations
        """
        start_time = datetime.now()
        session_id = f"ref_{start_time.strftime('%Y%m%d_%H%M%S')}"
        
        # Collect metrics from observer
        metrics = self.observer.get_summary()
        if custom_metrics:
            metrics.update(custom_metrics)
            
        # Analyze for bottlenecks
        bottlenecks = []
        for component, component_metrics in self.observer.component_metrics.items():
            if component_metrics:
                recent_values = {}
                for metric_name, values in component_metrics.items():
                    if values:
                        recent_values[metric_name] = sum(values[-10:]) / len(values[-10:])
                bottlenecks.extend(
                    self.analyzer.analyze_component(component, recent_values)
                )
                
        # Identify improvements
        improvements = self.analyzer.identify_improvements(
            bottlenecks, metrics
        )
        prioritized_improvements = self.analyzer.prioritize_improvements(improvements)
        
        # Generate strategic recommendations
        recommendations = self.advisor.generate_recommendations(
            bottlenecks, metrics
        )
        
        # Generate insights
        insights = self._generate_insights(bottlenecks, recommendations)
        self.insights.extend(insights)
        
        # Create session
        session = ReflectionSession(
            session_id=session_id,
            timestamp=start_time,
            duration_ms=int((datetime.now() - start_time).total_seconds() * 1000),
            insights_generated=len(insights),
            recommendations=recommendations,
            system_state_summary=metrics,
            reflection_notes=self._generate_reflection_notes(insights, recommendations)
        )
        self.sessions.append(session)
        self.last_reflection_time = datetime.now()
        self.cycle_count += 1
        
        # Trigger callbacks
        for callback in self.reflection_callbacks:
            try:
                callback(session)
            except Exception:
                pass  # Don't let callbacks fail the reflection
                
        return session
        
    def _generate_insights(
        self,
        bottlenecks: List[Bottleneck],
        recommendations: List[StrategicRecommendation]
    ) -> List[ReflectionInsight]:
        """Generate insights from bottlenecks and recommendations.
        
        Args:
            bottlenecks: List of detected bottlenecks
            recommendations: List of strategic recommendations
            
        Returns:
            List of generated reflection insights
        """
        insights = []
        
        # Insight from top bottleneck
        if bottlenecks:
            top_bottleneck = sorted(
                bottlenecks,
                key=lambda b: b.severity,
                reverse=True
            )[0]
            
            insights.append(ReflectionInsight(
                insight_id=f"insight_bottleneck_{top_bottleneck.bottleneck_id}",
                timestamp=datetime.now(),
                category="bottleneck",
                title=f"Critical bottleneck in {top_bottleneck.component}",
                description=top_bottleneck.description,
                confidence=top_bottleneck.severity,
                severity=top_bottleneck.severity,
                suggested_actions=top_bottleneck.suggested_actions,
                component=top_bottleneck.component
            ))
            
        # Insight from improvement opportunity
        if recommendations:
            top_rec = recommendations[0]
            if top_rec.priority == 1:
                insights.append(ReflectionInsight(
                    insight_id=f"insight_priority_{top_rec.recommendation_id}",
                    timestamp=datetime.now(),
                    category="opportunity",
                    title=f"Primary improvement opportunity: {top_rec.title}",
                    description=top_rec.description,
                    confidence=0.8,
                    severity=None,
                    suggested_actions=top_rec.dependencies,
                    component=top_rec.component
                ))
                
        # Insight from pattern recognition
        pattern_summary = self.observer.get_summary()
        if pattern_summary["unique_patterns"] > 5:
            insights.append(ReflectionInsight(
                insight_id="insight_pattern_richness",
                timestamp=datetime.now(),
                category="pattern",
                title=f"Rich behavior patterns detected ({pattern_summary['unique_patterns']} patterns)",
                description="System is exhibiting diverse behavioral patterns, suggesting complex interactions",
                confidence=0.7,
                severity=None,
                suggested_actions=[
                    "Review pattern trends for optimization opportunities",
                    "Consider Evo-Orchestrator to manage complexity"
                ],
                component="System-wide"
            ))
            
        return insights
        
    def _generate_reflection_notes(
        self,
        insights: List[ReflectionInsight],
        recommendations: List[StrategicRecommendation]
    ) -> str:
        """Generate human-readable reflection notes.
        
        Args:
            insights: List of generated insights
            recommendations: List of recommendations
            
        Returns:
            Formatted string with reflection notes
        """
        notes = []
        
        if insights:
            critical = [i for i in insights if i.severity and i.severity > 0.5]
            if critical:
                notes.append(f"[WARN] {len(critical)} critical issues require immediate attention")
            else:
                notes.append("[OK] System operating within acceptable parameters")
                
        if recommendations:
            high_priority = [r for r in recommendations if r.priority <= 2]
            if high_priority:
                notes.append(f"[LIST] {len(high_priority)} high-priority improvements recommended")
                
        notes.append(f"[INFO] Total insights generated: {len(insights)}")
        
        return "\n".join(notes)
        
    def should_reflect(self) -> bool:
        """Check if reflection should be triggered."""
        if self.last_reflection_time is None:
            return True
            
        elapsed = (datetime.now() - self.last_reflection_time).total_seconds()
        return elapsed >= self.reflection_interval
        
    def add_reflection_callback(self, callback: Callable) -> None:
        """Add a callback to be triggered after each reflection.
        
        Args:
            callback: Callable that accepts a ReflectionSession
        """
        self.reflection_callbacks.append(callback)
        
    def get_insights_summary(self) -> Dict[str, Any]:
        """Get summary of all insights."""
        by_category = {}
        by_component = {}
        
        for insight in self.insights:
            # By category
            if insight.category not in by_category:
                by_category[insight.category] = []
            by_category[insight.category].append(insight.insight_id)
            
            # By component
            if insight.component not in by_component:
                by_component[insight.component] = []
            by_component[insight.component].append(insight.insight_id)
            
        return {
            "total_insights": len(self.insights),
            "by_category": {k: len(v) for k, v in by_category.items()},
            "by_component": {k: len(v) for k, v in by_component.items()},
            "recent_insights": [
                {
                    "id": i.insight_id,
                    "title": i.title,
                    "category": i.category
                }
                for i in self.insights[-5:]
            ]
        }
        
    def get_full_status(self) -> Dict[str, Any]:
        """Get complete status of the meta-reflection system."""
        return {
            "observer": self.observer.get_summary(),
            "bottleneck_analysis": self.analyzer.get_bottleneck_summary(),
            "insights": self.get_insights_summary(),
            "recent_sessions": [
                {
                    "id": s.session_id,
                    "timestamp": s.timestamp.isoformat(),
                    "insights": s.insights_generated,
                    "notes": s.reflection_notes
                }
                for s in self.sessions[-3:]
            ],
            "configuration": {
                "reflection_interval": self.reflection_interval,
                "improvement_threshold": self.analyzer.improvement_threshold,
                "bottleneck_sensitivity": self.analyzer.bottleneck_sensitivity
            }
        }
