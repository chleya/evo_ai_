"""
Publisher - Event publisher for Evo communication
"""

from typing import Callable, Dict, Any
from event_bus import EventBus, EventPriority
from message import Message, MessagePriority
import uuid


class Publisher:
    """
    Publisher that sends events/messages to the event bus
    """
    
    def __init__(self, event_bus: EventBus, publisher_id: str = None):
        self.event_bus = event_bus
        self.publisher_id = publisher_id or str(uuid.uuid4())
        self._subscriptions: Dict[str, str] = {}
    
    def publish(self, event_type: str, payload: Dict[str, Any],
                priority: EventPriority = EventPriority.NORMAL) -> None:
        """Publish an event"""
        self.event_bus.publish(
            event_type=event_type,
            payload=payload,
            priority=priority,
            source=self.publisher_id
        )
    
    def publish_async(self, event_type: str, payload: Dict[str, Any],
                      priority: EventPriority = EventPriority.NORMAL) -> None:
        """Publish an event asynchronously"""
        self.event_bus.publish_async(
            event_type=event_type,
            payload=payload,
            priority=priority,
            source=self.publisher_id
        )
    
    def send_message(self, receiver: str, message_type: str,
                     payload: Dict[str, Any],
                     priority: MessagePriority = MessagePriority.NORMAL) -> Message:
        """Send a direct message to another agent"""
        msg = Message(
            message_type=message_type,
            sender=self.publisher_id,
            receiver=receiver,
            payload=payload,
            priority=priority
        )
        self.event_bus.publish(
            event_type="message_sent",
            payload={"message": msg.to_dict()},
            priority=EventPriority.NORMAL,
            source=self.publisher_id
        )
        return msg
