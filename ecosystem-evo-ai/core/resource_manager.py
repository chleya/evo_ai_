"""
Resource Manager - 资源管理器

功能:
1. 管理系统资源
2. 分配和回收资源
3. 监测资源消耗
4. 防止资源耗尽
"""

from typing import Any, Dict, List, Optional, Tuple
from dataclasses import dataclass
from enum import Enum
import numpy as np


class ResourceType(Enum):
    """资源类型"""
    ENERGY = "energy"           # 能量
    MATTER = "matter"           # 物质
    INFORMATION = "information" # 信息
    SPACE = "space"             # 空间
    TIME = "time"               # 时间


class ResourceStatus(Enum):
    """资源状态"""
    ABUNDANT = "abundant"       # 充足
    SUFFICIENT = "sufficient"   # 充足
    SCARCE = "scarce"           # 稀缺
    DEPLETED = "depleted"       # 耗尽


@dataclass
class ResourcePool:
    """资源池"""
    resource_type: ResourceType
    total_amount: float
    available_amount: float
    regeneration_rate: float    # 再生率
    consumption_rate: float     # 消耗率


@dataclass
class ResourceAllocation:
    """资源分配"""
    allocation_id: str
    resource_type: ResourceType
    amount: float
    recipient_id: str
    timestamp: float
    purpose: str


class ResourceManager:
    """
    资源管理器
    
    管理生态系统中的资源:
    1. 资源池管理
    2. 资源分配
    3. 资源再生
    4. 消耗监控
    """
    
    def __init__(self):
        self.resource_pools: Dict[ResourceType, ResourcePool] = {}
        self.allocations: List[ResourceAllocation] = []
        self.consumption_history: List[Dict] = []
        
    def create_resource_pool(self, resource_type: ResourceType, 
                            total_amount: float, regeneration_rate: float = 0.0) -> ResourcePool:
        """
        创建资源池
        
        Args:
            resource_type: 资源类型
            total_amount: 总数量
            regeneration_rate: 再生率
            
        Returns:
            创建的资源池
        """
        pool = ResourcePool(
            resource_type=resource_type,
            total_amount=total_amount,
            available_amount=total_amount,
            regeneration_rate=regeneration_rate,
            consumption_rate=0.0
        )
        
        self.resource_pools[resource_type] = pool
        return pool
    
    def allocate_resource(self, resource_type: ResourceType, amount: float,
                         recipient_id: str, purpose: str = "general") -> bool:
        """
        分配资源
        
        Args:
            resource_type: 资源类型
            amount: 分配数量
            recipient_id: 接收者ID
            purpose: 用途
            
        Returns:
            是否成功分配
        """
        if resource_type not in self.resource_pools:
            return False
            
        pool = self.resource_pools[resource_type]
        
        if pool.available_amount < amount:
            return False
        
        # 分配资源
        pool.available_amount -= amount
        pool.consumption_rate = (pool.consumption_rate * 0.9 + 
                                amount * 0.1)  # 平滑消耗率
        
        # 记录分配
        allocation = ResourceAllocation(
            allocation_id=f"alloc_{len(self.allocations)}",
            resource_type=resource_type,
            amount=amount,
            recipient_id=recipient_id,
            timestamp=np.datetime64('now').astype('float64') / 1e9,
            purpose=purpose
        )
        
        self.allocations.append(allocation)
        return True
    
    def release_resource(self, resource_type: ResourceType, amount: float) -> bool:
        """
        释放资源
        
        Args:
            resource_type: 资源类型
            amount: 释放数量
            
        Returns:
            是否成功
        """
        if resource_type not in self.resource_pools:
            return False
            
        pool = self.resource_pools[resource_type]
        pool.available_amount = min(pool.total_amount, pool.available_amount + amount)
        return True
    
    def regenerate_resources(self, time_step: float = 1.0) -> Dict:
        """
        资源再生
        
        Args:
            time_step: 时间步长
            
        Returns:
            再生结果
        """
        results = {}
        
        for resource_type, pool in self.resource_pools.items():
            if pool.regeneration_rate > 0:
                regenerated = pool.regeneration_rate * time_step
                pool.available_amount = min(
                    pool.total_amount,
                    pool.available_amount + regenerated
                )
                results[resource_type.value] = regenerated
        
        return results
    
    def get_resource_status(self, resource_type: ResourceType) -> ResourceStatus:
        """
        获取资源状态
        
        Args:
            resource_type: 资源类型
            
        Returns:
            资源状态
        """
        if resource_type not in self.resource_pools:
            return ResourceStatus.DEPLETED
            
        pool = self.resource_pools[resource_type]
        availability = pool.available_amount / pool.total_amount
        
        if availability > 0.8:
            return ResourceStatus.ABUNDANT
        elif availability > 0.4:
            return ResourceStatus.SUFFICIENT
        elif availability > 0.1:
            return ResourceStatus.SCARCE
        else:
            return ResourceStatus.DEPLETED
    
    def check_resource_availability(self, resource_type: ResourceType, 
                                   required_amount: float) -> bool:
        """
        检查资源可用性
        
        Args:
            resource_type: 资源类型
            required_amount: 需求数量
            
        Returns:
            是否满足需求
        """
        if resource_type not in self.resource_pools:
            return False
            
        pool = self.resource_pools[resource_type]
        return pool.available_amount >= required_amount
    
    def calculate_resource_sustainability(self, resource_type: ResourceType) -> float:
        """
        计算资源可持续性
        
        Args:
            resource_type: 资源类型
            
        Returns:
            可持续性分数 [0, 1]
        """
        if resource_type not in self.resource_pools:
            return 0.0
            
        pool = self.resource_pools[resource_type]
        
        # 基于再生率和消耗率计算
        if pool.regeneration_rate <= 0:
            return 0.0
            
        sustainability = pool.regeneration_rate / max(pool.consumption_rate, 0.01)
        return np.clip(sustainability, 0, 1)
    
    def get_resource_summary(self) -> Dict:
        """获取资源摘要"""
        summary = {
            'total_pools': len(self.resource_pools),
            'allocations_count': len(self.allocations),
            'by_status': {}
        }
        
        for resource_type in ResourceType:
            status = self.get_resource_status(resource_type)
            summary['by_status'][status.value] = summary['by_status'].get(status.value, 0) + 1
            
            if resource_type in self.resource_pools:
                pool = self.resource_pools[resource_type]
                if resource_type not in summary:
                    summary[resource_type.value] = {}
                summary[resource_type.value] = {
                    'total': pool.total_amount,
                    'available': pool.available_amount,
                    'availability': pool.available_amount / pool.total_amount if pool.total_amount > 0 else 0
                }
        
        return summary


# 便利函数
def create_resource_manager() -> ResourceManager:
    """创建资源管理器"""
    return ResourceManager()
