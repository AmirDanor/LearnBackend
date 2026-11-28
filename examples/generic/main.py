from registry import command, dispatch, known
from repository import Customer, InMemoryRepository, Product

customers: InMemoryRepository[Customer] = InMemoryRepository()
products: InMemoryRepository[Product] = InMemoryRepository()
customers.add(Customer("ada"))
products.add(Product("book"))
assert customers.get(1).name == "ada" and products.list()[0].sku == "book"  # same class, two entities


# A "new feature" is just this block. Nothing else in the codebase changes.
@command("greet")
def greet(payload: dict) -> dict:
    return {"message": f"hello {payload['name']}"}


assert dispatch("greet", {"name": "ada"}) == {"message": "hello ada"}
assert known() == ["greet"]
print("generic OK")
