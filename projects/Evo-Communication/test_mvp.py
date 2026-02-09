"""
MVP Tests for Evo-Communication
"""

import unittest
import time
import sys
import os

# Add parent directory to path for imports
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

# Import modules directly
import event_bus
import subscriber
import publisher
import agent_channel

# Create aliases
create_event_bus = event_bus.EventBus
EventPriority = event_bus.EventPriority
Subscriber = subscriber.Subscriber
Publisher = publisher.Publisher
AgentChannel = agent_channel.AgentChannel


class TestEventBus(unittest.TestCase):
    """Test EventBus functionality"""
    
    def test_publish_subscribe(self):
        """Test basic publish/subscribe"""
        bus = create_event_bus(async_mode=False)
        received = []
        
        def handler(event):
            received.append(event.payload)
        
        bus.subscribe("test_event", handler)
        bus.publish("test_event", {"data": "test"})
        
        self.assertEqual(len(received), 1)
        self.assertEqual(received[0]["data"], "test")
    
    def test_multiple_subscribers(self):
        """Test multiple subscribers for same event"""
        bus = create_event_bus(async_mode=False)
        count = [0, 0]
        
        def handler1(event):
            count[0] += 1
        
        def handler2(event):
            count[1] += 1
        
        bus.subscribe("multi", handler1)
        bus.subscribe("multi", handler2)
        bus.publish("multi", {})
        
        self.assertEqual(count[0], 1)
        self.assertEqual(count[1], 1)
    
    def test_priority_ordering(self):
        """Test that higher priority subscribers are called first"""
        bus = create_event_bus(async_mode=False)
        order = []
        
        def low_priority(event):
            order.append("low")
        
        def high_priority(event):
            order.append("high")
        
        bus.subscribe("priority", low_priority, EventPriority.LOW)
        bus.subscribe("priority", high_priority, EventPriority.HIGH)
        bus.publish("priority", {})
        
        self.assertEqual(order, ["high", "low"])
    
    def test_unsubscribe(self):
        """Test unsubscribe functionality"""
        bus = create_event_bus(async_mode=False)
        received = []
        
        def handler(event):
            received.append(event.payload)
        
        sub_id = bus.subscribe("unsub_test", handler)
        bus.publish("unsub_test", {"data": "before"})
        bus.unsubscribe(sub_id)
        bus.publish("unsub_test", {"data": "after"})
        
        self.assertEqual(len(received), 1)
        self.assertEqual(received[0]["data"], "before")


class TestAgentChannel(unittest.TestCase):
    """Test AgentChannel functionality"""
    
    def test_channel_connection(self):
        """Test channel connection"""
        channel1 = AgentChannel("agent1", buffer_size=10)
        channel2 = AgentChannel("agent2", buffer_size=10)
        
        channel1.connect("agent2")
        self.assertEqual(channel1.get_state().value, "connected")
        
        channel2.connect("agent1")
        self.assertEqual(channel2.get_state().value, "connected")
    
    def test_message_passing(self):
        """Test message passing between channels"""
        channel1 = AgentChannel("agent1", buffer_size=10)
        channel2 = AgentChannel("agent2", buffer_size=10)
        
        channel1.connect("agent2")
        channel2.connect("agent1")
        
        # Clear system messages first
        channel2.receive(timeout=0.1)
        channel1.receive(timeout=0.1)
        
        # Send message from agent1 to agent2
        result = channel1.send({"message": "hello"})
        self.assertTrue(result)
        
        # Receive message at agent2
        msg = channel2.receive(timeout=1)
        self.assertIsNotNone(msg)
        self.assertIn("message", msg.payload)
        self.assertEqual(msg.payload["message"], "hello")
    
    def test_timeout_receive(self):
        """Test timeout on receive"""
        channel = AgentChannel("test", buffer_size=10)
        # Don't connect, just test empty queue
        msg = channel.receive(timeout=0.1)
        self.assertIsNone(msg)


class TestPublisherSubscriber(unittest.TestCase):
    """Test Publisher and Subscriber"""
    
    def test_publisher_send(self):
        """Test message sending via publisher"""
        bus = create_event_bus(async_mode=False)
        pub = Publisher(bus, "publisher1")
        received = []
        
        def handler(event):
            received.append(event.payload)
        
        bus.subscribe("message_sent", handler)
        pub.publish("test", {"data": "test"})
        
        self.assertEqual(len(received), 1)
        self.assertEqual(received[0]["data"], "test")
    
    def test_subscriber_management(self):
        """Test subscriber subscription management"""
        bus = create_event_bus(async_mode=False)
        sub = Subscriber(bus, "subscriber1")
        
        sub.subscribe("event1", lambda e: None)
        sub.subscribe("event2", lambda e: None)
        
        subs = sub.get_subscriptions()
        self.assertIn("event1", subs)
        self.assertIn("event2", subs)
        
        sub.unsubscribe_all()
        self.assertEqual(len(sub.get_subscriptions()), 0)


if __name__ == "__main__":
    unittest.main()
