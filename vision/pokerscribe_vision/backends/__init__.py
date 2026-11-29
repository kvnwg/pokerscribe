"""Backends by name. Each is imported only when asked for, so a backend's dependencies (the
app's readers, OpenCV, an OCR engine) are needed only by those who use it."""
from __future__ import annotations

import importlib
from typing import Callable, Dict, List

_REGISTRY: Dict[str, str] = {
    "classic": "pokerscribe_vision.backends.classic:ClassicBackend",
    "mock": "pokerscribe_vision.backends.mock:MockBackend",
    "vlm": "pokerscribe_vision.backends.vlm:VlmBackend",
}


def register(name: str, target: str) -> None:
    """Make a backend available by name: `target` is "module:Class"."""
    _REGISTRY[name] = target


def names() -> List[str]:
    return sorted(_REGISTRY)


def load(name: str) -> Callable:
    try:
        target = _REGISTRY[name]
    except KeyError:
        raise ValueError(f"unknown backend {name!r}; known: {', '.join(names())}") from None
    module, _, attr = target.partition(":")
    return getattr(importlib.import_module(module), attr)


def create(name: str, **kwargs):
    return load(name)(**kwargs)
