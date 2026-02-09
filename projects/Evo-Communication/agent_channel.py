"""
AgentChannel - Direct channel for agent-to-agent communication
"""

from typing import Optional, Dict, Any
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
import threading
import queue
import uuid


class ChannelState(Enum):
    CONNECTED = "connected"
    DISCONNECTED = "disconnected"
    PAUSED = "paused"


@dataclass
class ChannelMessage:
    """Message in agent channel"""
    id: str
    sender: str
    payload: Dict[str, Any]
    timestamp: datetime
    is_system: bool = False
    
    def __init__(self, sender: str, payload: Dict[str, Any],
                 is_system: bool = False):
        self.id = str(uuid.uuid4())
        self.sender = sender
        self.payload = payload
        self.timestamp = datetime.now()
        self.is_system = is_system


class AgentChannel:
    """
    Direct communication channel between two agents
    
    Features:
    - Thread-safe message passing
    - Buffer size management
    - Message ordering
    - Blocking/non-blocking receive
    """
    
    def __init__(self, agent_id: str, buffer_size: int = 100):
        self.agent_id = agent_id
        self.buffer_size = buffer_size
        self._send_queue: queue.Queue = queue.Queue(maxsize=buffer_size)
        self._receive_queue: queue.Queue = queue.Queue(maxsize=buffer_size)
        self._state = ChannelState.DISCONNECTED
        self._lock = threading.Lock()
        self._peer_id: Optional[str] = None
    
    def connect(self, peer_id: str) -> None:
        """Connect to another agent"""
        with self._lock:
            self._peer_id = peer_id
            self._state = ChannelState.CONNECTED
        # Notify peer
        self._send_system_message("connected", {"peer_id": self.agent_id})
    
    def disconnect(self) -> None:
        """Disconnect from peer"""
        with self._lock:
            self._state = ChannelState.DISCONNECTED
            self._peer_id = None
    
    def send(self, payload: Dict[str, Any]) -> bool:
        """Send a message to peer"""
        if self._state != ChannelState.CONNECTED:
            return False
        
        try:
            msg = ChannelMessage(sender=self.agent_id, payload=payload)
            self._receive_queue.put_nowait(msg)
            return True
        except queue.Full:
            return False
    
    def receive(self, timeout: Optional[float] = None) -> Optional[ChannelMessage]:
        """Receive a message from peer"""
        try:
            return self._receive_queue.get(timeout=timeout)
        except queue.Empty:
            return None
    
    def send_sync(self, payload: Dict[str, Any], 
                 timeout: float = 5.0) -> Optional[Dict[str, Any]]:
        """Send and wait for response"""
        msg_id = str(uuid.uuid4())
        self.send({"request_id": msg_id, "payload": payload})
        
        # Wait for response
        import time
        start = time.time()
        while time.time() - start < timeout:
            msg = self.receive(timeout=0.5)
            if msg and msg.payload.get("response_id") == msg_id:
                return msg.payload
        return None
    
    def _send_system_message(self, system_type: str, 
                            data: Dict[str, Any]) -> None:
        """Send a system message"""
        msg = ChannelMessage(
            sender="SYSTEM",
            payload={"system_type": system_type, **data},
            is_system=True
        )
        self._receive_queue.put_nowait(msg)
    
    def get_state(self) -> ChannelState:
        """Get channel state"""
        return self._state
    
    def get_stats(self) -> Dict[str, Any]:
        """Get channel statistics"""
        return {
            "agent_id": self.agent_id,
            "state": self._state.value,
            "peer_id": self._peer_id,
            "send_queue_size": self._send_queue.qsize(),
            "receive_queue_size": self._receive_queue.qsize(),
            "buffer_size": self.buffer_size
        }
