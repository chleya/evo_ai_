"""
Competition - 竞争模块

功能:
1. 智能体间竞争
2. 竞争策略
3. 胜者选择
4. 竞争动态
"""

from typing import Any, Dict, List, Optional, Tuple
from dataclasses import dataclass
from enum import Enum
import numpy as np
from collections import defaultdict


class CompetitionType(Enum):
    """竞争类型"""
    ZERO_SUM = "zero_sum"         # 零和
    COOPERATIVE = "cooperative"   # 合作竞争
    TOURNAMENT = "tournament"     # 锦标赛
    LEAGUE = "league"             # 联赛


@dataclass
class CompetitionResult:
    """竞争结果"""
    competition_id: str
    participants: List[str]
    winner: Optional[str]
    scores: Dict[str, float]
    ranking: List[Tuple[str, float]]
    timestamp: float


class Competition:
    """
    竞争引擎
    
    管理智能体间的竞争:
    1. 竞争配对
    2. 竞争执行
    3. 排名更新
    4. 激励设计
    """
    
    def __init__(self):
        self.competition_history: List[CompetitionResult] = []
        self.agent_scores: Dict[str, float] = defaultdict(float)
        self.agent_rankings: Dict[str, int] = {}
        self.active_competitions: Dict[str, Dict] = {}
        
    def create_competition(self, competition_type: CompetitionType,
                          participants: List[str]) -> str:
        """
        创建竞争
        
        Args:
            competition_type: 竞争类型
            participants: 参与者ID列表
            
        Returns:
            竞争ID
        """
        competition_id = f"comp_{len(self.competition_history)}"
        
        self.active_competitions[competition_id] = {
            'type': competition_type,
            'participants': participants,
            'status': 'pending'
        }
        
        return competition_id
    
    def execute_competition(self, competition_id: str) -> CompetitionResult:
        """
        执行竞争
        
        Args:
            competition_id: 竞争ID
            
        Returns:
            竞争结果
        """
        if competition_id not in self.active_competitions:
            return None
        
        comp = self.active_competitions[competition_id]
        
        # 计算每个参与者的得分
        scores = {}
        for participant in comp['participants']:
            # 基于历史表现和随机因素计算
            base_score = self.agent_scores.get(participant, 0.5)
            scores[participant] = np.clip(base_score + np.random.uniform(-0.2, 0.2), 0, 1)
        
        # 排序
        ranking = sorted(scores.items(), key=lambda x: x[1], reverse=True)
        winner = ranking[0][0] if ranking else None
        
        result = CompetitionResult(
            competition_id=competition_id,
            participants=comp['participants'],
            winner=winner,
            scores=scores,
            ranking=ranking,
            timestamp=np.datetime64('now').astype('float64') / 1e9
        )
        
        self.competition_history.append(result)
        
        # 更新分数
        for participant, score in scores.items():
            self.agent_scores[participant] = (
                self.agent_scores[participant] * 0.7 + score * 0.3
            )
        
        # 更新排名
        for rank, (agent_id, _) in enumerate(ranking):
            self.agent_rankings[agent_id] = rank + 1
        
        # 清理
        del self.active_competitions[competition_id]
        
        return result
    
    def run_tournament(self, participants: List[str], 
                      rounds: int = 3) -> List[CompetitionResult]:
        """
        运行锦标赛
        
        Args:
            participants: 参与者
            rounds: 轮数
            
        Returns:
            各轮结果
        """
        results = []
        current_participants = participants.copy()
        
        for round_num in range(rounds):
            # 随机配对
            np.random.shuffle(current_participants)
            
            for i in range(0, len(current_participants) - 1, 2):
                comp_id = self.create_competition(
                    CompetitionType.TOURNAMENT,
                    [current_participants[i], current_participants[i+1]]
                )
                result = self.execute_competition(comp_id)
                results.append(result)
            
            # 晋级
            winners = [r.winner for r in results[-len(current_participants)//2:]]
            current_participants = winners
        
        return results
    
    def run_league(self, participants: List[str]) -> List[CompetitionResult]:
        """
        运行联赛
        
        Args:
            participants: 参与者
            
        Returns:
            所有比赛结果
        """
        results = []
        
        # 每个参与者与其他所有参与者比赛
        for i, p1 in enumerate(participants):
            for p2 in participants[i+1:]:
                comp_id = self.create_competition(
                    CompetitionType.LEAGUE,
                    [p1, p2]
                )
                result = self.execute_competition(comp_id)
                results.append(result)
        
        return results
    
    def get_agent_score(self, agent_id: str) -> float:
        """获取智能体分数"""
        return self.agent_scores.get(agent_id, 0.5)
    
    def get_agent_rank(self, agent_id: str) -> int:
        """获取智能体排名"""
        return self.agent_rankings.get(agent_id, 0)
    
    def update_rewards(self, competition_id: str, 
                      reward_scheme: Dict[str, float]) -> None:
        """
        更新奖励
        
        Args:
            competition_id: 竞争ID
            reward_scheme: 奖励方案
        """
        # 记录奖励方案
        pass
    
    def get_competition_statistics(self) -> Dict:
        """获取竞争统计"""
        return {
            'total_competitions': len(self.competition_history),
            'active_competitions': len(self.active_competitions),
            'total_participants': len(self.agent_scores),
            'top_agents': sorted(
                self.agent_scores.items(), 
                key=lambda x: x[1], 
                reverse=True
            )[:5],
            'avg_competition_score': np.mean([max(r.scores.values()) 
                                             for r in self.competition_history]) if self.competition_history else 0
        }


# 便利函数
def create_competition() -> Competition:
    """创建竞争引擎"""
    return Competition()
