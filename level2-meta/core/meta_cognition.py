"""
Meta Cognition - 元认知模块

功能:
1. 思考自己的思考过程
2. 监控认知状态
3. 调节认知策略
4. 评估认知效果
"""

from typing import Any, Dict, List, Optional, Tuple
from dataclasses import dataclass
from enum import Enum
import numpy as np
from datetime import datetime


class MetaCognitiveState(Enum):
    """元认知状态"""
    AWARE = "aware"               # 有意识
    REFLECTING = "reflecting"     # 反思中
    REGULATING = "regulating"     # 调节中
    MONITORING = "monitoring"     # 监控中
    UNAWARE = "unaware"           # 无意识


@dataclass
class CognitiveState:
    """认知状态"""
    current_strategy: str
    confidence: float             # 信心水平
    comprehension: float          # 理解程度
    difficulty: float             # 难度感知
    progress: float               # 进度感知
    fatigue: float                # 疲劳程度


@dataclass
class MetaCognitiveReport:
    """元认知报告"""
    state: MetaCognitiveState
    strengths: List[str]
    weaknesses: List[str]
    recommendations: List[str]
    confidence_level: float
    timestamp: float


class MetaCognition:
    """
    元认知引擎
    
    监控和调节认知过程:
    1. 认知状态监控
    2. 策略效果评估
    3. 认知资源分配
    4. 自我调节
    """
    
    def __init__(self):
        self.cognitive_states: List[CognitiveState] = []
        self.meta_reports: List[MetaCognitiveReport] = []
        self.strategy_effectiveness: Dict[str, float] = {}
        
    def assess_cognitive_state(self, current_task: Dict) -> CognitiveState:
        """
        评估当前认知状态
        
        Args:
            current_task: 当前任务
            
        Returns:
            认知状态
        """
        state = CognitiveState(
            current_strategy=current_task.get('strategy', 'unknown'),
            confidence=np.random.uniform(0.4, 0.9),
            comprehension=np.random.uniform(0.5, 0.95),
            difficulty=current_task.get('difficulty', 0.5),
            progress=current_task.get('progress', 0.0),
            fatigue=np.random.uniform(0.1, 0.5)
        )
        
        self.cognitive_states.append(state)
        return state
    
    def monitor_comprehension(self, content: Any) -> float:
        """
        监控理解程度
        
        Args:
            content: 学习内容
            
        Returns:
            理解分数 [0, 1]
        """
        # 模拟理解评估
        return np.random.uniform(0.5, 0.95)
    
    def assess_confidence(self, answer: Any, correctness: bool) -> float:
        """
        评估回答信心
        
        Args:
            answer: 回答
            correctness: 是否正确
            
        Returns:
            信心分数
        """
        base_confidence = np.random.uniform(0.4, 0.9)
        
        if correctness:
            return min(1.0, base_confidence + 0.1)
        else:
            return max(0.1, base_confidence - 0.2)
    
    def detect_confusion(self, signals: Dict) -> Tuple[bool, float]:
        """
        检测困惑
        
        Args:
            signals: 困惑信号
            
        Returns:
            (是否困惑, 困惑程度)
        """
        confusion_indicators = signals.get('indicators', [])
        
        confusion_score = len(confusion_indicators) / max(len(confusion_indicators) + 5, 1)
        is_confused = confusion_score > 0.5
        
        return is_confused, confusion_score
    
    def reflect_on_strategy(self, strategy: str, outcome: Dict) -> Dict:
        """
        反思策略效果
        
        Args:
            strategy: 策略名称
            outcome: 结果
            
        Returns:
            反思结果
        """
        # 记录策略效果
        effectiveness = outcome.get('success', 0.5) * np.random.uniform(0.8, 1.2)
        self.strategy_effectiveness[strategy] = effectiveness
        
        return {
            'strategy': strategy,
            'effectiveness': effectiveness,
            'success': effectiveness > 0.6,
            'improvement': f"建议{'继续使用' if effectiveness > 0.6 else '调整'}{strategy}"
        }
    
    def regulate_cognition(self, current_state: CognitiveState) -> Dict:
        """
        调节认知过程
        
        Args:
            current_state: 当前认知状态
            
        Returns:
            调节建议
        """
        recommendations = []
        
        # 基于状态生成建议
        if current_state.confidence < 0.5:
            recommendations.append("增加准备时间，提升信心")
        elif current_state.confidence > 0.9:
            recommendations.append("保持当前状态，但注意不要盲目自信")
        
        if current_state.comprehension < 0.6:
            recommendations.append("降低难度或寻求帮助")
        
        if current_state.fatigue > 0.7:
            recommendations.append("休息片刻，恢复认知资源")
        
        if current_state.progress < 0.3 and current_state.difficulty > 0.7:
            recommendations.append("考虑更换策略或分解任务")
        
        # 确定元认知状态
        if current_state.fatigue > 0.6:
            meta_state = MetaCognitiveState.REGULATING
        elif current_state.comprehension < 0.6:
            meta_state = MetaCognitiveState.MONITORING
        else:
            meta_state = MetaCognitiveState.AWARE
        
        return {
            'meta_state': meta_state.value,
            'recommendations': recommendations
        }
    
    def generate_meta_report(self, cognitive_state: CognitiveState) -> MetaCognitiveReport:
        """
        生成元认知报告
        
        Args:
            cognitive_state: 认知状态
            
        Returns:
            元认知报告
        """
        # 分析优劣势
        strengths = []
        weaknesses = []
        
        if cognitive_state.confidence > 0.7:
            strengths.append("高信心水平")
        else:
            weaknesses.append("信心不足")
        
        if cognitive_state.comprehension > 0.7:
            strengths.append("良好的理解能力")
        else:
            weaknesses.append("理解需要加强")
        
        if cognitive_state.fatigue < 0.4:
            strengths.append("认知资源充足")
        else:
            weaknesses.append("认知疲劳")
        
        # 计算总体信心水平
        overall_confidence = (
            cognitive_state.confidence * 0.3 +
            cognitive_state.comprehension * 0.4 +
            (1 - cognitive_state.fatigue) * 0.3
        )
        
        report = MetaCognitiveReport(
            state=MetaCognitiveState.REFLECTING,
            strengths=strengths,
            weaknesses=weaknesses,
            recommendations=self._generate_recommendations(strengths, weaknesses),
            confidence_level=overall_confidence,
            timestamp=datetime.now().timestamp()
        )
        
        self.meta_reports.append(report)
        return report
    
    def _generate_recommendations(self, strengths: List[str], 
                                  weaknesses: List[str]) -> List[str]:
        """生成建议"""
        recommendations = []
        
        for weakness in weaknesses:
            if "信心" in weakness:
                recommendations.append("通过练习和准备增强信心")
            if "理解" in weakness:
                recommendations.append("增加学习时间，使用多种学习策略")
            if "疲劳" in weakness:
                recommendations.append("适当休息，保持认知清晰")
        
        if not recommendations:
            recommendations.append("当前状态良好，继续保持")
        
        return recommendations
    
    def get_meta_cognition_statistics(self) -> Dict:
        """获取元认知统计"""
        return {
            'total_states': len(self.cognitive_states),
            'total_reports': len(self.meta_reports),
            'avg_confidence': np.mean([s.confidence for s in self.cognitive_states]) if self.cognitive_states else 0,
            'avg_comprehension': np.mean([s.comprehension for s in self.cognitive_states]) if self.cognitive_states else 0,
            'strategy_effectiveness': self.strategy_effectiveness
        }


# 便利函数
def create_meta_cognition() -> MetaCognition:
    """创建元认知引擎"""
    return MetaCognition()
