"""
Task Scheduler (任务调度器)

实现演化任务调度和资源分配。
"""

from typing import Dict, List, Optional, Any
from dataclasses import dataclass, field
from enum import Enum
import time
import heapq
import sys
sys.path.append('../..')


class TaskPriority(Enum):
    """任务优先级"""
    CRITICAL = 0
    HIGH = 1
    MEDIUM = 2
    LOW = 3


@dataclass
class ScheduledTask:
    """调度任务"""
    task_id: str
    priority: TaskPriority
    scheduled_time: float
    resource_requirements: Dict[str, float] = field(default_factory=dict)
    dependencies: List[str] = field(default_factory=list)
    status: str = "pending"
    execution_time: Optional[float] = None
    
    def __lt__(self, other):
        """用于堆排序"""
        return self.priority.value < other.priority.value


class TaskScheduler:
    """
    任务调度器
    
    管理任务的调度和执行顺序。
    
    特点：
    - 优先级调度
    - 资源感知
    - 依赖管理
    """
    
    def __init__(self,
                 max_concurrent: int = 4,
                 time_slice: float = 1.0):
        """
        初始化调度器
        
        Args:
            max_concurrent: 最大并发任务数
            time_slice: 时间片大小
        """
        self.max_concurrent = max_concurrent
        self.time_slice = time_slice
        
        self.task_queue: List[ScheduledTask] = []
        self.running_tasks: Dict[str, ScheduledTask] = {}
        self.completed_tasks: Dict[str, ScheduledTask] = {}
        self.resource_usage: Dict[str, float] = {}
    
    def add_task(self,
                 task_id: str,
                 priority: TaskPriority,
                 resource_requirements: Optional[Dict] = None,
                 dependencies: Optional[List[str]] = None):
        """添加任务"""
        task = ScheduledTask(
            task_id=task_id,
            priority=priority,
            scheduled_time=time.time(),
            resource_requirements=resource_requirements or {},
            dependencies=dependencies or []
        )
        
        heapq.heappush(self.task_queue, task)
    
    def schedule(self, available_resources: Dict[str, float]) -> List[ScheduledTask]:
        """
        调度可执行任务
        
        Args:
            available_resources: 可用资源
            
        Returns:
            调度的任务列表
        """
        scheduled = []
        
        # 清理已完成的任务
        self._cleanup_completed()
        
        # 检查并发限制
        if len(self.running_tasks) >= self.max_concurrent:
            return scheduled
        
        # 按优先级选择任务
        while self.task_queue and len(self.running_tasks) < self.max_concurrent:
            task = heapq.heappop(self.task_queue)
            
            # 检查依赖
            if not self._check_dependencies(task):
                # 依赖未满足，重新入队
                heapq.heappush(self.task_queue, task)
                break
            
            # 检查资源
            if self._check_resources(task, available_resources):
                self.running_tasks[task.task_id] = task
                task.status = "running"
                scheduled.append(task)
        
        return scheduled
    
    def _check_dependencies(self, task: ScheduledTask) -> bool:
        """检查依赖是否满足"""
        for dep_id in task.dependencies:
            if dep_id not in self.completed_tasks:
                return False
        return True
    
    def _check_resources(self,
                         task: ScheduledTask,
                         available: Dict[str, float]) -> bool:
        """检查资源是否充足"""
        for resource, amount in task.resource_requirements.items():
            available_amount = available.get(resource, 0) - self.resource_usage.get(resource, 0)
            if available_amount < amount:
                return False
        return True
    
    def complete_task(self,
                      task_id: str,
                      actual_execution_time: float):
        """完成任务"""
        if task_id in self.running_tasks:
            task = self.running_tasks.pop(task_id)
            task.status = "completed"
            task.execution_time = actual_execution_time
            self.completed_tasks[task_id] = task
            
            # 释放资源
            for resource in task.resource_requirements:
                self.resource_usage[resource] = max(
                    0, self.resource_usage.get(resource, 0) - 
                    task.resource_requirements.get(resource, 0)
                )
    
    def _cleanup_completed(self):
        """清理已完成的任务"""
        # 可以保留历史记录，这里只是清理内存引用
        pass
    
    def get_queue_status(self) -> Dict:
        """获取队列状态"""
        return {
            'queue_size': len(self.task_queue),
            'running_count': len(self.running_tasks),
            'completed_count': len(self.completed_tasks),
            'resource_usage': self.resource_usage.copy()
        }
    
    def get_info(self) -> dict:
        return {
            'name': 'TaskScheduler',
            'max_concurrent': self.max_concurrent,
            'queue_size': len(self.task_queue),
            'running_tasks': len(self.running_tasks)
        }


class PriorityScheduler(TaskScheduler):
    """优先级调度器（显式优先级队列）"""
    
    def __init__(self, max_concurrent: int = 4):
        super().__init__(max_concurrent)
        self.priority_queues: Dict[TaskPriority, List[ScheduledTask]] = {
            priority: [] for priority in TaskPriority
        }
    
    def add_task(self,
                 task_id: str,
                 priority: TaskPriority,
                 resource_requirements: Optional[Dict] = None,
                 dependencies: Optional[List[str]] = None):
        """添加任务到对应优先级队列"""
        task = ScheduledTask(
            task_id=task_id,
            priority=priority,
            scheduled_time=time.time(),
            resource_requirements=resource_requirements or {},
            dependencies=dependencies or []
        )
        
        heapq.heappush(self.priority_queues[priority], task)
    
    def schedule(self, available_resources: Dict[str, float]) -> List[ScheduledTask]:
        """从高优先级到低优先级调度"""
        scheduled = []
        
        for priority in TaskPriority:
            if len(self.running_tasks) >= self.max_concurrent:
                break
            
            queue = self.priority_queues[priority]
            
            while queue and len(self.running_tasks) < self.max_concurrent:
                task = queue[0]
                
                if not self._check_dependencies(task):
                    break
                
                if self._check_resources(task, available_resources):
                    task = heapq.heappop(queue)
                    self.running_tasks[task.task_id] = task
                    task.status = "running"
                    scheduled.append(task)
                else:
                    break
        
        return scheduled
    
    def get_info(self) -> dict:
        info = super().get_info()
        info['type'] = 'priority'
        info['queues'] = {
            p.name: len(q) for p, q in self.priority_queues.items()
        }
        return info


class RoundRobinScheduler(TaskScheduler):
    """轮转调度器"""
    
    def __init__(self, time_slice: float = 1.0, max_concurrent: int = 1):
        super().__init__(max_concurrent, time_slice)
        self.current_index = 0
        self.task_order: List[str] = []
    
    def add_task(self, task_id: str, priority: TaskPriority, **kwargs):
        """添加任务"""
        super().add_task(task_id, priority, **kwargs)
        self.task_order.append(task_id)
    
    def schedule(self, available_resources: Dict[str, float]) -> List[ScheduledTask]:
        """轮转调度"""
        if not self.task_order:
            return []
        
        scheduled = []
        
        # 尝试所有任务
        for _ in range(len(self.task_order)):
            if len(self.running_tasks) >= self.max_concurrent:
                break
            
            task_id = self.task_order[self.current_index]
            self.current_index = (self.current_index + 1) % len(self.task_order)
            
            # 跳过正在运行或已完成的任务
            if task_id in self.running_tasks or task_id in self.completed_tasks:
                continue
            
            # 找到任务对象
            task = None
            for t in self.task_queue:
                if t.task_id == task_id:
                    task = t
                    break
            
            if not task:
                continue
            
            # 检查依赖和资源
            if not self._check_dependencies(task):
                continue
            
            if not self._check_resources(task, available_resources):
                continue
            
            # 调度任务
            self.task_queue.remove(task)
            self.running_tasks[task_id] = task
            task.status = "running"
            scheduled.append(task)
        
        return scheduled
    
    def get_info(self) -> dict:
        info = super().get_info()
        info['type'] = 'round_robin'
        info['time_slice'] = self.time_slice
        return info
