# Evo-Communication Implementation

## Module: __init__.py
"""
Evo-Communication - Agent Messaging System

Inter-agent communication and messaging layer for Evo ecosystem.
"""

from .event_bus import EventBus
from .message import Message, MessagePriority
from .publisher import Publisher
from .subscriber import Subscriber
from .agent_channel import AgentChannel

__all__ = [
    'EventBus',
    'Message', 
    'MessagePriority',
    'Publisher',
    'Subscriber',
    'AgentChannel'
]

def create_event_bus(async_mode=True, max_queue_size=1000):
    """Factory function to create EventBus instance"""
    return EventBus(async_mode=async_mode, max_queue_size=max_queue_size)
