import unittest

from noesis.core.event_bus import EventBus


class TestEventBus(unittest.TestCase):

    def test_event_delivery(self):
        bus = EventBus()
        received = []

        def handler(data):
            received.append(data)

        bus.subscribe("test_event", handler)
        bus.publish("test_event", {"value": 42})

        self.assertEqual(received, [{"value": 42}])


    def test_multiple_subscribers(self):
        bus = EventBus()
        received_a = []
        received_b = []

        bus.subscribe("test_event", received_a.append)
        bus.subscribe("test_event", received_b.append)

        bus.publish("test_event", {"value": 42})

        self.assertEqual(received_a, [{"value": 42}])
        self.assertEqual(received_b, [{"value": 42}])


    def test_event_isolation(self):
        bus = EventBus()
        received_a = []
        received_b = []

        bus.subscribe("event_a", received_a.append)
        bus.subscribe("event_b", received_b.append)

        bus.publish("event_a", {"value": 42})

        self.assertEqual(received_a, [{"value": 42}])
        self.assertEqual(received_b, [])


    def test_no_subscribers(self):
        bus = EventBus()

        bus.publish("unknown_event", {"value": 42})

    def test_execution_order(self):
        bus = EventBus()
        execution_order = []

        def handler_a(data):
            execution_order.append("A")

        def handler_b(data):
            execution_order.append("B")

        def handler_c(data):
            execution_order.append("C")

        bus.subscribe("test_event", handler_a)
        bus.subscribe("test_event", handler_b)
        bus.subscribe("test_event", handler_c)

        bus.publish("test_event", {"value": 42})

        self.assertEqual(execution_order, ["A", "B", "C"])
        
if __name__ == "__main__":
    unittest.main()