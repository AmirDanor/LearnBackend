"""CIRCLE 4 - Frameworks & drivers: here, just the composition root (a real app: FastAPI, DB driver...)."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parents[1]))
from archcheck import assert_dependency_rule

from interface_adapters import InMemoryOrderGateway, JsonPresenter, OrderController
from use_cases import PlaceOrderInteractor

presenter = JsonPresenter()
controller = OrderController(PlaceOrderInteractor(InMemoryOrderGateway(), presenter))

controller.post({"customer": "ada", "total_cents": 4250})
assert presenter.response == (201, {"id": 1, "total": "42.50"}), presenter.response

controller.post({"customer": "ada", "total_cents": 0})
assert presenter.response[0] == 422

assert_dependency_rule(Path(__file__).parent, {
    "entities": {"use_cases", "interface_adapters"},
    "use_cases": {"interface_adapters"},
})
print("clean OK")
