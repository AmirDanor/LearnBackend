"""AGGREGATE: Order is the root. Outsiders hold an Order, never an OrderLine.

All changes go through root methods, so invariants can never be bypassed:
  1. an order has at most MAX_LINES lines
  2. only a DRAFT order can be changed
  3. you cannot place an empty order
Each state change records a DOMAIN EVENT (a fact, named in the past tense).
"""
from dataclasses import dataclass, field

from money import Money


class DomainError(Exception):
    pass


@dataclass(frozen=True)
class OrderPlaced:  # domain event
    order_id: str
    total: Money


@dataclass(frozen=True)
class OrderLine:  # entity inside the aggregate (lives and dies with the root)
    sku: str
    qty: int
    unit_price: Money

    @property
    def subtotal(self) -> Money:
        return self.unit_price.times(self.qty)


@dataclass
class Order:  # aggregate root: has identity (id)
    id: str
    status: str = "DRAFT"
    _lines: list[OrderLine] = field(default_factory=list)
    _events: list = field(default_factory=list)
    MAX_LINES = 3

    def add_line(self, sku: str, qty: int, unit_price: Money) -> None:
        if self.status != "DRAFT":
            raise DomainError("only draft orders can change")
        if len(self._lines) >= self.MAX_LINES:
            raise DomainError(f"max {self.MAX_LINES} lines")
        if qty <= 0:
            raise DomainError("qty must be positive")
        self._lines.append(OrderLine(sku, qty, unit_price))

    @property
    def total(self) -> Money:
        total = Money(0)
        for line in self._lines:
            total = total + line.subtotal
        return total

    def place(self) -> None:  # behavior, not a setter: status = "PLACED"
        if not self._lines:
            raise DomainError("cannot place an empty order")
        self.status = "PLACED"
        self._events.append(OrderPlaced(self.id, self.total))

    def pull_events(self) -> list:
        events, self._events = self._events, []
        return events
