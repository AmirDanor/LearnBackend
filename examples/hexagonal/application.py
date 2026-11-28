"""APPLICATION: use cases. Orchestrates the domain through ports only."""
from domain import Line, Order
from ports import OrderRepository, PaymentGateway


class PlaceOrderService:
    def __init__(self, repo: OrderRepository, payments: PaymentGateway) -> None:
        self._repo = repo
        self._payments = payments

    def __call__(self, customer: str, lines: list[Line]) -> Order:
        order = Order(customer=customer, lines=lines)
        self._payments.charge(customer, order.total_cents)  # may raise PaymentDeclined
        order.mark_paid()
        return self._repo.save(order)
