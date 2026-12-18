"""Build the stand-alone illustrated catalogue from the actual published NBT files."""

import base64
import json
from pathlib import Path
from zipfile import ZipFile

from src.classifier import _references
from src.config import DEFAULT_JAR, DEFAULT_OUTPUT
from src.worldgen.rotator import read_template, rotated_blocks
from .catalog import models

HERE = Path(__file__).parent
CATEGORIES = {
    "agriculture": "农业建筑", "landmark": "地标与塔楼", "chinese": "中式建筑",
    "education": "教育建筑", "public": "公共建筑", "commercial": "商业建筑",
    "transport": "交通设施", "sports": "体育场地", "industrial": "工业建筑",
    "residential": "居住建筑", "entertainment": "娱乐与旅宿", "cultural": "文化场馆",
    "prop": "街景小件", "nature": "自然景观", "road_structure": "道路与桥梁",
    "village": "原版村庄", "igloo": "原版雪屋", "pillager_outpost": "原版前哨站",
}
STYLES = {"plains": "平原", "taiga": "针叶林", "desert": "沙漠", "savanna": "热带草原", "snowy": "雪地"}
TIERS = {"prop": "街景装饰", "core_building": "主体建筑", "special_landmark": "特殊地标",
         "inline": "路网预留", "abandoned_building": "废弃建筑"}


def _json(path):
    return json.loads(path.read_bytes())


def _name_en(record):
    ref = record.get("building_ref", "").removeprefix("the ")
    if not ref:
        ref = record["name_en"]
    return ref[0].upper() + ref[1:]


def entries():
    full = {r["template_id"]: r for r in _json(DEFAULT_OUTPUT / "templates.json")}
    pool = {r["template_id"]: r for r in _json(DEFAULT_OUTPUT / "worldgen_templates.json")}
    names = {**_json(HERE / "names_zh.json"), **_json(HERE / "vanilla_zh.json")}
    order = ["mcvln:" + m.path[:-4] for m in models()]
    order.extend(k for k in names if k.startswith("minecraft:"))
    if len(set(order)) != len(order) or set(order) != set(full):
        raise ValueError(f"catalogue and templates.json differ: {set(order) ^ set(full)}")
    palette = {}
    items = []
    for tid in order:
        row = pool.get(tid, full[tid])
        if tid not in pool:
            row = {**row, **_references(row)}
        ground = row.get("placement_ground_y")
        if ground is None:
            ground = next(j["pos"][1] for j in row["jigsaws"] if j["orientation"] == "south_up")
        entrance = next((e for role in ("street_entrance", "street_connection", "exterior_candidate")
                         for e in row["entrances"] if e["role"] == role and e["outdoor_facing"]), None)
        direction = entrance["outdoor_facing"] if entrance else "south"
        root = read_template(DEFAULT_OUTPUT / row["structure_path"])
        data = bytearray()
        for pos, state, _ in rotated_blocks(root, 0, 0):
            if state == "minecraft:air":
                continue
            key = palette.setdefault(state, len(palette))
            data.extend((*pos, key & 255, key >> 8))
        if not data:
            raise ValueError(f"{tid} has no visible blocks")
        items.append(dict(id=tid, zh=names[tid], en=_name_en(row), family=row.get("name_en", ""),
                          cat=CATEGORIES[row["category"]], style=STYLES.get(row["style"], "通用"),
                          tier=TIERS[row.get("worldgen_tier", "inline")], size=row["size"],
                          y=ground, face=("south", "east", "north", "west").index(direction),
                          entry=entrance["pos"] if entrance else None,
                          data=base64.b64encode(data).decode("ascii")))
    return items, list(palette)


def build():
    from .atlas_materials import compile_materials

    items, states = entries()
    with ZipFile(DEFAULT_JAR) as jar:
        materials, textures = compile_materials(jar, states)
        cn = json.loads(jar.read("minecraft/lang/zh_cn.json"))
    if len(materials) != len(states):
        raise ValueError("missing block models")
    for material in materials:
        block = material["name"].partition("[")[0]
        material["zh"] = cn.get("block.minecraft." + block, block.replace("_", " "))
        if not material["boxes"]:
            raise ValueError(f"empty model: {block}")
    data = dict(items=items, materials=materials, textures=textures)
    template = (HERE / "atlas.html").read_text(encoding="utf-8")
    payload = json.dumps(data, ensure_ascii=False, separators=(",", ":")).replace("<", r"\u003c")
    page = template.replace("/* ATLAS */", payload).replace("/* RENDERER */",
                                                           (HERE / "atlas.js").read_text(encoding="utf-8"))
    out = DEFAULT_OUTPUT / "review" / "MC-VLN_结构总清单.html"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(page, encoding="utf-8", newline="\n")
    print(f"{len(items)} structures, {len(materials)} block states, {len(textures)} textures, {out}")


if __name__ == "__main__":
    build()
