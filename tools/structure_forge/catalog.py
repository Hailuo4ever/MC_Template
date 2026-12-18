"""Catalogue order is stable and starts with the 20 priority families."""

from . import buildings, priority, streets


def models():
    seen = set()
    for collection in (priority, buildings, streets):
        for model in collection.models():
            if model.path in seen:
                raise ValueError(f"duplicate model: {model.path}")
            seen.add(model.path)
            yield model
