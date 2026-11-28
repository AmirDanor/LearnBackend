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
    id: int | None = None
    status: str = "NEW"

    @property
    def total_cents(self) -> int:
        return sum(l.qty * l.unit_price_cents for l in self.lines)
