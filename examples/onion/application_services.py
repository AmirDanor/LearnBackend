"""RING 3: application services. Use-case orchestration."""
from domain_model import Line, Order, OrderRepository
from domain_services import DiscountPolicy


class OrderApplicationService:
    def __init__(self, repo: OrderRepository, discounts: DiscountPolicy) -> None:
        self._repo, self._discounts = repo, discounts

    def place_order(self, customer: str, lines: list[Line]) -> Order:
        order = Order(customer=customer, lines=lines)
        self._discounts.apply(order)
        return self._repo.save(order)
