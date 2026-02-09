#!/usr/bin/env python3
"""
Progress Tracker for 24-Hour Monitoring
Records progress every 2 hours and generates status reports.
"""

import json
import os
from datetime import datetime
from typing import Dict, List, Optional

class ProgressTracker:
    """Tracks and reports monitoring progress."""
    
    def __init__(self, checkpoint_dir: str = 'results/monitoring/checkpoints'):
        self.checkpoint_dir = checkpoint_dir
        self.reports_dir = 'results/monitoring/progress_reports'
        os.makedirs(self.reports_dir, exist_ok=True)
    
    def get_latest_checkpoint(self) -> Optional[Dict]:
        """Get the latest checkpoint data."""
        if not os.path.exists(self.checkpoint_dir):
            return None
        
        checkpoints = [f for f in os.listdir(self.checkpoint_dir) if f.endswith('.json')]
        if not checkpoints:
            return None
        
        # Sort by hour
        checkpoints.sort(key=lambda x: int(x.split('_')[1].replace('h.json', '0')))
        latest = checkpoints[-1]
        
        with open(os.path.join(self.checkpoint_dir, latest), 'r') as f:
            return json.load(f)
    
    def generate_progress_report(self) -> str:
        """Generate a progress report."""
        checkpoint = self.get_latest_checkpoint()
        if not checkpoint:
            return "No checkpoint data available"
        
        hours_elapsed = checkpoint.get('hours_elapsed', 0)
        timestamp = checkpoint.get('timestamp', 'Unknown')
        metrics_history = checkpoint.get('metrics_history', {})
        
        report = []
        report.append("=" * 70)
        report.append(f"PROGRESS REPORT - Hour {hours_elapsed}")
        report.append(f"Timestamp: {timestamp}")
        report.append("=" * 70)
        
        for scenario, history in metrics_history.items():
            if not history:
                continue
            
            latest = history[-1]
            report.append(f"\n[{scenario.upper()}]:")
            report.append(f"   Survival Rate: {latest['survival_rate']:.3f}")
            report.append(f"   Rejection Rate: {latest['rejection_rate']:.3f}")
            report.append(f"   Total Energy: {latest['total_energy']:.2f}")
            report.append(f"   Active Agents: {latest['active_agents']}/{latest['total_agents']}")
            report.append(f"   Generation: {latest['generation']}")
            report.append(f"   Gini Coefficient: {latest['gini_coefficient']:.3f}")
            
            # Trend analysis
            if len(history) > 1:
                first = history[0]
                survival_change = latest['survival_rate'] - first['survival_rate']
                energy_change = latest['total_energy'] - first['total_energy']
                
                report.append(f"\n   [TRENDS (since start)]:")
                report.append(f"      Survival Rate: {'+' if survival_change > 0 else ''}{survival_change:.3f}")
                report.append(f"      Energy Change: {'+' if energy_change > 0 else ''}{energy_change:.2f}")
        
        report.append("\n" + "=" * 70)
        
        report_text = '\n'.join(report)
        
        # Save report
        report_path = os.path.join(self.reports_dir, f'progress_report_{hours_elapsed}h.txt')
        with open(report_path, 'w') as f:
            f.write(report_text)
        
        return report_text
    
    def check_system_health(self) -> Dict:
        """Check overall system health."""
        checkpoint = self.get_latest_checkpoint()
        if not checkpoint:
            return {'status': 'unknown', 'issues': ['No data available']}
        
        issues = []
        metrics_history = checkpoint.get('metrics_history', {})
        
        for scenario, history in metrics_history.items():
            if not history:
                continue
            
            latest = history[-1]
            
            if latest['survival_rate'] < 0.3:
                issues.append(f"{scenario}: Critical survival rate ({latest['survival_rate']:.3f})")
            if latest['rejection_rate'] > 0.8:
                issues.append(f"{scenario}: High rejection rate ({latest['rejection_rate']:.3f})")
            if latest['gini_coefficient'] > 0.7:
                issues.append(f"{scenario}: Oligarchy detected (Gini: {latest['gini_coefficient']:.3f})")
        
        return {
            'status': 'healthy' if not issues else 'warning',
            'issues': issues,
            'hours_elapsed': checkpoint.get('hours_elapsed', 0)
        }


def main():
    """Main entry point."""
    tracker = ProgressTracker()
    
    # Generate progress report
    print("Generating progress report...")
    report = tracker.generate_progress_report()
    print(report)
    
    # Check system health
    health = tracker.check_system_health()
    print(f"\n[SYSTEM HEALTH]: {health['status'].upper()}")
    if health['issues']:
        for issue in health['issues']:
            print(f"   [!] {issue}")


if __name__ == '__main__':
    main()
