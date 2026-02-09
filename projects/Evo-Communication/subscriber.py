"""
Subscriber - Event subscriber for Evo communication
"""

from typing import Callable, Dict, Any
from event_bus import EventBus, EventPriority
import uuid


class Subscriber:
    """
    Subscriber that receives events from the event bus
    """
    
    def __init__(self, event_bus: EventBus, subscriber_id: str = None):
        self.event_bus = event_bus
        self.subscriber_id = subscriber_id or str(uuid.uuid4())
        self._subscriptions: Dict[str, str] = {}
    
    def subscribe(self, event_type: str, callback: Callable,
                  priority: EventPriority = EventPriority.NORMAL) -> str:
        """Subscribe to an event type"""
        subscription_id = self.event_bus.subscribe(
            event_type=event_type,
            callback=callback,
            priority=priority
        )
        self._subscriptions[event_type] = subscription_id
        return subscription_id
    
    def unsubscribe(self, event_type: str) -> bool:
        """Unsubscribe from an event type"""
        if event_type in self._subscriptions:
            result = self.event_bus.unsubscribe(self._subscriptions[event_type])
            if result:
                del self._subscriptions[event_type]
            return result
        return False
    
    def unsubscribe_all(self) -> None:
        """Unsubscribe from all events"""
        for event_type in list(self._subscriptions.keys()):
            self.unsubscribe(event_type)
    
    def get_subscriptions(self) -> Dict[str, str]:
        """Get all current subscriptions"""
        return self._subscriptions.copy()
