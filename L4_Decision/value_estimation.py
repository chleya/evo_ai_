"""
Value Estimation
价值估计
"""

from typing import Dict, List, Optional, Any
from dataclasses import dataclass
from enum import Enum


class ValueEstimation:
    """
    价值估计
    
    负责评估不同选项的价值
    """
    
    def __init__(self, config: Optional[Dict] = None):
        """初始化"""
        pass
    
    def estimate(self, option: Any) -> float:
        """估计价值"""
        pass
