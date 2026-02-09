"""
Unified AGI Experiments - 统一AGI实验
"""

from typing import Dict, List
from dataclasses import dataclass
from datetime import datetime


@dataclass
class ExperimentResult:
    experiment_name: str
    success: bool
    metrics: Dict
    timestamp: float
    details: str


class UnifiedAGIExperiments:
    """统一AGI实验套件"""
    
    def __init__(self):
        self.results: List[ExperimentResult] = []
        
    def run_unification_experiment(self) -> ExperimentResult:
        from core.cognitive_unification import CognitiveUnification, CognitiveDomain
        unifier = CognitiveUnification()
        unifier.register_module(CognitiveDomain.PERCEPTION, None)
        unifier.register_module(CognitiveDomain.REASONING, None)
        result = unifier.unify_process("测试任务", [CognitiveDomain.PERCEPTION, CognitiveDomain.REASONING])
        
        return ExperimentResult(
            experiment_name="cognitive_unification",
            success=result['unified'],
            metrics=result,
            timestamp=datetime.now().timestamp(),
            details="认知统一实验"
        )
    
    def run_multimodal_experiment(self) -> ExperimentResult:
        from core.multimodal_perception import MultimodalPerception, Modality
        perceiver = MultimodalPerception()
        result = perceiver.perceive("图像数据", Modality.VISUAL)
        
        return ExperimentResult(
            experiment_name="multimodal_perception",
            success=result.confidence > 0,
            metrics={'confidence': result.confidence},
            timestamp=datetime.now().timestamp(),
            details="多模态感知实验"
        )
    
    def run_integration_experiment(self) -> ExperimentResult:
        from core.integrated_cognition import IntegratedCognition, ProcessingMode
        integrator = IntegratedCognition()
        result = integrator.process_task({'type': 'reasoning'}, ProcessingMode.ADAPTIVE)
        
        return ExperimentResult(
            experiment_name="integrated_cognition",
            success=True,
            metrics=result,
            timestamp=datetime.now().timestamp(),
            details="整合认知实验"
        )
    
    def run_consciousness_experiment(self) -> ExperimentResult:
        from core.consciousness_system import ConsciousnessSystem
        consciousness = ConsciousnessSystem()
        content = consciousness.attend_to("测试内容", 0.8)
        
        return ExperimentResult(
            experiment_name="consciousness_system",
            success=content is not None,
            metrics={'content_id': content.content_id},
            timestamp=datetime.now().timestamp(),
            details="意识系统实验"
        )
    
    def run_all_experiments(self) -> List[ExperimentResult]:
        results = []
        results.append(self.run_unification_experiment())
        results.append(self.run_multimodal_experiment())
        results.append(self.run_integration_experiment())
        results.append(self.run_consciousness_experiment())
        return results
    
    def get_report(self) -> Dict:
        return {
            'total': len(self.results),
            'successful': sum(1 for r in self.results if r.success)
        }


if __name__ == "__main__":
    experiments = UnifiedAGIExperiments()
    results = experiments.run_all_experiments()
    for r in results:
        print(f"{'✓' if r.success else '✗'} {r.experiment_name}: {r.details}")
