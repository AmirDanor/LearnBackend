"""One feature = request + validation + logic + data access, in ONE file."""
from dataclasses import dataclass

import db


@dataclass
class Request:
    customer: str
    total_cents: int


def handle(req: Request) -> dict:
    if req.total_cents <= 0:
        raise ValueError("total must be positive")
    order_id = len(db.orders) + 1
    db.orders[order_id] = {"customer": req.customer, "total_cents": req.total_cents, "status": "NEW"}
    return {"id": order_id}
