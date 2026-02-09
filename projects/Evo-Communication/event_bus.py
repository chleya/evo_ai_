"""
EventBus - Central event bus for Evo ecosystem
"""

from typing import Dict, List, Callable, Any, Optional
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
import threading
import queue
import uuid


class EventPriority(Enum):
    LOW = 0
    NORMAL = 1
    HIGH = 2
    CRITICAL = 3


@dataclass
class Event:
    """Event representation"""
    id: str
    event_type: str
    payload: Dict[str, Any]
    timestamp: datetime
    priority: EventPriority
    source: Optional[str] = None
    
    def __init__(self, event_type: str, payload: Dict[str, Any], 
                 priority: EventPriority = EventPriority.NORMAL,
                 source: Optional[str] = None):
        self.id = str(uuid.uuid4())
        self.event_type = event_type
        self.payload = payload
        self.timestamp = datetime.now()
        self.priority = priority
        self.source = source


class EventBus:
    """
    Central event bus for cross-component communication
    
    Features:
    - Synchronous and asynchronous event publishing
    - Event priority handling
    - Dead letter queue for failed events
    - Thread-safe operation
    """
    
    def __init__(self, async_mode: bool = True, max_queue_size: int = 1000):
        self.async_mode = async_mode
        self.max_queue_size = max_queue_size
        self._subscriptions: Dict[str, List[Callable]] = {}
        self._queue: queue.Queue = queue.Queue(maxsize=max_queue_size)
        self._dead_letter: List[Event] = []
        self._lock = threading.Lock()
        self._running = False
        self._worker_thread: Optional[threading.Thread] = None
        
    def subscribe(self, event_type: str, callback: Callable, 
                  priority: EventPriority = EventPriority.NORMAL) -> str:
        """Subscribe to an event type"""
        subscription_id = str(uuid.uuid4())
        with self._lock:
            if event_type not in self._subscriptions:
                self._subscriptions[event_type] = []
            self._subscriptions[event_type].append({
                'id': subscription_id,
                'callback': callback,
                'priority': priority
            })
            # Sort by priority (higher priority first)
            self._subscriptions[event_type].sort(
                key=lambda x: x['priority'].value, reverse=True
            )
        return subscription_id
    
    def unsubscribe(self, subscription_id: str) -> bool:
        """Unsubscribe from an event"""
        with self._lock:
            for event_type, callbacks in self._subscriptions.items():
                for i, cb_info in enumerate(callbacks):
                    if cb_info['id'] == subscription_id:
                        callbacks.pop(i)
                        return True
        return False
    
    def publish(self, event_type: str, payload: Dict[str, Any],
                priority: EventPriority = EventPriority.NORMAL,
                source: Optional[str] = None) -> None:
        """Publish an event synchronously"""
        event = Event(event_type, payload, priority, source)
        self._dispatch_event(event)
    
    def publish_async(self, event_type: str, payload: Dict[str, Any],
                      priority: EventPriority = EventPriority.NORMAL,
                      source: Optional[str] = None) -> None:
        """Publish an event asynchronously"""
        if self.async_mode and self._running:
            try:
                event = Event(event_type, payload, priority, source)
                self._queue.put_nowait(event)
            except queue.Full:
                self._dead_letter.append(event)
        else:
            self.publish(event_type, payload, priority, source)
    
    def _dispatch_event(self, event: Event) -> None:
        """Dispatch event to all subscribers"""
        with self._lock:
            callbacks = self._subscriptions.get(event.event_type, []).copy()
        
        for cb_info in callbacks:
            try:
                cb_info['callback'](event)
            except Exception as e:
                # Log error and continue with other callbacks
                print(f"Error in event callback: {e}")
                self._dead_letter.append(event)
    
    def start(self) -> None:
        """Start the async event processor"""
        self._running = True
        self._worker_thread = threading.Thread(target=self._process_events)
        self._worker_thread.daemon = True
        self._worker_thread.start()
    
    def stop(self) -> None:
        """Stop the async event processor"""
        self._running = False
        if self._worker_thread:
            self._worker_thread.join(timeout=5)
    
    def _process_events(self) -> None:
        """Process events from the queue"""
        while self._running:
            try:
                event = self._queue.get(timeout=1)
                self._dispatch_event(event)
            except queue.Empty:
                continue
            except Exception as e:
                print(f"Error processing event: {e}")
    
    def get_dead_letter(self) -> List[Event]:
        """Get events that failed to process"""
        return self._dead_letter.copy()
    
    def clear_dead_letter(self) -> None:
        """Clear the dead letter queue"""
        self._dead_letter.clear()
    
    def get_stats(self) -> Dict[str, Any]:
        """Get event bus statistics"""
        with self._lock:
            subscription_count = sum(len(cb) for cb in self._subscriptions.values())
        return {
            'total_subscriptions': subscription_count,
            'event_types': len(self._subscriptions),
            'queue_size': self._queue.qsize(),
            'dead_letter_count': len(self._dead_letter),
            'running': self._running
        }
