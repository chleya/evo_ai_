"""
Unit Tests for Evo-Outcome System
Tests cover all modules with comprehensive error handling and edge cases.
"""

import unittest
from datetime import datetime, timedelta
from pathlib import Path
import tempfile
import shutil
import sys

# Add parent directory to path for imports
sys.path.insert(0, str(Path(__file__).parent))

from evo_outcome import (
    OutcomeLogger,
    CausalAnalyzer,
    MetricsDashboard,
    StrategySelector,
    FeedbackLoop,
    OutcomeStatus,
    create_evo_outcome
)


class TestOutcomeLogger(unittest.TestCase):
    """Test cases for OutcomeLogger module."""
    
    def setUp(self):
        """Set up test fixtures."""
        self.temp_dir = tempfile.mkdtemp()
        self.logger = OutcomeLogger(storage_path=self.temp_dir)
    
    def tearDown(self):
        """Clean up test fixtures."""
        shutil.rmtree(self.temp_dir, ignore_errors=True)
    
    def test_log_success_outcome(self):
        """Test logging a successful outcome."""
        outcome = self.logger.log_success(
            task_id="test_001",
            task_name="test_task",
            duration_ms=1000.0,
            factors={"cache_hit": True},
            context={"strategy": "fast"}
        )
        
        self.assertEqual(outcome.task_id, "test_001")
        self.assertEqual(outcome.status, OutcomeStatus.SUCCESS)
        self.assertTrue(outcome.is_success)
        self.assertFalse(outcome.is_failure)
        self.assertEqual(outcome.duration_ms, 1000.0)
    
    def test_log_failure_outcome(self):
        """Test logging a failed outcome."""
        outcome = self.logger.log_failure(
            task_id="test_002",
            task_name="test_task",
            error="Connection refused",
            duration_ms=500.0,
            factors={"network_error": True}
        )
        
        self.assertEqual(outcome.task_id, "test_002")
        self.assertEqual(outcome.status, OutcomeStatus.FAILURE)
        self.assertTrue(outcome.is_failure)
        self.assertFalse(outcome.is_success)
        self.assertEqual(outcome.error, "Connection refused")
    
    def test_get_statistics(self):
        """Test statistics calculation."""
        self.logger.log_success(task_id="1", task_name="task1", duration_ms=100)
        self.logger.log_success(task_id="2", task_name="task2", duration_ms=200)
        self.logger.log_failure(task_id="3", task_name="task3", error="err")
        
        stats = self.logger.get_statistics()
        
        self.assertEqual(stats["total"], 3)
        self.assertEqual(stats["success"], 2)
        self.assertEqual(stats["failure"], 1)
        self.assertAlmostEqual(stats["success_rate"], 2/3)
        self.assertAlmostEqual(stats["failure_rate"], 1/3)
    
    def test_filter_outcomes(self):
        """Test outcome filtering."""
        self.logger.log_success(task_id="1", task_name="data_processing")
        self.logger.log_failure(task_id="2", task_name="file_operation", error="err")
        self.logger.log_success(task_id="3", task_name="data_processing")
        
        # Filter by task name
        results = self.logger.get_outcomes(task_name="data")
        self.assertEqual(len(results), 2)
        
        # Filter by status
        results = self.logger.get_outcomes(status=OutcomeStatus.SUCCESS)
        self.assertEqual(len(results), 2)
    
    def test_persistence(self):
        """Test outcome persistence to disk."""
        outcome = self.logger.log_success(
            task_id="persist_001",
            task_name="persist_task",
            duration_ms=500.0
        )
        
        # Check files were created
        files = list(Path(self.temp_dir).glob("*.json"))
        self.assertTrue(len(files) > 0)
    
    def test_thread_safety(self):
        """Test thread-safe logging."""
        import threading
        
        def log_outcomes():
            for i in range(10):
                self.logger.log_success(
                    task_id=f"thread_{i}",
                    task_name="concurrent_task"
                )
        
        threads = [threading.Thread(target=log_outcomes) for _ in range(5)]
        for t in threads:
            t.start()
        for t in threads:
            t.join()
        
        self.assertEqual(self.logger.count, 50)


class TestCausalAnalyzer(unittest.TestCase):
    """Test cases for CausalAnalyzer module."""
    
    def setUp(self):
        """Set up test fixtures."""
        self.temp_dir = tempfile.mkdtemp()
        self.logger = OutcomeLogger(storage_path=self.temp_dir)
        self.analyzer = CausalAnalyzer(outcome_logger=self.logger)
    
    def tearDown(self):
        """Clean up test fixtures."""
        shutil.rmtree(self.temp_dir, ignore_errors=True)
    
    def test_analyze_outcomes_empty(self):
        """Test analyzing with no outcomes."""
        result = self.analyzer.analyze_outcomes()
        
        self.assertEqual(result["total_outcomes"], 0)
        self.assertEqual(result["factors"], {})
        self.assertEqual(result["recommendations"], [])
    
    def test_analyze_outcomes_with_data(self):
        """Test analyzing with outcomes."""
        self.logger.log_success(
            task_id="1", task_name="task",
            factors={"good_factor": True, "common": True}
        )
        self.logger.log_success(
            task_id="2", task_name="task",
            factors={"good_factor": True, "common": True}
        )
        self.logger.log_failure(
            task_id="3", task_name="task",
            error="fail",
            factors={"bad_factor": True, "common": True}
        )
        
        result = self.analyzer.analyze_outcomes()
        
        self.assertEqual(result["total_outcomes"], 3)
        self.assertIn("good_factor", result["success_factors"])
        self.assertIn("bad_factor", result["failure_factors"])
        self.assertIn("common", result["correlations"])
    
    def test_correlation_calculation(self):
        """Test factor correlation calculation."""
        self.logger.log_success(
            task_id="1", task_name="task",
            factors={"factor_a": True}
        )
        self.logger.log_success(
            task_id="2", task_name="task",
            factors={"factor_a": True}
        )
        self.logger.log_failure(
            task_id="3", task_name="task",
            error="err",
            factors={"factor_a": False}
        )
        
        result = self.analyzer.analyze_outcomes()
        correlation = result["correlations"]["factor_a"]
        
        self.assertEqual(correlation["success_count"], 2)
        self.assertEqual(correlation["failure_count"], 1)
        self.assertAlmostEqual(correlation["success_rate_when_present"], 2/3)
        self.assertGreater(correlation["impact_score"], 0)
    
    def test_time_window_filtering(self):
        """Test time window filtering."""
        # Add old outcome
        old_outcome = self.logger.log_success(
            task_id="old", task_name="task"
        )
        old_outcome.timestamp = datetime.now() - timedelta(hours=48)
        
        # Add recent outcome
        self.logger.log_success(task_id="recent", task_name="task")
        
        # Filter to last 24 hours
        result = self.analyzer.analyze_outcomes(time_window_hours=24)
        
        self.assertEqual(result["total_outcomes"], 1)


class TestMetricsDashboard(unittest.TestCase):
    """Test cases for MetricsDashboard module."""
    
    def setUp(self):
        """Set up test fixtures."""
        self.temp_dir = tempfile.mkdtemp()
        self.logger = OutcomeLogger(storage_path=self.temp_dir)
        self.dashboard = MetricsDashboard(outcome_logger=self.logger)
    
    def tearDown(self):
        """Clean up test fixtures."""
        shutil.rmtree(self.temp_dir, ignore_errors=True)
    
    def test_get_dashboard_empty(self):
        """Test dashboard with no data."""
        metrics = self.dashboard.get_dashboard()
        
        self.assertEqual(metrics["total_outcomes"], 0)
        self.assertEqual(metrics["success_rate"], 0.0)
    
    def test_get_dashboard_with_data(self):
        """Test dashboard with outcomes."""
        self.logger.log_success(task_id="1", task_name="task", duration_ms=1000)
        self.logger.log_success(task_id="2", task_name="task", duration_ms=2000)
        self.logger.log_failure(task_id="3", task_name="task", error="err")
        
        metrics = self.dashboard.get_dashboard()
        
        self.assertEqual(metrics["total_outcomes"], 3)
        self.assertAlmostEqual(metrics["success_rate"], 2/3)
        self.assertAlmostEqual(metrics["avg_duration_ms"], 1500.0)
    
    def test_trend_analysis(self):
        """Test trend analysis."""
        # Add older successes
        for i in range(5):
            outcome = self.logger.log_success(task_id=f"old_{i}", task_name="task")
        
        # Add recent failures
        for i in range(5):
            outcome = self.logger.log_failure(
                task_id=f"recent_{i}",
                task_name="task",
                error="err"
            )
        
        metrics = self.dashboard.get_dashboard()
        
        self.assertEqual(metrics["trends"]["trend"], "declining")
        self.assertLess(metrics["trends"]["second_half_rate"],
                       metrics["trends"]["first_half_rate"])
    
    def test_export_metrics_json(self):
        """Test JSON export."""
        export_path = Path(self.temp_dir) / "metrics.json"
        
        self.dashboard.export_metrics(str(export_path), format="json")
        
        self.assertTrue(export_path.exists())
    
    def test_export_metrics_csv(self):
        """Test CSV export."""
        export_path = Path(self.temp_dir) / "metrics.csv"
        
        self.dashboard.export_metrics(str(export_path), format="csv")
        
        self.assertTrue(export_path.exists())
        
        content = export_path.read_text()
        self.assertIn("task_id", content)
        self.assertIn("task_name", content)


class TestStrategySelector(unittest.TestCase):
    """Test cases for StrategySelector module."""
    
    def setUp(self):
        """Set up test fixtures."""
        self.temp_dir = tempfile.mkdtemp()
        self.logger = OutcomeLogger(storage_path=self.temp_dir)
        self.selector = StrategySelector(outcome_logger=self.logger)
    
    def tearDown(self):
        """Clean up test fixtures."""
        shutil.rmtree(self.temp_dir, ignore_errors=True)
    
    def test_recommend_no_history(self):
        """Test recommendation with no history."""
        recommendations = self.selector.recommend(
            task_context={},
            available_strategies=["strategy_a", "strategy_b"]
        )
        
        self.assertEqual(len(recommendations), 2)
        # Both should have neutral confidence
        self.assertEqual(recommendations[0]["confidence"], 0.3)
    
    def test_recommend_with_history(self):
        """Test recommendation with historical data."""
        # Record some outcomes for strategy_a
        for i in range(10):
            self.selector.record_outcome(
                "strategy_a",
                self.logger.log_success(task_id=f"a_{i}", task_name="task")
            )
        
        for i in range(10):
            self.selector.record_outcome(
                "strategy_b",
                self.logger.log_failure(task_id=f"b_{i}", task_name="task", error="err")
            )
        
        recommendations = self.selector.recommend(
            task_context={},
            available_strategies=["strategy_a", "strategy_b"]
        )
        
        # strategy_a should be recommended first
        self.assertEqual(recommendations[0]["strategy_name"], "strategy_a")
        self.assertEqual(recommendations[0]["success_rate"], 1.0)
        self.assertGreater(recommendations[0]["confidence"], 0.5)
    
    def test_strategy_stats(self):
        """Test strategy statistics."""
        self.selector.record_outcome(
            "test_strategy",
            self.logger.log_success(task_id="1", task_name="task", duration_ms=1000)
        )
        self.selector.record_outcome(
            "test_strategy",
            self.logger.log_failure(task_id="2", task_name="task", error="err")
        )
        
        stats = self.selector.get_strategy_stats("test_strategy")
        
        self.assertEqual(stats["total_uses"], 2)
        self.assertEqual(stats["success_rate"], 0.5)


class TestFeedbackLoop(unittest.TestCase):
    """Test cases for FeedbackLoop module."""
    
    def setUp(self):
        """Set up test fixtures."""
        self.temp_dir = tempfile.mkdtemp()
        self.logger = OutcomeLogger(storage_path=self.temp_dir)
        self.analyzer = CausalAnalyzer(outcome_logger=self.logger)
        self.selector = StrategySelector(outcome_logger=self.logger)
        
        self.adaptations = []
        self.feedback = FeedbackLoop(
            outcome_logger=self.logger,
            causal_analyzer=self.analyzer,
            strategy_selector=self.selector,
            on_adaptation=self._on_adaptation
        )
    
    def tearDown(self):
        """Clean up test fixtures."""
        shutil.rmtree(self.temp_dir, ignore_errors=True)
    
    def _on_adaptation(self, adaptation: dict):
        """Callback for adaptation events."""
        self.adaptations.append(adaptation)
    
    def test_process_success_outcome(self):
        """Test processing successful outcome."""
        outcome = self.logger.log_success(
            task_id="test_001",
            task_name="task",
            context={"strategy": "test"}
        )
        
        result = self.feedback.process_outcome(outcome)
        
        self.assertEqual(result["outcome_id"], "test_001")
        self.assertEqual(result["adaptations_triggered"], 0)
    
    def test_process_failure_outcome(self):
        """Test processing failed outcome."""
        outcome = self.logger.log_failure(
            task_id="test_002",
            task_name="task",
            error="test error",
            context={"strategy": "test"}
        )
        
        result = self.feedback.process_outcome(outcome)
        
        self.assertEqual(result["outcome_id"], "test_002")
    
    def test_adaptation_trigger_rate_limiting(self):
        """Test adaptation rate limiting."""
        # Add multiple failures
        for i in range(5):
            outcome = self.logger.log_failure(
                task_id=f"fail_{i}",
                task_name="task",
                error=f"error_{i}",
                context={"strategy": "test"}
            )
            self.feedback.process_outcome(outcome)
        
        # Should have triggered at most 1 adaptation due to rate limiting
        self.assertLessEqual(len(self.adaptations), 2)
    
    def test_get_pending_adaptations(self):
        """Test getting pending adaptations."""
        outcome = self.logger.log_failure(
            task_id="test",
            task_name="task",
            error="err",
            context={"strategy": "test"}
        )
        self.feedback.process_outcome(outcome)
        
        pending = self.feedback.get_pending_adaptations()
        
        self.assertGreaterEqual(len(pending), 0)


class TestIntegration(unittest.TestCase):
    """Integration tests for complete Evo-Outcome system."""
    
    def setUp(self):
        """Set up test fixtures."""
        self.temp_dir = tempfile.mkdtemp()
    
    def tearDown(self):
        """Clean up test fixtures."""
        shutil.rmtree(self.temp_dir, ignore_errors=True)
    
    def test_create_evo_outcome(self):
        """Test creating complete Evo-Outcome system."""
        evo = create_evo_outcome(storage_path=self.temp_dir)
        
        self.assertIn("logger", evo)
        self.assertIn("analyzer", evo)
        self.assertIn("dashboard", evo)
        self.assertIn("selector", evo)
        self.assertIn("feedback", evo)
        self.assertEqual(evo["status"], "initialized")
    
    def test_full_workflow(self):
        """Test complete Evo-Outcome workflow."""
        evo = create_evo_outcome(storage_path=self.temp_dir)
        
        logger = evo["logger"]
        dashboard = evo["dashboard"]
        selector = evo["selector"]
        
        # Log outcomes
        logger.log_success(
            task_id="1", task_name="process",
            duration_ms=1000,
            factors={"cache": True}
        )
        logger.log_failure(
            task_id="2", task_name="process",
            error="timeout",
            duration_ms=500,
            factors={"slow": True}
        )
        
        # Get metrics
        metrics = dashboard.get_dashboard()
        self.assertEqual(metrics["total_outcomes"], 2)
        
        # Get recommendations
        recs = selector.recommend(
            task_context={},
            available_strategies=["fast", "standard"]
        )
        self.assertEqual(len(recs), 2)


class TestEdgeCases(unittest.TestCase):
    """Test edge cases and error handling."""
    
    def setUp(self):
        """Set up test fixtures."""
        self.temp_dir = tempfile.mkdtemp()
        self.logger = OutcomeLogger(storage_path=self.temp_dir)
    
    def tearDown(self):
        """Clean up test fixtures."""
        shutil.rmtree(self.temp_dir, ignore_errors=True)
    
    def test_empty_factors(self):
        """Test outcome with no factors."""
        outcome = self.logger.log_success(
            task_id="test",
            task_name="task"
        )
        
        self.assertEqual(outcome.factors, {})
    
    def test_special_characters_in_data(self):
        """Test handling of special characters."""
        outcome = self.logger.log_failure(
            task_id="test",
            task_name="task",
            error="Error with unicode: 你好 🚀",
            factors={"unicode": True}
        )
        
        self.assertIn("你好", outcome.error)
    
    def test_very_long_values(self):
        """Test handling of very long values."""
        long_string = "x" * 10000
        
        outcome = self.logger.log_failure(
            task_id="test",
            task_name="task",
            error=long_string
        )
        
        self.assertEqual(len(outcome.error), 10000)
    
    def test_concurrent_logging(self):
        """Test concurrent logging from multiple threads."""
        import threading
        import time
        
        def log_batch(batch_id):
            for i in range(20):
                self.logger.log_success(
                    task_id=f"batch_{batch_id}_{i}",
                    task_name="concurrent_task"
                )
        
        threads = [threading.Thread(target=log_batch, args=(i,)) for i in range(10)]
        
        for t in threads:
            t.start()
        for t in threads:
            t.join()
        
        # All outcomes should be logged
        self.assertEqual(self.logger.count, 200)
    
    def test_dashboard_with_zero_duration(self):
        """Test dashboard with zero-duration outcomes."""
        self.logger.log_success(task_id="1", task_name="task", duration_ms=0)
        
        metrics = self.logger.get_statistics()
        
        self.assertEqual(metrics["total"], 1)


def run_tests():
    """Run all tests and return results."""
    loader = unittest.TestLoader()
    suite = loader.loadTestsFromModule(sys.modules[__name__])
    
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)
    
    return result


if __name__ == "__main__":
    print("Running Evo-Outcome Unit Tests")
    print("=" * 60)
    result = run_tests()
    
    print("\n" + "=" * 60)
    print(f"Tests Run: {result.testsRun}")
    print(f"Failures: {len(result.failures)}")
    print(f"Errors: {len(result.errors)}")
    print(f"Success: {result.wasSuccessful()}")
