"""Phase two street frontages and civic buildings, including the paired catalogue."""

from functools import partial

from .primitives import Model
from .buildings_parts import (
    BARS_X, BEAM, BLUE, BRICK, DARK, GLASS, GOLD, GREEN, IRON, LEAVES, LIGHT,
    RED, STONE, TILE, WHITE, WOOD, brace, car, dome, glyph, pillar, portal, portico,
    roof, room, tree, umbrella,
)
from .buildings_sites import sites


def campus(c, kind, alt):
    x, f, e = c.sx//2, c.sz-6, c.sx-2
    if kind == "kindergarten":
        room(c, 2, 2, e-1, f, 1, "yellow_concrete", "orange_concrete")
        for cx, color in ((4, "light_blue_concrete"), (e-3, "pink_concrete")):
            if alt:
                c.disc(cx, 4, f-2, 3, color)
                for t in range(4):
                    c.disc(cx, 5+t, f-2, 3-t, color)
                pillar(c, cx, f-2, 9, 10, BEAM)
                c.set(cx+1, 10, f-2, RED)
            else:
                room(c, cx-2, f-3, cx+2, f+1, 2, color, WHITE)
                for dx in (-2, 0, 2):
                    c.set(cx+dx, 9, f+1, color)
                    c.set(cx+dx, 9, f-3, color)
        for dx, color in enumerate(("red", "orange", "yellow", "lime", "blue")):
            pillar(c, x+dx-2, f, 5, 7-abs(dx-2), color+"_concrete")
        for n in range(4):
            pillar(c, 2+n, f+3, 1, 4-n, "lime_concrete")
            c.set(2+n, 4-n, f+3, "orange_concrete")
        c.fill(1, 4, f+2, 2, 4, f+3, "orange_concrete")
        pillar(c, 1, f+2, 1, 3, BLUE)
        for n, color in enumerate(("lime", "yellow", "orange", "light_blue")):
            c.set(x+2+n, 1, f+3, color+"_wool")
            if n%2:
                c.set(x+2+n, 2, f+3, color+"_wool")
        portal(c, x, f)
        return

    lab, teaching = kind == "lab_building", kind == "teaching_building"
    levels = 3 if teaching or lab or not alt else 4
    trim = "smooth_sandstone" if alt else WHITE
    body = WHITE if lab else (BRICK if not alt else "yellow_terracotta")
    room(c, 2, 2, e-1, f, levels, body, trim)
    if alt:
        room(c, 1, 1, 6, f+2, levels+1, GLASS, DARK, "white_stained_glass")
    else:
        for cx in (2, e-4):
            room(c, cx, 2, cx+3, f+1, 2, body, trim)
    if lab:
        for floor in (1, 5, 9):
            for cx in (x-2, x+2):
                c.fill(cx, floor, 4, cx, floor, f-2, "quartz_bricks")
                c.set(cx, floor+1, 5, "brewing_stand")
                c.set(cx, floor, f-3, "cauldron")
        for cx in range(2 if not alt else 7, e, 2):
            pillar(c, cx, f+1, 4, 13, DARK)
        if alt:
            for cx in (x, e-3):
                for cz in (4, 8):
                    c.fill(cx-1, 13, cz-1, cx+1, 14, cz+1, IRON)
                    c.set(cx, 15, cz, "daylight_detector")
        else:
            dome(c, x, 12, 7, 4, WHITE, BLUE)
            brace(c, x, 15, 10, x, 18, 13, DARK)
    else:
        # Wraparound corridors on schools, individual projecting bays on dorms.
        start = 7 if alt else 2
        for h in range(4, levels*4, 4):
            for u in range(start, e, 4):
                end = min(u+(3 if teaching else 2), e-1)
                c.fill(u, h, f+1, end, h, f+2, trim)
                c.fill(u, h+1, f+2, end, h+1, f+2, BARS_X)
                if teaching:
                    pillar(c, u, f+2, 1, levels*4, trim)
                else:
                    c.set(u+1, h+1, f, GLASS)
                    c.set(u, h+1, f+1, LEAVES)
        if teaching:
            c.fill(start, levels*4, f, e, levels*4, f+2, DARK)
            for h in range(1, levels*4, 4):
                c.fill(x-3, h+1, 3, x+3, h+2, 3, "green_terracotta")
                for cx in (x-3, x, x+3):
                    for cz in range(5, f-2, 3):
                        c.set(cx, h, cz, WOOD)
                        c.set(cx, h, cz+1, "oak_stairs[facing=south]")
                if h > 1:
                    c.fill(x, h, f, x+1, h+1, f, "air")
        elif not alt:
            roof(c, 1, 1, e, f+1, levels*4, 3, TILE, infill=body)
        if not teaching:
            for h in range(1, levels*4, 4):
                for cx in (x-3, x+3):
                    c.fill(cx, h, 3, cx, h+1, 4, "bookshelf")
                    c.fill(cx, h, f-3, cx, h, f-2, "blue_wool")
                    c.set(cx, h, f-3, "white_wool")
                    c.set(cx+1, h, f-3, "oak_planks")
                    c.set(cx+1, h+1, f-3, "lantern")
    portal(c, x, f)
    c.fill(x-3, 3, f+1, x+3, 3, f+3, BLUE if lab else trim)
    c.fill(x-1, 1, f+1, x+1, 2, f+3, "air")


def commerce(c, kind, alt):
    x, e, f = c.sx//2, c.sx-2, c.sz-6
    if kind == "shopping_mall":
        room(c, 1, 1, e, f, 2, WHITE, DARK)
        c.fill(x-3, 4, 4, x+3, 8, f, "air")
        c.fill(x-3, 1, f, x+3, 8, f, GLASS)
        if alt:
            room(c, 1, 4, 6, f+3, 3, "orange_concrete", WHITE)
            roof(c, x-4, 2, x+4, f+2, 8, 4, GLASS, arch=True)
            for dx in (-4, 4):
                pillar(c, x+dx, f+2, 1, 8, IRON)
        else:
            c.fill(x-3, 8, 3, x+3, 8, f-2, GLASS)
            dome(c, x, 9, 7, 4, GLASS)
            for cx in (1, e-4):
                room(c, cx, 1, cx+4, f+1, 2, "cyan_terracotta", WHITE)
        for h in (1, 5):
            for cx in (3, e-2):
                c.fill(cx, h, 3, cx, h+1, f-2, "bookshelf")
        portal(c, x, f)
        return

    bakery, cafe = kind == "bakery", kind == "cafe"
    store = kind == "convenience_store"
    if store:
        f = c.sz-3
    levels = 2 if cafe or (alt and not store) else 1
    wall = BRICK if bakery else ("stripped_oak_wood" if cafe else WHITE)
    color = "green_concrete" if cafe else ("orange_concrete" if bakery else RED)
    room(c, 1, 1, e, f, 1, wall, WOOD if bakery else WHITE, spacing=5)
    for cx in (3, e-2):
        c.fill(cx-1, 1, f, cx+1, 3, f, "glass")
        c.fill(cx-1, 1, f-1, cx+1, 1, f-1, "hay_block" if bakery else WOOD)
    if levels == 2:
        room(c, 1, 1, e if not alt else x+2, f-2, 1, wall, WHITE, y=4)
        c.fill(1, 5, f, e, 5, f, BARS_X)
    if store:
        if alt:
            room(c, e-3, 1, e, 4, 2, "orange_concrete", DARK)
        else:
            c.fill(0, 5, 0, e+1, 5, f+1, WHITE)
        for y, block in enumerate(("lime_concrete", WHITE, "orange_concrete"), 4):
            c.walls(1, y, 1, e, y, f+1, block)
        c.fill(x-3, 4, f+1, x+3, 7, f+1, "green_concrete")
        glyph(c, x, 4, f+2, ("###.#.#","..#.#.#","##..###","###...#"), LIGHT)
        for cx in (3, e-2):
            c.fill(cx, 1, 3, cx, 2, f-2, "bookshelf")
    else:
        if cafe:
            for cx in (3, x+2):
                c.set(cx, 5, f-1, WOOD)
                c.set(cx+1, 5, f-1, "oak_stairs[facing=west]")
            if alt:
                roof(c, 0, 0, x+3, f-1, 8, 3, GREEN)
        else:
            roof(c, 0, 0, x+3 if alt else e+1, f-1 if alt else f+1, levels*4, 3,
                 TILE if bakery else "red_nether_bricks", arch=alt and bakery, infill=wall)
        for cx in range(1, e+1):
            c.fill(cx, 4, f+1, cx, 4, f+2, color if cx%2 else WHITE)
            c.set(cx, 3, f+2, color if cx%2 else WHITE)
        if bakery:
            c.fill(2, 1, 2, 5, 3, 4, BRICK)
            c.fill(3, 2, 4, 4, 2, 4, "furnace[facing=south,lit=true]")
            for cx in ((2, 5) if alt else (3,)):
                c.fill(cx, 4, 2, cx+1, 4*levels+5, 3, BRICK)
                c.fill(cx, 4*levels+6, 2, cx+1, 4*levels+6, 3, STONE)
            c.fill(2, 1, f+3, 5, 1, f+3, WOOD)
            for cx in range(2, 6):
                c.set(cx, 2, f+3, "cake")
        else:
            umbrella(c, 3, 1, f+4, "lime_concrete" if cafe else RED)
            umbrella(c, e-2, 1, f+4, color)
            for cx in (4, e-3):
                c.fill(cx-1, 1, 4, cx+1, 1, 4, "birch_planks")
                c.set(cx, 1, 3, "spruce_stairs[facing=north]")
                c.set(cx, 1, 5, "spruce_stairs[facing=south]")
                c.set(cx, 2, 4, "potted_poppy" if cafe else "cake")
            if not cafe:
                c.fill(2, 1, 2, 5, 1, 2, "smoker[facing=south]")
    portal(c, x, f, WHITE, door="oak" if store else None)


def civic(c, kind, alt):
    x, e, f = c.sx//2, c.sx-2, c.sz-7
    if kind in {"police_station", "post_office"}:
        police = kind == "police_station"
        band = BLUE if police else "green_concrete"
        room(c, 1, 1, e, f, 2 if police else 1, WHITE, band)
        if alt:
            room(c, 1, 2, 5, f+1, 3 if police else 2, "cyan_terracotta", band)
            pillar(c, 3, 4, 9 if not police else 13, c.sy-1, IRON)
        else:
            roof(c, 0, 0, e+1, f+1, 8 if police else 4, 3, band, infill=WHITE)
        portal(c, x, f)
        c.fill(x-3, 4, f+1, x+3, 7, f+1, band)
        if police:
            glyph(c, x, 4, f+2, ("#####","#...#",".#.#.","..#.."), WHITE)
            c.set(x, 6, f+2, GOLD)
            for side in (-2, 2):
                c.fill(e-2+side, 0, f+1, e-2+side, 0, f+6, WHITE)
            car(c, e-2, f+3, BLUE, True)
        else:
            glyph(c, x, 4, f+2, ("#######","##...##","#.###.#","#######"), "yellow_concrete")
            for cx in (x-3, x+3):
                pillar(c, cx, f+3, 1, 3, band)
                c.set(cx, 2, f+4, "black_concrete")
                c.set(cx, 3, f+4, GOLD)
        return

    hall = kind == "city_hall"
    museum = kind == "museum"
    memorial = kind == "memorial_hall"
    body = (STONE if memorial else ("smooth_sandstone" if museum else "quartz_bricks"))
    room(c, 2, 2, e-1, f, 2, body, STONE if alt else WHITE, spacing=4)
    if hall or (alt and not memorial):
        for cx in (1, e-4):
            room(c, cx, 1, cx+4, f+2, 2 if hall else 1, body, WHITE)
            roof(c, cx-1, 0, cx+5, f+3, 8 if hall else 4, 2, GREEN if hall else TILE)
    if hall:
        if alt:
            room(c, x-4, 3, x+4, 11, 1, "smooth_sandstone", WHITE, y=8)
        dome(c, x, 12 if alt else 8, 7, 4 if alt else 5, GREEN if alt else WHITE, GOLD)
    elif memorial:
        if alt:
            for cx in (3, e-2):
                c.fill(cx-1, 1, f+1, cx+1, 12, f+3, TILE)
                c.set(cx, 11, f+3, GOLD)
        else:
            c.fill(1, 9, 1, e, 9, f, TILE)
            c.fill(3, 10, 3, e-2, 10, f-2, STONE)
        for dx in (-4, 4):
            pillar(c, x+dx, f+5, 1, 2, STONE)
            c.set(x+dx, 3, f+5, "campfire")
    elif alt:
        dome(c, x, 8, 6, 4, GLASS if museum else TILE)
    else:
        roof(c, 1, 1, e, f, 8, 3, TILE, infill=body)
    if museum:
        for i in range(3):
            c.fill(2+i, i, f+5-i, e-1-i, i, f+5-i, "quartz_stairs[facing=north]")
            c.fill(x-1, i, f+5-i, x+1, i, f+5-i, "air" if i else "stone")
        for dx in (-7, 7):
            pillar(c, x+dx, f+3, 1, 7, "quartz_pillar")
    portico(c, x, f+3, 8 if not alt else 7, 6 if museum else 5, body if memorial else "quartz_pillar")
    portal(c, x, f, DARK)
    if kind == "bank":
        # Recess the iron entrance under the portico, at the street datum.
        for cx in (x-2, x+2):
            c.fill(cx, 1, f+1, cx, 3, f+4, IRON)
        c.fill(x-2, 4, f, x+2, 4, f+4, STONE)
        portal(c, x, f+4, DARK, door="iron")
        c.fill(x-2, 4, f+1, x+2, 5, f+1, GOLD)
        c.fill(3, 1, 3, 6, 3, 5, IRON)
        c.set(5, 2, 5, GOLD)
    elif hall:
        for dx in (-6, 6):
            pillar(c, x+dx, f+4, 1, 8, IRON)
            c.fill(x+dx+1, 7, f+4, x+dx+2, 8, f+4, "red_wool")
    elif museum:
        for dx in (-3, 3):
            c.disc(x+dx, 1, 6, 1, STONE)
            pillar(c, x+dx, 6, 2, 3, "chiseled_quartz_block")
            c.set(x+dx, 3, 6, GOLD)


def housing(c, kind, alt):
    x, f, e = c.sx//2, c.sz-4, c.sx-2
    if kind == "townhouse":
        count, width = (3, 7) if alt else (2, 9)
        for n in range(count):
            start = n*width
            end, mid = start+width-1, start+width//2
            face = f - (1 if n == 1 and alt else 0)
            wall = ("orange_terracotta", "sandstone", "red_terracotta")[n]
            room(c, start, 1, end, face, 2, wall, WHITE)
            roof(c, start, 0, end, face+1, 8, 3 if alt else 4, TILE, infill=wall)
            c.set(mid, 9, face+1, LIGHT)
            portal(c, mid, face, BEAM)
            c.fill(mid-1, 0, face+1, mid+1, 0, c.sz-1, "stone")
        return
    if kind == "villa":
        room(c, 2, 2, e-1, f-1, 1, WHITE, DARK)
        room(c, 2, 2, x+3, f-3, 1, "smooth_sandstone", WHITE, y=4)
        if alt:
            roof(c, 1, 1, x+4, f-2, 8, 4, TILE)
            room(c, x+2, 4, e, f+1, 1, WHITE, STONE)
            roof(c, x+1, 3, e+1, f+2, 4, 3, TILE)
            c.fill(x+3, 1, f+1, e-1, 3, f+1, WOOD)
        else:
            c.fill(1, 4, 1, e, 4, f, WHITE)
            c.fill(1, 5, f, e, 5, f, "glass_pane[east=true,west=true]")
            c.fill(1, 8, 1, x+4, 8, f-2, WHITE)
            tree(c, e-2, 1, f+1)
        portal(c, x, f-1)
        c.fill(1, 1, f+1, x-3, 1, f+1, LEAVES)
        return

    high = kind == "high_rise"
    levels = (8 if alt else 7) if high else (4 if alt else 3)
    room(c, 2, 1, e-1, f, 1, DARK, WHITE, spacing=4)
    for i in range(1, levels):
        inset = 1 if alt and i >= levels-2 else 0
        room(c, 2+inset, 1+inset, e-1-inset, f-inset, 1,
             WHITE if high else BRICK, DARK if alt else WHITE, y=4*i)
        for cx in (2+inset, e-4-inset):
            front = f-inset
            c.fill(cx, 4*i, front, cx+3, 4*i, front+1, WHITE)
            c.fill(cx, 4*i+1, front+1, cx+3, 4*i+1, front+1, BARS_X)
    if alt:
        room(c, 0, 4, 3, f, levels, GLASS, DARK)
        pillar(c, 2, 5, 4*levels+1, 4*levels+3, IRON)
    else:
        c.fill(x-1, 4, f, x+1, 4*levels+1, f+1, "cyan_stained_glass")
        c.fill(x-2, 4*levels+1, 3, x+2, 4*levels+2, 6, DARK)
    portal(c, x, f)


def culture(c, kind, alt):
    x, e, f = c.sx//2, c.sx-2, c.sz-6
    if kind in ("cinema", "theater"):
        cinema = kind == "cinema"
        face = DARK if cinema else "red_terracotta"
        room(c, 1, 2, e, f, 2, face, TILE, glass=None)
        if cinema:
            for cx in (4, e-3):
                c.fill(cx-2, 2, f, cx+2, 7, f, GOLD)
                c.fill(cx-1, 3, f, cx+1, 6, f, "cyan_concrete" if cx == 4 else "purple_concrete")
                glyph(c, cx, 3, f+1, ("###",".#.","###"), "yellow_concrete")
            c.fill(x-4, 4, f+1, x+4, 4, f+4, RED)
            for dx in range(-4, 5, 2):
                c.set(x+dx, 4, f+4, LIGHT)
            if alt:
                c.fill(1, 8, f-3, 5, 14, f+1, DARK)
                glyph(c, 3, 9, f+2, ("..#..","..#..","#####",".###.",".#.#."), LIGHT)
            else:
                for dy in range(4):
                    c.fill(2+dy, 9+dy, f-1, e-1-dy, 9+dy, f+1, RED if dy%2 else LIGHT)
            c.fill(x-4, 6, f+1, x+4, 9, f+1, "black_concrete")
            glyph(c, x, 6, f+2, ("#..#....#","...###...","...###...","#..#....#"), LIGHT)
        else:
            c.fill(x-5, 8, 2, x+5, 15, 7, STONE)
            for cx in range(x-4, x+5, 2):
                pillar(c, cx, 7, 9, 14, WHITE)
            for cx in (4, e-3):
                c.fill(cx-1, 2, f, cx+1, 5, f, "red_stained_glass")
                c.set(cx, 6, f, "red_stained_glass")
                for dx in (-2, 2):
                    pillar(c, cx+dx, f+1, 1, 7, "quartz_pillar")
            if alt:
                portico(c, x, f+3, 8, 5, "quartz_pillar")
            else:
                dome(c, x, 8, f-3, 4, GREEN, GOLD)
                c.fill(x-4, 4, f, x+4, 4, f+3, GOLD)
        c.fill(2, 3, 3, e-1, 7, 3, WHITE if cinema else "red_wool")
        for z in range(6, f-1, 2):
            for cx in range(3, e-1):
                if abs(cx-x) > 1:
                    c.set(cx, 1, z, "red_nether_brick_stairs[facing=south]")
    elif kind == "hotel":
        floors = 5 if alt else 4
        room(c, 1, 1, e, f, 2, "smooth_sandstone", WHITE)
        room(c, 5 if alt else 2, 1, e-1, f, floors-2, "brown_terracotta", WHITE, y=8)
        if alt:
            room(c, 1, 2, 5, f+1, 4, "cyan_stained_glass", DARK)
            c.fill(5, 21, 4, 9, 21, 8, WHITE)
        else:
            roof(c, 1, 0, e, f+1, 16, 3, GREEN)
        for dx in (-5, 5):
            pillar(c, x+dx, f+3, 1, 4, "quartz_pillar")
        roof(c, x-5, f, x+5, f+4, 4, 2, GLASS, arch=True, infill="air")
        for dx in range(-4, 5, 2):
            c.set(x+dx, 8, f+1, GOLD)
    elif kind == "art_gallery":
        room(c, 4, 2, e-2, f, 1, DARK, WHITE, spacing=6)
        room(c, 1, 1, x+2, f+1, 1, WHITE, WHITE, glass=None, y=4)
        room(c, x+2, 2, e, f-2 if alt else f+2, 2 if alt else 1, GLASS, WHITE, y=4)
        if alt:
            for dx in (0, 3, 6):
                brace(c, x+dx, 5, f+1, x+dx+3, 12, f, WHITE)
                c.fill(x+dx+3, 12, f-2, x+dx+3, 12, f, WHITE)
        else:
            c.fill(1, 6, f+1, x-1, 7, f+1, "blue_stained_glass")
        for i, block in enumerate((RED, BLUE, "yellow_concrete")):
            c.fill(2+i, 1+i, f+3, 3+i, 1+i, f+3, block)
    else:
        room(c, 1, 1, e, f, 2, IRON, WHITE, spacing=5)
        n = 2 if alt else 3
        for i in range(n):
            lo, hi = 1+i*(e-1)//n, 1+(i+1)*(e-1)//n
            roof(c, lo, 1, hi, f+1, 8, 4 if alt else 3, GLASS, arch=alt)
            for cx in (lo, hi):
                pillar(c, cx, f+1, 1, 8, DARK)
        if alt:
            room(c, 2, 2, 7, f+3, 2, "orange_concrete", IRON)
        c.fill(x-4, 4, f, x+4, 4, f+3, WHITE)
    portal(c, x, f, WHITE)
    c.fill(x-1, 1, f+1, x+1, 2, f+4, "air")


# Each pair is a named silhouette with an independent site envelope. The alternate
# expands the floor plan, changes the roof profile or repositions a signature wing.
FACADES = (
    ("education", campus, (
        ("teaching_building", "colonnaded", (21, 14, 17), "taiga", "glass_tower", (25, 17, 19)),
        ("kindergarten", "battlement", (17, 10, 15), "savanna", "twin_turret", (19, 11, 17)),
        ("lab_building", "observatory", (19, 19, 19), "snowy", "ventilated", (23, 17, 19)),
        ("dormitory", "gabled", (21, 16, 15), "desert", "stepped", (25, 21, 19)),
    )),
    ("commercial", commerce, (
        ("shopping_mall", "glass_dome", (23, 15, 21), "desert", "vaulted", (25, 13, 23)),
        ("convenience_store", "canopied", (13, 8, 11), "savanna", "corner", (15, 9, 13)),
        ("restaurant", "gabled", (15, 8, 15), "desert", "terraced", (19, 12, 17)),
        ("cafe", "rooftop", (15, 9, 15), "taiga", "green_roofed", (17, 12, 17)),
        ("bakery", "brick_oven", (15, 11, 15), "taiga", "twin_chimney", (19, 15, 17)),
    )),
    ("public", civic, (
        ("police_station", "blue_roofed", (19, 12, 17), "snowy", "radio_tower", (21, 16, 19)),
        ("post_office", "green_roofed", (15, 8, 15), "savanna", "corner_tower", (17, 11, 17)),
        ("bank", "columned", (17, 13, 17), "desert", "domed", (19, 14, 19)),
        ("city_hall", "white_domed", (23, 15, 21), "taiga", "green_domed", (25, 18, 23)),
    )),
    ("residential", housing, (
        ("villa", "terraced", (17, 9, 15), "taiga", "double_gabled", (19, 13, 17)),
        ("apartment", "brick", (17, 15, 15), "snowy", "stepped", (19, 20, 17)),
        ("townhouse", "twin", (18, 13, 13), "desert", "triple", (21, 12, 15)),
        ("high_rise", "glass_fronted", (13, 31, 13), "snowy", "stepped", (15, 36, 15)),
    )),
    ("entertainment", culture, (
        ("cinema", "neon", (19, 13, 17), "taiga", "star_tower", (21, 15, 19)),
        ("theater", "domed", (21, 16, 21), "desert", "columned", (23, 16, 23)),
        ("hotel", "gabled", (19, 20, 17), "savanna", "split_tower", (21, 22, 19)),
    )),
    ("cultural", civic, (
        ("museum", "classical", (21, 13, 19), "desert", "skylit", (25, 14, 21)),
        ("memorial_hall", "terraced", (21, 13, 19), "taiga", "twin_pylon", (23, 13, 21)),
    )),
    ("cultural", culture, (
        ("art_gallery", "cantilevered", (19, 9, 17), "snowy", "slanted", (23, 13, 19)),
        ("exhibition_hall", "triple_gable", (19, 12, 17), "taiga", "double_vault", (25, 13, 19)),
    )),
)


def draw_facade(c, draw, kind, alt):
    c.fill(c.entry_x-1, 0, c.sz-7, c.entry_x+1, 0, c.sz-1, "stone")
    draw(c, kind, alt)


def models():
    for category, draw, catalogue in FACADES:
        for kind, first, size, style, second, other_size in catalogue:
            for alt, label, climate, dims in ((False, first, "plains", size), (True, second, style, other_size)):
                entry = 4 if kind == "townhouse" and not alt else None
                yield Model(category, kind, climate, label+"_"+kind, dims, 1,
                            partial(draw_facade, draw=draw, kind=kind, alt=alt), entry_x=entry)
    yield from sites()
