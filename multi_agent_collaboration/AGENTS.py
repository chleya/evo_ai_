"""
Multi-Agent Collaboration Framework - Agent Definitions

Four specialized agents with different capabilities:
- Personal: Daily light tasks
- Dev: Development tasks
- Work: Production tasks
- Research: Exploration tasks
"""

from dataclasses import dataclass
from enum import Enum
from typing import Dict, List, Optional, Any
from datetime import datetime
import random
import json


class AgentRole(Enum):
    PERSONAL = "personal"
    DEV = "dev"
    WORK = "work"
    RESEARCH = "research"


class TaskType(Enum):
    LIGHT = "light"          # Personal: Quick responses
    CODE = "code"            # Dev: Coding tasks
    EXECUTION = "execution"   # Work: Production tasks
    EXPLORATION = "exploration"  # Research: Experiments
    STANDARD = "standard"     # Common tasks
    CACHED = "cached"         # Memory-rich tasks
    FULL = "full"            # Complex tasks


@dataclass
class AgentConfig:
    role: AgentRole
    priority: int  # 1-10, higher = more priority
    capabilities: List[str]
    max_concurrent: int = 3
    timeout_seconds: int = 300


class Agent:
    """Base Agent Class"""
    
    def __init__(self, config: AgentConfig):
        self.role = config.role
        self.priority = config.priority
        self.capabilities = config.capabilities
        self.max_concurrent = config.max_concurrent
        self.timeout_seconds = config.timeout_seconds
        
        self.task_history: List[Dict] = []
        self.success_count = 0
        self.failure_count = 0
        self.current_tasks = 0
        
        self.state = "idle"
    
    def can_handle(self, task_type: TaskType) -> bool:
        """Check if agent can handle this task type"""
        return task_type.value in self.capabilities
    
    def get_load(self) -> float:
        """Get current load (0.0 - 1.0)"""
        return self.current_tasks / self.max_concurrent
    
    def assign_task(self, task: Dict) -> Dict:
        """Assign a task to this agent"""
        if self.current_tasks >= self.max_concurrent:
            return {"status": "rejected", "reason": "max_concurrent"}
        
        self.current_tasks += 1
        self.state = "working"
        
        # Simulate task execution
        result = self._execute_task(task)
        
        self.current_tasks -= 1
        self.task_history.append({
            "task": task,
            "result": result,
            "timestamp": datetime.now().isoformat()
        })
        
        if result["status"] == "success":
            self.success_count += 1
        else:
            self.failure_count += 1
        
        if self.current_tasks == 0:
            self.state = "idle"
        
        return result
    
    def _execute_task(self, task: Dict) -> Dict:
        """Execute task - override in subclasses"""
        return {"status": "success", "output": task}
    
    def get_stats(self) -> Dict:
        """Get agent statistics"""
        total = self.success_count + self.failure_count
        rate = self.success_count / total if total > 0 else 0
        
        return {
            "role": self.role.value,
            "priority": self.priority,
            "success_rate": rate,
            "total_tasks": total,
            "current_load": self.get_load(),
            "state": self.state
        }


# Agent Configurations
AGENT_CONFIGS = {
    AgentRole.PERSONAL: AgentConfig(
        role=AgentRole.PERSONAL,
        priority=3,
        capabilities=["light", "standard", "cached"],
        max_concurrent=5,
        timeout_seconds=60
    ),
    AgentRole.DEV: AgentConfig(
        role=AgentRole.DEV,
        priority=7,
        capabilities=["code", "standard", "full"],
        max_concurrent=3,
        timeout_seconds=300
    ),
    AgentRole.WORK: AgentConfig(
        role=AgentRole.WORK,
        priority=9,
        capabilities=["execution", "standard", "cached", "full"],
        max_concurrent=5,
        timeout_seconds=600
    ),
    AgentRole.RESEARCH: AgentConfig(
        role=AgentRole.RESEARCH,
        priority=5,
        capabilities=["exploration", "standard", "full"],
        max_concurrent=2,
        timeout_seconds=900
    ),
}


def create_agents() -> Dict[AgentRole, Agent]:
    """Create all four agents"""
    agents = {}
    for role, config in AGENT_CONFIGS.items():
        agents[role] = Agent(config)
    return agents


def print_agent_status(agents: Dict[AgentRole, Agent]):
    """Print current agent status"""
    print("\n" + "=" * 70)
    print("Agent Status")
    print("=" * 70)
    
    for role, agent in agents.items():
        stats = agent.get_stats()
        print(f"\n[{role.value.upper()}]")
        print(f"  State: {stats['state']}")
        print(f"  Load: {stats['current_load']:.0%}")
        print(f"  Success Rate: {stats['success_rate']:.0%}")
        print(f"  Total Tasks: {stats['total_tasks']}")
