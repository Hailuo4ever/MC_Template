"""Small street furnishings, self-contained parks and transportation exhibits."""

from functools import partial

from .primitives import Model
from . import streets_nature, streets_props, streets_roads


def models():
    for module in (streets_props, streets_roads, streets_nature):
        for category, family, name, ground, style, first, second in module.CATALOG:
            for i, (detail, size) in enumerate((first, second)):
                draw = partial(getattr(module, name), alt=bool(i))
                yield Model(category, family, style if i else "plains", f"{detail}_{name}",
                            size, ground, draw, prop=(category == "prop"))
