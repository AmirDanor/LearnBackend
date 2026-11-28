"""Event-driven order flow showing three production patterns:

  1. publishers don't know their consumers      (loose coupling)
  2. OUTBOX: save state + event atomically, publish afterwards   (no lost events)
  3. IDEMPOTENT consumer: brokers deliver at-least-once, so handle duplicates
"""
from dataclasses import dataclass

from event_bus import EventBus


@dataclass(frozen=True)
class OrderPlaced:
    event_id: str
    order_id: int
    total_cents: int


# ---- 2. Outbox: the "database" holds orders AND pending events in one transaction ----
class Db:
    def __init__(self) -> None:
        self.orders: dict[int, int] = {}
        self.outbox: list[OrderPlaced] = []

    def place_order(self, order_id: int, total_cents: int) -> None:
        # in SQL: BEGIN; INSERT order; INSERT outbox row; COMMIT  -> both or neither
        self.orders[order_id] = total_cents
        self.outbox.append(OrderPlaced(f"evt-{order_id}", order_id, total_cents))


def relay(db: Db, bus: EventBus) -> None:  # separate process/loop in real systems
    while db.outbox:
        bus.publish(db.outbox.pop(0))


# ---- 3. Idempotent consumers ----
emails_sent: list[int] = []
seen_events: set[str] = set()


def send_confirmation_email(e: OrderPlaced) -> None:
    if e.event_id in seen_events:
        return  # duplicate delivery -> do nothing
    seen_events.add(e.event_id)
    emails_sent.append(e.order_id)


loyalty_points: dict[int, int] = {}

bus = EventBus()
bus.subscribe(OrderPlaced, send_confirmation_email)
bus.subscribe(OrderPlaced, lambda e: loyalty_points.update({e.order_id: e.total_cents // 100}))

db = Db()
db.place_order(1, 4200)
relay(db, bus)
bus.publish(OrderPlaced("evt-1", 1, 4200))  # simulate broker redelivering the same event

assert emails_sent == [1]                    # still only one email
assert loyalty_points == {1: 42}
print("events OK")
