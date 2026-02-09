"""
Workflow Management (工作流管理)

定义和管理复杂的工作流程。
"""

from typing import Dict, List, Optional, Any, Callable
from dataclasses import dataclass, field
from enum import Enum
import json
import sys
sys.path.append('../..')


class StepStatus(Enum):
    """步骤状态"""
    PENDING = "pending"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"
    SKIPPED = "skipped"


@dataclass
class WorkflowStep:
    """工作流步骤"""
    step_id: str
    name: str
    module: str
    function: str
    inputs: List[str] = field(default_factory=list)
    outputs: List[str] = field(default_factory=list)
    dependencies: List[str] = field(default_factory=list)
    status: StepStatus = StepStatus.PENDING
    result: Any = None
    error: Optional[str] = None
    retry_count: int = 0
    max_retries: int = 3
    
    def __init__(self,
                 step_id: str,
                 name: str,
                 module: str,
                 function: str,
                 inputs: Optional[List[str]] = None,
                 outputs: Optional[List[str]] = None,
                 dependencies: Optional[List[str]] = None):
        self.step_id = step_id
        self.name = name
        self.module = module
        self.function = function
        self.inputs = inputs or []
        self.outputs = outputs or []
        self.dependencies = dependencies or []
        self.status = StepStatus.PENDING
        self.result = None
        self.error = None
        self.retry_count = 0
        self.max_retries = 3


class Workflow:
    """
    工作流
    
    定义和管理复杂的多步骤任务流程。
    
    特点：
    - 步骤依赖管理
    - 执行状态跟踪
    - 错误恢复
    """
    
    def __init__(self,
                 workflow_id: str,
                 name: str,
                 description: str = ""):
        """
        初始化工作流
        
        Args:
            workflow_id: 工作流ID
            name: 工作流名称
            description: 描述
        """
        self.workflow_id = workflow_id
        self.name = name
        self.description = description
        
        self.steps: Dict[str, WorkflowStep] = {}
        self.step_order: List[str] = []
        self.context: Dict[str, Any] = {}
        self.status = StepStatus.PENDING
        self.execution_history: List[Dict] = []
    
    def add_step(self, step: WorkflowStep):
        """添加步骤"""
        self.steps[step.step_id] = step
        self._update_step_order()
    
    def _update_step_order(self):
        """更新步骤执行顺序（拓扑排序）"""
        in_degree = {sid: 0 for sid in self.steps}
        
        for step in self.steps.values():
            for dep in step.dependencies:
                if dep in in_degree:
                    in_degree[step.step_id] += 1
        
        # Kahn算法
        queue = [sid for sid, degree in in_degree.items() if degree == 0]
        self.step_order = []
        
        while queue:
            current = queue.pop(0)
            self.step_order.append(current)
            
            for step in self.steps.values():
                if current in step.dependencies:
                    in_degree[step.step_id] -= 1
                    if in_degree[step.step_id] == 0:
                        queue.append(step.step_id)
    
    def execute_step(self,
                     step_id: str,
                     executor: Callable) -> bool:
        """
        执行单个步骤
        
        Args:
            step_id: 步骤ID
            executor: 执行器函数
            
        Returns:
            是否成功
        """
        step = self.steps.get(step_id)
        if not step:
            return False
        
        step.status = StepStatus.RUNNING
        
        try:
            # 准备输入
            inputs = {}
            for input_name in step.inputs:
                inputs[input_name] = self.context.get(input_name)
            
            # 执行
            result = executor(step.module, step.function, inputs)
            
            # 保存输出
            step.result = result
            for i, output_name in enumerate(step.outputs):
                if isinstance(result, (list, tuple)) and i < len(result):
                    self.context[output_name] = result[i]
                elif not isinstance(result, (list, tuple)):
                    self.context[output_name] = result
            
            step.status = StepStatus.COMPLETED
            
            self.execution_history.append({
                'step_id': step_id,
                'status': 'completed',
                'timestamp': len(self.execution_history)
            })
            
            return True
            
        except Exception as e:
            step.error = str(e)
            step.retry_count += 1
            
            if step.retry_count >= step.max_retries:
                step.status = StepStatus.FAILED
                self.execution_history.append({
                    'step_id': step_id,
                    'status': 'failed',
                    'error': str(e)
                })
            else:
                step.status = StepStatus.PENDING
            
            return step.retry_count < step.max_retries
    
    def run(self, executor: Callable) -> bool:
        """
        运行整个工作流
        
        Args:
            executor: 执行器函数
            
        Returns:
            是否全部成功
        """
        self.status = StepStatus.RUNNING
        
        for step_id in self.step_order:
            step = self.steps[step_id]
            
            # 跳过失败的步骤（如果允许）
            if step.status == StepStatus.FAILED:
                self.status = StepStatus.FAILED
                return False
            
            success = self.execute_step(step_id, executor)
            
            if not success:
                self.status = StepStatus.FAILED
                return False
        
        self.status = StepStatus.COMPLETED
        return True
    
    def to_dict(self) -> Dict:
        """转换为字典"""
        return {
            'workflow_id': self.workflow_id,
            'name': self.name,
            'description': self.description,
            'steps': {
                sid: {
                    'name': step.name,
                    'module': step.module,
                    'function': step.function,
                    'dependencies': step.dependencies,
                    'status': step.status.value
                }
                for sid, step in self.steps.items()
            },
            'status': self.status.value
        }
    
    @classmethod
    def from_dict(cls, data: Dict) -> 'Workflow':
        """从字典创建"""
        workflow = cls(
            workflow_id=data['workflow_id'],
            name=data['name'],
            description=data.get('description', '')
        )
        
        # 恢复步骤
        for sid, step_data in data.get('steps', {}).items():
            step = WorkflowStep(
                step_id=sid,
                name=step_data['name'],
                module=step_data['module'],
                function=step_data['function'],
                dependencies=step_data.get('dependencies', [])
            )
            step.status = StepStatus(step_data.get('status', 'pending'))
            workflow.add_step(step)
        
        return workflow
    
    def get_info(self) -> dict:
        return {
            'name': self.name,
            'step_count': len(self.steps),
            'completed_steps': sum(1 for s in self.steps.values() 
                                  if s.status == StepStatus.COMPLETED),
            'status': self.status.value
        }


class ConditionalWorkflow(Workflow):
    """条件工作流"""
    
    def __init__(self, workflow_id: str, name: str, description: str = ""):
        super().__init__(workflow_id, name, description)
        self.conditions: Dict[str, Callable] = {}
        self.branches: Dict[str, List[str]] = {}
    
    def add_condition(self,
                      condition_id: str,
                      condition_fn: Callable,
                      branch: List[str]):
        """添加条件分支"""
        self.conditions[condition_id] = condition_fn
        self.branches[condition_id] = branch
    
    def run(self, executor: Callable) -> bool:
        """运行条件工作流"""
        self.status = StepStatus.RUNNING
        
        for step_id in self.step_order:
            step = self.steps[step_id]
            
            # 检查条件
            for cond_id, condition_fn in self.conditions.items():
                if step_id in self.branches.get(cond_id, []):
                    if not condition_fn(self.context):
                        step.status = StepStatus.SKIPPED
                        continue
            
            if step.status == StepStatus.SKIPPED:
                continue
            
            success = self.execute_step(step_id, executor)
            
            if not success:
                self.status = StepStatus.FAILED
                return False
        
        self.status = StepStatus.COMPLETED
        return True
    
    def get_info(self) -> dict:
        info = super().get_info()
        info['type'] = 'conditional'
        return info
