#!/usr/bin/env python3
"""
Evo-AI Phase 1: 从思想实验到可运行系统

继承 Phase 0 三条公理，不引入 L6/L7，不修改涌现系统
目标: <10KB 极小可运行系统
"""

from dataclasses import dataclass
from typing import List, Dict
from random import uniform, choice, random

# === 配置 (继承 Phase 0 三条公理) ===
CONFIG = {
    'num_agents': 8,           # ≤10
    'max_cycles': 100,
    'task_pool_size': 30,
    'energy_efficiency_threshold': 0.05,  # Axiom 1
    'value_threshold': 0.5,              # Axiom 2
    'stable_preference_threshold': 0.15, # Axiom 3
}

# === 数据类 ===
@dataclass
class Agent:
    id: int
    energy: float = 100.0
    value: float = 0.5
    accepts: int = 0
    rejects: int = 0
    score: float = 0.0

@dataclass
class Task:
    id: int
    value: float
    cost: float
    is_valuable: bool = False
    
    def __post_init__(self):
        self.is_valuable = self.value > CONFIG['value_threshold']

class EvoSystem:
    """极小演化系统"""
    
    def __init__(self, cfg: dict = None):
        self.cfg = cfg or CONFIG
        self.agents = [Agent(i) for i in range(self.cfg['num_agents'])]
        self.tasks: List[Task] = []
        self.history: List[Dict] = []
        self._init_tasks()
    
    def _init_tasks(self):
        for i in range(self.cfg['task_pool_size']):
            v = uniform(0.6, 1.0) if random() > 0.5 else uniform(0.0, 0.4)
            self.tasks.append(Task(i, v, uniform(5, 15)))
    
    def _select(self, agent: Agent) -> Task:
        available = [t for t in self.tasks if t.cost <= agent.energy]
        return choice(available) if available else None
    
    def _evaluate(self, agent: Agent, task: Task) -> bool:
        eff = task.value / task.cost if task.cost > 0 else 0
        return eff >= self.cfg['energy_efficiency_threshold']
    
    def _execute(self, agent: Agent, task: Task) -> bool:
        if not self._evaluate(agent, task):
            agent.rejects += 1
            return False
        
        agent.energy -= task.cost
        agent.energy += uniform(1, 3) if task.is_valuable else uniform(0, 1)
        agent.accepts += 1
        agent.score = (agent.accepts - agent.rejects) / max(1, agent.accepts + agent.rejects)
        return True
    
    def run(self) -> Dict:
        for cycle in range(self.cfg['max_cycles']):
            for agent in self.agents:
                if (task := self._select(agent)) is not None:
                    self._execute(agent, task)
            
            self.history.append({
                'cycle': cycle,
                'avg_energy': sum(a.energy for a in self.agents) / len(self.agents),
                'avg_score': sum(a.score for a in self.agents) / len(self.agents),
                'total_accepts': sum(a.accepts for a in self.agents),
                'total_rejects': sum(a.rejects for a in self.agents),
            })
        
        return {'config': self.cfg, 'agents': [a.__dict__ for a in self.agents], 'history': self.history}

if __name__ == '__main__':
    result = EvoSystem().run()
    print(f"周期数: {len(result['history'])}")
    print(f"总接受: {result['history'][-1]['total_accepts']}")
    print(f"总拒绝: {result['history'][-1]['total_rejects']}")
