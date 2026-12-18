"""Bake vanilla 1.16.5 blockstates and face UVs for the standalone structure atlas.

Coordinates are in sixteenths of a block. The six face slots are south, east,
up, north, west, down. All resources come from the caller's open game JAR.
"""

from base64 import b64encode
import json
from struct import pack, unpack_from
import zlib

import numpy as np

from src.worldgen.rotator import parse_block_state


def _png_pixels(data):
    """Decode the first square frame of the JAR's non-interlaced 8-bit PNGs."""
    width, height, depth, color, _, _, interlace = unpack_from(">IIBBBBB", data, 16)
    channels = {0: 1, 2: 3, 3: 1, 4: 2, 6: 4}[color]
    if depth != 8 or interlace:
        raise ValueError("Atlas requires non-interlaced 8-bit block textures")
    chunks = {}
    offset = 8
    while offset < len(data):
        size, kind = unpack_from(">I4s", data, offset)
        chunks[kind] = chunks.get(kind, b"") + data[offset + 8:offset + 8 + size]
        offset += size + 12

    rowlen = width * channels
    height = min(height, width)
    src = zlib.decompress(chunks[b"IDAT"])
    raw = bytearray(height * rowlen)
    for y in range(height):
        start = y * (1 + rowlen)
        mode = src[start]
        for col in range(rowlen):
            idx = y * rowlen + col
            left = raw[idx-channels] if col >= channels else 0
            above = raw[idx-rowlen] if y else 0
            corner = raw[idx-rowlen-channels] if y and col >= channels else 0
            if mode == 4:  # Paeth predictor
                diffs = abs(above-corner), abs(left-corner), abs(left+above-2*corner)
                pred = (left, above, corner)[diffs.index(min(diffs))]
            else:
                pred = (0, left, above, (left + above) // 2)[mode]
            raw[idx] = (src[start+1+col] + pred) & 255
    pixels = np.frombuffer(raw, dtype=np.uint8).reshape(height, width, channels)
    if color == 6:
        return pixels
    out = np.full((height, width, 4), 255, dtype=np.uint8)
    if color == 3:
        palette = np.frombuffer(chunks[b"PLTE"], dtype=np.uint8).reshape(-1, 3)
        alpha = np.frombuffer(chunks.get(b"tRNS", b"").ljust(len(palette), b"\xff"), dtype=np.uint8)
        out[:, :, :3] = palette[pixels[:, :, 0]]
        out[:, :, 3] = alpha[pixels[:, :, 0]]
    else:
        out[:, :, :3] = pixels if color == 2 else pixels[:, :, :1]
        if color == 4:
            out[:, :, 3] = pixels[:, :, 1]
        elif b"tRNS" in chunks:
            transparent = np.frombuffer(chunks[b"tRNS"], dtype=">u2")
            out[np.all(pixels == transparent, axis=2), 3] = 0
    return out


def _encode(pixels):
    def chunk(kind, value):
        return pack(">I", len(value)) + kind + value + pack(">I", zlib.crc32(kind + value))

    h, w, _ = pixels.shape
    rows = b"".join(b"\0" + row.tobytes() for row in pixels)
    header = pack(">IIBBBBB", w, h, 8, 6, 0, 0, 0)
    data = (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", header) +
            chunk(b"IDAT", zlib.compress(rows)) + chunk(b"IEND", b""))
    return b64encode(data).decode("ascii")


class _Textures:
    """Use a separate key only when a face actually needs a new UV rectangle."""

    def __init__(self, jar):
        self.jar = jar
        self.source = {}
        self.encoded = {}

    def image(self, name):
        if name not in self.source:
            png = self.jar.read(f"assets/minecraft/textures/block/{name}.png")
            pixels = _png_pixels(png)
            if name == "grass_block_side":
                # The vanilla cube has a second coplanar layer of tinted foliage.
                overlay = self.image("grass_block_side_overlay")
                mask = overlay[:, :, 3] > 0
                pixels[mask, :3] = overlay[mask, :3] * (0.55, 0.83, 0.36)
            self.source[name] = pixels
        return self.source[name]

    def key(self, name, uv=(0, 0, 16, 16), turns=0):
        name = name.removeprefix("minecraft:").removeprefix("block/")
        turns %= 4
        u1, v1, u2, v2 = uv
        key = name
        if tuple(uv) != (0, 0, 16, 16) or turns:
            key += "@" + "_".join(f"{n:g}" for n in (*uv, turns))
        if key not in self.encoded:
            src = self.image(name)

            def indices(a, b, size):
                length = max(1, round(abs(b - a) * size / 16))
                coords = a + (np.arange(length) + .5) * (b-a) / length
                return np.clip((coords * size / 16).astype(int), 0, size-1)

            u = indices(u1, u2, src.shape[1])
            v = indices(v1, v2, src.shape[0])
            self.encoded[key] = _encode(np.rot90(src[np.ix_(v, u)], -turns))
        return key


_SIDES = ("south", "east", "up", "north", "west", "down")
_NORMALS = ((0, 0, 1), (1, 0, 0), (0, 1, 0), (0, 0, -1), (-1, 0, 0), (0, -1, 0))
# Texture axes viewed from outside each face.
_U = (1, 3, 1, 4, 0, 1)
_V = (5, 5, 0, 5, 5, 3)


def _rotate(pos, pitch, yaw, center=8):
    x, y, z = pos
    for _ in range(pitch):
        y, z = z, 2*center-y
    for _ in range(yaw):
        x, z = 2*center-z, x
    return x, y, z


def _rotated_box(bounds, pitch, yaw):
    a = _rotate(bounds[:3], pitch, yaw)
    b = _rotate(bounds[3:], pitch, yaw)
    axes = tuple(zip(a, b))
    return tuple(round(func(pair), 4) for func in (min, max) for pair in axes)


def _uv(face, bounds):
    x, y, z, xx, yy, zz = bounds
    return ((x, 16-yy, xx, 16-y), (16-zz, 16-yy, 16-z, 16-y),
            (x, z, xx, zz), (16-xx, 16-yy, 16-x, 16-y),
            (z, 16-yy, zz, 16-y), (x, 16-zz, xx, 16-z))[face]


def _rotation(face, pitch, yaw):
    def transformed(index):
        return _NORMALS.index(_rotate(_NORMALS[index], pitch, yaw, center=0))

    target = transformed(face)
    u, v = _U[target], _V[target]
    turns = (u, v, (u+3) % 6, (v+3) % 6).index(transformed(_U[face]))
    return target, turns


def _matches(condition, props):
    for key, value in condition.items():
        if key == "OR":
            ok = any(_matches(test, props) for test in value)
        elif key == "AND":
            ok = all(_matches(test, props) for test in value)
        else:
            ok = props.get(key) in value.split("|")
        if not ok:
            return False
    return True


def _models(definition, name, props):
    # Partial states in hand-built templates omit properties with vanilla defaults.
    wall = name.endswith("_wall")
    defaults = dict.fromkeys(("north", "east", "south", "west"), "none" if wall else "false")
    defaults.update(up="true" if wall else "false", axis="y", facing="north", type="bottom",
                    half="lower" if name.endswith("_door") else "bottom", hinge="left",
                    shape="north_south" if name.endswith("rail") else "straight",
                    open="false", powered="false", hanging="false", snowy="false",
                    lit="true" if name in ("campfire", "redstone_torch") else "false",
                    age="0", leaves="none", in_wall="false", attachment="floor",
                    face="wall", level="0", layers="1", moisture="0", stage="0")
    full = defaults | props
    if "variants" in definition:
        compatible = None
        for label, selection in definition["variants"].items():
            values = dict(pair.split("=") for pair in label.split(",") if pair)
            if _matches(values, full):
                yield selection
                return
            if compatible is None and all(k not in props or props[k] == v for k, v in values.items()):
                compatible = selection
        if compatible is not None:
            yield compatible
    for part in definition.get("multipart", []):
        if _matches(part.get("when", {}), full):
            yield part["apply"]


def _resource(name, textures):
    for _ in range(len(textures) + 1):
        if not name.startswith("#"):
            return name
        name = textures[name[1:]]
    raise ValueError("Circular texture alias in Minecraft model")


def _bars(props, tex):
    """Fold the iron bars' coplanar quads and end caps into at most two sections."""
    connected = {k for k in ("west", "east", "north", "south") if props.get(k) == "true"}
    post = tex.key("iron_bars", (7, 0, 9, 16))
    top = tex.key("iron_bars", (7, 7, 9, 9))
    if not connected:
        return [[7, 0, 7, 9, 16, 9, post, post, top, post, post, top]]
    sections = []
    if connected & {"west", "east"}:
        left, right = (0 if "west" in connected else 7), (16 if "east" in connected else 9)
        side = tex.key("iron_bars", (left, 0, right, 16))
        edge = tex.key("iron_bars", (left, 7, right, 9))
        sections.append([left, 0, 7, right, 16, 9, side, post, edge, side, post, edge])
    if connected & {"north", "south"}:
        back, front = (0 if "north" in connected else 7), (16 if "south" in connected else 9)
        side = tex.key("iron_bars", (front, 0, back, 16))
        edge = tex.key("iron_bars", (7, back, 9, front))
        sections.append([7, 0, back, 9, 16, front, post, side, edge, post, side, edge])
    return sections


def _special(name, props, tex):
    """Entity-rendered blocks and compact alternatives to layered cutout models."""
    def solid(bounds, block, uv=(0, 0, 16, 16)):
        yaw = ("south", "west", "north", "east").index(props.get("facing", "south"))
        return [*_rotated_box(bounds, 0, yaw), *([tex.key(block, uv)] * 6)]

    if name in {"air", "cave_air", "void_air", "structure_void"}:
        return []
    if name in {"water", "lava"}:
        level = int(props.get("level", 0))
        height = 16 if level >= 8 else round(16 * (8-level)/9, 2)
        return [solid((0, 0, 0, 16, height, 16), name + "_still")]
    if name.endswith("_bed"):
        wool = name.removesuffix("_bed") + "_wool"
        parts = [solid((0, 0, 0, 16, 3, 16), "oak_planks"),
                 solid((0, 3, 0, 16, 9, 16), wool)]
        if props.get("part") == "head":
            parts.append(solid((1, 9, 8, 15, 10, 15), "white_wool"))
        return parts
    if name.endswith("_wall_sign"):
        return [solid((0, 4, 0, 16, 13, 2), name.removesuffix("_wall_sign") + "_planks")]
    if name.endswith("_wall_banner"):
        return [solid((0, -13, 1, 16, 15, 2), name.removesuffix("_wall_banner") + "_wool"),
                solid((0, 15, 0, 16, 16, 2), "oak_planks")]
    if name == "chest":
        return [solid((1, 0, 1, 15, 9, 15), "oak_planks"),
                solid((1, 9, 1, 15, 10, 15), "dark_oak_planks"),
                solid((1, 10, 1, 15, 14, 15), "oak_planks"),
                solid((7, 7, 15, 9, 11, 16), "iron_block")]
    if name == "iron_bars":
        return _bars(props, tex)
    if name == "wall_torch":
        return [solid((7, 4, 0, 9, 9, 3), "torch", (7, 11, 9, 16)),
                solid((7, 9, 2, 9, 13, 5), "torch", (7, 6, 9, 11))]
    if name == "torch":
        return [solid((7, 0, 7, 9, 10, 9), "torch", (7, 6, 9, 16))]


def compile_materials(jar, states):
    """Return the material table in palette order and the referenced PNG payloads."""
    tex = _Textures(jar)
    files = {}

    def resource(path):
        path = path.removeprefix("minecraft:")
        if path not in files:
            files[path] = json.loads(jar.read(f"assets/minecraft/{path}.json"))
        return files[path]

    def model(path):
        layers = []
        while path and path != "builtin/entity":
            layer = resource("models/" + path.removeprefix("minecraft:"))
            layers.append(layer)
            path = layer.get("parent")
        textures = {}
        for layer in reversed(layers):
            textures.update(layer.get("textures", {}))
        elements = next((layer["elements"] for layer in layers if "elements" in layer), ())
        return elements, textures

    def blocks(name, props):
        special = _special(name, props, tex)
        if special is not None:
            return special
        cubes = {}
        for choice in _models(resource("blockstates/" + name), name, props):
            # A representative first choice keeps random and weighted variants stable.
            selected = choice[0] if isinstance(choice, list) else choice
            pitch, yaw = selected.get("x", 0)//90, selected.get("y", 0)//90
            elements, textures = model(selected["model"])
            for element in elements:
                bounds = (*element["from"], *element["to"])
                rotated = _rotated_box(bounds, pitch, yaw)
                # Crossed foliage planes are approximated by two thin axial boxes.
                lower, upper = list(rotated[:3]), list(rotated[3:])
                for i in range(3):
                    if lower[i] == upper[i]:
                        lower[i] -= .0625
                        upper[i] += .0625
                coords = (*lower, *upper)
                faces = cubes.setdefault(coords, [""] * 6)
                for side, info in element["faces"].items():
                    index = _SIDES.index(side)
                    destination, turns = _rotation(index, pitch, yaw)
                    if faces[destination]:
                        continue
                    raw = _resource(info["texture"], textures)
                    uv = info.get("uv", _uv(index, bounds))
                    if selected.get("uvlock") and (pitch or yaw):
                        uv, turns = _uv(destination, rotated), 0
                    faces[destination] = tex.key(raw, uv, turns + info.get("rotation", 0)//90)
        result = [[*pos, *faces] for pos, faces in cubes.items() if any(faces)]
        if name == "bell":
            result.extend([[4, 5, 4, 12, 13, 12, *([tex.key("gold_block")]*6)],
                           [3, 4, 3, 13, 6, 13, *([tex.key("gold_block")]*6)]])
        if not result:
            raise ValueError(f"No geometry for {name}: {props}")
        return result

    materials = []
    for state in states:
        block, props = parse_block_state(state)
        name = block.removeprefix("minecraft:")
        materials.append(dict(name=state.removeprefix("minecraft:"), boxes=blocks(name, props)))
    return materials, tex.encoded
