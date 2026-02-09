"""
Evo-Meta: Self-Reflection Module

Core components for meta-cognitive oversight of the Evo ecosystem.
"""

from .observer import MetaObserver
from .analyzer import ImprovementAnalyzer
from .advisor import StrategyAdvisor
from .reflection_engine import ReflectionEngine

__all__ = ['MetaObserver', 'ImprovementAnalyzer', 'StrategyAdvisor', 'ReflectionEngine']

def create_meta_system(config: dict = None) -> ReflectionEngine:
    """Create and initialize the meta-reflection system.
    
    Args:
        config: Optional configuration dictionary with settings for
               observation_window, metric_interval, improvement_threshold,
               bottleneck_sensitivity, and reflection_interval
            
    Returns:
        Configured and initialized ReflectionEngine instance
    """
    config = config or {}
    
    observer = MetaObserver(
        observation_window=config.get('observation_window', 100),
        metric_interval=config.get('metric_interval', 10)
    )
    
    analyzer = ImprovementAnalyzer(
        improvement_threshold=config.get('improvement_threshold', 0.1),
        bottleneck_sensitivity=config.get('bottleneck_sensitivity', 0.3)
    )
    
    advisor = StrategyAdvisor(analyzer)
    
    engine = ReflectionEngine(
        observer=observer,
        analyzer=analyzer,
        advisor=advisor,
        reflection_interval=config.get('reflection_interval', 50)
    )
    
    return engine
