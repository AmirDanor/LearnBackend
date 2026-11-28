"""A mediator in 6 lines: dispatch by request type. Adding a feature = adding a file + one line here."""
from features import cancel_order, place_order

HANDLERS = {
    place_order.Request: place_order.handle,
    cancel_order.Request: cancel_order.handle,
}


def send(request):
    return HANDLERS[type(request)](request)


oid = send(place_order.Request("ada", 1000))["id"]
assert send(cancel_order.Request(oid)) == {"id": oid, "status": "CANCELLED"}
print("vertical slice OK")
