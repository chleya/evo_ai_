
## 有效漂移判据（Effective Drift Criteria）

### 定义
A drift is considered **effective** if ALL of the following conditions are met:

1. **Reward改善条件**
   ΔReward_mean > ε
   其中 ε = 0.05（经验值）

2. **稳定性条件**
   Reward_variance 不增加（即不引入更多不确定性）

3. **规则存活条件**
   至少一个规则存活 ≥ K episodes
   其中 K = 3（经验值）

### 当前取值
- ε (reward_threshold) = 0.05
- K (rule_survival_threshold) = 3 episodes
- variance_tolerance = 0.1（最大允许方差增加）

### 验证方法
对每个drift episode，计算：
- reward_improvement = Reward_mean_after - Reward_mean_before
- variance_change = Variance_after - Variance_before
- rule_survival = max(individual_rule_survival_episodes)

drift_is_effective = (
    reward_improvement > ε and
    variance_change <= variance_tolerance and
    rule_survival >= K
)

### 注意事项
- 这些是经验值，需要根据实际数据调整
- ε 过小会导致噪声被误判为有效漂移
- K 过大可能导致没有规则被判定为"存活"
