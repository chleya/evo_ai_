# Evo-Memory Phase 2: 协同网络

> 多 Agent 记忆协同与知识共享

**一句话描述**: 支持多 Agent 间记忆共享、协同演化的分布式记忆网络系统。

## 核心功能

- **MemoryNetwork**: 记忆网络，管理分布式记忆节点
- **KnowledgeSyncer**: 知识同步器，协调多 Agent 间知识共享
- **ConsensusBuilder**: 共识构建器，聚合分布式记忆
- **NetworkProtocol**: 网络协议，支持记忆传输与验证

## 快速开始

```python
from memory_network import MemoryNetwork, KnowledgeSyncer

# 创建记忆网络
network = MemoryNetwork(
    node_id='agent_1',
    sync_interval=10,
    consensus_threshold=0.7
)

# 加入网络
network.join(network_address='224.0.0.1', port=5000)

# 同步知识
syncer = KnowledgeSyncer(network)
syncer.sync_with_peers()

# 构建共识
consensus = network.build_consensus(
    topic='task_selection_strategy',
    min_agreement=0.7
)
```

## 文件结构

```
evo_memory_phase2/
├── memory_network.py      # 记忆网络
├── knowledge_syncer.py    # 知识同步器
├── consensus_builder.py   # 共识构建器
├── network_protocol.py    # 网络协议
└── test_network.py       # 网络测试
```

## 使用示例

### 创建记忆网络节点

```python
from memory_network import MemoryNetwork

network = MemoryNetwork(
    node_id='agent_1',
    max_peers=5,
    sync_interval=5,
    gossip_probability=0.3
)

# 配置网络参数
network.configure(
    broadcast_address='224.0.0.1',
    port=5000,
    timeout=30
)

# 启动网络服务
network.start()
```

### 知识同步

```python
from knowledge_syncer import KnowledgeSyncer

syncer = KnowledgeSyncer(network)

# 主动同步
syncer.request_sync(peer_id='agent_2')

# 被动同步（接收其他节点的同步请求）
syncer.handle_incoming_sync(sync_data)

# 冲突解决
conflicts = syncer.detect_conflicts(local_patterns, remote_patterns)
resolved = syncer.resolve_conflicts(conflicts, strategy='last_write_wins')
```

### 共识构建

```python
from consensus_builder import ConsensusBuilder

builder = ConsensusBuilder(
    min_participants=3,
    consensus_threshold=0.7,
    timeout=60
)

# 发起共识投票
proposal = {
    'type': 'pattern_adoption',
    'pattern_id': 'task_selection_high_value',
    'evidence': {'success_rate': 0.85, 'usage_count': 50}
}

vote_result = builder.propose(proposal)

# 检查共识状态
if vote_result.is_reached():
    print(f"共识达成: {vote_result.agreement_rate:.1%}")
    apply_consensus(vote_result.consensus)
```

### 分布式记忆查询

```python
# 查询全局记忆
global_patterns = network.query_global(
    pattern_type='task_selection',
    min_success_rate=0.5,
    limit=10
)

# 广播新模式
network.broadcast_pattern(new_pattern, recipients=['agent_2', 'agent_3'])

# 接收模式
received = network.receive_pattern()
if received:
    integrate_pattern(received)
```

## 验证指标

- **同步延迟**: < 1 秒
- **一致性**: 99% 节点数据一致
- **网络效率**: 带宽使用降低 60%

## 依赖

- Python 3.10+
- evo_memory (Phase 1)
- networkx (可选，用于拓扑分析)

## License

MIT
