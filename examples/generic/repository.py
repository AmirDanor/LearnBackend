"""GENERIC = write the pattern once, reuse it for every entity.

Repository[T] works for Order, Customer, Product... without copy-paste.
Adding a new entity = a dataclass. Adding a new storage = one new class.
"""
from dataclasses import dataclass
from typing import Generic, Protocol, TypeVar


class HasId(Protocol):
    id: int | None


T = TypeVar("T", bound=HasId)


class Repository(Protocol[T]):
    def add(self, item: T) -> T: ...
    def get(self, id: int) -> T | None: ...
    def list(self) -> list[T]: ...


class InMemoryRepository(Generic[T]):
    def __init__(self) -> None:
        self._items: dict[int, T] = {}

    def add(self, item: T) -> T:
        item.id = item.id or len(self._items) + 1
        self._items[item.id] = item
        return item

    def get(self, id: int) -> T | None:
        return self._items.get(id)

    def list(self) -> list[T]:
        return list(self._items.values())


@dataclass
class Customer:
    name: str
    id: int | None = None


@dataclass
class Product:
    sku: str
    id: int | None = None
