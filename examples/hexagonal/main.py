"""Composition root: the ONE place where ports get bound to adapters."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parents[1]))
from archcheck import assert_dependency_rule

from adapters import FakePaymentGateway, HttpLikeAdapter, InMemoryOrderRepository
from application import PlaceOrderService

repo, payments = InMemoryOrderRepository(), FakePaymentGateway(decline_over_cents=5000)
api = HttpLikeAdapter(PlaceOrderService(repo, payments))

body = {"customer": "ada", "lines": [{"sku": "book", "qty": 2, "unit_price_cents": 1500}]}
assert api.post_order(body) == (201, {"id": 1, "status": "PAID"})
assert payments.charges == [("ada", 3000)]  # tested the use case with no DB, no network

big = {"customer": "ada", "lines": [{"sku": "tv", "qty": 1, "unit_price_cents": 90000}]}
assert api.post_order(big)[0] == 402
assert len(repo.rows) == 1  # declined order was never saved

here = Path(__file__).parent
assert_dependency_rule(here, {
    "domain": {"ports", "application", "adapters"},
    "ports": {"application", "adapters"},
    "application": {"adapters"},
})
print("hexagonal OK")
