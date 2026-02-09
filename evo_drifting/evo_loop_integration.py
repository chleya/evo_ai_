"""
Evo-Loop Integration: DriftBasedExecution

Integration Target: Evo-Loop → DriftBasedExecution

This module integrates Evo-Loop's execution system with Drifting's
drift-based task execution and optimization.
"""

import logging
from typing import Dict, List, Optional, Tuple
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
import random

logger = logging.getLogger(__name__)


class ExecutionMode(Enum):
    """执行模式"""
    DRIFT_ADAPTIVE = "drift_adaptive"
    DRIFT_GUIDED = "drift_guided"
    STABLE = "stable"
    EXPLORATION = "exploration"


@dataclass
class DriftExecutionTask:
    """漂移执行任务"""
    task_id: str
    task_type: str
    priority: float
    drift_sensitivity: float   # 对漂移的敏感度
    expected_drift: str        # 预期漂移方向
    execution_params: Dict
    created_at: str


@dataclass
class ExecutionResult:
    """执行结果"""
    task_id: str
    success: bool
    accuracy: float
    completeness: float
    efficiency: float
    drift_impact: float        # 漂移影响评估
    execution_time: float
    energy_change: float
    notes: str


class EvoLoopDriftingIntegration:
    """
    Evo-Loop 与 Drifting 执行的集成模块
    
    职责：
    - 将漂移状态融入任务执行决策
    - 基于漂移调整执行策略
    - 追踪执行过程中的漂移影响
    """
    
    def __init__(
        self,
        default_mode: str = "drift_adaptive",
        drift_response_threshold: float = 0.15,
        execution_adaptation_rate: float = 0.1,
        exploration_rate: float = 0.2
    ):
        """
        Args:
            default_mode: 默认执行模式
            drift_response_threshold: 漂移响应阈值
            execution_adaptation_rate: 执行适应速率
            exploration_rate: 探索率
        """
        self.default_mode = ExecutionMode(default_mode)
        self.drift_threshold = drift_response_threshold
        self.adaptation_rate = execution_adaptation_rate
        self.exploration_rate = exploration_rate
        
        # 执行状态
        self.current_drift_state: Dict = {
            'drift_detected': False,
            'drift_direction': 'stable',
            'drift_magnitude': 0.0
        }
        
        # 任务队列
        self.task_queue: List[DriftExecutionTask] = []
        self.execution_history: List[Dict] = []
        
        # 执行统计
        self.execution_stats = {
            'total_tasks': 0,
            'successful_tasks': 0,
            'drift_adaptations': 0,
            'avg_accuracy': 0.0,
            'avg_efficiency': 0.0
        }
        
        logger.info(f"EvoLoopDriftingIntegration 初始化完成: 模式={self.default_mode.value}")
    
    def integrate_execution(
        self,
        task: Dict,
        drift_state: Dict = None
    ) -> Dict:
        """
        集成任务执行与漂移系统
        
        Args:
            task: 任务定义
            drift_state: 当前漂移状态（可选）
            
        Returns:
            执行决策
        """
        # 更新漂移状态
        if drift_state:
            self.current_drift_state = drift_state
        
        # 确定执行模式
        mode = self._determine_execution_mode()
        
        # 调整任务参数
        adjusted_task = self._adjust_task_for_drift(task, mode)
        
        # 创建漂移执行任务
        drift_task = self._create_drift_task(adjusted_task, mode)
        
        # 添加到队列
        self.task_queue.append(drift_task)
        
        return {
            'task_id': drift_task.task_id,
            'execution_mode': mode.value,
            'adjusted_params': drift_task.execution_params,
            'drift_sensitivity': drift_task.drift_sensitivity,
            'recommendations': self._generate_execution_recommendations(mode)
        }
    
    def execute_task(self, task_id: str = None) -> ExecutionResult:
        """
        执行任务
        
        Args:
            task_id: 任务ID（可选，默认执行队首任务）
            
        Returns:
            执行结果
        """
        if not self.task_queue:
            return ExecutionResult(
                task_id=task_id or 'none',
                success=False,
                accuracy=0.0,
                completeness=0.0,
                efficiency=0.0,
                drift_impact=0.0,
                execution_time=0.0,
                energy_change=0.0,
                notes='任务队列为空'
            )
        
        # 获取任务
        if task_id:
            task = next((t for t in self.task_queue if t.task_id == task_id), None)
            if not task:
                return ExecutionResult(
                    task_id=task_id,
                    success=False,
                    accuracy=0.0,
                    completeness=0.0,
                    efficiency=0.0,
                    drift_impact=0.0,
                    execution_time=0.0,
                    energy_change=0.0,
                    notes=f'任务 {task_id} 不存在'
                )
        else:
            task = self.task_queue.pop(0)
        
        # 执行任务（模拟）
        result = self._simulate_execution(task)
        
        # 记录执行
        self._record_execution(task, result)
        
        # 更新漂移状态（基于执行结果）
        self._update_drift_from_execution(result)
        
        return result
    
    def _determine_execution_mode(self) -> ExecutionMode:
        """确定执行模式"""
        drift_detected = self.current_drift_state.get('drift_detected', False)
        drift_magnitude = self.current_drift_state.get('drift_magnitude', 0.0)
        
        # 探索模式
        if random.random() < self.exploration_rate:
            return ExecutionMode.EXPLORATION
        
        # 漂移响应
        if drift_detected and drift_magnitude > self.drift_threshold:
            # 漂移引导模式
            if drift_magnitude > self.drift_threshold * 2:
                return ExecutionMode.DRIFT_GUIDED
            return ExecutionMode.DRIFT_ADAPTIVE
        
        return ExecutionMode.STABLE
    
    def _adjust_task_for_drift(
        self,
        task: Dict,
        mode: ExecutionMode
    ) -> Dict:
        """根据漂移调整任务参数"""
        adjusted = task.copy()
        
        if mode == ExecutionMode.DRIFT_GUIDED:
            # 高漂移：大幅调整参数
            drift_dir = self.current_drift_state.get('drift_direction', 'stable')
            
            if drift_dir == 'toward_valuable':
                adjusted['priority'] = min(1.0, task.get('priority', 0.5) * 1.2)
                adjusted['energy_budget'] = task.get('energy_budget', 10) * 1.1
            else:
                adjusted['priority'] = max(0.0, task.get('priority', 0.5) * 0.8)
                adjusted['energy_budget'] = task.get('energy_budget', 10) * 0.9
        
        elif mode == ExecutionMode.DRIFT_ADAPTIVE:
            # 适度调整
            adjustment = self.adaptation_rate
            adjusted['priority'] = task.get('priority', 0.5) * (1 + adjustment * random.uniform(-1, 1))
        
        elif mode == ExecutionMode.EXPLORATION:
            # 探索模式：增加不确定性
            adjusted['priority'] = random.uniform(0.3, 0.7)
            adjusted['allow_uncertain'] = True
        
        # 稳定模式：保持原参数
        return adjusted
    
    def _create_drift_task(
        self,
        task: Dict,
        mode: ExecutionMode
    ) -> DriftExecutionTask:
        """创建漂移执行任务"""
        drift_sensitivity = self._calculate_drift_sensitivity(mode)
        
        return DriftExecutionTask(
            task_id=f"task_{datetime.now().strftime('%Y%m%d_%H%M%S_%f')}",
            task_type=task.get('type', 'general'),
            priority=task.get('priority', 0.5),
            drift_sensitivity=drift_sensitivity,
            expected_drift=self.current_drift_state.get('drift_direction', 'stable'),
            execution_params={
                'energy_budget': task.get('energy_budget', 10),
                'timeout': task.get('timeout', 30),
                'mode': mode.value,
                'adjusted_fields': list(task.keys())
            },
            created_at=datetime.now().isoformat()
        )
    
    def _calculate_drift_sensitivity(self, mode: ExecutionMode) -> float:
        """计算漂移敏感度"""
        if mode == ExecutionMode.DRIFT_GUIDED:
            return 0.9
        elif mode == ExecutionMode.DRIFT_ADAPTIVE:
            return 0.6
        elif mode == ExecutionMode.EXPLORATION:
            return 0.3
        else:
            return 0.1
    
    def _simulate_execution(self, task: DriftExecutionTask) -> ExecutionResult:
        """模拟任务执行"""
        # 基于任务参数和漂移状态生成执行结果
        base_accuracy = 0.85
        base_efficiency = 0.80
        
        # 漂移影响
        if task.drift_sensitivity > 0.5:
            drift_penalty = self.current_drift_state.get('drift_magnitude', 0) * 0.2
            accuracy = base_accuracy - drift_penalty
            efficiency = base_efficiency - drift_penalty * 0.5
        else:
            accuracy = base_accuracy + random.uniform(-0.05, 0.1)
            efficiency = base_efficiency + random.uniform(-0.05, 0.1)
        
        # 执行模式影响
        if task.execution_params.get('mode') == 'exploration':
            accuracy *= 0.9
            efficiency *= 0.85
        
        success = accuracy > 0.6 and efficiency > 0.5
        
        return ExecutionResult(
            task_id=task.task_id,
            success=success,
            accuracy=max(0, min(1, accuracy)),
            completeness=max(0, min(1, accuracy * random.uniform(0.9, 1.0))),
            efficiency=max(0, min(1, efficiency)),
            drift_impact=self._calculate_drift_impact(task),
            execution_time=random.uniform(0.1, 2.0),
            energy_change=random.uniform(-5, 10),
            notes=f"Mode: {task.execution_params.get('mode', 'unknown')}"
        )
    
    def _calculate_drift_impact(self, task: DriftExecutionTask) -> float:
        """计算漂移影响"""
        if not self.current_drift_state.get('drift_detected', False):
            return 0.0
        
        magnitude = self.current_drift_state.get('drift_magnitude', 0)
        sensitivity = task.drift_sensitivity
        
        return magnitude * sensitivity
    
    def _record_execution(
        self,
        task: DriftExecutionTask,
        result: ExecutionResult
    ):
        """记录执行结果"""
        self.execution_stats['total_tasks'] += 1
        if result.success:
            self.execution_stats['successful_tasks'] += 1
        
        # 更新平均统计
        stats = self.execution_stats
        n = stats['total_tasks']
        stats['avg_accuracy'] = (stats['avg_accuracy'] * (n - 1) + result.accuracy) / n
        stats['avg_efficiency'] = (stats['avg_efficiency'] * (n - 1) + result.efficiency) / n
        
        # 记录历史
        self.execution_history.append({
            'timestamp': datetime.now().isoformat(),
            'task_id': task.task_id,
            'task_type': task.task_type,
            'execution_mode': task.execution_params.get('mode'),
            'success': result.success,
            'accuracy': result.accuracy,
            'efficiency': result.efficiency,
            'drift_impact': result.drift_impact,
            'energy_change': result.energy_change
        })
        
        # 保持历史在合理范围内
        if len(self.execution_history) > 100:
            self.execution_history = self.execution_history[-50:]
    
    def _update_drift_from_execution(self, result: ExecutionResult):
        """基于执行结果更新漂移状态"""
        # 成功且高效率意味着当前策略有效
        if result.success and result.efficiency > 0.8:
            self.execution_stats['drift_adaptations'] += 1
        
        # 漂移影响高意味着需要调整
        if result.drift_impact > 0.1:
            # 更新漂移方向（简化：基于能量变化）
            if result.energy_change > 0:
                self.current_drift_state['drift_direction'] = 'toward_valuable'
            else:
                self.current_drift_state['drift_direction'] = 'toward_non_valuable'
    
    def _generate_execution_recommendations(self, mode: ExecutionMode) -> List[Dict]:
        """生成执行建议"""
        recommendations = []
        
        if mode == ExecutionMode.DRIFT_GUIDED:
            recommendations.append({
                'priority': 'high',
                'type': 'follow_drift',
                'description': '强漂移检测中，建议跟随漂移方向',
                'action': '调整策略参数匹配当前趋势'
            })
        
        elif mode == ExecutionMode.DRIFT_ADAPTIVE:
            recommendations.append({
                'priority': 'medium',
                'type': 'adaptive_execution',
                'description': '适度漂移，自适应执行',
                'action': '保持当前策略，微调参数'
            })
        
        elif mode == ExecutionMode.EXPLORATION:
            recommendations.append({
                'priority': 'low',
                'type': 'explore_options',
                'description': '探索模式，测试新策略',
                'action': '尝试非传统执行路径'
            })
        
        else:
            recommendations.append({
                'priority': 'low',
                'type': 'stable_execution',
                'description': '稳定执行，无显著漂移',
                'action': '保持当前策略不变'
            })
        
        return recommendations
    
    def get_execution_status(self) -> Dict:
        """获取执行状态"""
        stats = self.execution_stats
        
        success_rate = (
            stats['successful_tasks'] / stats['total_tasks']
            if stats['total_tasks'] > 0 else 0
        )
        
        return {
            'report_time': datetime.now().isoformat(),
            'current_mode': self.default_mode.value,
            'current_drift_state': self.current_drift_state,
            'queue_size': len(self.task_queue),
            'statistics': {
                'total_tasks': stats['total_tasks'],
                'successful_tasks': stats['successful_tasks'],
                'success_rate': success_rate,
                'avg_accuracy': stats['avg_accuracy'],
                'avg_efficiency': stats['avg_efficiency'],
                'drift_adaptations': stats['drift_adaptations']
            },
            'recent_executions': self.execution_history[-10:]
        }
    
    def update_drift_state(self, drift_state: Dict):
        """更新漂移状态"""
        self.current_drift_state = drift_state
        logger.info(f"漂移状态更新: {drift_state}")
    
    def clear_queue(self):
        """清空任务队列"""
        self.task_queue.clear()
        logger.info("任务队列已清空")
    
    def reset(self):
        """重置集成状态"""
        self.current_drift_state = {
            'drift_detected': False,
            'drift_direction': 'stable',
            'drift_magnitude': 0.0
        }
        self.task_queue.clear()
        self.execution_history.clear()
        self.execution_stats = {
            'total_tasks': 0,
            'successful_tasks': 0,
            'drift_adaptations': 0,
            'avg_accuracy': 0.0,
            'avg_efficiency': 0.0
        }
        logger.info("EvoLoopDriftingIntegration 已重置")


def create_evo_loop_drifting(config: dict = None) -> EvoLoopDriftingIntegration:
    """创建 Evo-Loop Drifting 集成实例"""
    config = config or {}
    return EvoLoopDriftingIntegration(
        default_mode=config.get('default_mode', 'drift_adaptive'),
        drift_response_threshold=config.get('drift_threshold', 0.15),
        execution_adaptation_rate=config.get('adaptation_rate', 0.1),
        exploration_rate=config.get('exploration_rate', 0.2)
    )
