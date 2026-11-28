"""A second slice. It shares NOTHING with place_order except the db module."""
from dataclasses import dataclass

import db


@dataclass
class Request:
    order_id: int


def handle(req: Request) -> dict:
    order = db.orders[req.order_id]
    if order["status"] != "NEW":
        raise ValueError("only NEW orders can be cancelled")
    order["status"] = "CANCELLED"
    return {"id": req.order_id, "status": order["status"]}
