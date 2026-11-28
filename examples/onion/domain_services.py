"""RING 2: domain services. Rules that span entities and don't belong on one of them."""
from domain_model import Order


class DiscountPolicy:
    """10% off orders of 100.00 or more."""

    THRESHOLD_CENTS = 10_000

    def apply(self, order: Order) -> None:
        gross = sum(l.qty * l.unit_price_cents for l in order.lines)
        order.discount_cents = gross // 10 if gross >= self.THRESHOLD_CENTS else 0
