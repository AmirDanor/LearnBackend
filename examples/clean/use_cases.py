"""CIRCLE 2 - Use cases (interactors): application-specific rules.

Distinctive Clean Architecture detail: the use case does not RETURN data to its
caller, it hands plain DTOs to an OutputBoundary (a presenter). That way even the
shape of the response is decided outside the core.
"""
from dataclasses import dataclass
from typing import Protocol

from entities import Order


@dataclass(frozen=True)
class PlaceOrderInput:          # request DTO
    customer: str
    total_cents: int


@dataclass(frozen=True)
class PlaceOrderOutput:         # response DTO
    order_id: int
    total_cents: int


class OrderGateway(Protocol):   # defined here, implemented in circle 3/4
    def save(self, order: Order) -> Order: ...


class PlaceOrderOutputBoundary(Protocol):
    def present(self, output: PlaceOrderOutput) -> None: ...
    def present_error(self, message: str) -> None: ...


class PlaceOrderInteractor:
    def __init__(self, gateway: OrderGateway, out: PlaceOrderOutputBoundary) -> None:
        self._gateway, self._out = gateway, out

    def execute(self, request: PlaceOrderInput) -> None:
        try:
            order = self._gateway.save(Order(request.customer, request.total_cents))
        except ValueError as e:
            self._out.present_error(str(e))
            return
        self._out.present(PlaceOrderOutput(order.id, order.total_cents))
