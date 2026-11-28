"""Run: python main.py   (wires the layers bottom-up, then exercises them)."""
from business import OrderService
from data import OrderRepository
from presentation import OrderController

controller = OrderController(OrderService(OrderRepository()))

status, body = controller.post_order(
    {"customer": "ada", "lines": [{"sku": "book", "qty": 2, "unit_price_cents": 1500}]}
)
assert (status, body) == (201, {"id": 1, "total_cents": 3000}), (status, body)

status, body = controller.post_order({"customer": "ada", "lines": []})
assert status == 422, (status, body)
print("layered OK")
