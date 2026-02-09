import sys
sys.path.insert(0, 'C:\\Users\\Administrator\\.openclaw\\workspace')

from evo_meta import MetaObserver, ImprovementAnalyzer, StrategyAdvisor, ReflectionEngine
from evo_meta.analyzer import BottleneckType, Bottleneck

def test_meta_observer():
    print("=== Testing MetaObserver ===")
    observer = MetaObserver(observation_window=50)
    
    for i in range(10):
        observer.record_metric("Evo-AI", "success_rate", 0.6 + (i * 0.02))
        observer.record_metric("Evo-Memory", "pattern_count", 20 + i)
    
    status = observer.get_component_status("Evo-AI")
    print(f"Evo-AI Status: {status['status']}")
    print(f"Metrics tracked: {len(status['metrics'])}")
    patterns = observer.get_all_patterns()
    print(f"Patterns detected: {len(patterns)}")
    print("PASSED\n")

def test_improvement_analyzer():
    print("=== Testing ImprovementAnalyzer ===")
    analyzer = ImprovementAnalyzer(improvement_threshold=0.1, bottleneck_sensitivity=0.3)
    
    metrics = {"success_rate": 0.45, "latency": 180, "memory_usage": 0.75}
    bottlenecks = analyzer.analyze_component("TestComponent", metrics)
    print(f"Bottlenecks: {len(bottlenecks)}")
    
    for b in bottlenecks:
        print(f"  - {b.bottleneck_type.value}: {b.description}")
    
    improvements = analyzer.identify_improvements(bottlenecks, {})
    print(f"Improvements: {len(improvements)}")
    print("PASSED\n")

def test_strategy_advisor():
    print("=== Testing StrategyAdvisor ===")
    analyzer = ImprovementAnalyzer()
    advisor = StrategyAdvisor(analyzer)
    
    bottlenecks = [
        Bottleneck("b1", "Evo-AI", BottleneckType.LEARNING, 0.7, "Low success", {}, ["Action1"]),
        Bottleneck("b2", "Evo-Memory", BottleneckType.MEMORY, 0.5, "High memory", {}, ["Action2"])
    ]
    
    recommendations = advisor.generate_recommendations(bottlenecks, {})
    print(f"Recommendations: {len(recommendations)}")
    for rec in recommendations:
        print(f"  [{rec.priority}] {rec.title}")
    print("PASSED\n")

def test_reflection_engine():
    print("=== Testing ReflectionEngine ===")
    observer = MetaObserver()
    analyzer = ImprovementAnalyzer()
    advisor = StrategyAdvisor(analyzer)
    
    for i in range(20):
        observer.record_metric("Evo-AI", "success_rate", 0.5 + (i * 0.01))
        observer.record_metric("Evo-Memory", "pattern_count", 30 + i)
        if i % 5 == 0:
            observer.record_metric("Evo-AI", "latency", 120 + (i * 5))
    
    engine = ReflectionEngine(observer, analyzer, advisor, reflection_interval=10)
    session = engine.reflect(trigger="manual")
    
    print(f"Session: {session.session_id}")
    print(f"Duration: {session.duration_ms}ms")
    print(f"Insights: {session.insights_generated}")
    notes = session.reflection_notes.replace("✅", "[OK]").replace("⚠️", "[WARN]").replace("📋", "[LIST]")
    print(f"Notes: {notes}")
    print("PASSED\n")

if __name__ == "__main__":
    print("Evo-Meta Phase 1 - MVP Test\n" + "=" * 40)
    test_meta_observer()
    test_improvement_analyzer()
    test_strategy_advisor()
    test_reflection_engine()
    print("=" * 40)
    print("ALL TESTS PASSED!")
