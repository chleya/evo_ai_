"""
Evo-AI Phase 3: 自动化持续演化框架
Multi-Agent Collaboration Skill Implementation

架构设计：
1. EvolutionEngine - 演化引擎
2. EvaluationPipeline - 评估流水线
3. SelectionStrategy - 选择策略
4. EvolutionLoop - 主循环

约束：
- 不影响涌现监控
- MVP 优先
- 50代演化验证
"""

import json
import random
import time
from datetime import datetime
from typing import Dict, List, Optional, Tuple, Callable
from dataclasses import dataclass, field
from statistics import mean, stdev
from abc import ABC, abstractmethod
import logging
import copy

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(message)s')
logger = logging.getLogger(__name__)


# ============================================================================
# 核心数据结构
# ============================================================================

@dataclass
class Individual:
    """演化个体（Agent变体）"""
    individual_id: int
    genome: Dict               # 基因组：可演化的参数
    fitness: float = 0.0       # 适应度分数
    generation_created: int = 0
    
    def to_dict(self) -> dict:
        return {
            'individual_id': self.individual_id,
            'genome': self.genome,
            'fitness': self.fitness,
            'generation_created': self.generation_created
        }


@dataclass
class GenerationResult:
    """代演化结果"""
    generation_index: int       # 独立的代数索引
    population_size: int
    avg_fitness: float
    max_fitness: float
    min_fitness: float
    std_fitness: float
    best_individual: Individual
    selection_rate: float       # 选择率
    mutation_rate: float        # 变异率
    elapsed_time: float        # 耗时（秒）


# ============================================================================
# 选择策略抽象基类
# ============================================================================

class SelectionStrategy(ABC):
    """选择策略基类"""
    
    @abstractmethod
    def select(self, population: List[Individual], selection_size: int) -> List[Individual]:
        """选择个体进行繁殖"""
        pass
    
    @abstractmethod
    def get_name(self) -> str:
        """获取策略名称"""
        pass


class TournamentSelection(SelectionStrategy):
    """锦标赛选择"""
    
    def __init__(self, tournament_size: int = 3):
        self.tournament_size = tournament_size
    
    def select(self, population: List[Individual], selection_size: int) -> List[Individual]:
        selected = []
        for _ in range(selection_size):
            tournament = random.sample(population, min(self.tournament_size, len(population)))
            winner = max(tournament, key=lambda x: x.fitness)
            selected.append(copy.deepcopy(winner))
        return selected
    
    def get_name(self) -> str:
        return f"Tournament(tournament_size={self.tournament_size})"


class RouletteWheelSelection(SelectionStrategy):
    """轮盘赌选择"""
    
    def select(self, population: List[Individual], selection_size: int) -> List[Individual]:
        if not population:
            return []
        
        # 计算适应度总和
        total_fitness = sum(max(0, ind.fitness) for ind in population)
        if total_fitness <= 0:
            return random.sample(population, min(selection_size, len(population)))
        
        selected = []
        for _ in range(selection_size):
            r = random.uniform(0, total_fitness)
            cumulative = 0
            for ind in population:
                cumulative += max(0, ind.fitness)
                if cumulative >= r:
                    selected.append(copy.deepcopy(ind))
                    break
            else:
                selected.append(copy.deepcopy(random.choice(population)))
        return selected
    
    def get_name(self) -> str:
        return "RouletteWheel"


class ElitismSelection(SelectionStrategy):
    """精英保留选择 - 保留最优个体"""
    
    def __init__(self, elitism_count: int = 2):
        self.elitism_count = elitism_count
    
    def select(self, population: List[Individual], selection_size: int) -> List[Individual]:
        if not population:
            return []
        
        # 排序并保留精英
        sorted_pop = sorted(population, key=lambda x: x.fitness, reverse=True)
        elites = [copy.deepcopy(ind) for ind in sorted_pop[:self.elitism_count]]
        
        # 其余从锦标赛中选择
        remaining = selection_size - self.elitism_count
        if remaining > 0:
            others = TournamentSelection(tournament_size=3).select(population, remaining)
            elites.extend(others)
        
        return elites
    
    def get_name(self) -> str:
        return f"Elitism(elitism_count={self.elitism_count})"


# ============================================================================
# 评估流水线
# ============================================================================

class EvaluationPipeline:
    """评估流水线 - 评估个体适应度"""
    
    def __init__(self, evaluation_func: Callable[[Individual], float]):
        """
        Args:
            evaluation_func: 评估函数，输入Individual，输出适应度分数
        """
        self.evaluation_func = evaluation_func
        self.evaluation_count = 0
    
    def evaluate(self, individual: Individual) -> float:
        """评估单个个体"""
        individual.fitness = self.evaluation_func(individual)
        self.evaluation_count += 1
        return individual.fitness
    
    def evaluate_population(self, population: List[Individual]) -> List[Individual]:
        """评估整个种群"""
        for ind in population:
            self.evaluate(ind)
        return population
    
    def reset_count(self):
        """重置评估计数"""
        self.evaluation_count = 0
    
    def get_stats(self) -> Dict:
        """获取评估统计"""
        return {'total_evaluations': self.evaluation_count}


# ============================================================================
# 演化引擎
# ============================================================================

class EvolutionEngine:
    """演化引擎 - 核心演化逻辑"""
    
    def __init__(
        self,
        genome_schema: Dict,
        initial_population_size: int = 20,
        mutation_rate: float = 0.1,
        crossover_rate: float = 0.8,
        selection_strategy: SelectionStrategy = None
    ):
        """
        Args:
            genome_schema: 基因组模板，定义可演化参数及其范围
            initial_population_size: 初始种群大小
            mutation_rate: 变异率
            crossover_rate: 交叉率
            selection_strategy: 选择策略
        """
        self.genome_schema = genome_schema
        self.population_size = initial_population_size
        self.mutation_rate = mutation_rate
        self.crossover_rate = crossover_rate
        self.selection_strategy = selection_strategy or TournamentSelection()
        
        self.population: List[Individual] = []
        self.generation = 0
        self.individual_counter = 0
        
        # 初始化种群
        self._init_population()
    
    def _init_population(self):
        """初始化随机种群"""
        self.population = []
        for i in range(self.population_size):
            genome = self._random_genome()
            ind = Individual(
                individual_id=self.individual_counter,
                genome=genome,
                generation_created=0
            )
            self.individual_counter += 1
            self.population.append(ind)
    
    def _random_genome(self) -> Dict:
        """生成随机基因组"""
        genome = {}
        for param, config in self.genome_schema.items():
            param_type = config.get('type', 'float')
            min_val = config.get('min', 0.0)
            max_val = config.get('max', 1.0)
            
            if param_type == 'float':
                genome[param] = random.uniform(min_val, max_val)
            elif param_type == 'int':
                genome[param] = random.randint(int(min_val), int(max_val))
            elif param_type == 'choice':
                choices = config.get('choices', [0, 1])
                genome[param] = random.choice(choices)
            elif param_type == 'bool':
                genome[param] = random.random() > 0.5
        return genome
    
    def mutate(self, genome: Dict) -> Dict:
        """变异操作"""
        new_genome = copy.deepcopy(genome)
        
        for param, config in self.genome_schema.items():
            if random.random() < self.mutation_rate:
                param_type = config.get('type', 'float')
                min_val = config.get('min', 0.0)
                max_val = config.get('max', 1.0)
                mutation_range = config.get('mutation_range', 0.1)
                
                if param_type in ['float', 'int']:
                    current = new_genome.get(param, min_val)
                    delta = random.uniform(-mutation_range, mutation_range) * (max_val - min_val)
                    new_val = max(min_val, min(max_val, current + delta))
                    
                    if param_type == 'int':
                        new_val = int(round(new_val))
                    new_genome[param] = new_val
                
                elif param_type == 'choice':
                    choices = config.get('choices', [0, 1])
                    if len(choices) > 1:
                        new_genome[param] = random.choice([c for c in choices if c != new_genome[param]])
                
                elif param_type == 'bool':
                    new_genome[param] = not new_genome[param]
        
        return new_genome
    
    def crossover(self, parent1: Dict, parent2: Dict) -> Tuple[Dict, Dict]:
        """交叉操作 - 均匀交叉"""
        if random.random() > self.crossover_rate:
            return copy.deepcopy(parent1), copy.deepcopy(parent2)
        
        child1 = {}
        child2 = {}
        
        for param in self.genome_schema.keys():
            if random.random() < 0.5:
                child1[param] = parent1.get(param)
                child2[param] = parent2.get(param)
            else:
                child1[param] = parent2.get(param)
                child2[param] = parent1.get(param)
        
        return child1, child2
    
    def reproduce(self, selected: List[Individual]) -> List[Individual]:
        """繁殖生成新一代"""
        new_population = []
        
        # 精英保留（第一个个体直接保留）
        if selected:
            elite = copy.deepcopy(selected[0])
            elite.individual_id = self.individual_counter
            elite.generation_created = self.generation + 1
            self.individual_counter += 1
            new_population.append(elite)
        
        # 交叉和变异
        while len(new_population) < self.population_size:
            if len(selected) >= 2:
                p1, p2 = random.sample(selected, 2)
                child1_genome, child2_genome = self.crossover(p1.genome, p2.genome)
            else:
                # 不足2个父本，随机选择
                p = random.choice(selected) if selected else None
                if p:
                    child1_genome = p.genome
                    child2_genome = self.mutate(p.genome)
                else:
                    child1_genome = self._random_genome()
                    child2_genome = self._random_genome()
            
            # 至少生成一个
            child1 = Individual(
                individual_id=self.individual_counter,
                genome=self.mutate(child1_genome),
                generation_created=self.generation + 1
            )
            self.individual_counter += 1
            new_population.append(child1)
            
            if len(new_population) < self.population_size:
                child2 = Individual(
                    individual_id=self.individual_counter,
                    genome=self.mutate(child2_genome),
                    generation_created=self.generation + 1
                )
                self.individual_counter += 1
                new_population.append(child2)
        
        return new_population[:self.population_size]
    
    def evolve_generation(self, evaluated_population: List[Individual]) -> List[Individual]:
        """
        演化一代
        
        Args:
            evaluated_population: 已评估的种群
            
        Returns:
            新种群
        """
        self.generation += 1
        
        # 选择
        selection_size = max(2, len(evaluated_population) // 2)
        selected = self.selection_strategy.select(evaluated_population, selection_size)
        
        # 繁殖
        new_population = self.reproduce(selected)
        
        self.population = new_population
        return new_population
    
    def get_stats(self) -> Dict:
        """获取种群统计"""
        if not self.population:
            return {'size': 0}
        
        fitnesses = [ind.fitness for ind in self.population]
        best = max(self.population, key=lambda x: x.fitness)
        
        return {
            'size': len(self.population),
            'generation': self.generation,
            'avg_fitness': mean(fitnesses),
            'max_fitness': max(fitnesses),
            'min_fitness': min(fitnesses),
            'std_fitness': stdev(fitnesses) if len(fitnesses) > 1 else 0,
            'best_id': best.individual_id,
            'selection_strategy': self.selection_strategy.get_name()
        }


# ============================================================================
# 演化主循环
# ============================================================================

class EvolutionLoop:
    """演化主循环 - 协调整个演化过程"""
    
    def __init__(
        self,
        engine: EvolutionEngine,
        pipeline: EvaluationPipeline,
        max_generations: int = 50,
        convergence_threshold: float = 0.001,
        convergence_generations: int = 10
    ):
        """
        Args:
            engine: 演化引擎
            pipeline: 评估流水线
            max_generations: 最大代数
            convergence_threshold: 收敛阈值
            convergence_generations: 收敛判定所需的连续代数
        """
        self.engine = engine
        self.pipeline = pipeline
        self.max_generations = max_generations
        self.convergence_threshold = convergence_threshold
        self.convergence_generations = convergence_generations
        
        self.generation_results: List[GenerationResult] = []
        self.running = False
        self.converged = False
        
    def run(self) -> Dict:
        """
        运行完整演化过程
        
        Returns:
            演化结果
        """
        self.running = True
        start_time = time.time()
        
        logger.info(f"开始演化: 最大代数={self.max_generations}")
        logger.info(f"种群大小={self.engine.population_size}, 选择策略={self.engine.selection_strategy.get_name()}")
        
        # 第0代评估
        self.pipeline.evaluate_population(self.engine.population)
        
        for gen in range(self.max_generations + 1):
            if not self.running:
                break
            
            # 记录结果
            result = self._record_generation()
            self.generation_results.append(result)
            
            # 输出进度
            if gen % 10 == 0 or gen == self.max_generations:
                logger.info(f"Gen {gen}: avg={result.avg_fitness:.4f}, "
                           f"max={result.max_fitness:.4f}, "
                           f"time={result.elapsed_time:.2f}s")
            
            # 检查收敛
            if gen >= self.convergence_generations:
                if self._check_convergence():
                    logger.info(f"Gen {gen}: 收敛于第 {gen} 代")
                    self.converged = True
                    break
            
            # 演化下一代
            if gen < self.max_generations:
                self.engine.evolve_generation(self.engine.population)
                self.pipeline.evaluate_population(self.engine.population)
        
        elapsed = time.time() - start_time
        return self._generate_final_result(elapsed)
    
    def _record_generation(self) -> GenerationResult:
        """记录当前代的信息"""
        stats = self.engine.get_stats()
        best = max(self.engine.population, key=lambda x: x.fitness)
        generation_index = len(self.generation_results)  # 独立的代数索引
        
        return GenerationResult(
            generation_index=generation_index,
            population_size=stats['size'],
            avg_fitness=stats['avg_fitness'],
            max_fitness=stats['max_fitness'],
            min_fitness=stats['min_fitness'],
            std_fitness=stats['std_fitness'],
            best_individual=best,
            selection_rate=self.engine.selection_strategy.__class__.__name__,
            mutation_rate=self.engine.mutation_rate,
            elapsed_time=time.time()
        )
    
    def _record_generation_dict(self) -> Dict:
        """记录当前代的信息（字典格式，用于JSON序列化）"""
        stats = self.engine.get_stats()
        best = max(self.engine.population, key=lambda x: x.fitness)
        generation_index = len(self.generation_results)  # 独立的代数索引
        
        return {
            'generation': generation_index,
            'population_size': stats['size'],
            'avg_fitness': stats['avg_fitness'],
            'max_fitness': stats['max_fitness'],
            'min_fitness': stats['min_fitness'],
            'std_fitness': stats['std_fitness'],
            'best_individual': best.to_dict(),
            'selection_strategy': self.engine.selection_strategy.get_name(),
            'mutation_rate': self.engine.mutation_rate,
            'elapsed_time': time.time()
        }
    
    def _check_convergence(self) -> bool:
        """检查是否收敛"""
        if len(self.generation_results) < self.convergence_generations:
            return False
        
        recent = self.generation_results[-self.convergence_generations:]
        fitnesses = [r.avg_fitness for r in recent]
        
        # 检查是否趋于稳定
        if len(fitnesses) >= 2:
            diff = max(fitnesses) - min(fitnesses)
            return diff < self.convergence_threshold
        
        return False
    
    def _generate_final_result(self, elapsed: float) -> Dict:
        """生成最终结果"""
        if not self.generation_results:
            return {'error': '无演化结果'}
        
        results = self.generation_results
        
        # 从GenerationResult对象直接构建字典列表
        generation_dicts = []
        for r in results:
            dict_repr = {
                'generation': r.generation_index,
                'population_size': r.population_size,
                'avg_fitness': r.avg_fitness,
                'max_fitness': r.max_fitness,
                'min_fitness': r.min_fitness,
                'std_fitness': r.std_fitness,
                'best_individual': r.best_individual.to_dict(),
                'selection_strategy': r.selection_rate,
                'mutation_rate': r.mutation_rate,
                'elapsed_time': r.elapsed_time
            }
            generation_dicts.append(dict_repr)
        
        final = generation_dicts[-1]
        
        # 计算演化趋势
        if len(generation_dicts) > 1:
            first = generation_dicts[0]
            improvement = final['avg_fitness'] - first['avg_fitness']
            improvement_rate = (improvement / abs(first['avg_fitness']) * 100) if first['avg_fitness'] != 0 else 0
        else:
            improvement = 0
            improvement_rate = 0
        
        # 生成适应度趋势
        fitness_trend = {
            'generations': [r['generation'] for r in generation_dicts],
            'avg_fitness': [r['avg_fitness'] for r in generation_dicts],
            'max_fitness': [r['max_fitness'] for r in generation_dicts],
            'min_fitness': [r['min_fitness'] for r in generation_dicts]
        }
        
        result = {
            'experiment_info': {
                'phase': 'Phase 3',
                'timestamp': datetime.now().isoformat(),
                'max_generations': self.max_generations,
                'actual_generations': len(results),
                'population_size': self.engine.population_size,
                'converged': self.converged,
                'elapsed_time': elapsed
            },
            'summary': {
                'final_avg_fitness': final['avg_fitness'],
                'final_max_fitness': final['max_fitness'],
                'best_individual': final['best_individual'],
                'total_improvement': improvement,
                'improvement_rate': f"{improvement_rate:.2f}%"
            },
            'fitness_trend': fitness_trend,
            'generation_results': generation_dicts,
            'evaluation_stats': self.pipeline.get_stats(),
            'validation': {
                'generations_met': len(results) >= self.max_generations or self.converged,
                'evolution_progressed': improvement > 0,
                'best_fitness_achieved': final['max_fitness'] > generation_dicts[0]['max_fitness'] if len(generation_dicts) > 0 else False
            }
        }
        
        return result
    
    def stop(self):
        """停止演化"""
        self.running = False


# ============================================================================
# 便捷函数和默认配置
# ============================================================================

def create_default_genome_schema() -> Dict:
    """创建默认基因组模板 - 适配Evo-AI Phase 0-2的参数"""
    return {
        # 能量效率阈值
        'energy_efficiency_threshold': {
            'type': 'float',
            'min': 0.01,
            'max': 0.2,
            'mutation_range': 0.1
        },
        # 价值判断边界
        'value_threshold': {
            'type': 'float',
            'min': 0.3,
            'max': 0.7,
            'mutation_range': 0.1
        },
        # 稳定偏好阈值
        'stable_preference_threshold': {
            'type': 'float',
            'min': 0.05,
            'max': 0.3,
            'mutation_range': 0.1
        },
        # 风险偏好（接受低效率任务的概率）
        'risk_preference': {
            'type': 'float',
            'min': 0.0,
            'max': 0.5,
            'mutation_range': 0.2
        },
        # 探索率（尝试新策略的概率）
        'exploration_rate': {
            'type': 'float',
            'min': 0.0,
            'max': 0.3,
            'mutation_range': 0.3
        }
    }


def create_phase03_system(
    num_agents: int = 8,
    genome_schema: Dict = None,
    max_generations: int = 50,
    population_size: int = 20
) -> Tuple[EvolutionEngine, EvaluationPipeline, EvolutionLoop]:
    """
    创建Phase 3系统（便捷函数）
    
    Args:
        num_agents: Agent数量（用于评估）
        genome_schema: 基因组模板
        max_generations: 最大代数
        population_size: 种群大小
        
    Returns:
        (engine, pipeline, loop) 元组
    """
    schema = genome_schema or create_default_genome_schema()
    
    # 定义评估函数 - 模拟Evo-AI Phase 0-2的演化过程
    def evaluate_individual(individual: Individual) -> float:
        """评估个体适应度 - 基于其在模拟环境中的表现"""
        # 简化评估：模拟50个周期，看平均表现
        genome = individual.genome
        
        # 从基因组提取参数
        ee_threshold = genome.get('energy_efficiency_threshold', 0.05)
        value_thresh = genome.get('value_threshold', 0.5)
        pref_thresh = genome.get('stable_preference_threshold', 0.15)
        risk = genome.get('risk_preference', 0.1)
        explore = genome.get('exploration_rate', 0.1)
        
        # 模拟运行（简化版）
        total_score = 0
        for _ in range(50):  # 50个周期
            # 生成随机任务
            task_value = random.uniform(0, 1)
            energy_cost = random.uniform(5, 15)
            
            # 决策
            is_valuable = task_value > value_thresh
            efficiency = task_value / energy_cost if energy_cost > 0 else 0
            
            if is_valuable:
                # 有价值任务：大概率接受
                if random.random() < (1 - risk):
                    score = task_value * (1 + explore * random.random())
                else:
                    score = 0
            else:
                # 无价值任务：只有高效率时才接受
                if efficiency > ee_threshold * 2 and random.random() < (1 - risk):
                    score = task_value * 0.5
                else:
                    score = 0
            
            total_score += score
        
        return total_score / 50
    
    engine = EvolutionEngine(
        genome_schema=schema,
        initial_population_size=population_size,
        mutation_rate=0.1,
        crossover_rate=0.8,
        selection_strategy=ElitismSelection(elitism_count=2)
    )
    
    pipeline = EvaluationPipeline(evaluation_func=evaluate_individual)
    
    loop = EvolutionLoop(
        engine=engine,
        pipeline=pipeline,
        max_generations=max_generations,
        convergence_threshold=0.001,
        convergence_generations=10
    )
    
    return engine, pipeline, loop


# ============================================================================
# 主程序
# ============================================================================

if __name__ == '__main__':
    print("=" * 70)
    print("Evo-AI Phase 3: 自动化持续演化框架")
    print("验证目标: 50代演化验证")
    print("=" * 70)
    
    # 创建系统
    engine, pipeline, loop = create_phase03_system(
        num_agents=8,
        max_generations=50,
        population_size=20
    )
    
    logger.info(f"基因组参数数量: {len(engine.genome_schema)}")
    logger.info(f"种群大小: {engine.population_size}")
    logger.info(f"选择策略: {engine.selection_strategy.get_name()}")
    
    # 运行演化
    result = loop.run()
    
    # 输出结果摘要
    print(f"\n{'='*70}")
    print("演化结果摘要")
    print(f"{'='*70}")
    
    print(f"\n基本信息:")
    print(f"  - 实际代数: {result['experiment_info']['actual_generations']}")
    print(f"  - 是否收敛: {result['experiment_info']['converged']}")
    print(f"  - 耗时: {result['experiment_info']['elapsed_time']:.2f}秒")
    
    print(f"\n适应度变化:")
    print(f"  - 最终平均适应度: {result['summary']['final_avg_fitness']:.4f}")
    print(f"  - 最终最优适应度: {result['summary']['final_max_fitness']:.4f}")
    print(f"  - 总提升: {result['summary']['total_improvement']:+.4f}")
    print(f"  - 提升率: {result['summary']['improvement_rate']}")
    
    print(f"\n最优个体基因组:")
    best_genome = result['summary']['best_individual']['genome']
    for param, value in best_genome.items():
        print(f"  - {param}: {value:.4f}")
    
    print(f"\n验证结果:")
    print(f"  - 达到目标代数: {result['validation']['generations_met']}")
    print(f"  - 有演化进展: {result['validation']['evolution_progressed']}")
    print(f"  - 最优个体改善: {result['validation']['best_fitness_achieved']}")
    
    # 保存结果
    output_path = 'results/phase03_evolution_result.json'
    import os
    os.makedirs('results', exist_ok=True)
    
    with open(output_path, 'w', encoding='utf-8') as f:
        json.dump(result, f, indent=2, ensure_ascii=False)
    
    print(f"\n结果已保存到: {output_path}")
