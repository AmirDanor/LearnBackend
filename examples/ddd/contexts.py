"""BOUNDED CONTEXTS: the word "Customer" means different things in different parts of the business.

Don't build one giant Customer class. Build one per context, and translate at the border
with an ANTI-CORRUPTION LAYER so one model's quirks don't leak into the other.
"""
from dataclasses import dataclass


# ---- Sales context: cares about credit and discounts
@dataclass
class SalesCustomer:
    id: str
    credit_limit_cents: int
    loyalty_tier: str


# ---- Shipping context: cares about where to deliver
@dataclass
class Recipient:
    customer_id: str
    address: str
    phone: str


# ---- Anti-corruption layer: Shipping's view of a legacy/CRM record
def recipient_from_crm(record: dict) -> Recipient:
    """The CRM stores 'addr_1/addr_2/city' and 'tel'. Shipping's model stays clean."""
    address = ", ".join(p for p in (record["addr_1"], record.get("addr_2"), record["city"]) if p)
    return Recipient(customer_id=str(record["cust_no"]), address=address, phone=record["tel"])
