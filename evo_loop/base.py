"""
Evo-Loop Base Module

This module defines the base class for the evolutionary-execution loop.
"""

from abc import ABC, abstractmethod
from typing import Generator, Any, Dict, Optional
import time


class EvoLoop(ABC):
    """
    Abstract base class for the evolutionary-execution loop.
    
    The EvoLoop implements the core cycle of:
    evolution → generation → execution → evaluation → selection → evolution
    """
    
    def __init__(
        self,
        population_size: int = 100,
        max_generations: int = 1000,
        feedback_window: int = 50,
        name: str = "EvoLoop"
    ):
        self.population_size = population_size
        self.max_generations = max_generations
        self.feedback_window = feedback_window
        self.name = name
        self.generation_count = 0
        self.execution_count = 0
        self.start_time = None
        
    @abstractmethod
    def initialize(self):
        """Initialize the evolutionary loop."""
        pass
    
    @abstractmethod
    def evolve(self) -> Any:
        """
        Generate new individuals through evolution.
        
        Returns:
            New individual or population
        """
        pass
    
    @abstractmethod
    def execute(self, individual: Any) -> Dict:
        """
        Execute an individual in the environment.
        
        Args:
            individual: Individual to execute
            
        Returns:
            Execution results and feedback
        """
        pass
    
    @abstractmethod
    def evaluate(self, results: Dict) -> float:
        """
        Evaluate execution results.
        
        Args:
            results: Execution results from the environment
            
        Returns:
            Fitness or quality score
        """
        pass
    
    @abstractmethod
    def select(self, candidates: list) -> Any:
        """
        Select individuals for next generation.
        
        Args:
            candidates: List of evaluated candidates
            
        Returns:
            Selected individuals
        """
        pass
    
    @abstractmethod
    def adapt(self, feedback: Dict):
        """
        Adapt based on execution feedback.
        
        Args:
            feedback: Feedback from execution and evaluation
        """
        pass
    
    @abstractmethod
    def check_convergence(self) -> bool:
        """
        Check if evolution has converged.
        
        Returns:
            True if converged, False otherwise
        """
        pass
    
    def run(self) -> Generator[int, None, None]:
        """
        Run the evolutionary-execution loop.
        
        Yields:
            Current generation number
        """
        self.initialize()
        self.start_time = time.time()
        
        for generation in range(self.max_generations):
            self.generation_count = generation
            
            # Evolution step
            individual = self.evolve()
            
            # Execution step
            results = self.execute(individual)
            self.execution_count += 1
            
            # Evaluation step
            fitness = self.evaluate(results)
            
            # Adaptation step
            self.adapt(results)
            
            # Check convergence
            if self.check_convergence():
                break
                
            yield generation
    
    def get_statistics(self) -> Dict:
        """Get loop statistics."""
        elapsed = time.time() - self.start_time if self.start_time else 0
        return {
            'generation': self.generation_count,
            'executions': self.execution_count,
            'elapsed_time': elapsed,
            'executions_per_second': self.execution_count / elapsed if elapsed > 0 else 0
        }
    
    def reset(self):
        """Reset the loop state."""
        self.generation_count = 0
        self.execution_count = 0
        self.start_time = None
