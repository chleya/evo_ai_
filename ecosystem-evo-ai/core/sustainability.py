"""
Sustainability - 可持续性模块

功能:
1. 评估生态系统可持续性
2. 预测长期稳定性
3. 识别风险因素
4. 提供改进建议
"""

from typing import Any, Dict, List, Optional, Tuple
from dataclasses import dataclass
from enum import Enum
import numpy as np


class SustainabilityDimension(Enum):
    """可持续性维度"""
    ENVIRONMENTAL = "environmental"   # 环境可持续性
    ECONOMIC = "economic"             # 经济可持续性
    SOCIAL = "social"                 # 社会可持续性
    ECOLOGICAL = "ecological"         # 生态可持续性


class SustainabilityStatus(Enum):
    """可持续性状态"""
    HEALTHY = "healthy"               # 健康
    STABLE = "stable"                 # 稳定
    VULNERABLE = "vulnerable"         # 脆弱
    CRITICAL = "critical"             # 危急


@dataclass
class SustainabilityMetrics:
    """可持续性指标"""
    overall_score: float
    by_dimension: Dict[SustainabilityDimension, float]
    status: SustainabilityStatus
    risk_factors: List[str]
    recommendations: List[str]


class Sustainability:
    """
    可持续性评估器
    
    多维度评估生态系统可持续性:
    1. 环境可持续性
    2. 经济可持续性
    3. 社会可持续性
    4. 生态可持续性
    """
    
    def __init__(self):
        self.assessment_history: List[SustainabilityMetrics] = []
        self.risk_registry: List[Dict] = []
        
    def evaluate_environmental(self, ecosystem_data: Dict) -> float:
        """评估环境可持续性"""
        # 基于环境指标
        factors = {
            'air_quality': ecosystem_data.get('air_quality', 0.7),
            'water_quality': ecosystem_data.get('water_quality', 0.7),
            'soil_health': ecosystem_data.get('soil_health', 0.7),
            'pollution_level': 1 - ecosystem_data.get('pollution', 0.3)
        }
        
        return np.mean(list(factors.values()))
    
    def evaluate_economic(self, ecosystem_data: Dict) -> float:
        """评估经济可持续性"""
        factors = {
            'resource_efficiency': ecosystem_data.get('efficiency', 0.6),
            'cost_effectiveness': ecosystem_data.get('cost_effectiveness', 0.6),
            'innovation_capacity': ecosystem_data.get('innovation', 0.5)
        }
        
        return np.mean(list(factors.values()))
    
    def evaluate_social(self, ecosystem_data: Dict) -> float:
        """评估社会可持续性"""
        factors = {
            'equity': ecosystem_data.get('equity', 0.6),
            'participation': ecosystem_data.get('participation', 0.5),
            'wellbeing': ecosystem_data.get('wellbeing', 0.7)
        }
        
        return np.mean(list(factors.values()))
    
    def evaluate_ecological(self, ecosystem_data: Dict) -> float:
        """评估生态可持续性"""
        factors = {
            'biodiversity': ecosystem_data.get('biodiversity', 0.6),
            'habitat_integrity': ecosystem_data.get('habitat', 0.7),
            'species_balance': ecosystem_data.get('balance', 0.6),
            'ecosystem_services': ecosystem_data.get('services', 0.6)
        }
        
        return np.mean(list(factors.values()))
    
    def assess_sustainability(self, ecosystem_data: Dict) -> SustainabilityMetrics:
        """
        综合可持续性评估
        
        Args:
            ecosystem_data: 生态系统数据
            
        Returns:
            可持续性指标
        """
        # 评估各维度
        by_dimension = {
            SustainabilityDimension.ENVIRONMENTAL: self.evaluate_environmental(ecosystem_data),
            SustainabilityDimension.ECONOMIC: self.evaluate_economic(ecosystem_data),
            SustainabilityDimension.SOCIAL: self.evaluate_social(ecosystem_data),
            SustainabilityDimension.ECOLOGICAL: self.evaluate_ecological(ecosystem_data)
        }
        
        # 计算总分
        overall = np.mean(list(by_dimension.values()))
        
        # 确定状态
        if overall > 0.8:
            status = SustainabilityStatus.HEALTHY
        elif overall > 0.6:
            status = SustainabilityStatus.STABLE
        elif overall > 0.4:
            status = SustainabilityStatus.VULNERABLE
        else:
            status = SustainabilityStatus.CRITICAL
        
        # 识别风险因素
        risk_factors = []
        for dimension, score in by_dimension.items():
            if score < 0.5:
                risk_factors.append(f"{dimension.value}可持续性低")
        
        # 生成建议
        recommendations = self._generate_recommendations(by_dimension)
        
        metrics = SustainabilityMetrics(
            overall_score=overall,
            by_dimension=by_dimension,
            status=status,
            risk_factors=risk_factors,
            recommendations=recommendations
        )
        
        self.assessment_history.append(metrics)
        return metrics
    
    def _generate_recommendations(self, by_dimension: Dict) -> List[str]:
        """生成改进建议"""
        recommendations = []
        
        # 环境建议
        if by_dimension[SustainabilityDimension.ENVIRONMENTAL] < 0.6:
            recommendations.append("加强环境保护，减少污染排放")
            recommendations.append("恢复受损生态系统")
        
        # 经济建议
        if by_dimension[SustainabilityDimension.ECONOMIC] < 0.6:
            recommendations.append("提高资源利用效率")
            recommendations.append("发展绿色经济模式")
        
        # 社会建议
        if by_dimension[SustainabilityDimension.SOCIAL] < 0.6:
            recommendations.append("提高社区参与度")
            recommendations.append("改善资源分配公平性")
        
        # 生态建议
        if by_dimension[SustainabilityDimension.ECOLOGICAL] < 0.6:
            recommendations.append("保护生物多样性")
            recommendations.append("维护栖息地完整性")
            recommendations.append("恢复生态平衡")
        
        if not recommendations:
            recommendations.append("维持当前良好状态")
            recommendations.append("继续监测和优化")
        
        return recommendations
    
    def identify_risks(self, ecosystem_data: Dict) -> List[Dict]:
        """
        识别长期风险
        
        Args:
            ecosystem_data: 生态系统数据
            
        Returns:
            风险列表
        """
        risks = []
        
        # 气候变化风险
        if ecosystem_data.get('climate_change', 0) > 0.5:
            risks.append({
                'risk': '气候变化影响',
                'severity': ecosystem_data['climate_change'],
                'timeframe': '长期',
                'mitigation': '减少温室气体排放，适应气候变化'
            })
        
        # 资源耗尽风险
        if ecosystem_data.get('resource_depletion', 0) > 0.6:
            risks.append({
                'risk': '资源耗尽',
                'severity': ecosystem_data['resource_depletion'],
                'timeframe': '中期',
                'mitigation': '发展循环经济，提高资源再利用'
            })
        
        # 生物多样性丧失风险
        if ecosystem_data.get('biodiversity_loss', 0) > 0.5:
            risks.append({
                'risk': '生物多样性丧失',
                'severity': ecosystem_data['biodiversity_loss'],
                'timeframe': '长期',
                'mitigation': '保护关键栖息地，恢复物种种群'
            })
        
        self.risk_registry.extend(risks)
        return risks
    
    def project_future_state(self, years: int = 10, 
                            trend: str = "current") -> Dict:
        """
        预测未来状态
        
        Args:
            years: 预测年份
            trend: 趋势 ("improving", "stable", "declining", "current")
            
        Returns:
            预测状态
        """
        if not self.assessment_history:
            current = 0.5
        else:
            current = self.assessment_history[-1].overall_score
        
        # 根据趋势调整
        trends = {
            "improving": 0.02,
            "stable": 0.0,
            "declining": -0.03,
            "current": np.random.uniform(-0.01, 0.01)
        }
        
        change_per_year = trends.get(trend, 0)
        projected_change = change_per_year * years
        projected_score = np.clip(current + projected_change, 0, 1)
        
        return {
            'current_score': current,
            'projected_score': projected_score,
            'years': years,
            'trend': trend,
            'change': projected_change
        }
    
    def get_sustainability_report(self) -> Dict:
        """获取可持续性报告"""
        return {
            'total_assessments': len(self.assessment_history),
            'current_status': self.assessment_history[-1].__dict__ if self.assessment_history else None,
            'risk_count': len(self.risk_registry),
            'recent_risks': self.risk_registry[-10:]
        }


# 便利函数
def create_sustainability() -> Sustainability:
    """创建可持续性评估器"""
    return Sustainability()
