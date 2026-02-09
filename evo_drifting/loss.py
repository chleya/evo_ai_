"""
Drifting Loss Functions - Loss computation for drifting parameter estimation.

Provides various loss functions tailored for drift detection and correction.
"""

from typing import Optional, Dict, Any, Tuple, Union
import numpy as np
from numpy.typing import NDArray


def drifting_loss(
    predicted: Union[float, NDArray[np.floating]],
    actual: Union[float, NDArray[np.floating]],
    drift_weights: Optional[NDArray[np.floating]] = None,
    epsilon: float = 1e-8,
    mode: str = "mse"
) -> Tuple[float, Dict[str, float]]:
    """
    Compute loss for drifting parameter estimation.
    
    This loss function accounts for expected drift in parameters,
    penalizing deviations more heavily when drift is expected.
    
    Args:
        predicted: Predicted value(s)
        actual: Actual/target value(s)
        drift_weights: Optional weights for drift-aware loss (higher = more drift expected)
        epsilon: Small value for numerical stability
        mode: Loss mode - 'mse', 'mae', 'huber', 'smooth_l1'
        
    Returns:
        Tuple of (loss_value, metrics_dict)
        
    Raises:
        ValueError: If mode is invalid or arrays have incompatible shapes
    """
    pred_arr = np.asarray(predicted, dtype=np.float64)
    actual_arr = np.asarray(actual, dtype=np.float64)
    
    if pred_arr.shape != actual_arr.shape:
        # Try broadcasting
        try:
            pred_arr = np.broadcast_to(pred_arr, actual_arr.shape)
        except ValueError as e:
            raise ValueError(
                f"Shape mismatch: predicted {pred_arr.shape} vs actual {actual_arr.shape}"
            ) from e
            
    valid_modes = {"mse", "mae", "huber", "smooth_l1"}
    if mode not in valid_modes:
        raise ValueError(f"Invalid mode '{mode}'. Valid modes: {valid_modes}")
        
    if drift_weights is None:
        drift_weights = np.ones_like(pred_arr, dtype=np.float64)
    else:
        drift_weights = np.asarray(drift_weights, dtype=np.float64)
        if drift_weights.shape != pred_arr.shape:
            try:
                drift_weights = np.broadcast_to(drift_weights, pred_arr.shape)
            except ValueError:
                drift_weights = np.ones_like(pred_arr, dtype=np.float64)
                
    # Compute base loss
    errors = actual_arr - pred_arr
    abs_errors = np.abs(errors)
    squared_errors = errors ** 2
    
    if mode == "mse":
        base_loss = np.mean(squared_errors)
    elif mode == "mae":
        base_loss = np.mean(abs_errors)
    elif mode == "huber":
        delta = 1.0
        quadratic = 0.5 * squared_errors
        linear = delta * (abs_errors - 0.5 * delta)
        base_loss = np.mean(np.where(abs_errors <= delta, quadratic, linear))
    elif mode == "smooth_l1":
        beta = 1.0
        base_loss = np.mean(
            np.where(
                abs_errors < beta,
                0.5 * squared_errors,
                beta * (abs_errors - 0.5 * beta)
            )
        )
    else:
        base_loss = 0.0
        
    # Apply drift weighting
    weighted_loss = np.mean(drift_weights * squared_errors) if mode == "mse" else base_loss
    
    # Compute additional metrics
    if len(errors) == 0:
        metrics: Dict[str, float] = {
            "loss": 0.0,
            "weighted_loss": 0.0,
            "mean_error": 0.0,
            "std_error": 0.0,
            "max_error": 0.0,
            "mean_abs_error": 0.0,
            "rmse": 0.0
        }
        if drift_weights is not None:
            metrics["drift_weight_mean"] = float(np.mean(drift_weights)) if len(drift_weights) > 0 else 0.0
            metrics["drift_weight_max"] = float(np.max(drift_weights)) if len(drift_weights) > 0 else 0.0
            metrics["drift_error_correlation"] = 0.0
        return 0.0, metrics
    
    metrics: Dict[str, float] = {
        "loss": float(base_loss),
        "weighted_loss": float(weighted_loss),
        "mean_error": float(np.mean(errors)),
        "std_error": float(np.std(errors)),
        "max_error": float(np.max(abs_errors)),
        "mean_abs_error": float(np.mean(abs_errors)),
        "rmse": float(np.sqrt(base_loss)) if mode == "mse" else float(np.sqrt(np.mean(squared_errors)))
    }
    
    # Add drift-specific metrics
    if drift_weights is not None:
        metrics["drift_weight_mean"] = float(np.mean(drift_weights))
        metrics["drift_weight_max"] = float(np.max(drift_weights))
        # Correlation between drift weights and errors
        if np.std(drift_weights) > epsilon and np.std(abs_errors) > epsilon:
            correlation = np.corrcoef(drift_weights.flatten(), abs_errors.flatten())[0, 1]
            if not np.isnan(correlation):
                metrics["drift_error_correlation"] = float(correlation)
                
    return float(base_loss), metrics


def adaptive_drift_loss(
    predicted: NDArray[np.floating],
    actual: NDArray[np.floating],
    drift_rate: float,
    adaptation_speed: float = 0.1,
    epsilon: float = 1e-8
) -> Tuple[float, Dict[str, float]]:
    """
    Compute adaptive loss that adjusts for estimated drift rate.
    
    The loss decreases as the predicted drift rate increases, allowing
    the model to adapt to drifting parameters.
    
    Args:
        predicted: Predicted values
        actual: Actual values
        drift_rate: Estimated drift rate
        adaptation_speed: How quickly to adapt to drift (0-1)
        epsilon: Numerical stability constant
        
    Returns:
        Tuple of (loss_value, metrics_dict)
    """
    base_loss, metrics = drifting_loss(predicted, actual, mode="mse")
    
    # Adaptation factor: higher drift rate -> lower penalty
    adaptation_factor = 1.0 / (1.0 + adaptation_speed * drift_rate + epsilon)
    
    adapted_loss = base_loss * adaptation_factor
    
    metrics["base_loss"] = base_loss
    metrics["adaptation_factor"] = adaptation_factor
    metrics["adapted_loss"] = adapted_loss
    metrics["drift_rate"] = drift_rate
    metrics["adaptation_speed"] = adaptation_speed
    
    return adapted_loss, metrics


def temporal_aware_loss(
    predicted: NDArray[np.floating],
    actual: NDArray[np.floating],
    timestamps: NDArray[np.floating],
    current_time: float,
    time_decay: float = 0.1,
    epsilon: float = 1e-8
) -> Tuple[float, Dict[str, float]]:
    """
    Compute loss with temporal weighting based on observation recency.
    
    Recent observations have higher weight than older ones.
    
    Args:
        predicted: Predicted values
        actual: Actual values
        timestamps: Timestamps for each observation
        current_time: Current timestamp
        time_decay: Exponential decay rate for time weights
        epsilon: Numerical stability constant
        
    Returns:
        Tuple of (loss_value, metrics_dict)
    """
    time_diffs = np.abs(current_time - np.asarray(timestamps))
    time_weights = np.exp(-time_decay * time_diffs)
    
    errors = np.asarray(actual) - np.asarray(predicted)
    squared_errors = errors ** 2
    
    # Weighted MSE
    weighted_mse = np.sum(time_weights * squared_errors) / (np.sum(time_weights) + epsilon)
    
    metrics: Dict[str, float] = {
        "temporal_weighted_loss": weighted_mse,
        "mean_time_weight": float(np.mean(time_weights)),
        "min_time_weight": float(np.min(time_weights)),
        "max_time_weight": float(np.max(time_weights)),
        "time_decay": time_decay
    }
    
    # Unweighted metrics for comparison
    metrics["unweighted_loss"] = float(np.mean(squared_errors))
    
    return weighted_mse, metrics


def consistency_loss(
    predictions: NDArray[np.floating],
    references: NDArray[np.floating],
    tolerance: float = 0.01,
    penalty_scale: float = 10.0
) -> Tuple[float, Dict[str, float]]:
    """
    Compute loss penalizing inconsistency with reference predictions.
    
    Used to maintain consistency when predictions should align
    with established patterns or references.
    
    Args:
        predictions: Current predictions
        references: Reference/predicted baseline values
        tolerance: Error tolerance before penalty applies
        penalty_scale: Scale factor for penalty beyond tolerance
        
    Returns:
        Tuple of (loss_value, metrics_dict)
    """
    pred_arr = np.asarray(predictions)
    ref_arr = np.asarray(references)
    
    if pred_arr.shape != ref_arr.shape:
        try:
            pred_arr = np.broadcast_to(pred_arr, ref_arr.shape)
        except ValueError as e:
            raise ValueError(
                f"Shape mismatch: predictions {pred_arr.shape} vs references {ref_arr.shape}"
            ) from e
            
    deviations = np.abs(pred_arr - ref_arr)
    exceedances = np.maximum(0, deviations - tolerance)
    
    consistency_loss = np.mean(exceedances) * penalty_scale
    
    metrics: Dict[str, float] = {
        "consistency_loss": consistency_loss,
        "mean_deviation": float(np.mean(deviations)),
        "max_deviation": float(np.max(deviations)),
        "violation_rate": float(np.mean(deviations > tolerance)),
        "tolerance": tolerance,
        "penalty_scale": penalty_scale
    }
    
    return consistency_loss, metrics


def ensemble_drift_loss(
    member_predictions: list[NDArray[np.floating]],
    actual: NDArray[np.floating],
    drift_rate: float,
    ensemble_weights: Optional[NDArray[np.floating]] = None,
    epsilon: float = 1e-8
) -> Tuple[float, Dict[str, float]]:
    """
    Compute loss for ensemble predictions with drift awareness.
    
    Combines member predictions with optional weights, applies drift
    adaptation, and penalizes ensemble disagreement.
    
    Args:
        member_predictions: List of predictions from ensemble members
        actual: Actual target values
        drift_rate: Estimated drift rate
        ensemble_weights: Optional weights for each member
        epsilon: Numerical stability constant
        
    Returns:
        Tuple of (loss_value, metrics_dict)
    """
    if not member_predictions:
        raise ValueError("member_predictions cannot be empty")
        
    member_arrays = [np.asarray(p) for p in member_predictions]
    actual_arr = np.asarray(actual)
    
    # Stack and compute mean prediction
    pred_matrix = np.stack(member_arrays)
    ensemble_mean = np.mean(pred_matrix, axis=0)
    ensemble_std = np.std(pred_matrix, axis=0)
    
    # Base loss on ensemble mean
    base_loss, base_metrics = drifting_loss(ensemble_mean, actual_arr, mode="mse")
    
    # Disagreement penalty (higher when members disagree)
    disagreement_penalty = float(np.mean(ensemble_std))
    
    # Drift adaptation
    adaptation_factor = 1.0 / (1.0 + drift_rate + epsilon)
    
    # Combined loss
    total_loss = (base_loss * adaptation_factor) + (disagreement_penalty * 0.1)
    
    metrics: Dict[str, float] = {
        "ensemble_loss": total_loss,
        "base_loss": base_loss,
        "disagreement_penalty": disagreement_penalty,
        "adaptation_factor": adaptation_factor,
        "drift_rate": drift_rate,
        "ensemble_std_mean": disagreement_penalty,
        "num_members": len(member_arrays),
        "member_std_max": float(np.max(ensemble_std)),
        "member_std_min": float(np.min(ensemble_std))
    }
    
    metrics.update({f"member_{i}_loss": float(np.mean((p - actual_arr) ** 2)) 
                    for i, p in enumerate(member_arrays[:5])})  # Max 5 members
    
    return total_loss, metrics
