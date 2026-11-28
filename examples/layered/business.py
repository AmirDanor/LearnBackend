"""BUSINESS layer: rules. Talks DOWN to data, never up to presentation.

Note the weakness this style is known for: we import the *concrete*
OrderRepository, so the business rules now depend on the storage layer.
Hexagonal/onion/clean exist to flip exactly this arrow.
"""
from data import OrderRepository
from models import Line, Order


class InvalidOrder(Exception):
    pass


class OrderService:
    def __init__(self, repo: OrderRepository) -> None:
        self._repo = repo

    def place_order(self, customer: str, lines: list[Line]) -> Order:
        if not lines:
            raise InvalidOrder("an order needs at least one line")
        if any(l.qty <= 0 for l in lines):
            raise InvalidOrder("quantity must be positive")
        return self._repo.save(Order(customer=customer, lines=lines))
