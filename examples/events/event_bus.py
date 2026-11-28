"""A generic in-process event bus. Swap for Kafka/SNS/RabbitMQ by re-implementing publish/subscribe."""
from collections import defaultdict
from collections.abc import Callable
from typing import TypeVar

E = TypeVar("E")


class EventBus:
    def __init__(self) -> None:
        self._handlers: dict[type, list[Callable]] = defaultdict(list)

    def subscribe(self, event_type: type[E], handler: Callable[[E], None]) -> None:
        self._handlers[event_type].append(handler)

    def publish(self, event: object) -> None:
        for handler in self._handlers[type(event)]:
            handler(event)  # a real broker delivers asynchronously and retries on failure
