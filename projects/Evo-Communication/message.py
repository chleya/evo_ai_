"""
Message - Message encapsulation for Evo communication
"""

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Dict, Any, Optional
import uuid


class MessagePriority(Enum):
    LOW = 0
    NORMAL = 1
    HIGH = 2
    URGENT = 3


class MessageType(Enum):
    REQUEST = "request"
    RESPONSE = "response"
    EVENT = "event"
    COMMAND = "command"
    BROADCAST = "broadcast"


@dataclass
class Message:
    """
    Message representation for agent communication
    """
    id: str
    message_type: MessageType
    sender: str
    receiver: str
    payload: Dict[str, Any]
    timestamp: datetime
    priority: MessagePriority
    correlation_id: Optional[str] = None
    reply_to: Optional[str] = None
    ttl: Optional[int] = None  # Time to live in milliseconds
    
    def __init__(self, message_type: MessageType, sender: str, 
                 receiver: str, payload: Dict[str, Any],
                 priority: MessagePriority = MessagePriority.NORMAL,
                 correlation_id: Optional[str] = None,
                 reply_to: Optional[str] = None,
                 ttl: Optional[int] = None):
        self.id = str(uuid.uuid4())
        self.message_type = message_type
        self.sender = sender
        self.receiver = receiver
        self.payload = payload
        self.timestamp = datetime.now()
        self.priority = priority
        self.correlation_id = correlation_id or str(uuid.uuid4())
        self.reply_to = reply_to
        self.ttl = ttl
    
    @classmethod
    def request(cls, sender: str, receiver: str, action: str, 
                params: Dict[str, Any] = None,
                priority: MessagePriority = MessagePriority.NORMAL) -> 'Message':
        """Create a request message"""
        return cls(
            message_type=MessageType.REQUEST,
            sender=sender,
            receiver=receiver,
            payload={'action': action, 'params': params or {}},
            priority=priority
        )
    
    @classmethod
    def response(cls, sender: str, receiver: str, 
                 correlation_id: str, result: Dict[str, Any],
                 success: bool = True) -> 'Message':
        """Create a response message"""
        return cls(
            message_type=MessageType.RESPONSE,
            sender=sender,
            receiver=receiver,
            payload={'correlation_id': correlation_id, 'result': result, 'success': success},
            priority=MessagePriority.NORMAL
        )
    
    @classmethod
    def broadcast(cls, sender: str, event_type: str, 
                 data: Dict[str, Any],
                 priority: MessagePriority = MessagePriority.NORMAL) -> 'Message':
        """Create a broadcast message"""
        return cls(
            message_type=MessageType.BROADCAST,
            sender=sender,
            receiver='*',  # Broadcast to all
            payload={'event_type': event_type, 'data': data},
            priority=priority
        )
    
    def is_valid(self) -> bool:
        """Check if message is valid"""
        return bool(self.sender and self.receiver and self.payload)
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert message to dictionary"""
        return {
            'id': self.id,
            'type': self.message_type.value,
            'sender': self.sender,
            'receiver': self.receiver,
            'payload': self.payload,
            'timestamp': self.timestamp.isoformat(),
            'priority': self.priority.value,
            'correlation_id': self.correlation_id,
            'reply_to': self.reply_to,
            'ttl': self.ttl
        }
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'Message':
        """Create message from dictionary"""
        return cls(
            message_type=MessageType(data['type']),
            sender=data['sender'],
            receiver=data['receiver'],
            payload=data['payload'],
            priority=MessagePriority(data['priority']),
            correlation_id=data.get('correlation_id'),
            reply_to=data.get('reply_to'),
            ttl=data.get('ttl')
        )
