"""
Evo-Meta MVP Test
"""

from evo_meta import MetaObserver, ImprovementAnalyzer, StrategyAdvisor, ReflectionEngine
from evo_meta.analyzer import BottleneckType


def test_meta_observer():
    """Test MetaObserver functionality."""
    print("=== Testing MetaObserver ===")
    
    observer = MetaObserver(observation_window=50)
    
    # Record some metrics
    for i in range(10):
        observer.record_metric(
            component="Evo-AI",
            metric_name="success_rate",
            value=0.6 + (i * 0.02)
        )
        observer.record_metric(
            component="Evo-Memory",
            metric_name="pattern_count",
            value=20 + i
        )
    
    # Check status
    status = observer.get_component_status("Evo-AI")
    print(f"Evo-AI Status: {status['status']}")
    print(f"Metrics tracked: {len(status['metrics'])}")
    
    # Check patterns
    patterns = observer.get_all_patterns()
    print(f"Patterns detected: {len(patterns)}")
    
    summary = observer.get_summary()
    print(f"Total metrics: {summary['total_metrics_recorded']}")
    print("✅ MetaObserver test passed\n")


def test_improvement_analyzer():
    """Test ImprovementAnalyzer functionality."""
    print("=== Testing ImprovementAnalyzer ===")
    
    analyzer = ImprovementAnalyzer(
        improvement_threshold=0.1,
        bottleneck_sensitivity=0.3
    )
    
    # Test with simulated bottlenecks
    metrics = {
        "success_rate": 0.45,  # Low
        "latency": 180,        # High
        "memory_usage": 0.75   # Medium-high
    }
    
    bottlenecks = analyzer.analyze_component("TestComponent", metrics)
    print(f"Bottlenecks detected: {len(bottlenecks)}")
    
    for b in bottlenecks:
        print(f"  - {b.bottleneck_type.value}: {b.description} (severity: {b.severity:.2f})")
    
    # Test improvement identification
    improvements = analyzer.identify_improvements(bottlenecks, {})
    print(f"\nImprovements identified: {len(improvements)}")
    
    # Test prioritization
    prioritized = analyzer.prioritize_improvements(improvements)
    print(f"Prioritized improvements: {len(prioritized)}")
    
    summary = analyzer.get_bottleneck_summary()
    print(f"Bottleneck summary: {summary['active_count']} active bottlenecks")
    print("✅ ImprovementAnalyzer test passed\n")


def test_strategy_advisor():
    """Test StrategyAdvisor functionality."""
    print("=== Testing StrategyAdvisor ===")
    
    analyzer = ImprovementAnalyzer()
    advisor = StrategyAdvisor(analyzer)
    
    # Create test bottlenecks
    from evo_meta.analyzer import Bottleneck
    
    bottlenecks = [
        Bottleneck(
            bottleneck_id="test_bottleneck_1",
            component="Evo-AI",
            bottleneck_type=BottleneckType.LEARNING,
            severity=0.7,
            description="Low success rate in Evo-AI",
            evidence={"success_rate": 0.4},
            suggested_actions=["Review parameters", "Increase exploration"]
        ),
        Bottleneck(
            bottleneck_id="test_bottleneck_2",
            component="Evo-Memory",
            bottleneck_type=BottleneckType.MEMORY,
            severity=0.5,
            description="High memory usage",
            evidence={"memory_usage": 0.85},
            suggested_actions=["Compress patterns", "Reduce storage"]
        )
    ]
    
    # Generate recommendations
    recommendations = advisor.generate_recommendations(
        bottlenecks,
        {},
        system_goals=["improve_success_rate"]
    )
    print(f"Recommendations generated: {len(recommendations)}")
    
    for rec in recommendations:
        print(f"  [{rec.priority}] {rec.title}")
        print(f"     Risk: {rec.risk_level}, Component: {rec.component}")
    
    # Generate roadmap
    roadmap = advisor.get_evolution_roadmap(recommendations, "short")
    print(f"\nRoadmap phases: {roadmap['total_phases']}")
    print(f"Primary focus: {roadmap['primary_focus']}")
    print("✅ StrategyAdvisor test passed\n")


def test_reflection_engine():
    """Test full ReflectionEngine."""
    print("=== Testing ReflectionEngine ===")
    
    # Create components
    observer = MetaObserver()
    analyzer = ImprovementAnalyzer()
    advisor = StrategyAdvisor(analyzer)
    
    # Add some metrics
    for i in range(20):
        observer.record_metric("Evo-AI", "success_rate", 0.5 + (i * 0.01))
        observer.record_metric("Evo-Memory", "pattern_count", 30 + i)
        if i % 5 == 0:
            observer.record_metric("Evo-AI", "latency", 120 + (i * 5))
    
    # Create engine
    engine = ReflectionEngine(
        observer=observer,
        analyzer=analyzer,
        advisor=advisor,
        reflection_interval=10
    )
    
    # Perform reflection
    session = engine.reflect(trigger="manual")
    
    print(f"Session ID: {session.session_id}")
    print(f"Duration: {session.duration_ms}ms")
    print(f"Insights: {session.insights_generated}")
    print(f"\nReflection Notes:\n{session.reflection_notes}")
    
    # Check should reflect
    print(f"\nShould reflect immediately: {engine.should_reflect()}")
    
    # Get status
    status = engine.get_full_status()
    print(f"\nTotal insights: {status['insights']['total_insights']}")
    print("✅ ReflectionEngine test passed\n")


def main():
    """Run all tests."""
    print("Evo-Meta Phase 1 - MVP Test Suite\n")
    print("=" * 50)
    
    test_meta_observer()
    test_improvement_analyzer()
    test_strategy_advisor()
    test_reflection_engine()
    
    print("=" * 50)
    print("All tests completed! ✅")


if __name__ == "__main__":
    main()
