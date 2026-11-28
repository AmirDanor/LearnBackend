from contexts import recipient_from_crm
from money import Money
from order import DomainError, Order, OrderPlaced

order = Order("o-1")
order.add_line("book", 2, Money(1500))
order.add_line("pen", 1, Money(200))
order.place()
assert order.total == Money(3200)                       # value objects compare by value
assert order.pull_events() == [OrderPlaced("o-1", Money(3200))]

for bad in (lambda: order.add_line("x", 1, Money(1)),   # invariant: not after placing
            lambda: Order("o-2").place()):              # invariant: not empty
    try:
        bad()
        raise SystemExit("invariant was bypassed!")
    except DomainError:
        pass

r = recipient_from_crm({"cust_no": 7, "addr_1": "1 Main St", "addr_2": None, "city": "Haifa", "tel": "050"})
assert r.address == "1 Main St, Haifa"
print("ddd OK")
