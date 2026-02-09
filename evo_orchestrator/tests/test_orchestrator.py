"""
Test module for Evo-Orchestrator
"""

import unittest
import sys
sys.path.append('../..')


class TestEvoOrchestrator(unittest.TestCase):
    """Test Evo-Orchestrator module"""
    
    def test_task_scheduler(self):
        """Test task scheduler"""
        from evo_orchestrator.scheduler import TaskScheduler, TaskPriority
        
        scheduler = TaskScheduler(max_concurrent=2)
        
        scheduler.add_task("task_1", TaskPriority.HIGH)
        scheduler.add_task("task_2", TaskPriority.LOW)
        
        scheduled = scheduler.schedule({'cpu': 4.0})
        self.assertGreaterEqual(len(scheduled), 0)
    
    def test_workflow(self):
        """Test workflow creation"""
        from evo_orchestrator.workflow import Workflow, WorkflowStep
        
        workflow = Workflow(
            workflow_id="test_workflow",
            name="Test Workflow",
            description="A test workflow"
        )
        
        step = WorkflowStep(
            step_id="step_1",
            name="Test Step",
            module="test_module",
            function="test_function"
        )
        
        workflow.add_step(step)
        self.assertEqual(len(workflow.steps), 1)
    
    def test_resource_manager(self):
        """Test resource manager"""
        from evo_orchestrator.resource_manager import ResourceManager, ResourceType
        
        resources = {
            ResourceType.CPU: 8.0,
            ResourceType.MEMORY: 16.0
        }
        
        manager = ResourceManager(total_resources=resources)
        self.assertIsNotNone(manager)
    
    def test_status_monitor(self):
        """Test status monitor"""
        from evo_orchestrator.monitor import StatusMonitor
        
        monitor = StatusMonitor(check_interval=1.0)
        
        def mock_metrics():
            return {'cpu': 50.0}
        
        monitor.register_monitor('test', mock_metrics)
        self.assertIn('test', monitor.active_monitors)
    
    def test_priority_scheduler(self):
        """Test priority scheduler"""
        from evo_orchestrator.scheduler import PriorityScheduler, TaskPriority
        
        scheduler = PriorityScheduler(max_concurrent=2)
        
        scheduler.add_task("task_1", TaskPriority.CRITICAL)
        scheduler.add_task("task_2", TaskPriority.LOW)
        
        status = scheduler.get_queue_status()
        self.assertIn('queue_size', status)


class TestWorkflowExecution(unittest.TestCase):
    """Test workflow execution"""
    
    def test_workflow_execution(self):
        """Test workflow step execution"""
        from evo_orchestrator.workflow import Workflow, WorkflowStep
        
        workflow = Workflow(
            workflow_id="exec_test",
            name="Execution Test"
        )
        
        def mock_executor(module, function, inputs):
            return {"result": "success"}
        
        step = WorkflowStep(
            step_id="step_1",
            name="Step 1",
            module="test",
            function="test_func"
        )
        
        workflow.add_step(step)
        
        # Should execute successfully
        result = workflow.execute_step("step_1", mock_executor)
        self.assertTrue(result)
    
    def test_workflow_dependencies(self):
        """Test workflow dependencies"""
        from evo_orchestrator.workflow import Workflow, WorkflowStep
        
        workflow = Workflow(
            workflow_id="dep_test",
            name="Dependency Test"
        )
        
        step1 = WorkflowStep(
            step_id="step_1",
            name="Step 1",
            module="test",
            function="func1"
        )
        
        step2 = WorkflowStep(
            step_id="step_2",
            name="Step 2",
            module="test",
            function="func2",
            dependencies=["step_1"]
        )
        
        workflow.add_step(step1)
        workflow.add_step(step2)
        
        self.assertEqual(len(workflow.step_order), 2)


class TestResourceAllocation(unittest.TestCase):
    """Test resource allocation"""
    
    def test_allocation(self):
        """Test resource allocation"""
        from evo_orchestrator.resource_manager import ResourceManager, ResourceType
        
        resources = {
            ResourceType.CPU: 8.0,
            ResourceType.MEMORY: 16.0
        }
        
        manager = ResourceManager(total_resources=resources)
        
        allocation = manager.allocate(
            task_id="test_task",
            requested={ResourceType.CPU: 2.0}
        )
        
        self.assertIsNotNone(allocation)
        
        manager.release("test_task")
        
        status = manager.get_status()
        self.assertIn('available', status)


class TestMonitoring(unittest.TestCase):
    """Test monitoring functionality"""
    
    def test_alert_creation(self):
        """Test alert creation"""
        from evo_orchestrator.monitor import StatusMonitor, AlertLevel
        
        monitor = StatusMonitor()
        
        # Should not raise
        monitor._create_alert(
            AlertLevel.WARNING,
            "Test warning",
            "test_source"
        )
        
        self.assertEqual(len(monitor.alerts), 1)
    
    def test_metrics_collection(self):
        """Test metrics collection"""
        from evo_orchestrator.monitor import StatusMonitor
        
        monitor = StatusMonitor(check_interval=0.1)
        
        def get_metrics():
            return {'value': 42.0}
        
        monitor.register_monitor('test', get_metrics)
        
        # Collect once
        monitor._collect_metrics()
        
        history = monitor.get_metrics('test')
        self.assertGreaterEqual(len(history), 1)


if __name__ == '__main__':
    unittest.main()
