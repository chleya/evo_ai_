#!/usr/bin/env python3
# ============================================================================
# 涌现行为检测器 - 主模块
# "真正涌现"标准判定系统
# 
# 核心约束:
# - 4/4 detector 全部通过才标记为 EMERGENT_BEHAVIOR_DETECTED
# - 不满足任意一条则判定为噪声/暂态/偶然协同
# - 所有阈值从 protocol.yaml 读取，可配置
# ============================================================================

import yaml
import json
import logging
import threading
from datetime import datetime
from typing import Dict, List, Optional, Any
from pathlib import Path
from enum import Enum

# 导入检测器模块
from detectors.statistical_pattern_detector import StatisticalPatternDetector
from detectors.irreducibility_checker import IrreducibilityChecker
from detectors.cross_run_consistency import CrossRunConsistency
from detectors.adaptive_value_evaluator import AdaptiveValueEvaluator

# 配置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class EmergenceStatus(Enum):
    """涌现状态枚举"""
    EMERGENT_BEHAVIOR_DETECTED = "EMERGENT_BEHAVIOR_DETECTED"
    NOT_EMERGENT = "NOT_EMERGENT"
    PENDING = "PENDING"
    ERROR = "ERROR"


class EmergenceDetector:
    """涌现行为主检测器"""
    
    def __init__(self, config_path: str = "emergence_protocol.yaml"):
        self.config = self._load_config(config_path)
        self.config_path = config_path
        
        # 初始化四个检测器
        self.statistical_detector = StatisticalPatternDetector(config_path)
        self.irreducibility_checker = IrreducibilityChecker(config_path)
        self.consistency_checker = CrossRunConsistency(config_path)
        self.adaptive_evaluator = AdaptiveValueEvaluator(config_path)
        
        # 状态管理
        self._lock = threading.Lock()
        self._last_result: Optional[Dict] = None
        self._detection_history: List[Dict] = []
        self._emergence_count = 0
        
        # 初始化日志
        self._init_logging()
        
        logger.info("EmergenceDetector initialized successfully")
    
    def _load_config(self, path: str) -> dict:
        """加载配置文件"""
        try:
            with open(path, 'r', encoding='utf-8') as f:
                return yaml.safe_load(f)
        except FileNotFoundError:
            logger.error(f"Config file not found: {path}")
            raise
    
    def _init_logging(self):
        """初始化日志"""
        log_config = self.config.get('logging', {})
        
        # 文件日志
        if log_config.get('file_enabled', True):
            log_file = self.config.get('storage', {}).get('events_log', 'emergence_events.log')
            file_handler = logging.FileHandler(log_file, encoding='utf-8')
            file_handler.setFormatter(logging.Formatter(
                log_config.get('format', '%(asctime)s - %(message)s')
            ))
            logger.addHandler(file_handler)
    
    def detect(self, data: Dict) -> Dict:
        """
        执行完整的涌现检测
        
        Args:
            data: 检测数据字典，需包含:
                - single_run_data: 单次运行数据 (用于统计显著性、功能独立性)
                - multi_run_data: 多次运行数据 (用于可复现性)
                - performance_data: 性能数据 (用于适应性价值)
                
        Returns:
            完整的检测结果
        """
        with self._lock:
            try:
                timestamp = datetime.now().isoformat()
                
                # 1. 统计显著性检测
                statistical_result = self.statistical_detector.detect(
                    data.get('single_run_data', {})
                )
                
                # 2. 功能独立性检测
                irreducibility_result = self.irreducibility_checker.detect(
                    data.get('single_run_data', {}),
                    data.get('known_rules', [])
                )
                
                # 3. 可复现性检测
                consistency_result = self.consistency_checker.detect(
                    data.get('multi_run_data', {})
                )
                
                # 4. 适应性价值检测
                adaptive_result = self.adaptive_evaluator.detect(
                    data.get('performance_data', {})
                )
                
                # 综合判定: 4/4 全部通过
                all_passed = (
                    statistical_result['is_significant'] and
                    irreducibility_result['is_irreducible'] and
                    consistency_result['is_reproducible'] and
                    adaptive_result['has_adaptive_value']
                )
                
                if all_passed:
                    status = EmergenceStatus.EMERGENT_BEHAVIOR_DETECTED
                    self._emergence_count += 1
                else:
                    status = EmergenceStatus.NOT_EMERGENT
                
                # 构建完整结果
                result = {
                    'timestamp': timestamp,
                    'status': status.value,
                    'all_detectors_passed': all_passed,
                    'detectors': {
                        'statistical': statistical_result,
                        'irreducibility': irreducibility_result,
                        'consistency': consistency_result,
                        'adaptive_value': adaptive_result
                    },
                    'summary': {
                        'statistical_passed': statistical_result['is_significant'],
                        'irreducibility_passed': irreducibility_result['is_irreducible'],
                        'consistency_passed': consistency_result['is_reproducible'],
                        'adaptive_value_passed': adaptive_result['has_adaptive_value']
                    },
                    'confidence': self._calculate_overall_confidence(
                        statistical_result, irreducibility_result,
                        consistency_result, adaptive_result
                    ),
                    'data_requirements': self._check_data_requirements(data)
                }
                
                # 保存结果
                self._last_result = result
                self._detection_history.append(result)
                
                # 记录日志
                self._log_detection(result)
                
                logger.info(f"[Detection Complete] Status: {status.value}, "
                           f"Confidence: {result['confidence']:.2%}")
                
                return result
                
            except Exception as e:
                logger.error(f"Detection error: {e}", exc_info=True)
                return {
                    'timestamp': datetime.now().isoformat(),
                    'status': EmergenceStatus.ERROR.value,
                    'error': str(e)
                }
    
    def _calculate_overall_confidence(self, stat: Dict, irr: Dict, 
                                       cons: Dict, adapt: Dict) -> float:
        """计算整体置信度"""
        confidences = [
            stat.get('confidence', 0),
            irr.get('confidence', 0),
            cons.get('confidence', 0),
            adapt.get('confidence', 0)
        ]
        
        # 加权平均
        weights = [0.25, 0.25, 0.25, 0.25]
        return sum(w * c for w, c in zip(weights, confidences))
    
    def _check_data_requirements(self, data: Dict) -> Dict:
        """检查数据需求满足情况"""
        requirements = {
            'single_run_data': {
                'required': True,
                'provided': 'single_run_data' in data,
                'keys': ['f_obs', 'f_random', 'T_pattern', 'behavior_sequence']
            },
            'multi_run_data': {
                'required': True,
                'provided': 'multi_run_data' in data,
                'keys': ['runs', 'random_seeds', 'initial_energy_distributions']
            },
            'performance_data': {
                'required': True,
                'provided': 'performance_data' in data,
                'keys': ['survival_rate', 'energy_growth_rate', 'decision_efficiency']
            }
        }
        
        # 检查各部分是否满足
        for key, req in requirements.items():
            if req['provided']:
                req['satisfied'] = True
            req['status'] = 'OK' if req.get('satisfied', False) else 'MISSING'
        
        return requirements
    
    def _log_detection(self, result: Dict):
        """记录检测结果到日志"""
        status = result.get('status', 'UNKNOWN')
        summary = result.get('summary', {})
        
        log_entry = {
            'timestamp': result.get('timestamp'),
            'status': status,
            'passed': result.get('all_detectors_passed'),
            'detector_results': {
                k: v.get('is_significant') or v.get('is_irreducible') or 
                   v.get('is_reproducible') or v.get('has_adaptive_value', False)
                for k, v in result.get('detectors', {}).items()
            },
            'confidence': result.get('confidence', 0)
        }
        
        logger.info(f"DETECTION_LOG: {json.dumps(log_entry, ensure_ascii=False)}")
    
    def get_status(self) -> Dict:
        """获取当前状态"""
        with self._lock:
            return {
                'status': self._last_result.get('status', 'NEVER_RUN') if self._last_result else 'NEVER_RUN',
                'total_detections': len(self._detection_history),
                'emergence_count': self._emergence_count,
                'last_detection': self._last_result.get('timestamp') if self._last_result else None,
                'config_path': self.config_path
            }
    
    def get_history(self, limit: int = 100) -> List[Dict]:
        """获取检测历史"""
        with self._lock:
            return self._detection_history[-limit:]
    
    def reset(self):
        """重置检测器状态"""
        with self._lock:
            self._last_result = None
            self._detection_history.clear()
            self._emergence_count = 0
            logger.info("EmergenceDetector reset")


# ============================================================================
# 24小时监控集成
# ============================================================================

class EmergenceMonitor:
    """24小时涌现监控器"""
    
    def __init__(self, detector: EmergenceDetector, config: dict = None):
        self.detector = detector
        self.config = config or {}
        self.monitoring_config = self.config.get('monitoring', {})
        
        self._running = False
        self._thread: Optional[threading.Thread] = None
        self._alert_callbacks: List[callable] = []
        
        logger.info("EmergenceMonitor initialized")
    
    def start(self):
        """启动24小时监控"""
        if self._running:
            logger.warning("Monitor already running")
            return
        
        self._running = True
        self._thread = threading.Thread(target=self._monitor_loop, daemon=True)
        self._thread.start()
        
        logger.info("24-hour emergence monitoring started")
    
    def stop(self):
        """停止监控"""
        self._running = False
        if self._thread:
            self._thread.join(timeout=5)
        
        logger.info("24-hour emergence monitoring stopped")
    
    def add_alert_callback(self, callback: callable):
        """添加告警回调"""
        self._alert_callbacks.append(callback)
    
    def _monitor_loop(self):
        """监控主循环"""
        interval = self.monitoring_config.get('check_interval', 300)
        
        while self._running:
            try:
                # 执行检测
                result = self.detector.detect(self._collect_data())
                
                # 检查是否检测到涌现
                if result.get('all_detectors_passed'):
                    self._trigger_emergence_alert(result)
                
                # 等待下一个检查周期
                self._sleep_interruptible(interval)
                
            except Exception as e:
                logger.error(f"Monitor loop error: {e}", exc_info=True)
                self._sleep_interruptible(interval)
    
    def _collect_data(self) -> Dict:
        """收集检测数据 - 子类实现"""
        # 默认返回空数据，实际使用时应覆盖
        return {}
    
    def _sleep_interruptible(self, seconds: int):
        """可中断的睡眠"""
        import time
        start = time.time()
        while time.time() - start < seconds and self._running:
            time.sleep(1)
    
    def _trigger_emergence_alert(self, result: Dict):
        """触发涌现告警"""
        alert_config = self.monitoring_config.get('alerts', {}).get('emergence_detected', {})
        
        alert = {
            'type': 'EMERGENT_BEHAVIOR_DETECTED',
            'timestamp': datetime.now().isoformat(),
            'level': alert_config.get('level', 'CRITICAL'),
            'result': result,
            'notify': alert_config.get('notify', True)
        }
        
        logger.critical(f"EMERGENCE ALERT: {json.dumps(alert, ensure_ascii=False)}")
        
        # 调用回调
        for callback in self._alert_callbacks:
            try:
                callback(alert)
            except Exception as e:
                logger.error(f"Alert callback error: {e}")
    
    def is_running(self) -> bool:
        """检查是否正在运行"""
        return self._running


# ============================================================================
# 与现有 monitoring.py 集成
# ============================================================================

def embed_in_monitoring():
    """
    生成嵌入到现有 monitoring.py 的代码示例
    """
    integration_code = '''
# ===== 在 monitoring.py 中添加 =====

# 导入涌现检测器
from emergence_detector import EmergenceDetector, EmergenceMonitor

class EnhancedMonitoring:
    """增强的监控系统 - 包含涌现检测"""
    
    def __init__(self):
        # ... 现有初始化代码 ...
        
        # 初始化涌现检测器
        self.emergence_detector = EmergenceDetector("emergence_protocol.yaml")
        
        # 初始化24小时涌现监控
        self.emergence_monitor = ProductionEmergenceMonitor(self.emergence_detector)
        self.emergence_monitor.add_alert_callback(self._on_emergence_alert)
    
    def _on_emergence_alert(self, alert: Dict):
        """涌现告警处理"""
        self.logger.critical(f"Emergence detected! Alert: {alert}")
        # 可以触发额外的通知、记录等操作
    
    def run_cycle(self):
        """运行监控周期"""
        # ... 现有代码 ...
        
        # 收集涌现检测数据
        emergence_data = self._collect_emergence_data()
        
        # 执行涌现检测
        result = self.emergence_detector.detect(emergence_data)
        
        if result.get('all_detectors_passed'):
            self.logger.critical("EMERGENT BEHAVIOR DETECTED!")
    
    def _collect_emergence_data(self) -> Dict:
        """收集涌现检测所需数据"""
        return {
            'single_run_data': {
                'f_obs': self.get_pattern_frequency(),
                'f_random': self.get_random_baseline(),
                'T_pattern': self.get_pattern_duration(),
                'behavior_sequence': self.get_behavior_history()
            },
            'multi_run_data': {
                'runs': self.get_recent_runs(),
                'random_seeds': [r.get('seed') for r in self.get_recent_runs()],
                'initial_energy_distributions': [r.get('initial_energy') for r in self.get_recent_runs()]
            },
            'performance_data': {
                'survival_rate': self.get_survival_rate(),
                'energy_growth_rate': self.get_energy_growth(),
                'decision_efficiency': self.get_decision_efficiency(),
                'with_emergence': self.get_performance_with_emergence(),
                'without_emergence': self.get_performance_without_emergence()
            }
        }
'''
    
    return integration_code


class ProductionEmergenceMonitor(EmergenceMonitor):
    """生产环境的涌现监控器"""
    
    def __init__(self, detector: EmergenceDetector, config: dict = None):
        # 加载完整配置
        with open("emergence_protocol.yaml", 'r', encoding='utf-8') as f:
            full_config = yaml.safe_load(f)
        
        super().__init__(detector, full_config)
        
        self.storage_config = full_config.get('storage', {})
        self.report_config = full_config.get('monitoring', {}).get('reports', {})
    
    def _collect_data(self) -> Dict:
        """从生产环境收集数据"""
        # 这里应该连接实际的数据源
        # 暂时返回模拟数据用于测试
        return self._generate_mock_data()
    
    def _generate_mock_data(self) -> Dict:
        """生成模拟数据用于测试"""
        import random
        
        return {
            'single_run_data': {
                'f_obs': random.uniform(0.1, 0.2),
                'f_random': random.uniform(0.01, 0.05),
                'T_pattern': random.randint(50, 200),
                'behavior_sequence': [random.randint(0, 1) for _ in range(50)]
            },
            'multi_run_data': {
                'runs': [
                    {'random_seed': 42, 'initial_energy': [1.0, 0.5], 
                     'behavior_sequence': [0, 1, 0, 1, 0] * 10, 'emergence_detected': True},
                    {'random_seed': 123, 'initial_energy': [0.8, 0.6], 
                     'behavior_sequence': [0, 1, 0, 1, 0] * 10, 'emergence_detected': True},
                    {'random_seed': 456, 'initial_energy': [1.2, 0.4], 
                     'behavior_sequence': [0, 1, 0, 1, 0] * 10, 'emergence_detected': True},
                ],
                'random_seeds': [42, 123, 456],
                'initial_energy_distributions': [[1.0, 0.5], [0.8, 0.6], [1.2, 0.4]]
            },
            'performance_data': {
                'survival_rate': 0.95,
                'energy_growth_rate': 0.15,
                'decision_efficiency': 0.88,
                'with_emergence': {
                    'survival_rate': 0.95,
                    'energy_growth_rate': 0.15,
                    'decision_efficiency': 0.88
                },
                'without_emergence': {
                    'survival_rate': 0.70,
                    'energy_growth_rate': 0.08,
                    'decision_efficiency': 0.65
                }
            }
        }


# ============================================================================
# 主入口
# ============================================================================

def main():
    """主函数 - 测试检测器"""
    print("=" * 60)
    print("涌现行为检测系统 - 测试运行")
    print("=" * 60)
    
    # 初始化检测器
    detector = EmergenceDetector("emergence_protocol.yaml")
    
    # 准备测试数据
    test_data = {
        'single_run_data': {
            'f_obs': 0.15,
            'f_random': 0.03,
            'T_pattern': 150,
            'decision_cycles': 10,
            'behavior_sequence': [0, 1, 0, 1, 0, 1, 0, 1, 0, 1],
            'actual_behavior': [0, 1, 0, 1, 1, 0, 1, 0, 1, 0]
        },
        'multi_run_data': {
            'runs': [
                {'random_seed': 42, 'initial_energy': [1.0, 0.5], 
                 'behavior_sequence': [0, 1, 0, 1, 0] * 10, 'emergence_detected': True},
                {'random_seed': 123, 'initial_energy': [0.8, 0.6], 
                 'behavior_sequence': [0, 1, 0, 1, 0] * 10, 'emergence_detected': True},
                {'random_seed': 456, 'initial_energy': [1.2, 0.4], 
                 'behavior_sequence': [0, 1, 0, 1, 0] * 10, 'emergence_detected': True},
            ],
            'random_seeds': [42, 123, 456],
            'initial_energy_distributions': [[1.0, 0.5], [0.8, 0.6], [1.2, 0.4]]
        },
        'performance_data': {
            'survival_rate': 0.95,
            'energy_growth_rate': 0.15,
            'decision_efficiency': 0.88,
            'with_emergence': {
                'survival_rate': 0.95,
                'energy_growth_rate': 0.15,
                'decision_efficiency': 0.88
            },
            'without_emergence': {
                'survival_rate': 0.70,
                'energy_growth_rate': 0.08,
                'decision_efficiency': 0.65
            }
        },
        'known_rules': [
            {'type': 'deterministic', 'condition': {}, 'action': 'same'}
        ]
    }
    
    # 执行检测
    print("\n执行涌现检测...")
    result = detector.detect(test_data)
    
    # 打印结果
    print(f"\n检测状态: {result['status']}")
    print(f"全部通过: {result['all_detectors_passed']}")
    print(f"置信度: {result['confidence']:.2%}")
    
    print("\n各检测器结果:")
    for name, summary in result['summary'].items():
        status = "✓ 通过" if summary else "✗ 未通过"
        print(f"  {name}: {status}")
    
    print("\n" + "=" * 60)
    
    return result


if __name__ == "__main__":
    main()
