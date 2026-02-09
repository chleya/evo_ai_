"""
Multi-Agent Collaboration Framework - Communication Protocol

Handles:
- Task assignment
- Conflict resolution
- Result aggregation
"""

from dataclasses import dataclass
from typing import Dict, List, Optional, Any, Tuple
from enum import Enum
from datetime import datetime
import random
import json

from AGENTS import Agent, AgentRole, TaskType, create_agents
from SHARED import SharedResources, create_shared_resources


class MessageType(Enum):
    TASK = "task"
    RESULT = "result"
    CONFLICT = "conflict"
    QUERY = "query"
    RESPONSE = "response"


@dataclass
class Task:
    """Task to be assigned"""
    task_id: str
    task_type: TaskType
    priority: int  # 1-10
    factors: Dict  # For outcome prediction
    depth: int = 2  # For DFA
    payload: Dict = None
    
    def __post_init__(self):
        if self.payload is None:
            self.payload = {}


@dataclass
class Message:
    """Agent Message"""
    msg_type: MessageType
    sender: AgentRole
    receiver: AgentRole
    content: Any
    timestamp: str = None
    
    def __post_init__(self):
        if self.timestamp is None:
            self.timestamp = datetime.now().isoformat()


class TaskScheduler:
    """Task Assignment Scheduler"""
    
    def __init__(self, agents: Dict[AgentRole, Agent], resources: SharedResources):
        self.agents = agents
        self.resources = resources
        self.task_queue: List[Task] = []
        self.executed_tasks: List[Dict] = []
        self.conflicts: List[Dict] = []
    
    def add_task(self, task: Task):
        """Add task to queue"""
        self.task_queue.append(task)
        self.task_queue.sort(key=lambda t: -t.priority)  # Sort by priority
    
    def assign_task(self, task: Task) -> Tuple[Agent, Dict]:
        """Assign task to best-fit agent"""
        # Filter capable agents
        capable = [(r, a) for r, a in self.agents.items() if a.can_handle(task.task_type)]
        
        if not capable:
            return None, {"status": "no_capable_agent", "task": task.task_id}
        
        # Select least loaded capable agent
        capable.sort(key=lambda x: x[1].get_load())
        selected_role, selected_agent = capable[0]
        
        # Check for conflicts
        conflict = self._check_conflict(task, selected_agent)
        if conflict:
            return None, conflict
        
        return selected_agent, {"status": "assigned", "agent": selected_role.value}
    
    def _check_conflict(self, task: Task, agent: Agent) -> Optional[Dict]:
        """Check for conflicts with other tasks"""
        # Simulate conflict detection
        if random.random() < 0.05:  # 5% conflict rate
            conflict_info = {
                "status": "conflict",
                "task": task.task_id,
                "agent": agent.role.value,
                "type": random.choice(["resource", "priority", "capability"])
            }
            self.conflicts.append(conflict_info)
            return conflict_info
        return None
    
    def execute_task(self, task: Task) -> Dict:
        """Execute a task through the system"""
        agent, assignment = self.assign_task(task)
        
        if agent is None:
            return {
                "task_id": task.task_id,
                "status": "failed",
                "reason": assignment["status"]
            }
        
        # Use outcome module to predict success
        predicted_success = self.resources.outcome.predict_success({
            "factors": task.factors,
            "type": task.task_type.value
        })
        
        # Execute task
        result = agent.assign_task({
            "task_id": task.task_id,
            "task_type": task.task_type.value,
            "factors": task.factors,
            "predicted_success": predicted_success
        })
        
        # Record result
        actual_success = result["status"] == "success"
        self.resources.outcome.record(task.factors, result["status"])
        self.resources.dfa.learn(task, actual_success)
        
        execution_result = {
            "task_id": task.task_id,
            "assigned_agent": agent.role.value,
            "predicted_success": predicted_success,
            "actual_success": actual_success,
            "status": result["status"],
            "execution_time": result.get("execution_time", 0)
        }
        
        self.executed_tasks.append(execution_result)
        
        return execution_result
    
    def run_round(self, tasks: List[Task]) -> Dict:
        """Execute a round of tasks"""
        results = []
        
        for task in tasks:
            result = self.execute_task(task)
            results.append(result)
        
        # Aggregate results
        success_count = sum(1 for r in results if r.get("actual_success"))
        total = len(results)
        
        return {
            "round_tasks": total,
            "success": success_count,
            "failure": total - success_count,
            "success_rate": success_count / total if total > 0 else 0,
            "results": results
        }
    
    def get_stats(self) -> Dict:
        """Get scheduler statistics"""
        return {
            "queue_size": len(self.task_queue),
            "executed_count": len(self.executed_tasks),
            "conflict_count": len(self.conflicts),
            "agents": {r.value: a.get_stats() for r, a in self.agents.items()},
            "resources": self.resources.get_all_stats()
        }


class ResultAggregator:
    """Aggregates results from multiple rounds"""
    
    def __init__(self):
        self.rounds: List[Dict] = []
    
    def add_round(self, round_result: Dict):
        """Add round result"""
        self.rounds.append(round_result)
    
    def aggregate(self) -> Dict:
        """Aggregate all rounds"""
        if not self.rounds:
            return {"status": "no_data"}
        
        total_tasks = sum(r["round_tasks"] for r in self.rounds)
        total_success = sum(r["success"] for r in self.rounds)
        
        agent_stats = {}
        for r in self.rounds:
            for res in r.get("results", []):
                agent = res.get("assigned_agent", "unknown")
                if agent not in agent_stats:
                    agent_stats[agent] = {"success": 0, "total": 0}
                agent_stats[agent]["total"] += 1
                if res.get("actual_success"):
                    agent_stats[agent]["success"] += 1
        
        return {
            "total_rounds": len(self.rounds),
            "total_tasks": total_tasks,
            "total_success": total_success,
            "overall_success_rate": total_success / total_tasks if total_tasks > 0 else 0,
            "agent_stats": agent_stats,
            "per_round": self.rounds
        }
    
    def print_summary(self):
        """Print aggregation summary"""
        agg = self.aggregate()
        
        print("\n" + "=" * 70)
        print("Multi-Agent Collaboration Test - Summary")
        print("=" * 70)
        
        print(f"\n[Rounds]")
        print(f"  Total Rounds: {agg['total_rounds']}")
        print(f"  Total Tasks: {agg['total_tasks']}")
        print(f"  Overall Success Rate: {agg['overall_success_rate']:.1%}")
        
        print(f"\n[Agent Performance]")
        for agent, stats in agg.get("agent_stats", {}).items():
            rate = stats["success"] / stats["total"] if stats["total"] > 0 else 0
            print(f"  {agent}: {stats['success']}/{stats['total']} = {rate:.0%}")
        
        # Target check
        target = 0.80
        if agg["overall_success_rate"] >= target:
            print(f"\n[PASS] Collaboration Success Rate >= {target:.0%}")
        else:
            print(f"\n[NEED IMPROVEMENT] Gap: {target - agg['overall_success_rate']:.0%}")
    
    def save_results(self, filepath: str):
        """Save results to file"""
        agg = self.aggregate()
        with open(filepath, 'w') as f:
            json.dump(agg, f, indent=2)
        print(f"\nResults saved to: {filepath}")


def create_protocol() -> Tuple[Dict, SharedResources, TaskScheduler, ResultAggregator]:
    """Create protocol components"""
    agents = create_agents()
    resources = create_shared_resources()
    scheduler = TaskScheduler(agents, resources)
    aggregator = ResultAggregator()
    
    return agents, resources, scheduler, aggregator
