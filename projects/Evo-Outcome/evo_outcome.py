"""
Evo-Outcome: Outcome-Driven Adaptive Learning System
Phase 1: Outcome Tracking System
Phase 2: Adaptive Learning Engine

This module provides:
- Outcome Logger: Capture every task result (success/failure/partial)
- Causal Analyzer: Identify factors contributing to outcomes
- Metrics Dashboard: Track success rates, failure patterns, improvement trends
- Strategy Selector: Recommend approaches based on historical outcomes
- Feedback Loop: Connect execution results to Evo-AI adaptation
- Auto-Improvement: Closed-loop optimization without human intervention
"""

from dataclasses import dataclass, field
from datetime import datetime, timedelta
from enum import Enum
from typing import Any, Dict, List, Optional, Callable
from collections import defaultdict
import json
import hashlib
import threading
from pathlib import Path

# Use RLock for reentrant locking to avoid deadlocks
_ThreadLock = threading.RLock


class OutcomeStatus(Enum):
    """Task execution outcome status."""
    SUCCESS = "success"
    FAILURE = "failure"
    PARTIAL = "partial"
    PENDING = "pending"
    CANCELLED = "cancelled"


class Severity(Enum):
    """Severity levels for errors and factors."""
    CRITICAL = 1
    HIGH = 2
    MEDIUM = 3
    LOW = 4
    INFO = 5


@dataclass
class Outcome:
    """Represents a task execution outcome."""
    task_id: str
    task_name: str
    status: OutcomeStatus
    timestamp: datetime = field(default_factory=datetime.now)
    duration_ms: float = 0.0
    factors: Dict[str, Any] = field(default_factory=dict)
    error: Optional[str] = None
    context: Dict[str, Any] = field(default_factory=dict)
    metadata: Dict[str, Any] = field(default_factory=dict)
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert outcome to dictionary for storage."""
        return {
            "task_id": self.task_id,
            "task_name": self.task_name,
            "status": self.status.value,
            "timestamp": self.timestamp.isoformat(),
            "duration_ms": self.duration_ms,
            "factors": self.factors,
            "error": self.error,
            "context": self.context,
            "metadata": self.metadata
        }
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'Outcome':
        """Create outcome from dictionary."""
        return cls(
            task_id=data["task_id"],
            task_name=data["task_name"],
            status=OutcomeStatus(data["status"]),
            timestamp=datetime.fromisoformat(data["timestamp"]),
            duration_ms=data.get("duration_ms", 0.0),
            factors=data.get("factors", {}),
            error=data.get("error"),
            context=data.get("context", {}),
            metadata=data.get("metadata", {})
        )
    
    @property
    def is_success(self) -> bool:
        """Check if outcome was successful."""
        return self.status == OutcomeStatus.SUCCESS
    
    @property
    def is_failure(self) -> bool:
        """Check if outcome was a failure."""
        return self.status == OutcomeStatus.FAILURE


class OutcomeLogger:
    """
    Captures every task result with full context.
    
    Features:
    - Thread-safe logging
    - Automatic timestamp preservation
    - Factor tracking
    - Error capture
    - Context preservation
    """
    
    def __init__(self, storage_path: Optional[str] = None):
        """Initialize the Outcome Logger."""
        self.storage_path = Path(storage_path) if storage_path else None
        self.outcomes: List[Outcome] = []
        self._lock = _ThreadLock()
        self._outcome_count = 0
        
        if self.storage_path:
            self.storage_path.mkdir(parents=True, exist_ok=True)
    
    def log_outcome(
        self,
        task_id: str,
        task_name: str,
        status: OutcomeStatus,
        duration_ms: float = 0.0,
        factors: Optional[Dict[str, Any]] = None,
        error: Optional[str] = None,
        context: Optional[Dict[str, Any]] = None,
        metadata: Optional[Dict[str, Any]] = None
    ) -> Outcome:
        """Log a task execution outcome."""
        outcome = Outcome(
            task_id=task_id,
            task_name=task_name,
            status=status,
            duration_ms=duration_ms,
            factors=factors or {},
            error=error,
            context=context or {},
            metadata=metadata or {}
        )
        
        with self._lock:
            self.outcomes.append(outcome)
            self._outcome_count += 1
            
            if self.storage_path:
                self._persist_outcome(outcome)
        
        return outcome
    
    def log_success(
        self,
        task_id: str,
        task_name: str,
        duration_ms: float = 0.0,
        factors: Optional[Dict[str, Any]] = None,
        context: Optional[Dict[str, Any]] = None,
        metadata: Optional[Dict[str, Any]] = None
    ) -> Outcome:
        """Log a successful task execution."""
        return self.log_outcome(
            task_id=task_id,
            task_name=task_name,
            status=OutcomeStatus.SUCCESS,
            duration_ms=duration_ms,
            factors=factors,
            context=context,
            metadata=metadata
        )
    
    def log_failure(
        self,
        task_id: str,
        task_name: str,
        error: str,
        duration_ms: float = 0.0,
        factors: Optional[Dict[str, Any]] = None,
        context: Optional[Dict[str, Any]] = None,
        metadata: Optional[Dict[str, Any]] = None
    ) -> Outcome:
        """Log a failed task execution."""
        return self.log_outcome(
            task_id=task_id,
            task_name=task_name,
            status=OutcomeStatus.FAILURE,
            duration_ms=duration_ms,
            factors=factors,
            error=error,
            context=context,
            metadata=metadata
        )
    
    def _persist_outcome(self, outcome: Outcome) -> None:
        """Persist outcome to storage file."""
        if not self.storage_path:
            return
            
        timestamp = outcome.timestamp.strftime("%Y%m%d_%H%M%S")
        filename = f"outcome_{timestamp}_{outcome.task_id}.json"
        filepath = self.storage_path / filename
        
        try:
            with open(filepath, 'w', encoding='utf-8') as f:
                json.dump(outcome.to_dict(), f, indent=2, ensure_ascii=False)
        except IOError as e:
            print(f"[Evo-Outcome] Warning: Failed to persist outcome: {e}")
    
    def get_outcomes(
        self,
        task_name: Optional[str] = None,
        status: Optional[OutcomeStatus] = None,
        start_time: Optional[datetime] = None,
        end_time: Optional[datetime] = None,
        limit: Optional[int] = None
    ) -> List[Outcome]:
        """Retrieve outcomes with optional filtering."""
        with self._lock:
            results = self.outcomes.copy()
        
        if task_name:
            results = [o for o in results if task_name.lower() in o.task_name.lower()]
        
        if status:
            results = [o for o in results if o.status == status]
        
        if start_time:
            results = [o for o in results if o.timestamp >= start_time]
        
        if end_time:
            results = [o for o in results if o.timestamp <= end_time]
        
        results.sort(key=lambda o: o.timestamp, reverse=True)
        
        if limit:
            results = results[:limit]
        
        return results
    
    def get_statistics(self) -> Dict[str, Any]:
        """Get overall outcome statistics."""
        with self._lock:
            outcomes = self.outcomes.copy()
        
        total = len(outcomes)
        if total == 0:
            return {
                "total": 0,
                "success": 0,
                "failure": 0,
                "partial": 0,
                "success_rate": 0.0,
                "failure_rate": 0.0
            }
        
        success = sum(1 for o in outcomes if o.status == OutcomeStatus.SUCCESS)
        failure = sum(1 for o in outcomes if o.status == OutcomeStatus.FAILURE)
        partial = sum(1 for o in outcomes if o.status == OutcomeStatus.PARTIAL)
        
        return {
            "total": total,
            "success": success,
            "failure": failure,
            "partial": partial,
            "success_rate": success / total if total > 0 else 0.0,
            "failure_rate": failure / total if total > 0 else 0.0
        }
    
    @property
    def count(self) -> int:
        """Get total number of logged outcomes."""
        with self._lock:
            return self._outcome_count


class CausalAnalyzer:
    """
    Identifies factors contributing to outcomes.
    
    Features:
    - Pattern recognition
    - Correlation analysis
    - Factor weighting
    - Success/failure factor extraction
    """
    
    def __init__(self, outcome_logger: OutcomeLogger):
        """Initialize the Causal Analyzer."""
        self.logger = outcome_logger
        self.factor_weights: Dict[str, float] = defaultdict(float)
        self.factor_counts: Dict[str, Dict[str, int]] = defaultdict(lambda: defaultdict(int))
    
    def analyze_outcomes(
        self,
        task_name: Optional[str] = None,
        status: Optional[OutcomeStatus] = None,
        time_window_hours: Optional[float] = None
    ) -> Dict[str, Any]:
        """Analyze outcomes to identify contributing factors."""
        outcomes = self.logger.get_outcomes(
            task_name=task_name,
            status=status
        )
        
        if time_window_hours:
            cutoff = datetime.now() - timedelta(hours=time_window_hours)
            outcomes = [o for o in outcomes if o.timestamp >= cutoff]
        
        if not outcomes:
            return {
                "total_outcomes": 0,
                "factors": {},
                "correlations": {},
                "recommendations": []
            }
        
        success_factors: Dict[str, int] = defaultdict(int)
        failure_factors: Dict[str, int] = defaultdict(int)
        
        for outcome in outcomes:
            factors = outcome.factors
            if outcome.is_success:
                for factor in factors:
                    success_factors[factor] += 1
            elif outcome.is_failure:
                for factor in factors:
                    failure_factors[factor] += 1
        
        correlations = self._calculate_correlations(
            outcomes, success_factors, failure_factors
        )
        
        top_success_factors = sorted(
            success_factors.items(), key=lambda x: x[1], reverse=True
        )[:5]
        top_failure_factors = sorted(
            failure_factors.items(), key=lambda x: x[1], reverse=True
        )[:5]
        
        return {
            "total_outcomes": len(outcomes),
            "success_factors": dict(top_success_factors),
            "failure_factors": dict(top_failure_factors),
            "correlations": correlations,
            "recommendations": self._generate_recommendations(
                correlations, top_success_factors, top_failure_factors
            )
        }
    
    def _calculate_correlations(
        self,
        outcomes: List[Outcome],
        success_factors: Dict[str, int],
        failure_factors: Dict[str, int]
    ) -> Dict[str, Dict[str, float]]:
        """Calculate factor correlations with success/failure."""
        correlations = {}
        
        all_factors = set(success_factors.keys()) | set(failure_factors.keys())
        
        for factor in all_factors:
            success_count = success_factors.get(factor, 0)
            failure_count = failure_factors.get(factor, 0)
            
            if success_count + failure_count == 0:
                continue
            
            success_rate = success_count / (success_count + failure_count)
            
            correlations[factor] = {
                "total_occurrences": success_count + failure_count,
                "success_count": success_count,
                "failure_count": failure_count,
                "success_rate_when_present": success_rate,
                "impact_score": abs(success_rate - 0.5) * 2
            }
        
        return correlations
    
    def _generate_recommendations(
        self,
        correlations: Dict[str, Dict[str, float]],
        top_success_factors: List[tuple],
        top_failure_factors: List[tuple]
    ) -> List[str]:
        """Generate actionable recommendations based on analysis."""
        recommendations = []
        
        if top_success_factors:
            factors = ", ".join(f[0] for f in top_success_factors[:3])
            recommendations.append(
                f"Consider promoting factors associated with success: {factors}"
            )
        
        if top_failure_factors:
            factors = ", ".join(f[0] for f in top_failure_factors[:3])
            recommendations.append(
                f"Consider mitigating factors associated with failure: {factors}"
            )
        
        high_impact = [
            (f, c) for f, c in correlations.items()
            if c.get("impact_score", 0) > 0.3
        ]
        high_impact.sort(key=lambda x: x[1]["impact_score"], reverse=True)
        
        for factor, correlation in high_impact[:3]:
            if correlation["success_rate_when_present"] > 0.7:
                recommendations.append(
                    f"Strong success correlation: '{factor}' "
                    f"({correlation['success_rate_when_present']:.0%} success rate)"
                )
            elif correlation["success_rate_when_present"] < 0.3:
                recommendations.append(
                    f"Strong failure correlation: '{factor}' "
                    f"({correlation['success_rate_when_present']:.0%} success rate)"
                )
        
        return recommendations


class MetricsDashboard:
    """
    Tracks and visualizes outcome metrics.
    
    Features:
    - Success rate calculation
    - Failure pattern identification
    - Trend analysis
    - Real-time metrics updates
    """
    
    def __init__(self, outcome_logger: OutcomeLogger):
        """Initialize the Metrics Dashboard."""
        self.logger = outcome_logger
        self.history: List[Dict[str, Any]] = []
        self._update_lock = _ThreadLock()
    
    def get_dashboard(self, time_window_hours: float = 24.0) -> Dict[str, Any]:
        """Get current dashboard metrics."""
        with self._update_lock:
            self._record_history()
        
        cutoff = datetime.now() - timedelta(hours=time_window_hours)
        recent_outcomes = [
            o for o in self.logger.get_outcomes()
            if o.timestamp >= cutoff
        ]
        
        return {
            "timestamp": datetime.now().isoformat(),
            "time_window_hours": time_window_hours,
            "total_outcomes": len(recent_outcomes),
            **self._calculate_metrics(recent_outcomes),
            "trends": self._analyze_trends(recent_outcomes),
            "patterns": self._identify_patterns(recent_outcomes)
        }
    
    def _record_history(self) -> None:
        """Record current metrics to history."""
        stats = self.logger.get_statistics()
        self.history.append({
            "timestamp": datetime.now(),
            "success_rate": stats["success_rate"]
        })
        
        if len(self.history) > 100:
            self.history = self.history[-100:]
    
    def _calculate_metrics(self, outcomes: List[Outcome]) -> Dict[str, Any]:
        """Calculate metrics from outcomes."""
        if not outcomes:
            return {
                "success_rate": 0.0,
                "failure_rate": 0.0,
                "avg_duration_ms": 0.0,
                "failure_reasons": {}
            }
        
        stats = self.logger.get_statistics()
        
        durations = [o.duration_ms for o in outcomes if o.duration_ms > 0]
        avg_duration = sum(durations) / len(durations) if durations else 0.0
        
        failure_reasons: Dict[str, int] = defaultdict(int)
        for outcome in outcomes:
            if outcome.is_failure and outcome.error:
                error_key = outcome.error[:50].lower()
                failure_reasons[error_key] += 1
        
        return {
            "success_rate": stats["success_rate"],
            "failure_rate": stats["failure_rate"],
            "avg_duration_ms": avg_duration,
            "failure_reasons": dict(sorted(
                failure_reasons.items(), key=lambda x: x[1], reverse=True
            )[:5])
        }
    
    def _analyze_trends(self, outcomes: List[Outcome]) -> Dict[str, Any]:
        """Analyze success rate trends."""
        if len(outcomes) < 5:
            return {"trend": "insufficient_data", "direction": "unknown"}
        
        sorted_outcomes = sorted(outcomes, key=lambda o: o.timestamp)
        
        mid = len(sorted_outcomes) // 2
        first_half = sorted_outcomes[:mid]
        second_half = sorted_outcomes[mid:]
        
        first_rate = sum(1 for o in first_half if o.is_success) / len(first_half)
        second_rate = sum(1 for o in second_half if o.is_success) / len(second_half)
        
        change = second_rate - first_rate
        
        if change > 0.1:
            direction = "improving"
        elif change < -0.1:
            direction = "declining"
        else:
            direction = "stable"
        
        return {
            "trend": direction,
            "change": change,
            "first_half_rate": first_rate,
            "second_half_rate": second_rate
        }
    
    def _identify_patterns(self, outcomes: List[Outcome]) -> Dict[str, Any]:
        """Identify failure patterns."""
        patterns = {
            "time_based": {},
            "duration_based": {},
            "context_based": {}
        }
        
        hours: Dict[int, List[Outcome]] = defaultdict(list)
        for outcome in outcomes:
            hour = outcome.timestamp.hour
            hours[hour].append(outcome)
        
        for hour, hour_outcomes in hours.items():
            if len(hour_outcomes) >= 3:
                rate = sum(1 for o in hour_outcomes if o.is_success) / len(hour_outcomes)
                if rate < 0.5:
                    patterns["time_based"][f"hour_{hour:02d}"] = {
                        "success_rate": rate,
                        "count": len(hour_outcomes)
                    }
        
        slow_outcomes = [o for o in outcomes if o.duration_ms > 10000]
        if slow_outcomes:
            slow_rate = sum(1 for o in slow_outcomes if o.is_success) / len(slow_outcomes)
            patterns["duration_based"]["slow_execution"] = {
                "success_rate": slow_rate,
                "count": len(slow_outcomes),
                "threshold_ms": 10000
            }
        
        return patterns
    
    def export_metrics(self, filepath: str, format: str = "json") -> None:
        """Export metrics to a file."""
        dashboard = self.get_dashboard()
        
        if format == "json":
            with open(filepath, 'w', encoding='utf-8') as f:
                json.dump(dashboard, f, indent=2)
        elif format == "csv":
            outcomes = self.logger.get_outcomes(limit=1000)
            lines = ["task_id,task_name,status,timestamp,duration_ms"]
            for o in outcomes:
                lines.append(
                    f"{o.task_id},{o.task_name},{o.status.value},"
                    f"{o.timestamp.isoformat()},{o.duration_ms}"
                )
            with open(filepath, 'w', encoding='utf-8') as f:
                f.write('\n'.join(lines))
        else:
            raise ValueError(f"Unsupported format: {format}")


class StrategySelector:
    """
    Recommends approaches based on historical outcomes.
    
    Features:
    - Historical outcome-based recommendations
    - Strategy ranking system
    - Confidence scoring
    """
    
    def __init__(self, outcome_logger: OutcomeLogger):
        """Initialize the Strategy Selector."""
        self.logger = outcome_logger
        self.strategy_history: Dict[str, Dict[str, Any]] = defaultdict(lambda: {
            "success_count": 0,
            "failure_count": 0,
            "total_duration": 0.0,
            "last_used": None,
            "factors": defaultdict(int)
        })
    
    def recommend(
        self,
        task_context: Dict[str, Any],
        available_strategies: List[str],
        top_k: int = 3
    ) -> List[Dict[str, Any]]:
        """Recommend strategies for a task based on history."""
        recommendations = []
        
        for strategy in available_strategies:
            history = self.strategy_history[strategy]
            total = history["success_count"] + history["failure_count"]
            
            if total == 0:
                recommendation = {
                    "strategy_name": strategy,
                    "success_rate": 0.5,
                    "confidence": 0.3,
                    "reasoning": "No historical data available",
                    "factors": [],
                    "usage_count": 0
                }
            else:
                success_rate = history["success_count"] / total
                confidence = min(0.95, 0.5 + (total / 100))
                
                reasoning_parts = []
                if success_rate > 0.7:
                    reasoning_parts.append(f"High success rate ({success_rate:.0%})")
                elif success_rate < 0.5:
                    reasoning_parts.append(f"Low success rate ({success_rate:.0%})")
                
                if history["last_used"]:
                    days_ago = (datetime.now() - history["last_used"]).days
                    if days_ago < 7:
                        reasoning_parts.append("Recently used")
                
                reasoning = ". ".join(reasoning_parts) if reasoning_parts else \
                    "Average historical performance"
                
                recommendation = {
                    "strategy_name": strategy,
                    "success_rate": success_rate,
                    "confidence": confidence,
                    "reasoning": reasoning,
                    "factors": list(history["factors"].keys())[:5],
                    "usage_count": total
                }
            
            recommendations.append(recommendation)
        
        recommendations.sort(
            key=lambda r: (r["success_rate"] * 0.7 + r["confidence"] * 0.3),
            reverse=True
        )
        
        return recommendations[:top_k]
    
    def record_outcome(self, strategy: str, outcome: Outcome) -> None:
        """Record an outcome for a strategy."""
        history = self.strategy_history[strategy]
        
        if outcome.is_success:
            history["success_count"] += 1
        else:
            history["failure_count"] += 1
        
        if outcome.duration_ms > 0:
            history["total_duration"] += outcome.duration_ms
        
        history["last_used"] = outcome.timestamp
        
        for factor in outcome.factors:
            history["factors"][factor] += 1
    
    def get_strategy_stats(self, strategy: str) -> Dict[str, Any]:
        """Get statistics for a specific strategy."""
        history = self.strategy_history[strategy]
        total = history["success_count"] + history["failure_count"]
        
        return {
            "strategy": strategy,
            "total_uses": total,
            "success_rate": history["success_count"] / total if total > 0 else 0.0,
            "avg_duration_ms": (
                history["total_duration"] / total if total > 0 else 0.0
            )
        }


class FeedbackLoop:
    """
    Connects execution results to Evo-AI adaptation.
    
    Features:
    - Execution-to-learning pipeline
    - Real-time feedback integration
    - Adaptation triggers
    """
    
    def __init__(
        self,
        outcome_logger: OutcomeLogger,
        causal_analyzer: CausalAnalyzer,
        strategy_selector: StrategySelector,
        on_adaptation: Optional[Callable[[Dict[str, Any]], None]] = None
    ):
        """Initialize the Feedback Loop."""
        self.logger = outcome_logger
        self.analyzer = causal_analyzer
        self.selector = strategy_selector
        self.on_adaptation = on_adaptation
        
        self.adaptation_count = 0
        self.pending_adaptations: List[Dict[str, Any]] = []
        self._lock = _ThreadLock()
    
    def process_outcome(self, outcome: Outcome) -> Dict[str, Any]:
        """Process an outcome and trigger adaptations if needed."""
        strategy = outcome.context.get("strategy", "default")
        self.selector.record_outcome(strategy, outcome)
        
        adaptations = []
        
        if outcome.is_failure:
            analysis = self.analyzer.analyze_outcomes(
                status=OutcomeStatus.FAILURE,
                time_window_hours=24
            )
            
            if len(analysis.get("failure_factors", {})) >= 2:
                adaptation = self._create_adaptation(
                    "failure_pattern_detected",
                    outcome,
                    analysis
                )
                adaptations.append(adaptation)
        
        stats = self.logger.get_statistics()
        if stats["success_rate"] < 0.6 and self._should_trigger_adaptation():
            analysis = self.analyzer.analyze_outcomes(time_window_hours=24)
            
            adaptation = self._create_adaptation(
                "success_rate_degraded",
                outcome,
                analysis
            )
            adaptations.append(adaptation)
        
        with self._lock:
            for adaptation in adaptations:
                self.pending_adaptations.append(adaptation)
                
                if self.on_adaptation:
                    self.on_adaptation(adaptation)
                
                self.adaptation_count += 1
        
        return {
            "outcome_id": outcome.task_id,
            "adaptations_triggered": len(adaptations),
            "total_adaptations": self.adaptation_count
        }
    
    def _should_trigger_adaptation(self) -> bool:
        """Check if adaptation should be triggered (rate limited)."""
        if len(self.pending_adaptations) == 0:
            return True
        
        last = self.pending_adaptations[-1]
        last_time = datetime.fromisoformat(last["timestamp"])
        since_last = (datetime.now() - last_time).total_seconds()
        
        return since_last > 300
    
    def _create_adaptation(
        self,
        trigger_type: str,
        outcome: Outcome,
        analysis: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Create an adaptation record."""
        adaptation = {
            "id": f"adapt_{datetime.now().strftime('%Y%m%d_%H%M%S')}",
            "timestamp": datetime.now().isoformat(),
            "trigger_type": trigger_type,
            "outcome": outcome.to_dict(),
            "analysis": analysis,
            "recommendations": analysis.get("recommendations", []),
            "status": "pending"
        }
        
        if trigger_type == "failure_pattern_detected":
            adaptation["suggestions"] = [
                "Review and update error handling for identified factors",
                "Consider alternative strategies for similar tasks",
                "Add monitoring for failure patterns"
            ]
        elif trigger_type == "success_rate_degraded":
            adaptation["suggestions"] = [
                "Conduct root cause analysis",
                "Review recent changes in environment or inputs",
                "Consider rolling back recent modifications"
            ]
        
        return adaptation
    
    def get_pending_adaptations(self) -> List[Dict[str, Any]]:
        """Get list of pending adaptations."""
        with self._lock:
            return self.pending_adaptations.copy()
    
    def clear_pending_adaptations(self) -> None:
        """Clear all pending adaptations."""
        with self._lock:
            self.pending_adaptations.clear()


def create_evo_outcome(
    storage_path: Optional[str] = None,
    on_adaptation: Optional[Callable[[Dict[str, Any]], None]] = None,
    target_success_rate: float = 0.8,
    enable_auto_improvement: bool = True
) -> Dict[str, Any]:
    """
    Create a complete Evo-Outcome system.
    
    Args:
        storage_path: Optional path to persist outcomes
        on_adaptation: Optional callback for adaptation events
        target_success_rate: Target success rate for auto-improvement (default: 80%)
        enable_auto_improvement: Whether to enable auto-improvement (default: True)
    
    Returns:
        Dictionary containing all Evo-Outcome components
    """
    # Create core components
    logger = OutcomeLogger(storage_path=storage_path)
    analyzer = CausalAnalyzer(outcome_logger=logger)
    dashboard = MetricsDashboard(outcome_logger=logger)
    selector = StrategySelector(outcome_logger=logger)
    feedback = FeedbackLoop(
        outcome_logger=logger,
        causal_analyzer=analyzer,
        strategy_selector=selector,
        on_adaptation=on_adaptation
    )
    
    result = {
        "logger": logger,
        "analyzer": analyzer,
        "dashboard": dashboard,
        "selector": selector,
        "feedback": feedback,
        "status": "initialized",
        "timestamp": datetime.now().isoformat()
    }
    
    # Add auto-improvement if enabled
    if enable_auto_improvement:
        try:
            from auto_improvement import create_auto_improvement_system
            
            # Connect feedback outcomes to auto-improvement
            def on_outcome_recorded(outcome):
                # Convert Outcome to success/failure
                success = outcome.is_success if hasattr(outcome, 'is_success') else bool(outcome)
                if hasattr(outcome, 'status'):
                    success = outcome.status.value == 'success'
                improver.record_evo_loop_outcome(success)
            
            # Create improver
            improver = create_auto_improvement_system(
                target_success_rate=target_success_rate
            )
            
            # Connect feedback loop to auto-improvement
            original_on_adaptation = on_adaptation
            def combined_callback(adaptation):
                # Record the adaptation as an outcome
                if adaptation.get("trigger_type") == "success_rate_degraded":
                    improver.record_evo_loop_outcome(False)
                elif adaptation.get("trigger_type") == "failure_pattern_detected":
                    improver.record_evo_loop_outcome(False)
                
                # Call original if exists
                if original_on_adaptation:
                    original_on_adaptation(adaptation)
            
            # Update feedback with combined callback
            feedback = result["feedback"]
            feedback.on_adaptation = combined_callback
            
            # Add improver to result
            result["improver"] = improver
            result["auto_improvement"] = True
            
        except ImportError:
            result["improver"] = None
            result["auto_improvement"] = False
    else:
        result["improver"] = None
        result["auto_improvement"] = False
    
    return result


if __name__ == "__main__":
    # Demo usage
    print("Evo-Outcome Demo")
    print("=" * 50)
    
    # Create system
    evo = create_evo_outcome()
    
    # Log some demo outcomes
    logger = evo["logger"]
    
    logger.log_success(
        task_id="task_001",
        task_name="data_processing",
        duration_ms=1500.0,
        factors={"proper_validation": True, "cached_data": True},
        context={"strategy": "fast_path"}
    )
    
    logger.log_failure(
        task_id="task_002",
        task_name="data_processing",
        error="Connection timeout",
        duration_ms=500.0,
        factors={"network_issue": True, "retry_needed": True},
        context={"strategy": "fast_path"}
    )
    
    logger.log_success(
        task_id="task_003",
        task_name="file_operation",
        duration_ms=800.0,
        factors={"file_exists": True, "permissions_ok": True},
        context={"strategy": "standard"}
    )
    
    # Get dashboard
    dashboard = evo["dashboard"]
    metrics = dashboard.get_dashboard()
    
    print("\nDashboard Metrics:")
    print(f"Total Outcomes: {metrics['total_outcomes']}")
    print(f"Success Rate: {metrics['success_rate']:.1%}")
    print(f"Trend: {metrics['trends']['trend']}")
    
    # Get recommendations
    selector = evo["selector"]
    recommendations = selector.recommend(
        task_context={"type": "data_processing"},
        available_strategies=["fast_path", "standard", "robust"]
    )
    
    print("\nStrategy Recommendations:")
    for rec in recommendations:
        print(f"  - {rec['strategy_name']}: {rec['success_rate']:.0%} "
              f"(confidence: {rec['confidence']:.2f})")
    
    print("\nEvo-Outcome system initialized successfully")


