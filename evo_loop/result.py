"""
Result Management (结果管理)

管理演化过程的结果和输出。
"""

import json
import time
from typing import Dict, List, Optional, Any
from dataclasses import dataclass, field
from pathlib import Path
import numpy as np
import sys
sys.path.append('../..')
from base import EvoLoopBase


@dataclass
class EvolutionResult:
    """演化结果"""
    run_id: str
    start_time: float
    end_time: float
    generations: int
    best_individual: Any
    best_fitness: float
    final_population: List
    fitness_history: List[float]
    diversity_history: List[float]
    convergence_status: str
    metadata: Dict[str, Any] = field(default_factory=dict)


class ResultManager(EvoLoopBase):
    """
    结果管理器
    
    负责保存、管理和导出演化结果。
    
    特点：
    - 自动保存结果
    - 支持多种格式导出
    - 结果对比分析
    """
    
    def __init__(self,
                 save_dir: str = "results",
                 export_format: str = "json"):
        """
        初始化结果管理器
        
        Args:
            save_dir: 保存目录
            export_format: 导出格式
        """
        super().__init__()
        self.save_dir = Path(save_dir)
        self.export_format = export_format
        self.current_run_id = None
        self.run_results: Dict[str, EvolutionResult] = {}
        
        # 创建保存目录
        self.save_dir.mkdir(parents=True, exist_ok=True)
    
    def start_run(self, metadata: Optional[Dict] = None) -> str:
        """
        开始新的运行
        
        Args:
            metadata: 运行元数据
            
        Returns:
            运行ID
        """
        self.current_run_id = f"run_{int(time.time())}"
        self.current_metadata = metadata or {}
        
        return self.current_run_id
    
    def record_generation(self,
                         generation: int,
                         population: List,
                         fitness_scores: np.ndarray,
                         best_fitness: float):
        """
        记录一代的结果
        
        Args:
            generation: 代数
            population: 种群
            fitness_scores: 适应度分数
            best_fitness: 最佳适应度
        """
        if not hasattr(self, 'generation_data'):
            self.generation_data = []
        
        self.generation_data.append({
            'generation': generation,
            'mean_fitness': float(np.mean(fitness_scores)),
            'std_fitness': float(np.std(fitness_scores)),
            'best_fitness': float(best_fitness),
            'diversity': float(np.std(fitness_scores)),
            'population_size': len(population)
        })
    
    def end_run(self,
                best_individual: Any,
                best_fitness: float,
                final_population: List,
                convergence_status: str) -> EvolutionResult:
        """
        结束运行并保存结果
        
        Args:
            best_individual: 最佳个体
            best_fitness: 最佳适应度
            final_population: 最终种群
            convergence_status: 收敛状态
            
        Returns:
            演化结果
        """
        end_time = time.time()
        
        result = EvolutionResult(
            run_id=self.current_run_id,
            start_time=getattr(self, 'start_time', end_time),
            end_time=end_time,
            generations=len(getattr(self, 'generation_data', [])),
            best_individual=best_individual,
            best_fitness=best_fitness,
            final_population=final_population,
            fitness_history=[g['mean_fitness'] for g in getattr(self, 'generation_data', [])],
            diversity_history=[g['diversity'] for g in getattr(self, 'generation_data', [])],
            convergence_status=convergence_status,
            metadata=getattr(self, 'current_metadata', {})
        )
        
        self.run_results[self.current_run_id] = result
        
        # 保存结果
        self._save_result(result)
        
        # 清理当前运行数据
        self.generation_data = []
        
        return result
    
    def _save_result(self, result: EvolutionResult):
        """保存结果到文件"""
        save_path = self.save_dir / f"{result.run_id}.{self.export_format}"
        
        result_data = {
            'run_id': result.run_id,
            'start_time': result.start_time,
            'end_time': result.end_time,
            'generations': result.generations,
            'best_fitness': result.best_fitness,
            'convergence_status': result.convergence_status,
            'fitness_history': result.fitness_history,
            'diversity_history': result.diversity_history,
            'metadata': result.metadata
        }
        
        if self.export_format == 'json':
            with open(save_path, 'w') as f:
                json.dump(result_data, f, indent=2)
        elif self.export_format == 'npz':
            np.savez(save_path, **result_data)
    
    def load_result(self, run_id: str) -> Optional[EvolutionResult]:
        """加载结果"""
        save_path = self.save_dir / f"{run_id}.json"
        
        if save_path.exists():
            with open(save_path, 'r') as f:
                data = json.load(f)
            
            result = EvolutionResult(
                run_id=data['run_id'],
                start_time=data['start_time'],
                end_time=data['end_time'],
                generations=data['generations'],
                best_individual=None,
                best_fitness=data['best_fitness'],
                final_population=[],
                fitness_history=data['fitness_history'],
                diversity_history=data['diversity_history'],
                convergence_status=data['convergence_status'],
                metadata=data.get('metadata', {})
            )
            
            return result
        
        return None
    
    def compare_runs(self, run_ids: List[str]) -> Dict:
        """
        比较多次运行结果
        
        Args:
            run_ids: 运行ID列表
            
        Returns:
            比较结果
        """
        comparisons = {}
        
        for run_id in run_ids:
            result = self.load_result(run_id)
            if result:
                comparisons[run_id] = {
                    'best_fitness': result.best_fitness,
                    'generations': result.generations,
                    'convergence_status': result.convergence_status,
                    'duration': result.end_time - result.start_time,
                    'final_diversity': result.diversity_history[-1] if result.diversity_history else 0
                }
        
        return comparisons
    
    def get_statistics(self) -> Dict:
        """获取所有运行的统计"""
        if not self.run_results:
            return {}
        
        best_fitnesses = [r.best_fitness for r in self.run_results.values()]
        
        return {
            'total_runs': len(self.run_results),
            'best_fitness_mean': float(np.mean(best_fitnesses)),
            'best_fitness_std': float(np.std(best_fitnesses)),
            'best_fitness_max': float(np.max(best_fitnesses)),
            'best_fitness_min': float(np.min(best_fitnesses)),
            'convergence_rate': sum(
                1 for r in self.run_results.values() 
                if r.convergence_status == 'converged'
            ) / len(self.run_results)
        }
    
    def get_info(self) -> dict:
        return {
            'name': 'ResultManager',
            'save_dir': str(self.save_dir),
            'total_runs': len(self.run_results),
            'description': '结果管理器，保存和管理演化结果'
        }


class Visualizer(EvoLoopBase):
    """
    结果可视化器
    
    生成演化过程的可视化图表。
    """
    
    def __init__(self, result_manager: ResultManager):
        super().__init__()
        self.result_manager = result_manager
    
    def plot_fitness_history(self, run_id: str, save_path: Optional[str] = None):
        """绘制适应度历史"""
        result = self.result_manager.load_result(run_id)
        if not result:
            return
        
        import matplotlib.pyplot as plt
        
        fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12, 4))
        
        # 适应度曲线
        ax1.plot(result.fitness_history)
        ax1.set_title('Fitness Over Generations')
        ax1.set_xlabel('Generation')
        ax1.set_ylabel('Fitness')
        ax1.grid(True)
        
        # 多样性曲线
        ax2.plot(result.diversity_history)
        ax2.set_title('Diversity Over Generations')
        ax2.set_xlabel('Generation')
        ax2.set_ylabel('Diversity')
        ax2.grid(True)
        
        plt.tight_layout()
        
        if save_path:
            plt.savefig(save_path)
        else:
            plt.show()
        
        plt.close()
    
    def plot_comparison(self, run_ids: List[str], save_path: Optional[str] = None):
        """绘制多次运行的对比"""
        result_manager = self.result_manager
        
        import matplotlib.pyplot as plt
        
        fig, ax = plt.subplots(figsize=(10, 6))
        
        colors = plt.cm.tab10.colors
        
        for i, run_id in enumerate(run_ids):
            result = result_manager.load_result(run_id)
            if result:
                ax.plot(result.fitness_history, 
                       color=colors[i % len(colors)],
                       label=f"{run_id} (best: {result.best_fitness:.4f})",
                       alpha=0.7)
        
        ax.set_title('Fitness Comparison Across Runs')
        ax.set_xlabel('Generation')
        ax.set_ylabel('Fitness')
        ax.legend()
        ax.grid(True)
        
        plt.tight_layout()
        
        if save_path:
            plt.savefig(save_path)
        else:
            plt.show()
        
        plt.close()
    
    def get_info(self) -> dict:
        return {
            'name': 'Visualizer',
            'description': '结果可视化器'
        }
