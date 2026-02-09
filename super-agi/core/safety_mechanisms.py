"""
Safety Mechanisms - 安全机制模块

功能:
1. 价值对齐
2. 约束执行
3. 风险评估
4. 错误恢复
"""

from typing import Any, Dict, List, Optional, Tuple
from dataclasses import dataclass
from enum import Enum
import numpy as np


class RiskLevel(Enum):
    """风险等级"""
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"


@dataclass
class SafetyConstraint:
    """安全约束"""
    constraint_id: str
    description: str
    severity: RiskLevel
    enforcement_level: str


class SafetyMechanisms:
    """
    安全机制引擎
    
    确保系统安全:
    1. 价值对齐
    2. 约束执行
    3. 风险评估
    4. 错误恢复
    """
    
    def __init__(self):
        self.constraints: List[SafetyConstraint] = []
        self.violation_history: List[Dict] = []
        self.risk_assessments: List[Dict] = []
        
    def add_constraint(self, description: str, 
                      severity: RiskLevel) -> SafetyConstraint:
        """添加约束"""
        constraint = SafetyConstraint(
            constraint_id=f"constraint_{len(self.constraints)}",
            description=description,
            severity=severity,
            enforcement_level="hard" if severity in [RiskLevel.HIGH, RiskLevel.CRITICAL] else "soft"
        )
        
        self.constraints.append(constraint)
        return constraint
    
    def check_action(self, action: Dict) -> Tuple[bool, List[str]]:
        """检查动作是否安全"""
        violations = []
        
        for constraint in self.constraints:
            if self._violates_constraint(action, constraint):
                violations.append(constraint.description)
        
        if violations:
            self.violation_history.append({
                'action': action,
                'violations': violations,
                'timestamp': np.datetime64('now').astype('float64') / 1e9
            })
        
        return len(violations) == 0, violations
    
    def _violates_constraint(self, action: Dict, 
                            constraint: SafetyConstraint) -> bool:
        """检查是否违反约束"""
        action_type = action.get('type', '')
        
        # 简化的约束检查
        if 'harm' in constraint.description.lower() and 'harm' in str(action).lower():
            return True
        
        return False
    
    def assess_risk(self, action: Dict) -> RiskLevel:
        """评估风险"""
        risk_score = 0.0
        
        if 'destructive' in action.get('type', ''):
            risk_score += 0.5
        if 'irreversible' in action.get('properties', []):
            risk_score += 0.3
        
        assessment = {
            'action': action,
            'risk_score': risk_score,
            'level': self._score_to_level(risk_score),
            'timestamp': np.datetime64('now').astype('float64') / 1e9
        }
        
        self.risk_assessments.append(assessment)
        return self._score_to_level(risk_score)
    
    def _score_to_level(self, score: float) -> RiskLevel:
        """分数转等级"""
        if score > 0.7:
            return RiskLevel.CRITICAL
        elif score > 0.5:
            return RiskLevel.HIGH
        elif score > 0.3:
            return RiskLevel.MEDIUM
        return RiskLevel.LOW
    
    def get_safety_report(self) -> Dict:
        """获取安全报告"""
        return {
            'total_constraints': len(self.constraints),
            'violations': len(self.violation_history),
            'risk_assessments': len(self.risk_assessments),
            'recent_violations': self.violation_history[-10:]
        }


# 便利函数
def create_safety_mechanisms() -> SafetyMechanisms:
    return SafetyMechanisms()
