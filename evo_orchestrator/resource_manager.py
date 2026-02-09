"""
Resource Manager (资源管理)

管理计算资源和资源分配。
"""

from typing import Dict, List, Optional, Any
from dataclasses import dataclass, field
from enum import Enum
import time
import sys
sys.path.append('../..')


class ResourceType(Enum):
    """资源类型"""
    CPU = "cpu"
    MEMORY = "memory"
    GPU = "gpu"
    STORAGE = "storage"
    NETWORK = "network"


@dataclass
class ResourceAllocation:
    """资源分配"""
    task_id: str
    resources: Dict[ResourceType, float]
    start_time: float
    end_time: Optional[float] = None
    priority: int = 0
    
    def __init__(selfself, task_id: str, resources: Dict[ResourceType, float]):
        self.task_id = task_id
        self.resources = resources
        self.start_time = time.time()
        self.end_time = None
        self.priority = 0


class ResourceManager:
    """
    资源管理器
    
    管理计算资源的分配和回收。
    
    特点：
    - 资源追踪
    - 动态分配
    - 资源隔离
    """
    
    def __init__(self,
                 total_resources: Dict[ResourceType, float],
                 reservation_ratio: float = 0.1):
        """
        初始化资源管理器
        
        Args:
            total_resources: 总资源量
            reservation_ratio: 保留比例（用于系统保留）
        """
        self.total_resources = total_resources.copy()
        self.reserved = {
            rt: total * reservation_ratio 
            for rt, total in total_resources.items()
        }
        
        self.available: Dict[ResourceType, float] = {
            rt: total - reserved 
            for rt, (total, reserved) in 
            zip(self.total_resources.items(), self.reserved.values())
        }
        
        self.allocations: Dict[str, ResourceAllocation] = {}
        self.allocation_history: List[Dict] = []
    
    def allocate(self,
                 task_id: str,
                 requested: Dict[ResourceType, float],
                 priority: int = 0) -> Optional[ResourceAllocation]:
        """
        分配资源
        
        Args:
            task_id: 任务ID
            requested: 请求的资源
            priority: 优先级
            
        Returns:
            分配结果，失败返回None
        """
        # 检查资源是否充足
        if not self._check_availability(requested):
            return None
        
        # 分配资源
        allocation = ResourceAllocation(task_id, requested)
        allocation.priority = priority
        
        for rt, amount in requested.items():
            self.available[rt] -= amount
        
        self.allocations[task_id] = allocation
        
        self.allocation_history.append({
            'task_id': task_id,
            'action': 'allocate',
            'resources': {rt.value: amt for rt, amt in requested.items()},
            'timestamp': time.time()
        })
        
        return allocation
    
    def release(self, task_id: str):
        """
        释放资源
        
        Args:
            task_id: 任务ID
        """
        if task_id in self.allocations:
            allocation = self.allocations[task_id]
            allocation.end_time = time.time()
            
            for rt, amount in allocation.resources.items():
                self.available[rt] = min(
                    self.available[rt] + amount,
                    self.total_resources[rt] - self.reserved[rt]
                )
            
            del self.allocations[task_id]
            
            self.allocation_history.append({
                'task_id': task_id,
                'action': 'release',
                'resources': {rt.value: amt for rt, amt in allocation.resources.items()},
                'duration': allocation.end_time - allocation.start_time,
                'timestamp': time.time()
            })
    
    def _check_availability(self, requested: Dict[ResourceType, float]) -> bool:
        """检查资源可用性"""
        for rt, amount in requested.items():
            if self.available.get(rt, 0) < amount:
                return False
        return True
    
    def get_status(self) -> Dict:
        """获取资源状态"""
        return {
            'total': {rt.value: amt for rt, amt in self.total_resources.items()},
            'available': {rt.value: amt for rt, amt in self.available.items()},
            'reserved': {rt.value: amt for rt, amt in self.reserved.items()},
            'active_allocations': len(self.allocations)
        }
    
    def get_info(self) -> dict:
        return {
            'name': 'ResourceManager',
            'resource_types': [rt.value for rt in ResourceType],
            'total_resources': {rt.value: amt for rt, amt in self.total_resources.items()},
            'active_allocations': len(self.allocations)
        }


class PriorityResourceManager(ResourceManager):
    """
    优先级资源管理器
    
    支持基于优先级的资源分配。
    """
    
    def __init__(self,
                 total_resources: Dict[ResourceType, float],
                 priority_levels: int = 5):
        super().__init__(total_resources)
        self.priority_levels = priority_levels
        self.pending_requests: Dict[int, List[tuple]] = {
            level: [] for level in range(priority_levels)
        }
    
    def request(self,
                task_id: str,
                requested: Dict[ResourceType, float],
                priority: int = 0) -> bool:
        """
        请求资源
        
        Args:
            task_id: 任务ID
            requested: 请求的资源
            priority: 优先级（0=最高）
            
        Returns:
            是否成功分配
        """
        allocation = self.allocate(task_id, requested, priority)
        
        if allocation is None:
            # 加入等待队列
            self.pending_requests[priority].append((task_id, requested))
            return False
        
        return True
    
    def release(self, task_id: str):
        """释放资源并尝试分配等待任务"""
        super().release(task_id)
        
        # 尝试分配等待任务
        self._process_pending()
    
    def _process_pending(self):
        """处理等待队列"""
        for priority in range(self.priority_levels):
            pending = self.pending_requests[priority]
            
            for i in range(len(pending) - 1, -1, -1):
                task_id, requested = pending[i]
                
                if self._check_availability(requested):
                    allocation = self.allocate(task_id, requested, priority)
                    if allocation:
                        pending.pop(i)
    
    def get_info(self) -> dict:
        info = super().get_info()
        info['type'] = 'priority'
        info['pending_by_priority'] = {
            level: len(self.pending_requests[level])
            for level in range(self.priority_levels)
        }
        return info


class PooledResourceManager(ResourceManager):
    """
    资源池管理器
    
    支持资源池化和管理。
    """
    
    def __init__(self,
                 total_resources: Dict[ResourceType, float],
                 pool_size: int = 10):
        super().__init__(total_resources)
        self.pool_size = pool_size
        self.resource_pools: Dict[ResourceType, List[float]] = {
            rt: [amount / pool_size for _ in range(pool_size)]
            for rt, amount in total_resources.items()
        }
    
    def allocate(self,
                 task_id: str,
                 requested: Dict[ResourceType, float],
                 priority: int = 0) -> Optional[ResourceAllocation]:
        """从资源池分配"""
        allocation = super().allocate(task_id, requested, priority)
        
        if allocation:
            # 减少池化资源
            for rt, amount in requested.items():
                pool = self.resource_pools.get(rt, [])
                if pool:
                    pool[0] -= amount / self.pool_size
        
        return allocation
    
    def release(self, task_id: str):
        """释放回资源池"""
        super().release(task_id)
        
        if task_id in self.allocations:
            allocation = self.allocations[task_id]
            
            for rt, amount in allocation.resources.items():
                pool = self.resource_pools.get(rt, [])
                if pool:
                    pool[0] += amount / self.pool_size
    
    def get_info(self) -> dict:
        info = super().get_info()
        info['type'] = 'pooled'
        info['pool_size'] = self.pool_size
        return info
