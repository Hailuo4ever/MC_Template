"""Canonical single-palette export, also for re-importing a model edited in BuilderMCP."""

import argparse
import gzip
from collections import deque
from functools import lru_cache
from io import BytesIO
from pathlib import Path

from nbtlib import Compound, File, Int, List, String

from src.worldgen.block_registry import blocks_motion
from src.worldgen.rotator import format_block_state, parse_block_state, read_template
from .primitives import Canvas, Model, state


_DIRECTIONS = {"north": (0, -1), "east": (1, 0), "south": (0, 1), "west": (-1, 0)}

# MOTION_BLOCKING includes fluids and partial shapes. None of these provide
# a full side for a horizontal connection in the 1.16.5 structure library.
_PARTIAL = {
    "water", "lava", "bubble_column", "kelp", "kelp_plant", "seagrass", "tall_seagrass",
    "bamboo", "cactus", "anvil", "chipped_anvil", "damaged_anvil", "bell", "brewing_stand",
    "cake", "campfire", "soul_campfire", "cauldron", "chain", "chest", "trapped_chest",
    "ender_chest", "composter", "conduit", "daylight_detector", "dragon_egg", "enchanting_table",
    "end_portal_frame", "farmland", "grass_path", "grindstone", "honey_block", "hopper",
    "lantern", "soul_lantern", "lectern", "moving_piston", "piston_head", "soul_sand",
    "stonecutter", "turtle_egg",
}
_PARTIAL_SUFFIXES = ("_stairs", "_slab", "_door", "_trapdoor", "_bed", "_sign", "_banner",
                     "_pressure_plate", "_leaves", "_coral", "_coral_fan", "_coral_wall_fan")


@lru_cache(maxsize=1024)
def _connection_kind(name):
    if name.endswith("_fence"):
        return "nether" if name == "nether_brick_fence" else "wood"
    if name in ("iron_bars", "glass_pane") or name.endswith("_stained_glass_pane"):
        return "pane"
    if name.endswith("_wall"):
        return "wall"
    return None


def _connects(kind, direction, neighbor):
    name = neighbor.partition("[")[0]
    other = _connection_kind(name)
    if other:
        return kind == other or {kind, other} == {"pane", "wall"}
    if name.endswith("_fence_gate"):
        _, props = parse_block_state(state(neighbor))
        # The gate spans the axis perpendicular to its facing.
        spans_east_west = props.get("facing", "north") in ("north", "south")
        return kind != "pane" and spans_east_west == (direction in ("east", "west"))
    return (name not in _PARTIAL and not name.endswith(_PARTIAL_SUFFIXES)
            and blocks_motion("minecraft:" + name, {}))


def _connections(c):
    # Full Anvil chunks do not get a placement pass. Resolve neighbors while
    # the eventual jigsaw final states are still ordinary blocks on the canvas.
    for (x, y, z), block in c.blocks.items():
        kind = _connection_kind(block.partition("[")[0])
        if not kind:
            continue
        name, props = parse_block_state(state(block))
        on, off = ("low", "none") if kind == "wall" else ("true", "false")
        for side, (dx, dz) in _DIRECTIONS.items():
            if props.get(side) in ("true", "tall"):
                continue
            neighbor = c.blocks.get((x + dx, y, z + dz), "air")
            props[side] = on if _connects(kind, side, neighbor) else off
        if kind == "wall":
            sides = {side for side in _DIRECTIONS if props[side] != "none"}
            straight = sides in ({"north", "south"}, {"east", "west"})
            above = c.blocks.get((x, y + 1, z), "air").partition("[")[0]
            clear = above in {"air", "cave_air", "void_air", "structure_void"}
            props["up"] = "false" if straight and clear else "true"
        c.set(x, y, z, format_block_state(name, props))


_BLOCK_ENTITIES = {
    "bell", "barrel", "furnace", "blast_furnace", "smoker", "campfire", "soul_campfire",
    "brewing_stand", "daylight_detector", "lectern", "chest", "trapped_chest", "ender_chest",
    "hopper", "dispenser", "dropper", "jukebox", "beacon", "beehive", "conduit",
    "enchanting_table", "end_portal", "end_gateway", "shulker_box",
}


def _entity_id(name):
    block = name.removeprefix("minecraft:")
    if block in _BLOCK_ENTITIES:
        return name
    # Variants sharing one block entity type need its registered ID.
    for suffix, entity in (("_sign", "sign"), ("_banner", "banner"), ("_bed", "bed"),
                           ("_shulker_box", "shulker_box"), ("_head", "skull"), ("_skull", "skull")):
        if block.endswith(suffix) and block != "piston_head":
            return "minecraft:" + entity
    return {"bee_nest": "minecraft:beehive", "spawner": "minecraft:mob_spawner",
            "moving_piston": "minecraft:piston"}.get(block)


def _interior(c):
    # The roof and a floor also delimit rooms with an open shopfront.
    # Only clear above a recorded floor, never dig below overhanging eaves.
    if not c.model.prop:
        for x in range(c.sx):
            for z in range(c.sz):
                floor = c.ground - 1
                if c.blocks.get((x, floor, z), "air") == "air":
                    continue
                ceiling = max((y for y in range(c.ground, c.sy)
                               if c.blocks.get((x, y, z), "air") != "air"), default=floor)
                for y in range(c.ground, ceiling):
                    c.blocks.setdefault((x, y, z), "air")
    # Flood from the outdoor rim on each storey. Closed doors delimit the room.
    # Leave exterior voids alone, including setback corners below ground level.
    for y in range(c.sy):
        gaps = {(x, z) for x in range(c.sx) for z in range(c.sz)
                if c.blocks.get((x, y, z), "air") == "air"}
        border = deque((x, z) for x, z in gaps if x in (0, c.sx-1) or z in (0, c.sz-1))
        while border:
            pos = border.popleft()
            if pos not in gaps:
                continue
            gaps.remove(pos)
            x, z = pos
            border.extend(((x-1, z), (x+1, z), (x, z-1), (x, z+1)))
        for x, z in gaps:
            c.set(x, y, z, "air")


def _ports(c):
    x, y, z = c.entry_x, c.ground, c.sz - 1
    if c.model.prop:
        yield (x, y, c.sz // 2), "down_south", "bottom"
    elif c.model.inline:
        kind = c.model.subcategory
        yield (x, y, z), "south_up", "road"
        yield (x, y + (4 if kind == "inline_steps_ramp" else 0), 0), "north_up", "road"
        if kind in ("inline_roundabout", "inline_interchange"):
            h = y + (6 if kind == "inline_interchange" else 0)
            yield (0, h, c.sz // 2), "west_up", "road"
            yield (c.sx - 1, h, c.sz // 2), "east_up", "road"
    else:
        # The connector occupies the player's feet layer, not the floor.
        if not y:
            raise ValueError(f"{c.model.path}: entrance requires a floor")
        c.set(x, y-1, z, "stone_bricks")
        c.set(x, y, z, "air")
        c.set(x, y+1, z, "air")
        for dy in (0, 1):
            c.blocks.setdefault((x, y+dy, z-1), "air")
        if "_door[" in c.blocks.get((x, y, z-2), ""):
            c.set(x, y-1, z-1, "stone_bricks")
            c.set(x, y, z-1, "air")
            c.set(x, y+1, z-1, "air")
        yield (x, y, z), "south_up", "building_entrance"


def _compound(**fields):
    return Compound({k: String(v) for k, v in fields.items()})


def normalize(c: Canvas) -> bytes:
    """Preserve the block under a bottom connector and discard editor metadata."""
    ports = list(_ports(c))
    _interior(c)
    _connections(c)
    anchors = {}
    blocks = c.blocks.copy()
    for pos, orientation, name in ports:
        if not all(0 <= i < n for i, n in zip(pos, c.model.size)):
            raise ValueError(f"{c.model.path}: anchor outside model: {pos}")
        anchors[pos] = _compound(id="minecraft:jigsaw", name="minecraft:" + name,
                                 target="minecraft:empty", pool="minecraft:empty",
                                 final_state=state(c.blocks.get(pos, "air")))
        blocks[pos] = f"minecraft:jigsaw[orientation={orientation}]"
    palette, indices, rows = List[Compound](), {}, List[Compound]()
    entity_ids = {}
    for pos in sorted(blocks, key=lambda p: (p[1], p[2], p[0])):
        value = blocks[pos] if pos in anchors else state(blocks[pos])
        if value not in indices:
            name, props = parse_block_state(value)
            tag = _compound(Name=name)
            if props:
                tag["Properties"] = _compound(**props)
            indices[value] = len(palette)
            palette.append(tag)
            entity_id = _entity_id(name)
            if entity_id:
                entity_ids[value] = entity_id
        row = Compound(pos=List[Int](pos), state=Int(indices[value]))
        if pos in anchors:
            row["nbt"] = anchors[pos]
        elif value in entity_ids:
            row["nbt"] = Compound(id=String(entity_ids[value]))
        rows.append(row)
    root = File(dict(DataVersion=Int(2586), size=List[Int](c.model.size), palette=palette,
                     blocks=rows, entities=List[Compound]()))
    stream = BytesIO()
    root.write(stream)
    data = bytearray(gzip.compress(stream.getvalue(), mtime=0))
    data[9] = 255  # Normalize the OS byte on Python versions delegating mtime=0 to zlib.
    return bytes(data)


def from_editor(model: Model, source: Path) -> Canvas:
    root = read_template(source)
    if int(root.get("DataVersion", -1)) != 2586 or tuple(root["size"]) != model.size:
        raise ValueError(f"{source}: expected Java 1.16.5 and size {model.size}")
    c = Canvas(model)
    for row in root["blocks"]:
        tag = root["palette"][int(row["state"])]
        name = str(tag["Name"])
        if name == "minecraft:structure_void":
            continue
        if name == "minecraft:jigsaw":
            block = str(row["nbt"]["final_state"])
        else:
            # Ignore editor block entities (including any loot data). normalize
            # reconstructs the minimal tag from the final block state.
            block = format_block_state(name, tag.get("Properties", {}))
        c.set(*map(int, row["pos"]), block)
    return c


if __name__ == "__main__":
    from .catalog import models

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("target", type=Path, help="catalog path ending in <category>/<subcategory>/<style>_<slug>.nbt")
    args = parser.parse_args()
    match = next((m for m in models() if args.target.as_posix().endswith(m.path)), None)
    if match is None:
        parser.error("unknown model path")
    args.target.write_bytes(normalize(from_editor(match, args.source)))
