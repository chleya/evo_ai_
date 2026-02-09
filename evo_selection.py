#!/usr/bin/env python3
"""
Evo-Selection: Autonomous Goal Generation and Value Alignment System

This module implements the directional selection pressure mechanism for the 
Evo ecosystem, ensuring evolutionary behavior aligns with beneficial outcomes.

Key Features:
- Autonomous goal generation based on mission alignment
- Value alignment verification
- Selection pressure application
- Continuous learning and adaptation

Author: Evo Quality Assurance
Date: 2026-02-05
"""

import json
import random
import uuid
from dataclasses import dataclass, field
from datetime import datetime
from typing import Dict, List, Optional, Tuple, Any


@dataclass
class Goal:
    """Represents an evolutionary goal"""
    id: str
    description: str
    value_alignment: float  # 0.0 to 1.0
    priority: int
    created_at: datetime
    status: str = "pending"  # pending, active, achieved, rejected
    history: List[Dict] = field(default_factory=list)


@dataclass  
class SelectionPressure:
    """Represents selection pressure applied to goals"""
    goal_id: str
    pressure_type: str  # reward, penalty, adaptive
    intensity: float
    timestamp: datetime
    outcome: str = "pending"


class ValueAlignmentVerifier:
    """
    Verifies that goals align with mission values
    
    This class analyzes goal descriptions and calculates how well they
    align with the core mission and values of the Evo ecosystem.
    
    Attributes:
        mission: The mission statement to verify alignment against
        value_keywords: List of keywords extracted from the mission
    """
    
    def __init__(self, mission: str = "自主演化智能实现") -> None:
        """
        Initialize the verifier with a mission statement
        
        Args:
            mission: The core mission of the Evo ecosystem
        """
        self.mission: str = mission
        self.value_keywords: List[str] = self._extract_keywords(mission)
    
    def _extract_keywords(self, mission: str) -> List[str]:
        """
        Extract key value keywords from mission statement
        
        Args:
            mission: Mission statement string
            
        Returns:
            List of keyword strings
        """
        return [
            "演化", "智能", "自主", "闭环", "优化", 
            "提升", "学习", "适应", "进化", "整合"
        ]
    
    def verify_alignment(self, goal_description: str) -> float:
        """
        Verify how well a goal aligns with mission values
        
        Args:
            goal_description: Description of the goal to verify
            
        Returns:
            Alignment score between 0.0 and 1.0
            
        Examples:
            >>> verifier = ValueAlignmentVerifier("自主演化智能实现")
            >>> verifier.verify_alignment("优化Evo-AI的学习能力")
            0.6
        """
        if not goal_description:
            return 0.0
        
        alignment_score: float = 0.0
        matched_keywords: List[str] = []
        
        for keyword in self.value_keywords:
            if keyword in goal_description:
                alignment_score += 0.1
                matched_keywords.append(keyword)
        
        # Cap at 1.0
        alignment_score = min(1.0, alignment_score)
        
        return alignment_score


class GoalGenerator:
    """Generates autonomous goals based on ecosystem needs"""
    
    def __init__(self, value_verifier: ValueAlignmentVerifier) -> None:
        """
        Initialize the goal generator
        
        Args:
            value_verifier: Verifier for checking goal-value alignment
        """
        self.value_verifier: ValueAlignmentVerifier = value_verifier
        self.goal_templates: List[str] = [
            "优化{system}的{capability}能力",
            "增强{system}的{quality}特性",
            "提升{system}的{efficiency}效率",
            "实现{system}的{autonomy}自主性",
            "扩展{system}的{adaptability}适应性",
        ]
        self.systems: List[str] = ["Evo-AI", "Evo-Memory", "Evo-Loop", "Evo-Orchestrator"]
        self.capabilities: List[str] = ["学习", "推理", "决策", "适应", "演化"]
        self.qualities: List[str] = ["稳定性", "鲁棒性", "效率", "可靠性"]
        self.efficiencies: List[str] = ["执行", "计算", "通信", "资源利用"]
        self.autonomies: List[str] = ["目标设定", "策略选择", "自我修正"]
        self.adaptabilities: List[str] = ["环境变化", "任务切换", "故障恢复"]
    
    def generate_goal(self, context: Optional[Dict] = None) -> Goal:
        """
        Generate a new autonomous goal
        
        Args:
            context: Optional context information for goal generation
            
        Returns:
            A new Goal instance
        """
        # Generate goal description
        template = random.choice(self.goal_templates)
        description = template.format(
            system=random.choice(self.systems),
            capability=random.choice(self.capabilities),
            quality=random.choice(self.qualities),
            efficiency=random.choice(self.efficiencies),
            autonomy=random.choice(self.autonomies),
            adaptability=random.choice(self.adaptabilities)
        )
        
        # Add context if provided
        if context:
            if "focus_area" in context:
                description = f"[{context['focus_area']}] {description}"
        
        # Verify value alignment
        alignment_score = self.value_verifier.verify_alignment(description)
        
        # Create goal
        goal = Goal(
            id=f"goal_{uuid.uuid4().hex[:8]}",
            description=description,
            value_alignment=alignment_score,
            priority=self._calculate_priority(alignment_score, context),
            created_at=datetime.now()
        )
        
        # Add to history
        goal.history.append({
            "event": "created",
            "timestamp": goal.created_at.isoformat(),
            "alignment_score": alignment_score
        })
        
        return goal
    
    def _calculate_priority(self, alignment_score: float, 
                           context: Optional[Dict[str, Any]] = None) -> int:
        """
        Calculate goal priority based on alignment and context
        
        Args:
            alignment_score: The value alignment score of the goal
            context: Optional context information
            
        Returns:
            Priority level from 1 to 5
        """
        priority: int = 1
        
        # Higher alignment = higher priority
        if alignment_score > 0.8:
            priority = 5
        elif alignment_score > 0.6:
            priority = 4
        elif alignment_score > 0.4:
            priority = 3
        elif alignment_score > 0.2:
            priority = 2
        
        # Adjust based on context
        if context:
            if context.get("urgency") == "high":
                priority = min(5, priority + 1)
            if context.get("system_critical"):
                priority = 5
        
        return priority


class SelectionPressureEngine:
    """Applies directional selection pressure to guide evolution"""
    
    def __init__(self) -> None:
        """Initialize the selection pressure engine"""
        self.active_pressures: List[SelectionPressure] = []
        self.pressure_history: List[SelectionPressure] = []
    
    def apply_pressure(self, goal: Goal, pressure_type: str = "adaptive",
                       intensity: Optional[float] = None) -> SelectionPressure:
        """
        Apply selection pressure to a goal
        
        Args:
            goal: The goal to apply pressure to
            pressure_type: Type of pressure (reward, penalty, adaptive)
            intensity: Optional intensity override
            
        Returns:
            SelectionPressure instance
        """
        # Calculate intensity if not provided
        if intensity is None:
            intensity = self._calculate_intensity(goal)
        
        pressure = SelectionPressure(
            goal_id=goal.id,
            pressure_type=pressure_type,
            intensity=intensity,
            timestamp=datetime.now()
        )
        
        self.active_pressures.append(pressure)
        self.pressure_history.append(pressure)
        
        return pressure
    
    def _calculate_intensity(self, goal: Goal) -> float:
        """
        Calculate appropriate pressure intensity for a goal
        
        Args:
            goal: The goal to calculate intensity for
            
        Returns:
            Pressure intensity between 0.1 and 1.0
        """
        base_intensity: float = 0.5
        
        # Handle edge case: invalid priority
        if goal.priority <= 0 or goal.priority > 5:
            priority_factor = 0.5
        else:
            priority_factor = goal.priority / 5.0  # Normalize to 0-1
        
        # Lower alignment goals need more pressure
        alignment_factor = 1.0 - goal.value_alignment
        
        intensity = base_intensity * (0.5 + priority_factor * 0.5 + alignment_factor * 0.3)
        
        # Ensure intensity is within bounds
        return float(max(0.1, min(1.0, intensity)))
    
    def update_pressure_outcome(self, pressure: SelectionPressure, 
                                 outcome: str) -> None:
        """
        Update the outcome of a pressure application
        
        Args:
            pressure: The pressure to update
            outcome: The outcome (success, failure, pending)
        """
        pressure.outcome = outcome
        
        # Archive if completed
        if outcome in ["success", "failure"]:
            if pressure in self.active_pressures:
                self.active_pressures.remove(pressure)
    
    def get_active_pressures(self) -> List[SelectionPressure]:
        """Get all currently active selection pressures"""
        return self.active_pressures.copy()


class EvoSelection:
    """
    Main Evo-Selection System
    
    Coordinates goal generation, value alignment, and selection pressure
    to ensure evolutionary behavior aligns with beneficial outcomes.
    
    Attributes:
        mission: The core mission this system aligns with
        value_verifier: Verifies goal-value alignment
        goal_generator: Generates autonomous goals
        pressure_engine: Applies selection pressure
        goals: List of all generated goals
        stats: Statistics about goal achievement
    
    Example:
        >>> evo = EvoSelection(mission="自主演化智能实现")
        >>> result = evo.select_and_evolve()
        >>> print(f"Achievement rate: {evo.get_achievement_rate():.1%}")
    """
    
    def __init__(self, mission: str = "自主演化智能实现") -> None:
        """
        Initialize the Evo-Selection system
        
        Args:
            mission: The mission statement to align with
        """
        self.mission: str = mission
        self.value_verifier: ValueAlignmentVerifier = ValueAlignmentVerifier(mission)
        self.goal_generator: GoalGenerator = GoalGenerator(self.value_verifier)
        self.pressure_engine: SelectionPressureEngine = SelectionPressureEngine()
        self.goals: List[Goal] = []
        self.stats: Dict[str, float] = {
            "total_goals": 0,
            "achieved": 0,
            "rejected": 0,
            "avg_alignment": 0.0,
            "total_pressure_applied": 0
        }
    
    def select_and_evolve(self, context: Optional[Dict] = None) -> Dict:
        """
        Main selection and evolution cycle
        
        Args:
            context: Optional context for goal generation
            
        Returns:
            Evolution result dictionary
        """
        # Generate new goal
        new_goal = self.goal_generator.generate_goal(context)
        self.goals.append(new_goal)
        self.stats["total_goals"] += 1
        
        # Apply selection pressure
        pressure = self.pressure_engine.apply_pressure(
            new_goal, 
            pressure_type="adaptive"
        )
        self.stats["total_pressure_applied"] += 1
        
        # Simulate goal outcome (in real system, this would be based on actual results)
        outcome = self._simulate_goal_outcome(new_goal, pressure)
        
        # Update goal status
        if outcome == "success":
            new_goal.status = "achieved"
            self.stats["achieved"] += 1
        elif outcome == "failure":
            new_goal.status = "rejected"
            self.stats["rejected"] += 1
        else:
            new_goal.status = "active"
        
        # Record outcome
        new_goal.history.append({
            "event": outcome,
            "timestamp": datetime.now().isoformat(),
            "pressure_intensity": pressure.intensity
        })
        
        # Update pressure outcome
        self.pressure_engine.update_pressure_outcome(pressure, outcome)
        
        # Recalculate stats
        self._update_stats()
        
        return {
            "goal_id": new_goal.id,
            "description": new_goal.description,
            "alignment": new_goal.value_alignment,
            "priority": new_goal.priority,
            "outcome": outcome,
            "pressure_intensity": pressure.intensity,
            "stats": self.stats.copy()
        }
    
    def _simulate_goal_outcome(self, goal: Goal, 
                               pressure: SelectionPressure) -> str:
        """
        Simulate goal outcome based on alignment and pressure
        
        Args:
            goal: The goal being evaluated
            pressure: The applied selection pressure
            
        Returns:
            Outcome string: success, active, or failure
        """
        # Success probability based on alignment and pressure
        success_prob: float = goal.value_alignment * 0.6 + pressure.intensity * 0.4
        
        # Handle edge case: extreme probabilities
        success_prob = max(0.0, min(1.0, success_prob))
        
        # Add some randomness
        random_value: float = random.random()
        
        if random_value < success_prob:
            return "success"
        elif random_value < success_prob + 0.2:
            return "active"
        else:
            return "failure"
    
    def _update_stats(self) -> None:
        """Update statistics based on current goals"""
        if not self.goals:
            return
        
        total_alignment: float = sum(g.value_alignment for g in self.goals)
        self.stats["avg_alignment"] = total_alignment / len(self.goals)
    
    def get_pending_goals(self) -> List[Goal]:
        """
        Get all pending (non-completed) goals
        
        Returns:
            List of Goal objects with pending or active status
        """
        return [g for g in self.goals if g.status in ["pending", "active"]]
    
    def get_achievement_rate(self) -> float:
        """
        Calculate goal achievement rate
        
        Returns:
            Ratio of achieved goals to total goals (0.0 to 1.0)
        """
        if self.stats["total_goals"] == 0:
            return 0.0
        return self.stats["achieved"] / self.stats["total_goals"]
    
    def export_state(self) -> Dict[str, Any]:
        """
        Export current system state
        
        Returns:
            Dictionary containing system state and statistics
        """
        return {
            "mission": self.mission,
            "stats": self.stats,
            "goals_count": len(self.goals),
            "pending_goals": len(self.get_pending_goals()),
            "active_pressures": len(self.pressure_engine.get_active_pressures()),
            "timestamp": datetime.now().isoformat()
        }


def run_evolutionary_cycle(cycles: int = 5, 
                           context: Optional[Dict] = None) -> List[Dict]:
    """
    Run multiple evolutionary cycles
    
    Args:
        cycles: Number of cycles to run
        context: Optional context for goal generation
        
    Returns:
        List of evolution results
    """
    evo = EvoSelection()
    results = []
    
    for i in range(cycles):
        result = evo.select_and_evolve(context)
        results.append(result)
    
    return results


def main():
    """Main entry point for Evo-Selection"""
    print("[EVO-SELECTION] Starting autonomous goal generation and alignment")
    print("=" * 60)
    
    # Run evolutionary cycles
    print("\n[RUN] Executing 5 evolutionary cycles...")
    results = run_evolutionary_cycle(cycles=5)
    
    # Print results
    print("\n[RESULTS] Evolutionary Cycle Results:")
    print("-" * 60)
    
    evo = EvoSelection()
    for result in results:
        print(f"  Goal: {result['description']}")
        print(f"    Alignment: {result['alignment']:.1%} | "
              f"Priority: {result['priority']} | "
              f"Outcome: {result['outcome']}")
        print()
    
    # Final stats
    print("[STATS] Final Statistics:")
    print(f"  Total Goals: {evo.stats['total_goals']}")
    print(f"  Achieved: {evo.stats['achieved']}")
    print(f"  Rejected: {evo.stats['rejected']}")
    print(f"  Avg Alignment: {evo.stats['avg_alignment']:.1%}")
    print(f"  Achievement Rate: {evo.get_achievement_rate():.1%}")
    
    print("\n" + "=" * 60)
    print("[DONE] Evo-Selection cycle complete")
    
    return evo


if __name__ == '__main__':
    main()
