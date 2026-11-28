"""CQRS: separate models for changing state (commands) and reading it (queries).

The read model is denormalized and kept up to date by reacting to events.
In real systems it is often a different table, index, or database entirely.
"""
from dataclasses import dataclass, field

# ---------- write side ----------------------------------------------------
@dataclass
class Order:
    id: int
    customer: str
    lines: list[tuple[str, int, int]]  # sku, qty, unit_price_cents
    status: str = "NEW"


write_store: dict[int, Order] = {}
subscribers: list = []  # tiny event bus


def place_order(customer: str, lines: list[tuple[str, int, int]]) -> int:  # COMMAND: returns an id, not data
    order = Order(len(write_store) + 1, customer, lines)
    write_store[order.id] = order
    for handler in subscribers:
        handler({"type": "OrderPlaced", "order": order})
    return order.id


# ---------- read side -----------------------------------------------------
@dataclass
class CustomerSummary:
    orders: int = 0
    spent_cents: int = 0


read_store: dict[str, CustomerSummary] = {}


def project(event: dict) -> None:  # projection: events -> read model
    if event["type"] == "OrderPlaced":
        o = event["order"]
        s = read_store.setdefault(o.customer, CustomerSummary())
        s.orders += 1
        s.spent_cents += sum(q * p for _, q, p in o.lines)


subscribers.append(project)


def customer_summary(customer: str) -> CustomerSummary:  # QUERY: no side effects
    return read_store.get(customer, CustomerSummary())


place_order("ada", [("book", 2, 1500)])
place_order("ada", [("pen", 1, 200)])
assert customer_summary("ada") == CustomerSummary(orders=2, spent_cents=3200)
print("cqrs OK")
