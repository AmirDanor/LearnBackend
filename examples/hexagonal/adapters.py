"""ADAPTERS: the only code that knows about the outside world.

Swap any of these (SQL, Stripe, FastAPI, CLI, queue consumer...) and the
domain + application code does not change by a single line.
"""
from domain import Line, Order, PaymentDeclined
from ports import PlaceOrder


# ---- driven adapters (we call them) -------------------------------------
class InMemoryOrderRepository:
    def __init__(self) -> None:
        self.rows: dict[int, Order] = {}

    def save(self, order: Order) -> Order:
        order.id = order.id or len(self.rows) + 1
        self.rows[order.id] = order
        return order


class FakePaymentGateway:
    def __init__(self, decline_over_cents: int = 10**9) -> None:
        self.limit = decline_over_cents
        self.charges: list[tuple[str, int]] = []

    def charge(self, customer: str, amount_cents: int) -> None:
        if amount_cents > self.limit:
            raise PaymentDeclined(f"{amount_cents} over limit")
        self.charges.append((customer, amount_cents))


# ---- driving adapter (it calls us) --------------------------------------
class HttpLikeAdapter:
    def __init__(self, place_order: PlaceOrder) -> None:
        self._place_order = place_order

    def post_order(self, body: dict) -> tuple[int, dict]:
        try:
            order = self._place_order(body["customer"], [Line(**l) for l in body["lines"]])
        except PaymentDeclined as e:
            return 402, {"error": str(e)}
        return 201, {"id": order.id, "status": order.status}
