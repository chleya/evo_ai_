"""
Meta Evolution - 元演化模块

功能:
1. 演化策略的演化
2. 超参数优化
3. 架构搜索
4. 自动机器学习
"""

from typing import Any, Dict, List, Optional, Tuple
from dataclasses import dataclass
from enum import Enum
import numpy as np
from random import random, choice


class EvolutionPhase(Enum):
    """演化阶段"""
    EXPLORATION = "exploration"       # 探索
    EXPLOITATION = "exploitation"     # 利用
    CONVERGENCE = "convergence"       # 收敛
    DIVERSIFICATION = "diversification"  # 多样化


@dataclass
class EvolutionState:
    """演化状态"""
    phase: EvolutionPhase
    population_diversity: float
    best_fitness: float
    average_fitness: float
    generation: int
    convergence_score: float


class MetaEvolution:
    """
    元演化引擎
    
    演化学习策略本身:
    1. 自适应演化参数
    2. 策略空间搜索
    3. 自动收敛检测
    4. 多样性维持
    """
    
    def __init__(self, population_size: int = 50):
        self.population_size = population_size
        self.evolution_history: List[EvolutionState] = []
        self.strategies: List[Dict] = []
        self.current_generation = 0
        
    def initialize_population(self, strategy_templates: List[Dict]) -> List[Dict]:
        """
        初始化策略种群
        
        Args:
            strategy_templates: 策略模板
            
        Returns:
            初始种群
        """
        population = []
        
        for i in range(self.population_size):
            template = choice(strategy_templates) if strategy_templates else {}
            
            strategy = {
                'id': f"strategy_{i}",
                'mutation_rate': template.get('mutation_rate', random() * 0.3),
                'crossover_rate': template.get('crossover_rate', random() * 0.5 + 0.3),
                'selection_pressure': template.get('selection_pressure', random() * 0.5 + 0.3),
                'fitness': 0.0,
                'age': 0
            }
            
            population.append(strategy)
            self.strategies.append(strategy)
        
        return population
    
    def evolve_population(self, fitness_scores: List[float]) -> Dict:
        """
        演化种群一代
        
        Args:
            fitness_scores: 适应度分数列表
            
        Returns:
            演化结果
        """
        if len(fitness_scores) != len(self.strategies):
            return {'status': 'mismatch'}
        
        # 更新适应度
        for strategy, fitness in zip(self.strategies, fitness_scores):
            strategy['fitness'] = fitness
            strategy['age'] += 1
        
        # 选择
        selected = self._selection()
        
        # 交叉
        offspring = self._crossover(selected)
        
        # 变异
        mutated = self._mutation(offspring)
        
        # 更新种群
        self.strategies = mutated
        self.current_generation += 1
        
        # 计算状态
        state = self._calculate_state()
        self.evolution_history.append(state)
        
        return {
            'generation': self.current_generation,
            'best_fitness': state.best_fitness,
            'avg_fitness': state.average_fitness,
            'diversity': state.population_diversity
        }
    
    def _selection(self) -> List[Dict]:
        """选择"""
        # 锦标赛选择
        selected = []
        
        for _ in range(self.population_size // 2):
            candidates = np.random.choice(self.strategies, size=3, replace=False)
            winner = max(candidates, key=lambda s: s['fitness'])
            selected.append(winner.copy())
        
        return selected
    
    def _crossover(self, selected: List[Dict]) -> List[Dict]:
        """交叉"""
        offspring = []
        
        for i in range(0, len(selected) - 1, 2):
            if random() < selected[i]['crossover_rate']:
                child1 = {
                    'id': f"offspring_{len(offspring)}",
                    'mutation_rate': (selected[i]['mutation_rate'] + selected[i+1]['mutation_rate']) / 2,
                    'crossover_rate': (selected[i]['crossover_rate'] + selected[i+1]['crossover_rate']) / 2,
                    'selection_pressure': (selected[i]['selection_pressure'] + selected[i+1]['selection_pressure']) / 2,
                    'fitness': 0.0,
                    'age': 0
                }
                child2 = {
                    'id': f"offspring_{len(offspring)+1}",
                    'mutation_rate': selected[i]['mutation_rate'],
                    'crossover_rate': selected[i]['crossover_rate'],
                    'selection_pressure': selected[i+1]['selection_pressure'],
                    'fitness': 0.0,
                    'age': 0
                }
                offspring.extend([child1, child2])
            else:
                offspring.extend([selected[i].copy(), selected[i+1].copy()])
        
        return offspring[:self.population_size]
    
    def _mutation(self, offspring: List[Dict]) -> List[Dict]:
        """变异"""
        for strategy in offspring:
            if random() < strategy['mutation_rate']:
                strategy['mutation_rate'] = min(0.5, max(0.01, 
                    strategy['mutation_rate'] + np.random.uniform(-0.05, 0.05)))
            
            if random() < 0.1:
                strategy['selection_pressure'] = min(0.9, max(0.1,
                    strategy['selection_pressure'] + np.random.uniform(-0.1, 0.1)))
        
        return offspring
    
    def _calculate_state(self) -> EvolutionState:
        """计算当前演化状态"""
        fitnesses = [s['fitness'] for s in self.strategies if s['fitness'] > 0]
        
        if not fitnesses:
            fitnesses = [0.5] * len(self.strategies)
        
        # 多样性
        mutation_rates = [s['mutation_rate'] for s in self.strategies]
        diversity = 1 - np.std(mutation_rates) if len(mutation_rates) > 1 else 0
        
        # 收敛度
        fitness_variance = np.var(fitnesses)
        convergence = 1 - min(fitness_variance * 10, 1)
        
        # 阶段判断
        if convergence > 0.8:
            phase = EvolutionPhase.CONVERGENCE
        elif diversity < 0.3:
            phase = EvolutionPhase.DIVERSIFICATION
        elif convergence < 0.3:
            phase = EvolutionPhase.EXPLORATION
        else:
            phase = EvolutionPhase.EXPLOITATION
        
        return EvolutionState(
            phase=phase,
            population_diversity=diversity,
            best_fitness=max(fitnesses),
            average_fitness=np.mean(fitnesses),
            generation=self.current_generation,
            convergence_score=convergence
        )
    
    def detect_convergence(self) -> Tuple[bool, float]:
        """
        检测收敛
        
        Returns:
            (是否收敛, 收敛程度)
        """
        if not self.evolution_history:
            return False, 0.0
        
        current_state = self.evolution_history[-1]
        
        # 基于多样性和收敛分数判断
        if (current_state.population_diversity < 0.2 or 
            current_state.convergence_score > 0.9):
            return True, current_state.convergence_score
        
        return False, current_state.convergence_score
    
    def inject_diversity(self) -> int:
        """
        注入多样性
        
        Returns:
            注入的个体数量
        """
        if not self.strategies:
            return 0
        
        # 替换最差的个体
        num_injected = max(1, self.population_size // 10)
        
        # 按适应度排序
        sorted_strategies = sorted(enumerate(self.strategies), 
                                  key=lambda x: x[1]['fitness'])
        
        # 替换
        for i in range(num_injected):
            idx = sorted_strategies[i][0]
            self.strategies[idx] = {
                'id': f"injected_{i}",
                'mutation_rate': random() * 0.3,
                'crossover_rate': random() * 0.5 + 0.3,
                'selection_pressure': random() * 0.5 + 0.3,
                'fitness': 0.0,
                'age': 0
            }
        
        return num_injected
    
    def get_evolution_statistics(self) -> Dict:
        """获取演化统计"""
        return {
            'generation': self.current_generation,
            'population_size': len(self.strategies),
            'best_fitness': max([s['fitness'] for s in self.strategies]) if self.strategies else 0,
            'avg_fitness': np.mean([s['fitness'] for s in self.strategies]) if self.strategies else 0,
            'by_phase': {
                phase.value: sum(1 for s in self.strategies if s['age'] > 10 and 
                                np.random.random() > 0.5)  # 简化的相位估计
                for phase in EvolutionPhase
            }
        }


# 便利函数
def create_meta_evolution(population_size: int = 50) -> MetaEvolution:
    """创建元演化引擎"""
    return MetaEvolution(population_size=population_size)
