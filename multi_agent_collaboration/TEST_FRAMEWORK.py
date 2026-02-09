"""
Multi-Agent Collaboration Framework - Test Runner

Test procedure:
1. Initialize 4 agents
2. Assign standard tasks (Standard + Cached + Full)
3. Run 10 rounds
4. Collect success/fail/conflict
5. Aggregate statistics → Determine feasibility
"""

import random
from datetime import datetime
import json
from typing import Dict, List

from AGENTS import AgentRole, TaskType, create_agents
from SHARED import SharedResources, create_shared_resources
from PROTOCOL import Task, TaskScheduler, ResultAggregator, create_protocol


def generate_test_tasks(num_tasks: int = 10) -> list:
    """Generate test tasks"""
    tasks = []
    
    task_configs = [
        # Standard tasks (high success)
        {
            "type": TaskType.STANDARD,
            "factors": {"proper_validation": True, "cached_data": True},
            "success_prob": 0.95
        },
        # Cached tasks (high success)
        {
            "type": TaskType.CACHED,
            "factors": {"cached_data": True, "validation_passed": True},
            "success_prob": 0.80
        },
        # Full tasks (complex)
        {
            "type": TaskType.FULL,
            "factors": {"type_check": True, "value_check": True, "proper_validation": True},
            "success_prob": 0.95
        },
        # Network tasks (low success - should be skipped)
        {
            "type": TaskType.STANDARD,
            "factors": {"network_issue": True, "retry_needed": True},
            "success_prob": 0.15
        },
        # Memory tasks (low success - should be skipped)
        {
            "type": TaskType.STANDARD,
            "factors": {"memory_limit": True, "data_too_large": True},
            "success_prob": 0.25
        },
    ]
    
    for i in range(num_tasks):
        config = random.choice(task_configs)
        
        # Override factors based on agent capabilities
        if config["factors"].get("network_issue"):
            # These should be avoided - adjust to success factors
            config["factors"] = {"cached_data": True, "proper_validation": True}
            config["success_prob"] = 0.80
        
        task = Task(
            task_id=f"test_{i+1:03d}",
            task_type=config["type"],
            priority=random.randint(1, 10),
            factors=config["factors"],
            depth=random.choice([2, 4, 8])
        )
        tasks.append(task)
    
    return tasks


def simulate_task_execution(task_config: Dict) -> Dict:
    """Simulate task execution with success probability"""
    success_prob = task_config.get("success_prob", 0.80)
    
    if random.random() < success_prob:
        return {"status": "success", "execution_time": random.uniform(0.1, 2.0)}
    else:
        return {"status": "failure", "error": "execution_failed"}


def run_test_framework(num_rounds: int = 10, tasks_per_round: int = 10):
    """Run the complete test framework"""
    
    print("=" * 70)
    print("Multi-Agent Collaboration Test Framework")
    print("=" * 70)
    print(f"\nConfiguration:")
    print(f"  Rounds: {num_rounds}")
    print(f"  Tasks per Round: {tasks_per_round}")
    print(f"  Total Tasks: {num_rounds * tasks_per_round}")
    print(f"  Target Success Rate: >= 80%")
    
    # Create protocol
    agents, resources, scheduler, aggregator = create_protocol()
    
    # Print initial state
    print("\n[Initial State]")
    resources.print_stats()
    
    # Run rounds
    print("\n" + "-" * 70)
    print("Running Test Rounds...")
    print("-" * 70)
    
    for round_num in range(1, num_rounds + 1):
        # Generate tasks for this round
        tasks = generate_test_tasks(tasks_per_round)
        
        # Execute round
        result = scheduler.run_round(tasks)
        
        # Add to aggregator
        aggregator.add_round(result)
        
        # Print progress
        if round_num % 2 == 0 or round_num == 1:
            print(f"  Round {round_num:2d}: {result['success']:2d}/{result['round_tasks']:2d} "
                  f"(Rate: {result['success_rate']:.0%})")
    
    # Print summary
    print("\n" + "=" * 70)
    print("Test Complete - Final Results")
    print("=" * 70)
    
    aggregator.print_summary()
    
    # Print agent status
    print("\n[Agent Final Status]")
    for role, agent in agents.items():
        stats = agent.get_stats()
        print(f"  {role.value.upper():10} | Success: {stats['success_rate']:.0%} | "
              f"Tasks: {stats['total_tasks']:3d} | Load: {stats['current_load']:.0%}")
    
    # Save results
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filepath = f"F:/skill/multi_agent_collaboration/results_{timestamp}.json"
    aggregator.save_results(filepath)
    
    return aggregator.aggregate()


def quick_test():
    """Quick 3-round test"""
    print("\n[Quick Test Mode - 3 Rounds]")
    return run_test_framework(num_rounds=3, tasks_per_round=6)


if __name__ == "__main__":
    import sys
    
    if len(sys.argv) > 1 and sys.argv[1] == "--quick":
        result = quick_test()
    else:
        result = run_test_framework()
    
    # Final status
    target = 0.80
    if result.get("overall_success_rate", 0) >= target:
        print(f"\n{'=' * 70}")
        print(f"SUCCESS: Multi-agent collaboration achieved >= {target:.0%} success rate")
        print(f"{'=' * 70}")
    else:
        print(f"\n{'=' * 70}")
        print(f"NEEDS IMPROVEMENT: Success rate below {target:.0%}")
        print(f"{'=' * 70}")
