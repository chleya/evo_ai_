"""
Drifting Phase 2: Evo Integration Tests

Integration Targets:
1. Evo-AI → DriftingStrategyEvolution
2. Evo-Swarm → AgentDriftCoordination
3. Evo-Memory → PatternDriftMatching
4. Evo-Loop → DriftBasedExecution

Test coverage:
- Module imports
- Basic functionality
- Integration points
- Edge cases
"""

import sys
import os
import unittest
import random
from datetime import datetime
from typing import Dict, List

# Add parent directory to path for imports
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from evo_drifting.evo_ai_integration import (
    EvoAIDriftingIntegration,
    DriftStrategy,
    create_evo_ai_drifting
)

from evo_drifting.evo_swarm_integration import (
    EvoSwarmDriftingIntegration,
    AgentDriftState,
    SwarmDriftPattern,
    create_evo_swarm_drifting
)

from evo_drifting.evo_memory_integration import (
    EvoMemoryDriftingIntegration,
    DriftPatternMatch,
    PatternDriftRecord,
    create_evo_memory_drifting
)

from evo_drifting.evo_loop_integration import (
    EvoLoopDriftingIntegration,
    DriftExecutionTask,
    ExecutionResult,
    ExecutionMode,
    create_evo_loop_drifting
)


class TestEvoAIDriftingIntegration(unittest.TestCase):
    """Test Evo-AI Drifting Integration"""
    
    def setUp(self):
        self.integration = EvoAIDriftingIntegration()
    
    def test_initialization(self):
        """Test module initialization"""
        self.assertIsNotNone(self.integration)
        self.assertEqual(self.integration.current_preference, 0.0)
        self.assertEqual(len(self.integration.preference_history), 0)
    
    def test_integrate_evo_ai_state(self):
        """Test integrating Evo-AI state"""
        agent_states = [
            {'agent_id': 0, 'energy': 100},
            {'agent_id': 1, 'energy': 95}
        ]
        cycle_stats = {
            'valuable_accepts': 5,
            'non_valuable_accepts': 2,
            'rejections': 1
        }
        
        result = self.integration.integrate_evo_ai_state(
            agent_states, cycle_stats, agent_count=8
        )
        
        self.assertIn('preference_score', result)
        self.assertIn('drift_detected', result)
        self.assertIn('evolution_suggestions', result)
        self.assertIn('system_health', result)
    
    def test_preference_tracking(self):
        """Test preference history tracking"""
        preferences = [0.1, 0.15, 0.2, 0.25, 0.3]
        
        for pref in preferences:
            self.integration.preference_history.append(pref)
        
        trend = self.integration._get_preference_trend()
        self.assertEqual(trend['trend'], 'increasing')
        self.assertEqual(trend['current'], 0.3)
    
    def test_drift_detection(self):
        """Test drift detection"""
        # Add stable history
        self.integration.preference_history = [0.5, 0.51, 0.49]
        detected, direction = self.integration._detect_preference_drift()
        
        # Should not detect drift in stable history
        self.assertFalse(detected)
    
    def test_strategy_state_update(self):
        """Test strategy state updates"""
        preference = 0.3
        drift_detected = True
        
        result = self.integration._update_strategy_state(preference, drift_detected)
        
        self.assertIn('strategy_id', result)
        self.assertIn('stage', result)
        self.assertIn('fitness_score', result)
        self.assertEqual(result['drift_events_count'], 1)
    
    def test_system_health_assessment(self):
        """Test system health assessment"""
        self.integration.preference_history = [0.4, 0.42, 0.41, 0.43, 0.42]
        
        health = self.integration._assess_system_health()
        
        self.assertIn('healthy', health)
        self.assertIn('score', health)
        self.assertIn('reasons', health)
    
    def test_create_integration(self):
        """Test factory function"""
        config = {
            'drift_threshold': 0.2,
            'convergence_threshold': 0.7,
            'evolution_rate': 0.15
        }
        
        integration = create_evo_ai_drifting(config)
        
        self.assertIsInstance(integration, EvoAIDriftingIntegration)
        self.assertEqual(integration.drift_threshold, 0.2)


class TestEvoSwarmDriftingIntegration(unittest.TestCase):
    """Test Evo-Swarm Drifting Integration"""
    
    def setUp(self):
        self.integration = EvoSwarmDriftingIntegration(num_agents=5)
    
    def test_initialization(self):
        """Test module initialization"""
        self.assertIsNotNone(self.integration)
        self.assertEqual(len(self.integration.agent_states), 5)
    
    def test_agent_state_initialization(self):
        """Test agent states are properly initialized"""
        for agent_id, state in self.integration.agent_states.items():
            self.assertEqual(state.agent_id, agent_id)
            self.assertEqual(state.current_position, 0.5)
            self.assertEqual(state.drift_direction, 'stable')
            self.assertEqual(state.coordination_score, 0.5)
    
    def test_integrate_agent_decisions(self):
        """Test integrating agent decisions"""
        decisions = [
            {'agent_id': 0, 'task_value': 0.8, 'accepted': True, 'energy_change': 2},
            {'agent_id': 1, 'task_value': 0.3, 'accepted': False, 'energy_change': -1}
        ]
        
        result = self.integration.integrate_agent_decisions(decisions)
        
        self.assertIn('coherence_score', result)
        self.assertIn('pattern_detected', result)
        self.assertIn('coordination_needed', result)
        self.assertIn('agent_states_summary', result)
    
    def test_coherence_calculation(self):
        """Test swarm coherence calculation"""
        # All agents at same position = high coherence
        for state in self.integration.agent_states.values():
            state.current_position = 0.5
        
        coherence = self.integration._calculate_coherence()
        self.assertAlmostEqual(coherence, 1.0, places=1)
    
    def test_swarm_pattern_detection(self):
        """Test swarm pattern detection"""
        # Set up divergent positions
        self.integration.agent_states[0].current_position = 0.1
        self.integration.agent_states[1].current_position = 0.9
        self.integration.agent_states[2].current_position = 0.5
        
        coherence = self.integration._calculate_coherence()
        pattern = self.integration._detect_swarm_pattern(coherence)
        
        self.assertIsInstance(pattern, SwarmDriftPattern)
        self.assertIn('pattern_type', pattern.__dict__)
    
    def test_agent_coordination(self):
        """Test agent coordination actions"""
        # Set up agents with different positions
        self.integration.agent_states[0].current_position = 0.2
        self.integration.agent_states[1].current_position = 0.8
        
        actions = self.integration._coordinate_agents()
        
        # Should generate alignment actions
        self.assertTrue(len(actions) > 0)
    
    def test_agent_summary(self):
        """Test agent summary generation"""
        summary = self.integration._get_agent_summary()
        
        self.assertIn('total_agents', summary)
        self.assertIn('avg_position', summary)
        self.assertIn('avg_energy', summary)
        self.assertEqual(summary['total_agents'], 5)
    
    def test_create_integration(self):
        """Test factory function"""
        config = {
            'num_agents': 10,
            'coherence_threshold': 0.8,
            'coordination_rate': 0.15
        }
        
        integration = EvoSwarmDriftingIntegration(**config)
        
        self.assertIsInstance(integration, EvoSwarmDriftingIntegration)
        self.assertEqual(len(integration.agent_states), 10)


class TestEvoMemoryDriftingIntegration(unittest.TestCase):
    """Test Evo-Memory Drifting Integration"""
    
    def setUp(self):
        self.integration = EvoMemoryDriftingIntegration()
    
    def test_initialization(self):
        """Test module initialization"""
        self.assertIsNotNone(self.integration)
        self.assertEqual(len(self.integration.pattern_states), 0)
    
    def test_integrate_pattern_matching(self):
        """Test pattern matching integration"""
        current_state = {
            'task_value': 0.7,
            'energy_cost': 10,
            'success_rate': 0.8
        }
        stored_patterns = [
            {
                'pattern_id': 'p1',
                'pattern_features': {'task_value': 0.6, 'energy_cost': 12}
            },
            {
                'pattern_id': 'p2', 
                'pattern_features': {'task_value': 0.8, 'energy_cost': 8}
            }
        ]
        
        result = self.integration.integrate_pattern_matching(
            current_state, stored_patterns, 'task_selection'
        )
        
        self.assertIn('drift_detected', result)
        self.assertIn('drift_similarity', result)
        self.assertIn('strategy_suggestions', result)
        self.assertIn('pattern_stability', result)
    
    def test_pattern_state_tracking(self):
        """Test pattern state tracking"""
        state1 = {'task_value': 0.5, 'energy_cost': 10}
        state2 = {'task_value': 0.6, 'energy_cost': 12}
        
        result1 = self.integration._track_pattern_state('test', state1)
        result2 = self.integration._track_pattern_state('test', state2)
        
        self.assertFalse(result1['changed'])
        self.assertTrue(result2['changed'])
        self.assertIn('previous', result2)
        self.assertIn('current', result2)
    
    def test_drift_similarity_calculation(self):
        """Test drift similarity calculation"""
        current = {'task_value': 0.7, 'energy_cost': 10}
        patterns = [
            {'pattern_id': 'p1', 'pattern_features': {'task_value': 0.7, 'energy_cost': 10}},
            {'pattern_id': 'p2', 'pattern_features': {'task_value': 0.3, 'energy_cost': 5}}
        ]
        
        similarity = self.integration._calculate_drift_similarity(current, patterns)
        
        self.assertIn('similarity', similarity)
        self.assertIn('closest_pattern', similarity)
        self.assertEqual(similarity['closest_pattern'], 'p1')
    
    def test_drift_detection(self):
        """Test drift detection"""
        # Build up history
        for i in range(5):
            self.integration.state_history['test'].append({
                'state': {'task_value': 0.5 + i * 0.1}
            })
        
        current_state = {'task_value': 0.9}
        state_change = {'changed': True, 'changes': {'task_value': {'change': 0.2}}}
        
        detected, info = self.integration._detect_drift('test', current_state, state_change)
        
        self.assertTrue(detected)
        self.assertIn('drift_velocity', info)
        self.assertIn('drift_direction', info)
    
    def test_drift_pattern_matching(self):
        """Test drift pattern matching"""
        # Directly add to storage
        self.integration.drift_patterns['task_selection'].append(
            DriftPatternMatch(
                pattern_id='pattern_2',
                drift_type='converging',
                similarity=0.85,
                drift_velocity=0.02,
                confidence=0.8,
                match_reason='Test pattern',
                timestamp=datetime.now().isoformat()
            )
        )
        
        matches = self.integration._find_drift_patterns(
            {'task_value': 0.7}, True, 'task_selection'
        )
        
        self.assertTrue(len(matches) > 0)
    
    def test_pattern_stability_assessment(self):
        """Test pattern stability assessment"""
        # Build stable history
        for i in range(10):
            self.integration.state_history['stable'].append({
                'state': {'task_value': 0.5 + random.uniform(-0.02, 0.02)}
            })
        
        stability = self.integration._assess_pattern_stability('stable')
        
        self.assertIn('stable', stability)
        self.assertIn('volatility', stability)
        self.assertTrue(stability['stable'])
    
    def test_create_integration(self):
        """Test factory function"""
        config = {
            'similarity_threshold': 0.7,
            'velocity_threshold': 0.03,
            'history_window': 30
        }
        
        integration = create_evo_memory_drifting(config)
        
        self.assertIsInstance(integration, EvoMemoryDriftingIntegration)
        self.assertEqual(integration.similarity_threshold, 0.7)


class TestEvoLoopDriftingIntegration(unittest.TestCase):
    """Test Evo-Loop Drifting Integration"""
    
    def setUp(self):
        self.integration = EvoLoopDriftingIntegration()
    
    def test_initialization(self):
        """Test module initialization"""
        self.assertIsNotNone(self.integration)
        self.assertEqual(self.integration.default_mode, ExecutionMode.DRIFT_ADAPTIVE)
        self.assertEqual(len(self.integration.task_queue), 0)
    
    def test_integrate_execution(self):
        """Test execution integration"""
        task = {
            'type': 'task_execution',
            'priority': 0.7,
            'energy_budget': 15,
            'timeout': 30
        }
        
        result = self.integration.integrate_execution(task)
        
        self.assertIn('task_id', result)
        self.assertIn('execution_mode', result)
        self.assertIn('adjusted_params', result)
        self.assertIn('recommendations', result)
    
    def test_execute_task(self):
        """Test task execution"""
        # Add a task first
        task = {'type': 'test', 'priority': 0.5, 'energy_budget': 10}
        self.integration.integrate_execution(task)
        
        result = self.integration.execute_task()
        
        self.assertIsInstance(result, ExecutionResult)
        self.assertIn('task_id', result.__dict__)
        self.assertIn('success', result.__dict__)
        self.assertIn('accuracy', result.__dict__)
        self.assertIn('efficiency', result.__dict__)
    
    def test_execution_mode_determination(self):
        """Test execution mode determination"""
        # Test stable mode (no drift)
        self.integration.current_drift_state = {
            'drift_detected': False,
            'drift_magnitude': 0
        }
        mode = self.integration._determine_execution_mode()
        self.assertIn(mode, [ExecutionMode.STABLE, ExecutionMode.EXPLORATION])
    
    def test_task_adjustment_for_drift(self):
        """Test task parameter adjustment"""
        task = {'priority': 0.5, 'energy_budget': 10}
        
        # Test drift-guided adjustment
        self.integration.current_drift_state = {
            'drift_detected': True,
            'drift_magnitude': 0.4,
            'drift_direction': 'toward_valuable'
        }
        
        adjusted = self.integration._adjust_task_for_drift(
            task, ExecutionMode.DRIFT_GUIDED
        )
        
        self.assertGreater(adjusted['priority'], task['priority'])
    
    def test_execution_result_recording(self):
        """Test execution result recording"""
        task = DriftExecutionTask(
            task_id='test_123',
            task_type='test',
            priority=0.5,
            drift_sensitivity=0.5,
            expected_drift='stable',
            execution_params={'mode': 'stable'},
            created_at=datetime.now().isoformat()
        )
        
        result = ExecutionResult(
            task_id='test_123',
            success=True,
            accuracy=0.9,
            completeness=0.85,
            efficiency=0.8,
            drift_impact=0.1,
            execution_time=1.5,
            energy_change=5,
            notes='Test execution'
        )
        
        self.integration._record_execution(task, result)
        
        stats = self.integration.execution_stats
        self.assertEqual(stats['total_tasks'], 1)
        self.assertEqual(stats['successful_tasks'], 1)
    
    def test_execution_status(self):
        """Test execution status report"""
        status = self.integration.get_execution_status()
        
        self.assertIn('current_mode', status)
        self.assertIn('queue_size', status)
        self.assertIn('statistics', status)
        self.assertIn('recent_executions', status)
    
    def test_drift_state_update(self):
        """Test drift state update"""
        new_state = {
            'drift_detected': True,
            'drift_magnitude': 0.3,
            'drift_direction': 'toward_valuable'
        }
        
        self.integration.update_drift_state(new_state)
        
        self.assertEqual(
            self.integration.current_drift_state['drift_magnitude'], 0.3
        )
    
    def test_create_integration(self):
        """Test factory function"""
        config = {
            'default_mode': 'drift_guided',
            'drift_threshold': 0.2,
            'adaptation_rate': 0.15,
            'exploration_rate': 0.25
        }
        
        integration = create_evo_loop_drifting(config)
        
        self.assertIsInstance(integration, EvoLoopDriftingIntegration)
        self.assertEqual(integration.default_mode, ExecutionMode.DRIFT_GUIDED)


class TestIntegrationWorkflows(unittest.TestCase):
    """Test end-to-end integration workflows"""
    
    def test_full_drift_workflow(self):
        """Test complete drift workflow across all modules"""
        # Initialize all integrations
        ai_integration = create_evo_ai_drifting()
        swarm_integration = EvoSwarmDriftingIntegration(num_agents=5)
        memory_integration = create_evo_memory_drifting()
        loop_integration = create_evo_loop_drifting()
        
        # Step 1: Evo-AI generates state
        cycle_stats = {
            'valuable_accepts': 8,
            'non_valuable_accepts': 2,
            'rejections': 2
        }
        agent_states = [{'agent_id': i, 'energy': 100 - i * 5} for i in range(5)]
        
        ai_result = ai_integration.integrate_evo_ai_state(
            agent_states, cycle_stats, agent_count=5
        )
        
        # Step 2: Evo-Swarm coordinates agents
        decisions = [
            {'agent_id': i, 'task_value': 0.6 + i * 0.05, 'accepted': True, 'energy_change': 2}
            for i in range(5)
        ]
        
        swarm_result = swarm_integration.integrate_agent_decisions(decisions)
        
        # Step 3: Evo-Memory matches patterns
        current_state = {
            'task_value': 0.7,
            'energy_cost': 10,
            'acceptance_rate': 0.8
        }
        stored_patterns = [
            {'pattern_id': f'p{i}', 'pattern_features': {'task_value': 0.5 + i * 0.1}}
            for i in range(5)
        ]
        
        memory_result = memory_integration.integrate_pattern_matching(
            current_state, stored_patterns
        )
        
        # Step 4: Evo-Loop executes tasks
        drift_state = {
            'drift_detected': ai_result['drift_detected'],
            'drift_magnitude': abs(ai_result['preference_score']),
            'drift_direction': ai_result.get('drift_direction', 'stable')
        }
        
        loop_integration.update_drift_state(drift_state)
        
        task = {'type': 'drift_adaptive', 'priority': 0.7, 'energy_budget': 15}
        loop_result = loop_integration.integrate_execution(task)
        
        # Verify all results
        self.assertIn('preference_score', ai_result)
        self.assertIn('coherence_score', swarm_result)
        self.assertIn('drift_similarity', memory_result)
        self.assertIn('execution_mode', loop_result)
    
    def test_drift_adaptation_cycle(self):
        """Test drift adaptation cycle"""
        ai = EvoAIDriftingIntegration()
        swarm = EvoSwarmDriftingIntegration(num_agents=4)
        
        # Simulate gradual drift
        for cycle in range(10):
            # Evo-AI cycle stats showing drift
            valuable = 5 + cycle
            non_valuable = max(0, 5 - cycle)
            rejections = max(1, 5 - cycle // 2)
            
            cycle_stats = {
                'valuable_accepts': valuable,
                'non_valuable_accepts': non_valuable,
                'rejections': rejections
            }
            
            ai_result = ai.integrate_evo_ai_state([], cycle_stats, 4)
            
            # Swarm coordination
            swarm_decisions = [
                {'agent_id': i, 'task_value': 0.5 + (i + cycle) * 0.05, 'accepted': True}
                for i in range(4)
            ]
            swarm_result = swarm.integrate_agent_decisions(swarm_decisions)
        
        # Verify drift was detected or preference changed significantly
        final_pref = ai.current_preference
        drift_events = len(ai.drift_events)
        
        self.assertTrue(
            drift_events > 0 or final_pref > 0.3,
            f"Expected drift detection or preference change: drift_events={drift_events}, final_pref={final_pref}"
        )


def run_integration_tests():
    """Run all integration tests and return results"""
    loader = unittest.TestLoader()
    suite = unittest.TestSuite()
    
    # Add all test classes
    suite.addTests(loader.loadTestsFromTestCase(TestEvoAIDriftingIntegration))
    suite.addTests(loader.loadTestsFromTestCase(TestEvoSwarmDriftingIntegration))
    suite.addTests(loader.loadTestsFromTestCase(TestEvoMemoryDriftingIntegration))
    suite.addTests(loader.loadTestsFromTestCase(TestEvoLoopDriftingIntegration))
    suite.addTests(loader.loadTestsFromTestCase(TestIntegrationWorkflows))
    
    # Run tests
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)
    
    return result


if __name__ == '__main__':
    print("=" * 70)
    print("Drifting Phase 2: Evo Integration Tests")
    print("=" * 70)
    
    result = run_integration_tests()
    
    print("\n" + "=" * 70)
    print("Test Summary")
    print("=" * 70)
    print(f"Tests Run: {result.testsRun}")
    print(f"Failures: {len(result.failures)}")
    print(f"Errors: {len(result.errors)}")
    print(f"Success: {result.wasSuccessful()}")
    
    if result.wasSuccessful():
        print("\n✓ All integration tests passed!")
    else:
        print("\n✗ Some tests failed. Check output above.")
    
    sys.exit(0 if result.wasSuccessful() else 1)
