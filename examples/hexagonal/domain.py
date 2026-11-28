"""DOMAIN: pure Python. Imports nothing from this project, nothing from any framework."""
from dataclasses import dataclass


class PaymentDeclined(Exception):
    pass


@dataclass(frozen=True)
class Line:
    sku: str
    qty: int
    unit_price_cents: int


@dataclass
class Order:
    customer: str
    lines: list[Line]
    id: int | None = None
    status: str = "NEW"

    @property
    def total_cents(self) -> int:
        return sum(l.qty * l.unit_price_cents for l in self.lines)

    def mark_paid(self) -> None:
        self.status = "PAID"
