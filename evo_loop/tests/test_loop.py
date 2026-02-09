"""
Test module for Evo-Loop
"""

import unittest
import sys
sys.path.append('../..')


class TestEvoLoop(unittest.TestCase):
    """Test Evo-Loop module"""
    
    def test_execution_engine(self):
        """Test execution engine"""
        from evo_loop.execution import ExecutionEngine, ExecutionStatus
        
        engine = ExecutionEngine(max_workers=2, timeout=5.0)
        self.assertIsNotNone(engine)
        
        # Test basic execution
        class MockIndividual:
            id = "test_001"
        
        result = engine.execute(MockIndividual())
        self.assertEqual(result.status, ExecutionStatus.COMPLETED)
    
    def test_feedback_processor(self):
        """Test feedback processor"""
        from evo_loop.feedback import FeedbackProcessor
        
        processor = FeedbackProcessor(window_size=50)
        self.assertIsNotNone(processor)
    
    def test_adaptation_mechanism(self):
        """Test adaptation mechanism"""
        from evo_loop.adaptation import AdaptationMechanism
        
        mechanism = AdaptationMechanism()
        self.assertIsNotNone(mechanism)
    
    def test_convergence_detector(self):
        """Test convergence detector"""
        from evo_loop.convergence import ConvergenceDetector, ConvergenceStatus
        
        detector = ConvergenceDetector(
            convergence_threshold=1e-6,
            stagnation_threshold=10
        )
        self.assertIsNotNone(detector)
    
    def test_result_manager(self):
        """Test result manager"""
        from evo_loop.result import ResultManager
        
        manager = ResultManager(save_dir="/tmp/test_results")
        self.assertIsNotNone(manager)


class TestFeedbackProcessing(unittest.TestCase):
    """Test feedback processing"""
    
    def test_feedback_trend(self):
        """Test feedback trend analysis"""
        from evo_loop.feedback import FeedbackProcessor
        
        processor = FeedbackProcessor()
        
        # Add some feedback
        class MockResult:
            individual_id = "test"
            fitness = 0.5
            status = None
            metrics = {}
            timestamp = 0
        
        for i in range(10):
            MockResult.fitness = 0.5 + i * 0.01
            processor.process_feedback(MockResult())
        
        trend = processor.get_feedback_trend()
        self.assertIn('trend', trend)


class TestConvergence(unittest.TestCase):
    """Test convergence detection"""
    
    def test_convergence_status(self):
        """Test convergence status determination"""
        from evo_loop.convergence import ConvergenceDetector, ConvergenceStatus
        import numpy as np
        
        detector = ConvergenceDetector()
        
        # Simulate convergence
        fitness = np.random.rand(20) * 0.1  # Low variance
        best = 0.9
        
        metrics = detector.check_convergence(fitness, best)
        self.assertIn(metrics.status.value, 
                     [s.value for s in ConvergenceStatus])


if __name__ == '__main__':
    unittest.main()
