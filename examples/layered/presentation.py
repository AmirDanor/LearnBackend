"""PRESENTATION layer: translate HTTP-ish requests <-> business calls."""
from business import InvalidOrder, OrderService
from models import Line


class OrderController:
    def __init__(self, service: OrderService) -> None:
        self._service = service

    def post_order(self, body: dict) -> tuple[int, dict]:
        try:
            lines = [Line(**l) for l in body.get("lines", [])]
            order = self._service.place_order(body["customer"], lines)
        except InvalidOrder as e:
            return 422, {"error": str(e)}
        return 201, {"id": order.id, "total_cents": order.total_cents}
