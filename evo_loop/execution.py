"""
Evolution Execution Engine (演化执行引擎)

实现演化-执行闭环的执行部分。
"""

import time
import threading
from typing import List, Dict, Optional, Callable, Any
from dataclasses import dataclass, field
from enum import Enum
import numpy as np
import sys
sys.path.append('../..')
from base import EvoLoopBase


class ExecutionStatus(Enum):
    """执行状态"""
    PENDING = "pending"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"
    TIMEOUT = "timeout"
    CANCELLED = "cancelled"


@dataclass
class ExecutionResult:
    """执行结果"""
    individual_id: str
    status: ExecutionStatus
    fitness: float = 0.0
    metrics: Dict[str, float] = field(default_factory=dict)
    execution_time: float = 0.0
    error: Optional[str] = None
    output: Any = None
    metadata: Dict[str, Any] = field(default_factory=dict)


class ExecutionEngine(EvoLoopBase):
    """
    演化执行引擎
    
    负责执行演化生成的个体/策略。
    
    特点：
    - 支持并行执行
    - 超时控制
    - 执行监控
    """
    
    def __init__(self,
                 max_workers: int = 4,
                 timeout: float = 30.0,
                 execution_fn: Optional[Callable] = None):
        """
        初始化执行引擎
        
        Args:
            max_workers: 最大并行工作线程数
            timeout: 执行超时时间（秒）
            execution_fn: 执行函数
        """
        super().__init__()
        self.max_workers = max_workers
        self.timeout = timeout
        self.execution_fn = execution_fn
        self.executor = None
    
    def execute(self,
                individual,
                context: Optional[Dict] = None) -> ExecutionResult:
        """
        执行单个个体
        
        Args:
            individual: 要执行的个体
            context: 执行上下文
            
        Returns:
            执行结果
        """
        if self.execution_fn is None:
            return self._default_execute(individual, context)
        
        return self.execution_fn(individual, context)
    
    def _default_execute(self,
                         individual,
                         context: Optional[Dict]) -> ExecutionResult:
        """默认执行逻辑"""
        result = ExecutionResult(
            individual_id=str(individual.id),
            status=ExecutionStatus.RUNNING
        )
        
        try:
            # 模拟执行
            time.sleep(0.1)
            
            # 生成模拟结果
            result.status = ExecutionStatus.COMPLETED
            result.fitness = np.random.rand()
            result.execution_time = 0.1
            result.metrics = {
                'accuracy': np.random.rand(),
                'latency': np.random.rand() * 100
            }
            
        except Exception as e:
            result.status = ExecutionStatus.FAILED
            result.error = str(e)
        
        return result
    
    def execute_parallel(self,
                        individuals: List,
                        context: Optional[Dict] = None) -> List[ExecutionResult]:
        """
        并行执行多个个体
        
        Args:
            individuals: 个体列表
            context: 执行上下文
            
        Returns:
            执行结果列表
        """
        from concurrent.futures import ThreadPoolExecutor, as_completed
        
        results = []
        
        with ThreadPoolExecutor(max_workers=self.max_workers) as executor:
            futures = {
                executor.submit(self.execute, ind, context): ind 
                for ind in individuals
            }
            
            for future in as_completed(futures):
                result = future.result(timeout=self.timeout)
                results.append(result)
        
        return results
    
    def execute_batch(self,
                      individuals: List,
                      context: Optional[Dict] = None,
                      batch_size: Optional[int] = None) -> List[ExecutionResult]:
        """
        分批执行
        
        Args:
            individuals: 个体列表
            context: 执行上下文
            batch_size: 批次大小
            
        Returns:
            执行结果列表
        """
        batch_size = batch_size or self.max_workers
        all_results = []
        
        for i in range(0, len(individuals), batch_size):
            batch = individuals[i:i + batch_size]
            batch_results = self.execute_parallel(batch, context)
            all_results.extend(batch_results)
        
        return all_results
    
    def get_info(self) -> dict:
        """获取引擎信息"""
        return {
            'name': 'ExecutionEngine',
            'max_workers': self.max_workers,
            'timeout': self.timeout,
            'type': 'execution',
            'description': '演化执行引擎，支持并行执行'
        }


class AsyncExecutionEngine(ExecutionEngine):
    """
    异步执行引擎
    
    支持异步执行和回调。
    """
    
    def __init__(self,
                 max_workers: int = 4,
                 timeout: float = 30.0):
        super().__init__(max_workers, timeout)
        self.callbacks: Dict[str, List[Callable]] = {
            'on_start': [],
            'on_complete': [],
            'on_error': [],
            'on_progress': []
        }
        self.active_count = 0
        self.lock = threading.Lock()
    
    def execute(self,
                individual,
                context: Optional[Dict] = None) -> ExecutionResult:
        """异步执行"""
        self._trigger_callbacks('on_start', individual)
        
        result = super().execute(individual, context)
        
        if result.status == ExecutionStatus.COMPLETED:
            self._trigger_callbacks('on_complete', result)
        else:
            self._trigger_callbacks('on_error', result)
        
        return result
    
    def execute_async(self,
                      individual,
                      context: Optional[Dict] = None,
                      callback: Optional[Callable] = None) -> None:
        """
        异步执行（不阻塞）
        
        Args:
            individual: 要执行的个体
            context: 执行上下文
            callback: 完成回调
        """
        def run():
            result = self.execute(individual, context)
            if callback:
                callback(result)
        
        thread = threading.Thread(target=run)
        thread.start()
    
    def add_callback(self, event: str, callback: Callable):
        """添加回调函数"""
        if event in self.callbacks:
            self.callbacks[event].append(callback)
    
    def _trigger_callbacks(self, event: str, *args):
        """触发回调"""
        for callback in self.callbacks.get(event, []):
            try:
                callback(*args)
            except Exception:
                pass
    
    def get_info(self) -> dict:
        info = super().get_info()
        info['type'] = 'async_execution'
        return info


class ParallelExecutionEngine(ExecutionEngine):
    """
    并行执行引擎（进程级别）
    
    使用多进程进行并行执行。
    """
    
    def __init__(self,
                 max_workers: int = None,
                 timeout: float = 30.0,
                 use_multiprocessing: bool = True):
        super().__init__(max_workers or 4, timeout)
        self.use_multiprocessing = use_multiprocessing
    
    def execute_parallel(self,
                        individuals: List,
                        context: Optional[Dict] = None) -> List[ExecutionResult]:
        """使用多进程并行执行"""
        if not self.use_multiprocessing:
            return super().execute_parallel(individuals, context)
        
        from multiprocessing import Pool, cpu_count
        
        num_workers = min(self.max_workers, cpu_count())
        
        with Pool(processes=num_workers) as pool:
            results = pool.starmap(
                self.execute,
                [(ind, context) for ind in individuals]
            )
        
        return results
    
    def get_info(self) -> dict:
        info = super().get_info()
        info['type'] = 'parallel_execution'
        info['multiprocessing'] = self.use_multiprocessing
        return info
