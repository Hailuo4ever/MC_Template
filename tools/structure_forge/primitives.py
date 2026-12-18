"""Shape primitives in local XYZ coordinates. South (+Z) faces the street."""

from dataclasses import dataclass
from functools import lru_cache
from typing import Callable

from src.worldgen.block_registry import blocks_motion
from src.worldgen.rotator import parse_block_state, format_block_state, FORBIDDEN


@dataclass(frozen=True)
class Model:
    category: str
    subcategory: str
    style: str
    slug: str
    size: tuple[int, int, int]
    ground: int
    draw: Callable[["Canvas"], None]
    entry_x: int | None = None
    prop: bool = False

    @property
    def path(self):
        return f"{self.category}/{self.subcategory}/{self.style}_{self.slug}.nbt"

    @property
    def inline(self):
        return self.category == "road_structure" and self.subcategory.startswith("inline_")


@lru_cache(maxsize=2048)
def state(block: str) -> str:
    name, props = parse_block_state(block if ":" in block else "minecraft:" + block)
    if name in FORBIDDEN or name in {"minecraft:command_block", "minecraft:barrier",
                                     "minecraft:chain_command_block", "minecraft:repeating_command_block"}:
        raise ValueError(f"Reserved block: {name}")
    blocks_motion(name, props)
    return format_block_state(name, props)


class Canvas:
    def __init__(self, model: Model):
        self.model = model
        self.sx, self.sy, self.sz = model.size
        self.ground = model.ground
        self.entry_x = self.sx // 2 if model.entry_x is None else model.entry_x
        if not (1 <= min(model.size) <= max(model.size) <= 48 and
                0 <= self.ground <= min(self.sy - 1, 3) and 0 <= self.entry_x < self.sx):
            raise ValueError(f"{model.path}: invalid dimensions or anchor")
        self.blocks: dict[tuple[int, int, int], str] = {}

    def set(self, x, y, z, block):
        if not (0 <= x < self.sx and 0 <= y < self.sy and 0 <= z < self.sz):
            raise ValueError(f"{self.model.path}: {(x, y, z)} outside {self.model.size} ({block})")
        self.blocks[x, y, z] = state(block).removeprefix("minecraft:")

    def fill(self, x1, y1, z1, x2, y2, z2, block):
        for y in range(min(y1, y2), max(y1, y2) + 1):
            for z in range(min(z1, z2), max(z1, z2) + 1):
                for x in range(min(x1, x2), max(x1, x2) + 1):
                    self.set(x, y, z, block)

    def walls(self, x1, y1, z1, x2, y2, z2, block):
        for x in (x1, x2):
            self.fill(x, y1, z1, x, y2, z2, block)
        for z in (z1, z2):
            self.fill(x1, y1, z, x2, y2, z, block)

    def line(self, x1, y1, z1, x2, y2, z2, block):
        steps = max(abs(x2 - x1), abs(y2 - y1), abs(z2 - z1), 1)
        for i in range(steps + 1):
            self.set(round(x1 + (x2 - x1) * i / steps), round(y1 + (y2 - y1) * i / steps),
                     round(z1 + (z2 - z1) * i / steps), block)

    def disc(self, x, y, z, r, block, hollow=False):
        for dx in range(-r, r + 1):
            for dz in range(-r, r + 1):
                d2 = dx * dx + dz * dz
                if d2 < (r + .5) ** 2 and (not hollow or r == 0 or d2 >= (r - .5) ** 2):
                    self.set(x + dx, y, z + dz, block)

    def door(self, x, y, z, material="oak"):
        for dy, half in enumerate(("lower", "upper")):
            self.set(x, y + dy, z, f"{material}_door[facing=south,half={half},hinge=left,open=false,powered=false]")
