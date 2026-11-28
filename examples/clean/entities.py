"""CIRCLE 1 - Entities: enterprise-wide business rules. Know nothing else."""
from dataclasses import dataclass


@dataclass
class Order:
    customer: str
    total_cents: int
    id: int | None = None

    def __post_init__(self) -> None:
        if self.total_cents <= 0:
            raise ValueError("order total must be positive")
