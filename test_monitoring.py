#!/usr/bin/env python3
"""
Quick Test Script for Monitoring System
Validates all components before 24-hour run.
"""

import sys
import os
sys.path.insert(0, os.path.dirname(__file__))

from monitoring import (
    MonitoringMetrics, 
    AlertManager, 
    DataCollector, 
    TrendChartGenerator,
    MonitoringOrchestrator
)
from datetime import datetime

def test_metrics_collection():
    """Test metrics collection."""
    print("Testing Metrics Collection...")
    collector = DataCollector(scenarios=['test_scenario'])
    
    metrics = collector.collect_metrics('test_scenario')
    print(f"  OK Collected metrics: survival={metrics.survival_rate:.3f}, rejection={metrics.rejection_rate:.3f}")
    return True

def test_alert_manager():
    """Test alert manager."""
    print("Testing Alert Manager...")
    alert_manager = AlertManager()
    
    # Test with normal metrics
    normal_metrics = MonitoringMetrics(
        timestamp=datetime.now().isoformat(),
        survival_rate=0.9,
        rejection_rate=0.2,
        total_energy=500.0,
        avg_cognitive_capacity=0.7,
        active_agents=15,
        total_agents=16,
        generation=5,
        completed_tasks=100,
        rejected_tasks=10,
        gini_coefficient=0.3
    )
    
    should_stop, reason = alert_manager.check_conditions(normal_metrics)
    print(f"  OK Normal conditions: should_stop={should_stop}")
    
    # Test with critical metrics
    critical_metrics = MonitoringMetrics(
        timestamp=datetime.now().isoformat(),
        survival_rate=0.2,  # Below 30% threshold
        rejection_rate=0.9,
        total_energy=50.0,
        avg_cognitive_capacity=0.3,
        active_agents=3,
        total_agents=16,
        generation=10,
        completed_tasks=50,
        rejected_tasks=100,
        gini_coefficient=0.8
    )
    
    should_stop, reason = alert_manager.check_conditions(critical_metrics)
    print(f"  OK Critical conditions: should_stop={should_stop}, reason={reason}")
    
    return True

def test_trend_chart_generation():
    """Test trend chart generation."""
    print("Testing Trend Chart Generation...")
    generator = TrendChartGenerator(output_dir='results/test_monitoring')
    
    # Create mock history
    history = []
    for i in range(10):
        metrics = MonitoringMetrics(
            timestamp=datetime.now().isoformat(),
            survival_rate=0.9 - i * 0.02,
            rejection_rate=0.1 + i * 0.01,
            total_energy=1000 - i * 20,
            avg_cognitive_capacity=0.6 + i * 0.01,
            active_agents=16 - i,
            total_agents=16,
            generation=i,
            completed_tasks=i * 100,
            rejected_tasks=i * 10,
            gini_coefficient=0.2 + i * 0.01
        )
        history.append(metrics)
    
    chart_path = generator.generate_trend_charts(history, 2)
    print(f"  OK Generated trend chart: {chart_path}")
    
    report = generator.generate_summary_report(history, 2)
    print(f"  OK Generated summary report: {len(report)} characters")
    
    return True

def test_full_orchestrator_short():
    """Test full orchestrator with short duration."""
    print("Testing Full Orchestrator (3 iterations)...")
    
    orchestrator = MonitoringOrchestrator(
        sampling_interval_minutes=1,  # Fast for testing
        scenarios=['test_scenario']
    )
    
    # Override total duration for testing
    orchestrator.total_duration_hours = 0.1  # ~6 minutes
    
    results = orchestrator.start()
    print(f"  OK Completed with {len(results['test_scenario'])} data points")
    
    return True

def run_all_tests():
    """Run all tests."""
    print("\n" + "=" * 60)
    print("MONITORING SYSTEM TEST SUITE")
    print("=" * 60 + "\n")
    
    tests = [
        ("Metrics Collection", test_metrics_collection),
        ("Alert Manager", test_alert_manager),
        ("Trend Chart Generation", test_trend_chart_generation),
        ("Full Orchestrator", test_full_orchestrator_short),
    ]
    
    passed = 0
    failed = 0
    
    for name, test_func in tests:
        try:
            if test_func():
                passed += 1
                print(f"  OK {name} PASSED\n")
            else:
                failed += 1
                print(f"  FAIL {name} FAILED\n")
        except Exception as e:
            failed += 1
            print(f"  FAIL {name} ERROR: {e}\n")
    
    print("=" * 60)
    print(f"TEST RESULTS: {passed} passed, {failed} failed")
    print("=" * 60)
    
    return failed == 0

if __name__ == '__main__':
    success = run_all_tests()
    sys.exit(0 if success else 1)
