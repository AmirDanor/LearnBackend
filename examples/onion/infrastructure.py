"""RING 4 (outermost): infrastructure. Implements the interfaces declared by the inner rings."""
from domain_model import Order, OrderRepository


class InMemoryOrderRepository(OrderRepository):
    def __init__(self) -> None:
        self.rows: dict[int, Order] = {}

    def save(self, order: Order) -> Order:
        order.id = order.id or len(self.rows) + 1
        self.rows[order.id] = order
        return order
