"""Run with python -m tools.structure_forge.build_all from the repository root."""

import argparse
from pathlib import Path

from src.config import DEFAULT_CUSTOM_STRUCTURES
from .catalog import models
from .normalize_nbt import normalize
from .primitives import Canvas


def generate(model):
    canvas = Canvas(model)
    model.draw(canvas)
    if not canvas.blocks:
        raise ValueError(f"empty structure: {model.path}")
    return normalize(canvas)


def build_all(directory=DEFAULT_CUSTOM_STRUCTURES, family=None):
    root = directory / "data/mcvln/structures"
    # Finish modelling before replacing any source files. Leave hand-edited extras alone.
    outputs = {root / m.path: generate(m) for m in models() if not family or m.subcategory == family}
    if not outputs:
        raise ValueError(f"unknown family: {family}")
    for path, data in outputs.items():
        if not path.exists() or path.read_bytes() != data:
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(data)
    return len(outputs)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--custom-dir", type=Path, default=DEFAULT_CUSTOM_STRUCTURES)
    parser.add_argument("--family", help="regenerate a single subcategory")
    args = parser.parse_args()
    count = build_all(args.custom_dir, args.family)
    print(f"{count} models in {args.custom_dir}")
