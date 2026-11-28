"""DATA layer: the only place that knows how orders are stored."""
from models import Order


class OrderRepository:
    def __init__(self) -> None:
        self._rows: dict[int, Order] = {}
        self._next_id = 1

    def save(self, order: Order) -> Order:
        if order.id is None:
            order.id, self._next_id = self._next_id, self._next_id + 1
        self._rows[order.id] = order
        return order

    def get(self, order_id: int) -> Order | None:
        return self._rows.get(order_id)
