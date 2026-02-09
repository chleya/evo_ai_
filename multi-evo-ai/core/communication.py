"""
Communication - 通信模块

功能:
1. 智能体间通信
2. 消息传递
3. 协议管理
4. 语义理解
"""

from typing import Any, Dict, List, Optional, Tuple
from dataclasses import dataclass, field
from enum import Enum
import numpy as np
from datetime import datetime


class MessageType(Enum):
    """消息类型"""
    REQUEST = "request"           # 请求
    RESPONSE = "response"         # 响应
    NOTIFICATION = "notification" # 通知
    QUERY = "query"               # 查询
    ANSWER = "answer"             # 回答
    PROPOSE = "propose"           # 提议


class MessagePriority(Enum):
    """消息优先级"""
    LOW = 1
    NORMAL = 2
    HIGH = 3
    URGENT = 4


@dataclass
class Message:
    """消息"""
    message_id: str
    sender: str
    receiver: str
    message_type: MessageType
    content: Any
    priority: MessagePriority
    timestamp: float
    requires_ack: bool
    acknowledged: bool


@dataclass
class Conversation:
    """对话"""
    conversation_id: str
    participants: List[str]
    messages: List[Message]
    topic: str
    status: str  # active, closed
    created_at: float


class Communication:
    """
    通信引擎
    
    管理智能体间的通信:
    1. 消息发送和接收
    2. 对话管理
    3. 协议转换
    4. 语义理解
    """
    
    def __init__(self):
        self.message_queue: List[Message] = []
        self.conversations: Dict[str, Conversation] = {}
        self.message_history: List[Message] = []
        self.agent_communication_stats: Dict[str, Dict] = defaultdict(lambda: {
            'sent': 0,
            'received': 0,
            'avg_response_time': 0
        })
        
    def send_message(self, sender: str, receiver: str, 
                    message_type: MessageType, content: Any,
                    priority: MessagePriority = MessagePriority.NORMAL,
                    requires_ack: bool = False) -> Message:
        """
        发送消息
        
        Args:
            sender: 发送者
            receiver: 接收者
            message_type: 消息类型
            content: 内容
            priority: 优先级
            requires_ack: 是否需要确认
            
        Returns:
            发送的消息
        """
        message = Message(
            message_id=f"msg_{len(self.message_history)}",
            sender=sender,
            receiver=receiver,
            message_type=message_type,
            content=content,
            priority=priority,
            timestamp=datetime.now().timestamp(),
            requires_ack=requires_ack,
            acknowledged=False
        )
        
        self.message_queue.append(message)
        self.message_history.append(message)
        self.agent_communication_stats[sender]['sent'] += 1
        
        return message
    
    def receive_message(self, receiver: str) -> List[Message]:
        """
        接收消息
        
        Args:
            receiver: 接收者ID
            
        Returns:
            消息列表
        """
        received = []
        
        for message in self.message_queue:
            if message.receiver == receiver:
                received.append(message)
                self.agent_communication_stats[receiver]['received'] += 1
        
        # 移除已接收的消息
        self.message_queue = [m for m in self.message_queue 
                            if m.receiver != receiver]
        
        return received
    
    def acknowledge_message(self, message_id: str) -> bool:
        """
        确认消息
        
        Args:
            message_id: 消息ID
            
        Returns:
            是否成功
        """
        for message in self.message_history:
            if message.message_id == message_id:
                message.acknowledged = True
                return True
        return False
    
    def start_conversation(self, conversation_id: str, participants: List[str],
                          topic: str) -> Conversation:
        """
        开始对话
        
        Args:
            conversation_id: 对话ID
            participants: 参与者
            topic: 主题
            
        Returns:
            创建的对话
        """
        conversation = Conversation(
            conversation_id=conversation_id,
            participants=participants,
            messages=[],
            topic=topic,
            status='active',
            created_at=datetime.now().timestamp()
        )
        
        self.conversations[conversation_id] = conversation
        return conversation
    
    def send_in_conversation(self, conversation_id: str, sender: str,
                            message_type: MessageType, content: Any) -> Message:
        """
        在对话中发送消息
        
        Args:
            conversation_id: 对话ID
            sender: 发送者
            message_type: 消息类型
            content: 内容
            
        Returns:
            发送的消息
        """
        if conversation_id not in self.conversations:
            return None
        
        conversation = self.conversations[conversation_id]
        
        if sender not in conversation.participants:
            return None
        
        message = Message(
            message_id=f"msg_{len(self.message_history)}",
            sender=sender,
            receiver="all" if message_type == MessageType.NOTIFICATION else conversation.participants[0],
            message_type=message_type,
            content=content,
            priority=MessagePriority.NORMAL,
            timestamp=datetime.now().timestamp(),
            requires_ack=False,
            acknowledged=False
        )
        
        conversation.messages.append(message)
        self.message_history.append(message)
        
        return message
    
    def close_conversation(self, conversation_id: str) -> bool:
        """
        关闭对话
        
        Args:
            conversation_id: 对话ID
            
        Returns:
            是否成功
        """
        if conversation_id not in self.conversations:
            return False
        
        self.conversations[conversation_id].status = 'closed'
        return True
    
    def broadcast_message(self, sender: str, receivers: List[str],
                         message_type: MessageType, content: Any) -> List[Message]:
        """
        广播消息
        
        Args:
            sender: 发送者
            receivers: 接收者列表
            message_type: 消息类型
            content: 内容
            
        Returns:
            发送的消息列表
        """
        messages = []
        
        for receiver in receivers:
            if receiver != sender:
                msg = self.send_message(sender, receiver, message_type, content)
                messages.append(msg)
        
        return messages
    
    def get_conversation_history(self, conversation_id: str) -> List[Message]:
        """
        获取对话历史
        
        Args:
            conversation_id: 对话ID
            
        Returns:
            消息列表
        """
        if conversation_id not in self.conversations:
            return []
        
        return self.conversations[conversation_id].messages
    
    def get_communication_statistics(self) -> Dict:
        """获取通信统计"""
        return {
            'total_messages': len(self.message_history),
            'queued_messages': len(self.message_queue),
            'active_conversations': sum(1 for c in self.conversations.values() if c.status == 'active'),
            'closed_conversations': sum(1 for c in self.conversations.values() if c.status == 'closed'),
            'by_type': {
                mt.value: sum(1 for m in self.message_history if m.message_type == mt)
                for mt in MessageType
            },
            'agent_stats': dict(self.agent_communication_stats)
        }


# 便利函数
def create_communication() -> Communication:
    """创建通信引擎"""
    return Communication()
