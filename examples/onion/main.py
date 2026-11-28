import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parents[1]))
from archcheck import assert_dependency_rule

from application_services import OrderApplicationService
from domain_model import Line
from domain_services import DiscountPolicy
from infrastructure import InMemoryOrderRepository

service = OrderApplicationService(InMemoryOrderRepository(), DiscountPolicy())
big = service.place_order("ada", [Line("tv", 1, 20_000)])
small = service.place_order("bob", [Line("pen", 2, 150)])
assert (big.total_cents, small.total_cents) == (18_000, 300)

# Dependencies point INWARD only: ring 4 -> 3 -> 2 -> 1
assert_dependency_rule(Path(__file__).parent, {
    "domain_model": {"domain_services", "application_services", "infrastructure"},
    "domain_services": {"application_services", "infrastructure"},
    "application_services": {"infrastructure"},
})
print("onion OK")
