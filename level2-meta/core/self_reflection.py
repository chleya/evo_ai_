"""
Self Reflection - 自我反思模块

功能:
1. 深度自我审视
2. 经验总结
3. 模式识别
4. 自我改进
"""

from typing import Any, Dict, List, Optional, Tuple
from dataclasses import dataclass
from enum import Enum
import numpy as np
from datetime import datetime


class ReflectionDepth(Enum):
    """反思深度"""
    SURFACE = "surface"           # 表面
    SUPERFICIAL = "superficial"   # 浅层
    DEEP = "deep"                 # 深层
    INSIGHT = "insight"           # 洞察


@dataclass
class Reflection:
    """反思记录"""
    reflection_id: str
    topic: str
    depth: ReflectionDepth
    insights: List[str]
    patterns_identified: List[str]
    action_items: List[str]
    timestamp: float


class SelfReflection:
    """
    自我反思引擎
    
    支持深度自我审视:
    1. 经验回顾
    2. 模式识别
    3. 原因分析
    4. 改进规划
    """
    
    def __init__(self):
        self.reflection_history: List[Reflection] = []
        self.pattern_database: Dict[str, Dict] = {}
        self.insights_gained: List[str] = []
        
    def start_reflection(self, topic: str) -> Reflection:
        """
        开始反思
        
        Args:
            topic: 反思主题
            
        Returns:
            反思记录
        """
        reflection = Reflection(
            reflection_id=f"reflection_{len(self.reflection_history)}",
            topic=topic,
            depth=ReflectionDepth.SUPERFICIAL,
            insights=[],
            patterns_identified=[],
            action_items=[],
            timestamp=datetime.now().timestamp()
        )
        
        return reflection
    
    def deepen_reflection(self, reflection_id: str, 
                         new_information: Dict) -> Reflection:
        """
        深化反思
        
        Args:
            reflection_id: 反思ID
            new_information: 新信息
            
        Returns:
            更新后的反思
        """
        # 查找反思记录
        reflection = None
        for r in self.reflection_history:
            if r.reflection_id == reflection_id:
                reflection = r
                break
        
        if not reflection:
            return None
        
        # 深度增加
        depth_order = [ReflectionDepth.SURFACE, ReflectionDepth.SUPERFICIAL, 
                      ReflectionDepth.DEEP, ReflectionDepth.INSIGHT]
        
        current_index = depth_order.index(reflection.depth)
        if current_index < len(depth_order) - 1:
            reflection.depth = depth_order[current_index + 1]
        
        # 生成洞察
        if new_information.get('cause_analysis'):
            insight = self._generate_insight(new_information)
            reflection.insights.append(insight)
            self.insights_gained.append(insight)
        
        # 识别模式
        patterns = self._identify_patterns(new_information)
        reflection.patterns_identified.extend(patterns)
        
        return reflection
    
    def _generate_insight(self, information: Dict) -> str:
        """生成洞察"""
        if information.get('success_factor'):
            return f"成功因素: {information['success_factor']}"
        elif information.get('failure_factor'):
            return f"失败原因: {information['failure_factor']}"
        elif information.get('pattern'):
            return f"发现模式: {information['pattern']}"
        else:
            return "新的自我认识"
    
    def _identify_patterns(self, information: Dict) -> List[str]:
        """识别模式"""
        patterns = []
        
        # 检查重复出现的行为
        if information.get('recurring_behavior'):
            patterns.append(f"反复行为: {information['recurring_behavior']}")
        
        # 检查因果关系
        if information.get('cause_effect'):
            patterns.append(f"因果链: {information['cause_effect']}")
        
        # 检查趋势
        if information.get('trend'):
            patterns.append(f"发展趋势: {information['trend']}")
        
        return patterns
    
    def analyze_experience(self, experience: Dict) -> Dict:
        """
        分析经验
        
        Args:
            experience: 经验数据
            
        Returns:
            分析结果
        """
        # 提取关键要素
        outcome = experience.get('outcome', 'neutral')
        actions = experience.get('actions', [])
        context = experience.get('context', {})
        
        # 分析因果关系
        analysis = {
            'what_happened': outcome,
            'key_actions': actions[:3],
            'context_factors': list(context.keys())[:3],
            'lessons': self._extract_lessons(experience),
            'transferability': self._assess_transferability(experience)
        }
        
        return analysis
    
    def _extract_lessons(self, experience: Dict) -> List[str]:
        """提取教训"""
        lessons = []
        
        if experience.get('outcome') == 'success':
            lessons.append("有效的策略可以继续使用")
            if experience.get('key_factor'):
                lessons.append(f"关键成功因素: {experience['key_factor']}")
        elif experience.get('outcome') == 'failure':
            lessons.append("需要调整方法")
            if experience.get('mistake'):
                lessons.append(f"避免的错误: {experience['mistake']}")
        
        return lessons
    
    def _assess_transferability(self, experience: Dict) -> float:
        """评估经验可迁移性"""
        # 基于情境相似度和结果的普适性
        context_specificity = experience.get('context_specificity', 0.5)
        outcome_universality = experience.get('outcome_universality', 0.5)
        
        return (1 - context_specificity) * 0.5 + outcome_universality * 0.5
    
    def generate_action_plan(self, reflection_id: str) -> List[str]:
        """
        生成行动改进计划
        
        Args:
            reflection_id: 反思ID
            
        Returns:
            行动项目列表
        """
        reflection = None
        for r in self.reflection_history:
            if r.reflection_id == reflection_id:
                reflection = r
                break
        
        if not reflection:
            return []
        
        # 基于洞察生成行动
        actions = []
        
        for insight in reflection.insights:
            if "避免" in insight:
                actions.append(f"制定策略避免{insight.split(':')[-1]}")
            if "因素" in insight:
                actions.append(f"强化{insight.split(':')[-1]}")
        
        for pattern in reflection.patterns_identified:
            if "反复" in pattern:
                actions.append(f"改变{pattern.split(':')[-1]}的模式")
        
        reflection.action_items = actions
        return actions
    
    def get_reflection_insights(self) -> Dict:
        """获取反思洞察"""
        return {
            'total_reflections': len(self.reflection_history),
            'insights_gained': len(self.insights_gained),
            'by_depth': {
                d.value: sum(1 for r in self.reflection_history if r.depth == d)
                for d in ReflectionDepth
            },
            'recent_insights': self.insights_gained[-10:],
            'patterns_identified': list(set(p for r in self.reflection_history 
                                          for p in r.patterns_identified))
        }


# 便利函数
def create_self_reflection() -> SelfReflection:
    """创建自我反思引擎"""
    return SelfReflection()
