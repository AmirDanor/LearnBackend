"""RING 1 (center): entities + value objects + repository INTERFACES."""
from abc import ABC, abstractmethod
from dataclasses import dataclass


@dataclass(frozen=True)
class Line:
    sku: str
    qty: int
    unit_price_cents: int


@dataclass
class Order:
    customer: str
    lines: list[Line]
    discount_cents: int = 0
    id: int | None = None

    @property
    def total_cents(self) -> int:
        return sum(l.qty * l.unit_price_cents for l in self.lines) - self.discount_cents


class OrderRepository(ABC):
    """Onion puts the repository contract INSIDE the core, next to the entity it stores."""

    @abstractmethod
    def save(self, order: Order) -> Order: ...
