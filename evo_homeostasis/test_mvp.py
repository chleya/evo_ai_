"""
MVP Test Suite for Evo-Homeostasis

Test all core components of the bio-inspired balance system.
"""

import sys
import os

# Set UTF-8 encoding for Windows
import io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from evo_homeostasis import (
    EnergyManager,
    HomeostaticRegulator,
    FatigueDetector,
    RecoveryController,
    HomeostasisSystem,
    create_homeostasis_system
)

# Use ASCII instead of Unicode for Windows compatibility
CHECK = "[OK]"
FAIL = "[FAIL]"
PASS = "PASSED"
ERROR = "ERROR"


def test_energy_manager():
    """Test Energy Manager functionality"""
    print("\n=== Testing EnergyManager ===")
    
    manager = EnergyManager(max_energy=1000, efficiency_target=0.7)
    
    # Test initial state
    status = manager.get_status()
    assert status.available == 1000, "Initial energy should be max"
    print(f"{CHECK} Initial energy: {status.available}")
    
    # Test consumption
    success = manager.consume(150)
    assert success, "Should consume 150 energy"
    status = manager.get_status()
    assert status.available == 850, f"Energy should be 850, got {status.available}"
    print(f"{CHECK} After consumption: {status.available}")
    
    # Test insufficient energy
    # Set energy low
    manager.current_energy = 50
    success = manager.consume(100)
    assert not success, "Should not consume more than available"
    print(f"{CHECK} Correctly rejected over-consumption")
    
    # Test recharge
    recharge = manager.recharge(100)
    assert recharge == 100, "Should recharge 100"
    assert manager.get_available() == 150, "Should have 150 after recharge"
    print(f"{CHECK} After recharge: {manager.get_available()}")
    
    # Test efficiency suggestions
    manager.efficiency_history = [0.5, 0.4, 0.3]
    suggestions = manager.get_efficiency_suggestions()
    assert len(suggestions) > 0, "Should generate suggestions for low efficiency"
    print(f"{CHECK} Generated {len(suggestions)} efficiency suggestions")
    
    # Test stats
    stats = manager.get_stats()
    assert "current_energy" in stats, "Stats should include current_energy"
    print(f"{CHECK} Stats: energy_remaining={stats['energy_remaining_pct']:.1f}%")
    
    print("EnergyManager: PASSED")
    return True


def test_homeostatic_regulator():
    """Test Homeostatic Regulator functionality"""
    print("\n=== Testing HomeostaticRegulator ===")
    
    regulator = HomeostaticRegulator(
        target_load=0.6,
        load_tolerance=0.1
    )
    
    # Test balanced state
    adjustment = regulator.get_adjustment(current_load=0.65)
    assert adjustment.action == "maintain", "Should maintain balanced load"
    assert adjustment.magnitude == 0.0, "Should have zero magnitude"
    print(f"{CHECK} Balanced state: action={adjustment.action}")
    
    # Test high load - magnitude should be negative (reduce load capacity)
    adjustment = regulator.get_adjustment(current_load=0.85)
    assert adjustment.magnitude < 0, "Should reduce load for high load"
    assert "reduce" in adjustment.action.lower() or "scale" in adjustment.action.lower(), "Action should indicate load reduction"
    print(f"{CHECK} High load adjustment: magnitude={adjustment.magnitude:.3f}")
    
    # Test low load - magnitude should be positive (increase load capacity)
    adjustment = regulator.get_adjustment(current_load=0.3)
    assert adjustment.magnitude > 0, "Should increase load for low load"
    assert "increase" in adjustment.action.lower() or "scale" in adjustment.action.lower()
    print(f"{CHECK} Low load adjustment: magnitude={adjustment.magnitude:.3f}")
    
    # Test apply_adjustment
    result = regulator.apply_adjustment(adjustment)
    assert result, "Should successfully apply adjustment"
    
    # Test balance status
    status = regulator.get_balance_status()
    assert "is_balanced" in status.to_dict(), "Status should indicate balance"
    print(f"{CHECK} Balance status: is_balanced={status.is_balanced}")
    
    print("HomeostaticRegulator: PASSED")
    return True


def test_fatigue_detector():
    """Test Fatigue Detector functionality"""
    print("\n=== Testing FatigueDetector ===")
    
    detector = FatigueDetector(
        degradation_threshold=0.2,
        consecutive_cycles=5
    )
    
    # Pre-populate performance history with baseline metrics (enough to withstand one degraded entry)
    baseline_metrics = {'latency': 100, 'error_rate': 0.01, 'throughput': 100, 'memory_usage': 0.5}
    for _ in range(20):  # More entries to make baseline stable
        detector.performance_history.append(baseline_metrics.copy())
    
    # Test normal operation
    current = {'latency': 100, 'error_rate': 0.01, 'throughput': 100, 'memory_usage': 0.5}
    fatigue = detector.detect_fatigue(current)
    assert not fatigue.is_fatigued, "Should not be fatigued with normal metrics"
    print(f"{CHECK} Normal state: fatigue_level={fatigue.level:.3f}")
    
    # Test performance degradation - significant enough to trigger fatigue
    current_degraded = {'latency': 300, 'error_rate': 0.1, 'throughput': 40, 'memory_usage': 0.9}
    fatigue = detector.detect_fatigue(current_degraded)
    assert fatigue.is_fatigued, "Should detect fatigue with degraded metrics"
    assert fatigue.level > detector.degradation_threshold
    print(f"{CHECK} Degraded state: fatigue_level={fatigue.level:.3f}, is_fatigued={fatigue.is_fatigued}")
    
    # Test severity detection
    assert fatigue.severity in ["medium", "high", "critical"], "Should have severity"
    print(f"{CHECK} Severity: {fatigue.severity}")
    
    # Test trend detection
    trend = fatigue.trend
    assert trend in ["increasing", "stable", "decreasing"], "Should have trend"
    print(f"{CHECK} Trend: {trend}")
    
    # Test recovery detection
    detector.reset()  # Reset to have clean state
    detector.record_recovery_start()
    recovery_status = detector.get_fatigue_status()
    assert recovery_status["recovery_sequence"] == 1, "Should record recovery"
    print("Recovery tracking: PASSED")
    
    print("FatigueDetector: PASSED")
    return True


def test_recovery_controller():
    """Test Recovery Controller functionality"""
    print("\n=== Testing RecoveryController ===")
    
    controller = RecoveryController(
        recovery_timeout=100,
        max_consecutive_recoveries=3
    )
    
    # Test should_recover when idle (no active recovery)
    assert controller.active_recovery is None, "Should not have active recovery when idle"
    print("No active recovery when idle")
    
    # Test start recovery
    session = controller.start_recovery(
        reason="energy_depletion",
        current_state={'energy': 100}
    )
    assert session.status == "in_progress", "Session should be in_progress"
    assert session.strategy in ["energy_conservation", "load_shedding"]
    print(f"{CHECK} Started recovery: strategy={session.strategy}")
    
    # Test get recovery status
    status = controller.get_recovery_status(session.id)
    assert status["id"] == session.id, "Should get correct status"
    print(f"{CHECK} Recovery progress: {status['progress']*100:.0f}%")
    
    # Test complete recovery
    completed = controller.complete_recovery(session.id, {"success": True})
    assert completed.status == "completed", "Should complete successfully"
    print("Recovery completed successfully")
    
    # Test stats
    stats = controller.get_stats()
    assert stats["total_recoveries"] == 1, "Should track total recoveries"
    assert stats["success_rate"] == 1.0, "Should have 100% success rate"
    print(f"{CHECK} Recovery stats: success_rate={stats['success_rate']*100:.0f}%")
    
    # Test consecutive recoveries
    controller.start_recovery("high_load", {})
    controller.start_recovery("fatigue", {})
    controller.start_recovery("resource_exhaustion", {})
    
    # Fourth recovery should still work
    session = controller.start_recovery("emergency", {})
    assert session.strategy == "emergency_reset", "Should use emergency strategy"
    print("Emergency strategy triggered for consecutive failures")
    
    print("RecoveryController: PASSED")
    return True


def test_homeostasis_system():
    """Test integrated Homeostasis System"""
    print("\n=== Testing HomeostasisSystem ===")
    
    system = create_homeostasis_system(
        energy_budget=1000,
        max_load_threshold=0.9,
        target_load=0.6
    )
    
    # Test initial status
    status = system.get_status()
    assert status.health_score > 0.8, "Initial health should be high"
    assert not status.needs_recovery, "Should not need recovery initially"
    print(f"{CHECK} Initial health: {status.health_score:.1%}")
    
    # Test energy update
    system.update_energy(-300)
    status = system.get_status()
    assert status.energy_remaining_pct < 100, "Energy should decrease"
    print(f"{CHECK} Energy after consumption: {status.energy_remaining_pct:.1f}%")
    
    # Test load update
    system.update_load(0.85)
    status = system.get_status()
    print(f"{CHECK} Load after adjustment: {status.current_load:.1%}")
    
    # Test fatigue check
    fatigue = system.check_fatigue({
        'latency': 150,
        'error_rate': 0.02,
        'throughput': 80,
        'memory_usage': 0.6
    })
    print(f"{CHECK} Fatigue level: {fatigue.level:.3f}")
    
    # Test needs_recovery detection
    # Drain energy to trigger recovery
    while system.energy_manager.get_available() > 50:
        system.energy_manager.consume(50)
    
    assert system.needs_recovery(), "Should need recovery when energy low"
    print("Correctly detected need for recovery")
    
    # Test trigger recovery
    session = system.trigger_recovery("low_energy")
    assert session.status == "in_progress", "Recovery should start"
    print(f"Recovery triggered: {session.strategy}")
    
    # Test full cycle
    result = system.run_cycle()
    assert "status" in result, "Cycle should return status"
    assert "actions_taken" in result, "Cycle should track actions"
    print(f"Full cycle executed: cycle={result['cycle']}")
    
    # Test stats
    stats = system.get_full_stats()
    assert "energy" in stats, "Stats should include energy"
    assert "regulator" in stats, "Stats should include regulator"
    assert "detector" in stats, "Stats should include detector"
    print("Full stats: PASSED")
    
    print("HomeostasisSystem: PASSED")
    return True


def main():
    """Run all tests"""
    print("=" * 50)
    print("Evo-Homeostasis MVP Test Suite")
    print("=" * 50)
    
    all_passed = True
    
    try:
        test_energy_manager()
        test_homeostatic_regulator()
        test_fatigue_detector()
        test_recovery_controller()
        test_homeostasis_system()
        
        print("\n" + "=" * 50)
        print("ALL TESTS PASSED!")
        print("=" * 50)
        
    except AssertionError as e:
        print(f"\n[FAIL] TEST FAILED: {e}")
        all_passed = False
    except Exception as e:
        print(f"\n[ERROR] ERROR: {e}")
        import traceback
        traceback.print_exc()
        all_passed = False
    
    return all_passed


if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
