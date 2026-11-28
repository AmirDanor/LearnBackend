"""PLUGIN REGISTRY: add a feature by adding a file with a decorator. No central if/elif to edit.

This is the Open/Closed principle in practice: open for extension, closed for modification.
"""
from collections.abc import Callable

_handlers: dict[str, Callable[[dict], dict]] = {}


def command(name: str):
    def register(fn: Callable[[dict], dict]) -> Callable[[dict], dict]:
        if name in _handlers:
            raise ValueError(f"duplicate command {name!r}")
        _handlers[name] = fn
        return fn

    return register


def dispatch(name: str, payload: dict) -> dict:
    if name not in _handlers:
        raise KeyError(f"unknown command {name!r}; known: {sorted(_handlers)}")
    return _handlers[name](payload)


def known() -> list[str]:
    return sorted(_handlers)
