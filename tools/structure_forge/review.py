"""Generate a local orthographic model comparison page. No game client or server required."""

import base64
import json
from pathlib import Path
from zipfile import ZipFile

from src.config import DEFAULT_JAR, DEFAULT_OUTPUT
from src.worldgen.rotator import read_template, rotated_blocks
from .catalog import models
from .priority import models as first_wave


def _texture(jar, block, top):
    name = block.split("[")[0]
    # Some blocks use a multipart blockstate or an entity renderer.
    fallback = {
        "stone_brick_wall": "stone_bricks", "prismarine_wall": "prismarine",
        "bell": "gold_block", "campfire": "campfire_log_lit", "glass_pane": "glass",
        "wheat": "wheat_stage7", "potted_poppy": "poppy", "bamboo": "bamboo_stalk",
        "rose_bush": "rose_bush_top" if "half=upper" in block else "rose_bush_bottom",
    }
    if name in fallback:
        return fallback[name]
    candidates = [name, name + "_post", name + "_inventory"]
    if name.endswith("_door"):
        candidates.insert(0, name + ("_top" if "half=upper" in block else "_bottom"))
    if name == "water":
        return "water_still"
    if name == "grass_block":
        return "grass_block_top" if top else "grass_block_side"
    for model in candidates:
        try:
            textures = json.loads(jar.read(f"assets/minecraft/models/block/{model}.json")).get("textures", {})
        except KeyError:
            continue
        for key in (("top", "end") if top else ("side", "front")) + ("all", "texture", "particle", "bottom", "cross"):
            value = textures.get(key, "")
            if value and not value.startswith("#"):
                return value.split("/")[-1]
    return name


def review():
    selected = {m.path for m in first_wave()}
    palette, groups, textures = {}, {}, {}
    candidates = {r["template_id"]: r for r in json.loads((DEFAULT_OUTPUT / "worldgen_templates.json").read_bytes())}
    for m in models():
        tid = "mcvln:" + m.path[:-4]
        row = candidates.get(tid)
        family = row["name_en"] if row else m.subcategory.replace("_", " ")
        if m.subcategory == "bus_stop":
            family = "bus stop"
        if m.slug.endswith("_flower_bed_extra"):
            family = "flower bed"
        phase = 1 if m.path in selected else 3 if m.category in ("road_structure", "nature") else 2
        raw = bytearray()
        root = read_template(DEFAULT_OUTPUT / "structures/mcvln" / m.path)
        for pos, state, _ in rotated_blocks(root, 0, 0):
            if state == "minecraft:air":
                continue
            i = palette.setdefault(state.removeprefix("minecraft:"), len(palette))
            raw.extend((*pos, i & 255, i >> 8))
        groups.setdefault((phase, family), []).append(dict(
            id=tid, style=m.style, size=m.size, ground=m.ground, x=m.entry_x if m.entry_x is not None else m.size[0]//2,
            tier=row["worldgen_tier"] if row else "inline", data=base64.b64encode(raw).decode()))
    materials = []
    with ZipFile(DEFAULT_JAR) as jar:
        for block in palette:
            pair = [_texture(jar, block, top) for top in (False, True)]
            for key in pair:
                if key in textures:
                    continue
                try:
                    png = jar.read(f"assets/minecraft/textures/block/{key}.png")
                except KeyError:
                    continue
                textures[key] = base64.b64encode(png).decode()
            materials.append([block, *pair])
    page = Path(__file__).with_name("review.html").read_text(encoding="utf-8")
    data = dict(materials=materials, textures=textures, groups=[
        dict(phase=p, name=n, items=v) for (p, n), v in groups.items()])
    dest = DEFAULT_OUTPUT / "review" / "structures.html"
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_text(page.replace("/* DATA */", json.dumps(data, separators=(",", ":"))), encoding="utf-8")
    return dest


if __name__ == "__main__":
    print(review())
