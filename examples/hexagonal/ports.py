"""PORTS: the hexagon's edge, expressed as interfaces (typing.Protocol).

Driving ports  = what the outside world can ask of us   (use cases)
Driven ports   = what we need from the outside world    (storage, payments, ...)
Protocol = structural typing: adapters don't even have to inherit from these.
"""
from typing import Protocol

from domain import Line, Order


class OrderRepository(Protocol):  # driven
    def save(self, order: Order) -> Order: ...


class PaymentGateway(Protocol):  # driven
    def charge(self, customer: str, amount_cents: int) -> None:
        """Raise domain.PaymentDeclined on failure."""


class PlaceOrder(Protocol):  # driving
    def __call__(self, customer: str, lines: list[Line]) -> Order: ...
