"""CIRCLE 3 - Interface adapters: convert between the web/DB world and the use-case world."""
from entities import Order
from use_cases import PlaceOrderInput, PlaceOrderInteractor, PlaceOrderOutput


class OrderController:
    """Raw request -> use-case input DTO."""

    def __init__(self, interactor: PlaceOrderInteractor) -> None:
        self._interactor = interactor

    def post(self, body: dict) -> None:
        self._interactor.execute(PlaceOrderInput(body["customer"], int(body["total_cents"])))


class JsonPresenter:
    """Use-case output DTO -> view model (here: status code + JSON body)."""

    def __init__(self) -> None:
        self.response: tuple[int, dict] | None = None

    def present(self, output: PlaceOrderOutput) -> None:
        self.response = (201, {"id": output.order_id, "total": f"{output.total_cents / 100:.2f}"})

    def present_error(self, message: str) -> None:
        self.response = (422, {"error": message})


class InMemoryOrderGateway:
    def __init__(self) -> None:
        self.rows: dict[int, Order] = {}

    def save(self, order: Order) -> Order:
        order.id = len(self.rows) + 1
        self.rows[order.id] = order
        return order
