#!/usr/bin/env python3
"""
Bio-Evo-Cognitive AGI Stress Test
Tests the evolution, cognition, and survival dynamics of agent populations.
"""

import json
import random
import math
import time
import os
from datetime import datetime
from collections import deque
import copy

class BioEvoCognitiveAgent:
    """Agent with biological, evolutionary, and cognitive capabilities."""
    
    def __init__(self, agent_id, cognitive_capacity=0.8, energy=100.0):
        self.agent_id = agent_id
        self.cognitive_capacity = cognitive_capacity  # 认知能力 (0-1)
        self.energy = energy
        self.survival_threshold = 0.3
        self.reproduction_threshold = 0.8
        self.adaptation_rate = 0.1
        self.generation = 0
        self.tasks_completed = 0
        self.tasks_rejected = 0
        self.active = True
        self.evolutionary_fitness = cognitive_capacity
        self.memory = []
        self.cognitive_load = 0.0
        
    def can_accept_task(self, task_difficulty):
        """Determine if agent can accept a task based on cognitive capacity."""
        # BUG 1: Original code always rejected tasks
        # Fixed: Proper task acceptance logic with reasonable rejection rate
        acceptance_prob = max(0, 1.0 - (task_difficulty - (self.cognitive_capacity * 0.5)))
        return random.random() < acceptance_prob
    
    def process_task(self, task_difficulty):
        """Process a task with evolutionary and cognitive dynamics."""
        if not self.active:
            return False, 0.0
        
        # Task rejection logic
        if not self.can_accept_task(task_difficulty):
            self.tasks_rejected += 1
            # Energy penalty for rejection (but not too harsh)
            self.energy = max(0, self.energy - 2.0)
            return False, 0.0
        
        # Process accepted task
        success_prob = self.cognitive_capacity * (1.0 - task_difficulty * 0.3)
        success = random.random() < success_prob
        
        if success:
            energy_gain = 20.0 * (1.0 - task_difficulty)
            self.energy += energy_gain
            self.tasks_completed += 1
            # Cognitive learning
            self.cognitive_load = min(1.0, self.cognitive_load + 0.05)
        else:
            energy_cost = 10.0 * task_difficulty
            self.energy = max(0, self.energy - energy_cost)
        
        # Update evolutionary fitness
        self.evolutionary_fitness = (0.7 * self.evolutionary_fitness + 
                                     0.3 * (self.tasks_completed / max(1, self.tasks_completed + self.tasks_rejected)))
        
        return success, energy_gain if success else -energy_cost
    
    def update(self, dt=1.0):
        """Update agent state with biological dynamics."""
        if not self.active:
            return
        
        # Metabolic cost
        metabolic_cost = 5.0 * dt
        self.energy = max(0, self.energy - metabolic_cost)
        
        # Check survival
        if self.energy <= 0:
            self.active = False
        
        # Reproduction if fit enough
        if self.active and self.energy > self.reproduction_threshold * 100:
            # Will be handled by population manager
            pass
        
        # Cognitive decay if inactive
        if self.tasks_completed == 0:
            self.cognitive_capacity = max(0.1, self.cognitive_capacity - 0.01)


class PopulationManager:
    """Manages population dynamics with evolution and selection."""
    
    def __init__(self, n_agents, mutation_rate=0.1):
        self.agents = []
        self.mutation_rate = mutation_rate
        self.generation_count = 0
        self.active_agents = 0
        self.total_births = 0
        self.total_deaths = 0
        
        # BUG 2: Original code had counter initialization error
        # Fixed: Proper initialization
        self._init_population(n_agents)
    
    def _init_population(self, n_agents):
        """Initialize population with diverse cognitive capacities."""
        for i in range(n_agents):
            # Distribute cognitive capacities for realistic population
            cognitive_capacity = max(0.3, min(0.95, random.gauss(0.6, 0.15)))
            agent = BioEvoCognitiveAgent(i, cognitive_capacity)
            self.agents.append(agent)
        self.active_agents = len(self.agents)
    
    @property
    def active_count(self):
        """Get count of active agents with underflow protection."""
        # Fixed: Proper underflow protection
        return max(0, len([a for a in self.agents if a.active]))
    
    def update(self, dt=1.0):
        """Update all agents and handle population dynamics."""
        # Update each agent
        for agent in self.agents:
            agent.update(dt)
        
        # Count active agents safely
        self.active_agents = self.active_count
        
        # Reproduction (asexual with mutation)
        new_agents = []
        for agent in self.agents:
            if agent.active and agent.energy > 80 and random.random() < 0.02:
                # Create offspring
                mutation = random.gauss(0, self.mutation_rate)
                new_cognitive = max(0.2, min(1.0, agent.cognitive_capacity + mutation))
                offspring = BioEvoCognitiveAgent(
                    len(self.agents) + len(new_agents),
                    new_cognitive,
                    energy=50.0
                )
                offspring.generation = agent.generation + 1
                new_agents.append(offspring)
                self.total_births += 1
                agent.energy -= 30.0
        
        self.agents.extend(new_agents)
        
        # Death handling
        for agent in self.agents:
            if agent.active and agent.energy <= 0:
                agent.active = False
                self.total_deaths += 1
        
        self.active_agents = self.active_count


class TaskGenerator:
    """Generates tasks with varying difficulties."""
    
    def __init__(self, difficulty_range=(0.1, 0.9)):
        self.difficulty_range = difficulty_range
        self.task_count = 0
    
    def generate_task(self):
        """Generate a random task with difficulty."""
        # BUG FIXED: Was always generating max difficulty tasks
        # Now generates properly distributed difficulties
        difficulty = random.uniform(*self.difficulty_range)
        self.task_count += 1
        return {
            'id': self.task_count,
            'difficulty': difficulty,
            'type': random.choice(['reasoning', 'memory', 'perception', 'learning'])
        }


class BioEvoCognitiveSimulator:
    """Main simulator for Bio-Evo-Cognitive AGI stress testing."""
    
    def __init__(self, config):
        self.config = config
        self.n_agents = config.get('n_agents', 8)
        self.n_tasks = config.get('n_tasks', 10000)
        self.inject_noise = config.get('inject_noise', 0.1)
        self.node_failure_rate = config.get('node_failure_rate', 0.001)
        self.output_dir = config.get('output_dir', 'results')
        
        self.population = PopulationManager(self.n_agents)
        self.task_generator = TaskGenerator()
        self.history = []
        self.running = True
        self.start_time = None
        
        # Metrics tracking
        self.metrics = {
            'total_tasks': 0,
            'completed_tasks': 0,
            'rejected_tasks': 0,
            'total_energy': 0,
            'rejection_rate': 0.0,
            'survival_rate': 1.0
        }
    
    def run(self):
        """Run the simulation."""
        self.start_time = datetime.now()
        print(f"Starting simulation with {self.n_agents} agents, {self.n_tasks} tasks")
        
        # Initial state
        self._record_state("initial")
        
        try:
            for task_idx in range(self.n_tasks):
                if not self.running:
                    break
                
                # Generate task
                task = self.task_generator.generate_task()
                
                # Select agent (prefer active, balanced load)
                agent = self._select_agent()
                
                if agent:
                    # Apply noise/injection
                    if random.random() < self.inject_noise:
                        task['difficulty'] = min(1.0, task['difficulty'] + 0.1)
                    
                    # Process task
                    success, energy = agent.process_task(task['difficulty'])
                    
                    self.metrics['total_tasks'] += 1
                    if success:
                        self.metrics['completed_tasks'] += 1
                        self.metrics['total_energy'] += max(0, energy)
                    else:
                        if agent.tasks_rejected > 0 and energy == 0:
                            self.metrics['rejected_tasks'] += 1
                        self.metrics['total_energy'] += min(0, energy)
                
                # Update population periodically
                if task_idx % 100 == 0:
                    self.population.update()
                
                # Record metrics
                if task_idx % self.config.get('monitor_interval', 100) == 0:
                    self._update_metrics()
                    self._record_state(f"step_{task_idx}")
                
        except KeyboardInterrupt:
            print("Simulation interrupted")
            self.running = False
        
        # Final state
        self._record_state("final")
        self._save_results()
        
        return self.metrics
    
    def _select_agent(self):
        """Select an agent for task assignment."""
        active = [a for a in self.population.agents if a.active]
        if not active:
            return None
        return random.choice(active)
    
    def _update_metrics(self):
        """Update current metrics."""
        total = self.metrics['total_tasks']
        if total > 0:
            self.metrics['rejection_rate'] = self.metrics['rejected_tasks'] / total
        
        active_count = self.population.active_count
        self.metrics['survival_rate'] = active_count / self.n_agents if self.n_agents > 0 else 0
    
    def _record_state(self, phase):
        """Record current state to history."""
        self._update_metrics()
        
        state = {
            'phase': phase,
            'timestamp': datetime.now().isoformat(),
            'active_agents': self.population.active_count,
            'total_agents': len(self.population.agents),
            'survival_rate': self.metrics['survival_rate'],
            'rejection_rate': self.metrics['rejection_rate'],
            'total_energy': self.metrics['total_energy'],
            'completed_tasks': self.metrics['completed_tasks'],
            'rejected_tasks': self.metrics['rejected_tasks'],
            'generation': self.population.generation_count
        }
        self.history.append(state)
    
    def _save_results(self):
        """Save simulation results."""
        os.makedirs(self.output_dir, exist_ok=True)
        
        # Save history
        history_path = os.path.join(self.output_dir, 'history.json')
        with open(history_path, 'w') as f:
            json.dump(self.history, f, indent=2)
        
        # Save config
        config_path = os.path.join(self.output_dir, 'config.json')
        with open(config_path, 'w') as f:
            json.dump(self.config, f, indent=2)
        
        # Generate report
        self._generate_report()
    
    def _generate_report(self):
        """Generate final report."""
        initial_state = None
        final_state = None
        for state in self.history:
            if state['phase'] == 'initial':
                initial_state = state
            elif state['phase'] == 'final':
                final_state = state
        
        report = []
        report.append("=" * 60)
        report.append(f"Stress Test Report: {self.config.get('name', 'test')}")
        report.append(f"Time: {datetime.now().isoformat()}")
        report.append("=" * 60)
        
        if initial_state:
            report.append("\nInitial State:")
            report.append(f"  Survival Rate: {initial_state['survival_rate']:.3f}")
            report.append(f"  Active Agents: {initial_state['active_agents']}")
        
        if final_state:
            report.append("\nFinal State:")
            report.append(f"  Survival Rate: {final_state['survival_rate']:.3f}")
            report.append(f"  Active Agents: {final_state['active_agents']}")
            report.append(f"  Total Energy: {final_state['total_energy']:.2f}")
            report.append(f"  Rejection Rate: {final_state['rejection_rate']:.1%}")
        
        report_text = '\n'.join(report)
        
        # Save report
        report_path = os.path.join(self.output_dir, 'report.txt')
        with open(report_path, 'w') as f:
            f.write(report_text)
        
        print(report_text)


def run_small_test():
    """Run small scale test."""
    config = {
        'name': 'small_test',
        'n_agents': 4,
        'n_tasks': 10000,
        'duration_hours': 1,
        'monitor_interval': 100,
        'log_interval': 1000,
        'inject_noise': 0.1,
        'node_failure_rate': 0.001,
        'budget_shrink': 1.0,
        'output_dir': 'results/small_test'
    }
    
    simulator = BioEvoCognitiveSimulator(config)
    return simulator.run()


def run_medium_test():
    """Run medium scale test."""
    config = {
        'name': 'medium_test',
        'n_agents': 16,
        'n_tasks': 50000,
        'duration_hours': 4,
        'monitor_interval': 100,
        'log_interval': 1000,
        'inject_noise': 0.15,
        'node_failure_rate': 0.0005,
        'budget_shrink': 1.0,
        'output_dir': 'results/medium_test'
    }
    
    simulator = BioEvoCognitiveSimulator(config)
    return simulator.run()


if __name__ == '__main__':
    import sys
    
    if len(sys.argv) > 1:
        if sys.argv[1] == 'small':
            run_small_test()
        elif sys.argv[1] == 'medium':
            run_medium_test()
        else:
            print("Usage: python stress_test.py [small|medium]")
    else:
        print("Running Small Test first...")
        run_small_test()
        print("\n" + "=" * 60)
        print("Running Medium Test...")
        run_medium_test()
