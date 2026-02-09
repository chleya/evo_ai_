"""
Behavior Selection
行为选择
"""

from typing import Dict, List, Optional, Any
from dataclasses import dataclass
from enum import Enum


class BehaviorSelection:
    """
    行为选择
    
    负责选择合适的行为
    """
    
    def __init__(self, config: Optional[Dict] = None):
        """初始化"""
        pass
    
    def select(self, context: Any) -> Any:
        """选择行为"""
        pass
