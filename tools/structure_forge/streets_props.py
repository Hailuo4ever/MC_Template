"""Small roadside scenes, in pairs with distinct silhouettes."""

from math import cos, pi, sin


def _prop(family, name, first, second, style="taiga", ground=0):
    return "prop", family, name, ground, style, first, second


CATALOG = [
    _prop("road_facility", "traffic_light", ("overhead", (7, 9, 3)), ("twin", (5, 7, 3))),
    _prop("road_facility", "street_sign", ("crossed", (5, 6, 5)), ("tiered", (7, 7, 3))),
    _prop("road_facility", "direction_board", ("gantry", (9, 8, 3)), ("arrow", (7, 6, 3))),
    _prop("road_facility", "road_barrier", ("striped", (7, 3, 3)), ("lit", (9, 4, 5))),
    _prop("road_facility", "guardrail", ("stone", (9, 3, 3)), ("corner", (7, 3, 5))),
    _prop("public_facility", "park_bench", ("lamplit", (7, 6, 3)), ("corner", (6, 4, 6))),
    _prop("public_facility", "trash_bins", ("sheltered", (7, 5, 4)), ("stepped", (5, 4, 3))),
    _prop("public_facility", "mailbox", ("red", (3, 4, 3)), ("paired", (5, 4, 3))),
    _prop("public_facility", "phone_booth", ("red", (3, 6, 3)), ("double", (7, 6, 4))),
    _prop("public_facility", "bulletin_board", ("roofed", (7, 6, 3)), ("freestanding", (5, 5, 5))),
    _prop("commercial_facility", "vending_machine", ("double", (7, 5, 3)), ("corner", (5, 6, 5))),
    _prop("commercial_facility", "newsstand", ("green", (7, 6, 5)), ("canopied", (7, 7, 6))),
    _prop("commercial_facility", "sun_umbrella", ("striped", (7, 6, 7)), ("twin", (9, 6, 5)), "desert"),
    _prop("commercial_facility", "fruit_stand", ("timber", (7, 6, 5)), ("market_cart", (7, 5, 4)), "savanna"),
    _prop("vehicle", "car", ("compact", (3, 4, 5)), ("yellow", (3, 5, 7)), "desert"),
    _prop("vehicle", "bus", ("yellow_school", (4, 5, 9)), ("red_double_decker", (4, 7, 9))),
    _prop("vehicle", "truck", ("white_box", (4, 6, 9)), ("red_flatbed", (4, 5, 8))),
    _prop("vehicle", "bicycle_rack", ("covered", (8, 5, 5)), ("open", (6, 3, 7))),
    _prop("vehicle", "train_car", ("steam_engine", (5, 7, 9)), ("passenger", (5, 6, 9))),
    _prop("landscape_facility", "flower_bed_extra", ("pyramidal", (7, 5, 7)), ("terraced", (7, 5, 5)), ground=1),
    _prop("landscape_facility", "fountain", ("tiered", (9, 7, 9)), ("sandstone_wall", (7, 6, 5)), ground=1),
    _prop("landscape_facility", "gazebo", ("domed", (9, 9, 9)), ("open_gable", (9, 8, 7)), ground=1),
    _prop("landscape_facility", "mini_sculpture", ("heart", (7, 8, 3)), ("twisted", (5, 8, 5)), ground=1),
    _prop("play_facility", "swing_set", ("double", (9, 7, 5)), ("tire", (7, 6, 5))),
    _prop("play_facility", "slide", ("red", (5, 6, 7)), ("double", (7, 7, 8))),
    _prop("play_facility", "seesaw", ("tilted", (7, 4, 3)), ("double", (7, 4, 5))),
    _prop("play_facility", "basketball_hoop", ("park", (5, 7, 4)), ("double", (5, 7, 7))),
    _prop("infrastructure", "utility_pole", ("timber", (5, 9, 3)), ("twin", (7, 10, 3))),
    _prop("infrastructure", "power_tower", ("steel_lattice", (9, 12, 5)), ("delta", (9, 12, 5))),
    _prop("infrastructure", "telecom_tower", ("striped", (5, 12, 5)), ("dish", (7, 10, 5))),
    _prop("infrastructure", "solar_panel", ("sloping", (7, 5, 6)), ("butterfly", (9, 5, 5)), "desert"),
]

WHITE = "white_concrete"
BLACK = "black_concrete"
RED = "red_concrete"
LIGHT = "sea_lantern"
STEEL = "iron_block"
BEAM = "spruce_log[axis=x]"
POST = "spruce_log"
CHAIN = "chain[axis=y]"
SLAB = "smooth_stone_slab"
GLASS = "light_blue_stained_glass"


def traffic_light(c, alt):
    c.fill(0, 0, 1, 0, c.sy-1, 1, STEEL)
    c.fill(0, c.sy-1, 1, c.sx-1, c.sy-1, 1, STEEL)
    for x in ([1, 4] if alt else [5]):
        for i, lamp in enumerate(["redstone_block", "yellow_concrete", "lime_concrete"]):
            y = c.sy-2-i
            c.set(x, y, 1, BLACK)
            c.set(x, y, 2, lamp)
    if alt:
        c.fill(2, 0, 1, 2, 6, 1, STEEL)
    else:
        c.line(0, 5, 1, 3, 8, 1, STEEL)
        c.set(0, 3, 2, LIGHT)


def street_sign(c, alt):
    x, z = c.sx//2, c.sz//2
    c.fill(x, 0, z, x, c.sy-1, z, POST)
    if alt:
        for i in range(3):
            c.fill(x, i+3, z+1, x+(3 if i%2 else -3), i+3, z+1, "birch_planks")
    else:
        c.fill(0, 3, z, 4, 3, z, "dark_oak_planks")
        c.fill(x, 4, 0, x, 4, 4, "birch_planks")
    c.set(x, c.sy-1, z, LIGHT)


def direction_board(c, alt):
    for x in ([3] if alt else [1, 7]):
        c.fill(x, 0, 1, x, c.sy-1, 1, STEEL)
    y = c.sy-3
    c.fill(0, y-1, 2, c.sx-1, y+2, 2, "green_concrete")
    if alt:
        c.fill(1, y, 2, 5, y, 2, WHITE)
        for dy in (-1, 1):
            c.set(4, y+dy, 2, WHITE)
    else:
        for x in (2, 6):
            c.fill(x, y-1, 2, x, y+1, 2, WHITE)
            for dx in (-1, 1):
                c.set(x+dx, y, 2, WHITE)


def road_barrier(c, alt):
    for x in range(c.sx):
        z = abs(4-x)//2+1 if alt else 1
        c.fill(x, 1, z, x, 2 if alt else 1, z, RED if x%2 else WHITE)
        if x in (1, c.sx-2):
            c.fill(x, 0, z-1, x, 0, z+1, BLACK)
            c.set(x, c.sy-1, z, LIGHT if alt else "orange_concrete")


def guardrail(c, alt):
    c.fill(0, 1, 1, c.sx-1, 1, 1, "iron_bars[east=true,west=true]")
    if alt:
        c.fill(0, 1, 1, 0, 1, 4, "iron_bars[north=true,south=true]")
    for x, z in ([(0, 1), (6, 1), (0, 4)] if alt else [(0, 1), (4, 1), (8, 1)]):
        c.fill(x, 0, z, x, 1, z, "stone_bricks")
        c.set(x, 2, z, SLAB)


def park_bench(c, alt):
    c.fill(1, 0, 1, 4, 0, 1, "spruce_stairs[facing=north]")
    c.fill(1, 1, 0, 4, 1, 0, BEAM)
    for x in (0, 5):
        c.fill(x, 0, 0, x, 1, 1, "oak_slab[type=double]")
    if alt:
        c.fill(0, 1, 2, 0, 1, 5, "spruce_log[axis=z]")
        c.fill(1, 0, 2, 1, 0, 5, "spruce_stairs[facing=west]")
        c.fill(0, 0, 5, 1, 1, 5, "oak_planks")
        c.fill(0, 2, 0, 0, 3, 0, LIGHT)
    else:
        c.fill(6, 0, 1, 6, 4, 1, "stone_brick_wall[up=true]")
        c.set(6, 5, 1, LIGHT)


def trash_bins(c, alt):
    for i, color in enumerate(("blue", "green", "red")):
        x = i*2 + int(not alt)
        c.fill(x, 0, 1, x, 1+int(alt and i == 1), 1, color+"_concrete")
        c.set(x, 2+int(alt and i == 1), 1, SLAB)
    if not alt:
        for x in (0, 6):
            c.fill(x, 0, 0, x, 3, 0, POST)
        c.fill(0, 4, 0, 6, 4, 3, "spruce_slab")


def mailbox(c, alt):
    for x in ([1, 3] if alt else [1]):
        c.fill(x, 0, 1, x, 2, 1, POST if alt else RED)
        c.fill(x, 2, 0 if alt else 1, x, 2, 2, "blue_concrete" if alt else RED)
        c.set(x, 2, 2, BLACK)
        c.set(x, 3, 1, "brick_slab")
        if alt:
            c.set(x, 3, 0, RED)
        else:
            c.fill(0, 0, 1, 2, 0, 1, "bricks")
            c.fill(0, 2, 1, 2, 2, 1, RED)
            c.fill(0, 3, 1, 2, 3, 2, "brick_slab")
            c.set(1, 1, 2, "birch_trapdoor[facing=south,open=true]")


def phone_booth(c, alt):
    for x in ([0, 4] if alt else [0]):
        c.walls(x, 0, 0, x+2, 3, 2, GLASS)
        for u in (x, x+2):
            for z in (0, 2):
                c.fill(u, 0, z, u, 4, z, RED)
        c.fill(x, 4, 0, x+2, 4, 2, RED)
        c.set(x+1, 4, 2, LIGHT)
        c.set(x+1, 1, 1, BLACK)
        c.set(x+1, 5, 1, "brick_slab")
    if alt:
        c.fill(0, 5, 0, 6, 5, 3, "dark_oak_slab")


def bulletin_board(c, alt):
    for x in (1, c.sx-2):
        c.fill(x, 0, 1, x, 4, 1, POST)
    c.fill(1, 2, 1, c.sx-2, 3, 1, "birch_planks")
    c.set(2, 2, 1, WHITE)
    if alt:
        c.fill(1, 2, 2, 1, 3, 4, "oak_planks")
        c.fill(1, 0, 4, 1, 4, 4, POST)
    else:
        for z in range(3):
            c.fill(0, 5-abs(1-z), z, 6, 5-abs(1-z), z, "spruce_planks")


def vending_machine(c, alt):
    c.fill(0, 0, 0, 2, 4, 1, RED)
    c.fill(0, 2, 1, 1, 3, 1, LIGHT)
    c.fill(0, 1, 1, 1, 1, 1, BLACK)
    c.set(2, 2, 1, "gold_block")
    if alt:
        c.fill(0, 0, 2, 1, 4, 4, "blue_concrete")
        c.fill(1, 2, 2, 1, 3, 3, LIGHT)
        c.fill(0, 5, 0, 3, 5, 4, SLAB)
    else:
        c.fill(4, 0, 0, 6, 4, 1, "blue_concrete")
        c.fill(4, 2, 1, 5, 3, 1, LIGHT)
        c.fill(4, 1, 1, 5, 1, 1, BLACK)
        c.set(6, 2, 1, "gold_block")
        c.fill(0, 4, 0, 6, 4, 2, SLAB)


def newsstand(c, alt):
    c.fill(1, 0, 0, 5, 3, 0, "bookshelf")
    c.fill(1, 0, 3, 5, 0, 3, "spruce_planks")
    c.fill(1, 1, 3, 5, 1, 3, "bookshelf")
    for x in (1, 5):
        c.fill(x, 0, 2, x, 3, 2, POST)
    for x in range(7):
        y = 4 + (min(x, 6-x, 2) if alt else 0)
        c.fill(x, y, 0, x, y, c.sz-1, "green_wool" if x%2 or not alt else WHITE)
    if not alt:
        c.fill(1, 5, 1, 5, 5, 3, "spruce_slab")
        c.fill(2, 3, 3, 4, 3, 3, LIGHT)


def sun_umbrella(c, alt):
    r = 2 if alt else 3
    for x in ([2, 6] if alt else [3]):
        c.fill(x, 0, r, x, 4, r, POST)
        c.disc(x, 1, r, 1, "oak_slab")
        for dx in range(-r, r+1):
            for dz in range(-r, r+1):
                distance = dx*dx+dz*dz
                if distance <= r*r+1:
                    c.set(x+dx, 4-int(distance >= r*r-1), r+dz, RED if abs(dx)>abs(dz) else WHITE)
        c.set(x, 5, r, "oak_slab")
        for sign in (-1, 1):
            c.set(x, 0, r+sign*2, "oak_stairs[facing=" + ("south" if sign>0 else "north") + "]")


def fruit_stand(c, alt):
    for x in range(1, 6):
        c.fill(x, 0, 1, x, 0, 2, "oak_planks")
        c.set(x, 1, 2, ["melon", "pumpkin", "hay_block", "melon", "red_wool"][x-1])
    for x in (1, 5):
        c.fill(x, 1, 1, x, 3, 1, POST)
        if alt:
            c.set(x-1 if x==1 else x+1, 0, 2, BLACK)
    if alt:
        for x in range(7):
            c.fill(x, 4, 0, x, 4, 3, RED if x%2 else WHITE)
    else:
        for z in range(5):
            c.fill(0, 5-z//2, z, 6, 5-z//2, z, "spruce_planks")


def _chassis(c, paint):
    end = c.sz - 1
    c.fill(1, 0, 1, c.sx-2, 0, end-1, "gray_concrete")
    c.fill(0, 1, 0, c.sx-1, 1, end, paint)
    for x in (0, c.sx-1):
        for z in (1, end-1):
            c.set(x, 0, z, BLACK)
        c.set(x, 1, end, LIGHT)
        c.set(x, 1, 0, "redstone_block")
    c.fill(1, 0, end, c.sx-2, 0, end, STEEL)


def car(c, alt):
    paint = "yellow_concrete" if alt else "light_blue_concrete"
    _chassis(c, paint)
    c.fill(0, 2, 1, 2, 2, c.sz-3, "gray_stained_glass")
    c.fill(0, 3, 1, 2, 3, c.sz-3, "cut_sandstone_slab" if alt else SLAB)
    if alt:
        c.fill(0, 3, 2, 2, 3, 3, paint)
        c.set(1, 4, 3, LIGHT)
        for x in (0, 2):
            c.set(x, 2, 2, BLACK)
            c.set(x, 1, 3, BLACK)
    else:
        c.fill(0, 2, 3, 2, 2, 3, GLASS)
        c.fill(0, 3, 3, 2, 3, 3, SLAB)


def bus(c, alt):
    paint = RED if alt else "yellow_concrete"
    _chassis(c, paint)
    for y in ((2, 4) if alt else (2,)):
        c.walls(0, y, 0, 3, y, 8, "gray_stained_glass")
        c.fill(0, y+1, 0, 3, y+1, 8, paint)
        for x in (0, 3):
            for z in range(0, 8, 2):
                c.set(x, y, z, paint)
    c.fill(0, c.sy-1, 0, 3, c.sy-1, 8, SLAB)
    c.fill(1, 3, 8, 2, 3, 8, BLACK)
    c.fill(0, 1, 6, 0, 2, 7, "black_stained_glass")
    if not alt:
        c.fill(1, 1, 8, 2, 1, 8, "gray_concrete")
        c.fill(0, 3, 0, 3, 3, 0, "orange_concrete")


def truck(c, alt):
    _chassis(c, RED if alt else "blue_concrete")
    z = c.sz-3
    c.walls(0, 2, z, 3, 3, z+2, GLASS)
    c.fill(0, 4, z, 3, 4, z+2, RED if alt else "blue_concrete")
    if alt:
        c.walls(0, 2, 0, 3, 2, z-1, "dark_oak_planks")
        c.fill(1, 2, 0, 2, 3, z-1, "oak_log[axis=z]")
        c.fill(1, 3, 2, 2, 3, 2, "gray_wool")
    else:
        c.fill(0, 2, 0, 3, 5, z-1, WHITE)
        c.walls(0, 3, 0, 3, 3, z-1, "cyan_concrete")
        c.fill(1, 2, 0, 2, 4, 0, STEEL)


def bicycle_rack(c, alt):
    for x in (1, 4) if alt else (1, 3, 5):
        z = x-1 if alt else 1
        c.set(x, 0, z, BLACK)
        c.set(x, 0, z+2, BLACK)
        c.fill(x, 1, z, x, 1, z+2, RED if x==1 else "blue_concrete")
        c.set(x, 2, z, "dark_oak_slab")
        c.fill(x-1, 2, z+2, x+1, 2, z+2, "chain[axis=x]")
        if alt:
            c.fill(x+1, 0, z, x+1, 1, z+1, STEEL)
    if not alt:
        for x in (0, 7):
            c.fill(x, 0, 0, x, 3, 0, STEEL)
            c.fill(x, 3, 0, x, 3, 4, STEEL)
        c.fill(0, 4, 0, 7, 4, 4, GLASS)


def train_car(c, alt):
    for x in (1, 3):
        c.fill(x, 0, 0, x, 0, 8, "polished_andesite")
    c.fill(0, 1, 0, 4, 1, 8, "dark_oak_planks")
    for x in (0, 4):
        for z in (1, 3, 5, 7):
            c.set(x, 0, z, BLACK)
    if alt:
        c.walls(0, 2, 0, 4, 4, 8, "green_concrete")
        c.fill(0, 5, 0, 4, 5, 8, SLAB)
        for x in (0, 4):
            for z in (1, 3, 5, 7):
                c.set(x, 3, z, GLASS)
        c.fill(2, 2, 8, 2, 4, 8, "dark_oak_planks")
    else:
        c.fill(1, 2, 0, 3, 4, 2, RED)
        c.walls(1, 4, 0, 3, 4, 2, GLASS)
        c.fill(0, 5, 0, 4, 5, 2, "dark_oak_slab")
        c.fill(1, 2, 3, 3, 3, 7, BLACK)
        c.fill(2, 4, 3, 2, 4, 7, BLACK)
        c.fill(2, 5, 6, 2, 6, 6, BLACK)
        c.fill(1, 6, 6, 3, 6, 6, "polished_blackstone")
        c.set(2, 3, 8, LIGHT)
        c.fill(0, 1, 8, 4, 1, 8, RED)


def flower_bed_extra(c, alt):
    for x in range(7):
        for z in range(c.sz):
            radius = max(abs(x-3), abs(z-3))
            if not alt and radius == 3 and min(abs(x-3), abs(z-3)) == 3:
                continue
            h = (4-z)//2 if alt else 3-radius
            if x in (0, 6) or z in (0, c.sz-1):
                c.fill(x, 0, z, x, h, z, "spruce_planks" if alt else "bricks")
                continue
            c.fill(x, 0, z, x, h, z, "grass_block")
            flower = ["red_tulip", "oxeye_daisy", "allium", "cornflower"][(x+z+h)%4]
            c.set(x, h+1, z, flower)


def fountain(c, alt):
    # Raised, sealed basins. Glass rims on the upper bowl keep the water static.
    if alt:
        c.fill(0, 0, 0, 6, 1, 4, "stone_bricks")
        c.fill(1, 1, 1, 5, 1, 3, "water[level=0]")
        c.fill(0, 2, 0, 6, 4, 0, "mossy_stone_bricks")
        c.fill(1, 5, 0, 5, 5, 0, SLAB)
        c.fill(2, 3, 1, 4, 4, 1, "chiseled_sandstone")
        c.set(3, 3, 2, "sandstone_stairs[facing=north]")
        c.set(3, 2, 2, GLASS)
    else:
        for y in (0, 1):
            c.disc(4, y, 4, 4, "quartz_block")
        c.disc(4, 1, 4, 3, "water[level=0]")
        c.fill(4, 1, 4, 4, 6, 4, "quartz_pillar")
        c.disc(4, 3, 4, 2, "quartz_block")
        c.disc(4, 4, 4, 2, GLASS)
        c.disc(4, 4, 4, 1, "water[level=0]")
        c.set(4, 4, 4, "quartz_pillar")
        c.set(4, 6, 4, LIGHT)


def gazebo(c, alt):
    if alt:
        c.fill(0, 0, 0, 8, 0, 6, "birch_planks")
        for z in range(7):
            y = 7-abs(3-z)
            c.fill(0, y, z, 8, y, z, "dark_prismarine")
        points = [(x, z) for x in (1, 4, 7) for z in (1, 5)]
    else:
        c.disc(4, 0, 4, 4, "stone_bricks")
        for y, r in enumerate((4, 3, 3, 2, 1), start=4):
            c.disc(4, y, 4, r, "prismarine_bricks")
        points = [(4+dx, 4+dz) for dx in (-3, -1, 1, 3) for dz in (-4+abs(dx), 4-abs(dx))]
    for x, z in points:
        c.fill(x, 1, z, x, 4, z, "quartz_pillar")
    c.set(4, 1, c.sz//2, "quartz_slab")


def mini_sculpture(c, alt):
    m = c.sx//2
    c.fill(m-1, 0, 0, m+1, 1, c.sz-1, "polished_andesite")
    if alt:
        for y in range(2, 8):
            angle = pi*(y-2)/4
            dx, dz = round(1.5*cos(angle)), round(1.5*sin(angle))
            c.line(m-dx, y, 2-dz, m+dx, y, 2+dz, "gold_block" if y%2 else "prismarine")
    else:
        for y, row in enumerate(("...#...", "..#.#..", ".#...#.", "#.....#", "#..#..#", ".##.##."), 2):
            for x, pixel in enumerate(row):
                if pixel == "#":
                    c.set(x, y, 1, RED)


def swing_set(c, alt):
    high = c.sy-1
    for x in (0, c.sx-1):
        for z in (0, 4):
            c.line(x, 0, z, x, high, 2, POST)
    c.fill(0, high, 2, c.sx-1, high, 2, BEAM)
    if alt:
        c.fill(3, 3, 2, 3, high-1, 2, CHAIN)
        c.disc(3, 2, 2, 1, BLACK, hollow=True)
    else:
        for x in (1, 5):
            for u in (x, x+2):
                c.fill(u, 2, 2, u, high-1, 2, CHAIN)
            c.fill(x, 1, 2, x+2, 1, 2, "spruce_slab")


def slide(c, alt):
    for x in ([2, 4] if alt else [2]):
        c.fill(x, 0, 1, x, 4, 1, "blue_concrete")
        c.fill(x, 0, 0, x, 4, 0, "ladder[facing=north]")
        for z in range(2, 7):
            c.set(x, 6-z, z, "orange_concrete" if alt and x==2 else RED)
            for edge in (x-1, x+1):
                c.set(edge, 6-z, z, "yellow_concrete")
        for edge in (x-1, x+1):
            c.fill(edge, 0, 1, edge, 5, 1, STEEL)
        if alt:
            c.set(x, 0, 7, RED)
    if alt:
        c.fill(0, 6, 0, 6, 6, 2, "blue_wool")


def seesaw(c, alt):
    for z in ([1, 3] if alt else [1]):
        c.fill(3, 0, z, 3, 1, z, STEEL)
        for x in range(7):
            y = 2 if alt else 3-(x+1)//3
            c.set(x, y, z, RED if x<3 else "yellow_concrete")
            if x in (2, 4):
                c.set(x, 3, z, "oak_fence")
            if x in (0, 6):
                c.fill(x, y-1, z-1, x, y-1, z+1, "spruce_slab[type=top]")


def basketball_hoop(c, alt):
    z = 3 if alt else 0
    c.fill(2, 0, z, 2, 5, z, STEEL)
    for direction in ((1, -1) if alt else (1,)):
        c.fill(0, 4, z+direction, 4, 6, z+direction, WHITE)
        c.fill(1, 4, z+2*direction, 3, 4, z+2*direction, RED)
        c.set(2, 3, z+2*direction, "cobweb")


def utility_pole(c, alt):
    for x in ((1, 5) if alt else (2,)):
        c.fill(x, 0, 1, x, c.sy-2, 1, POST)
    for y in ([5, 8] if alt else [7]):
        c.fill(0, y, 1, c.sx-1, y, 1, BEAM)
        for x in (0, c.sx-1):
            c.set(x, y+1, 1, "quartz_slab")
    if not alt:
        c.set(2, 5, 2, STEEL)
        c.set(2, 4, 2, LIGHT)


def power_tower(c, alt):
    for z in (1, 3):
        for sign in (-1, 1):
            x = 4+sign*2
            c.line(x, 0, z, 4+sign, 6, z, STEEL)
            c.line(x, 0, z, 4-sign, 6, z, "iron_bars")
            c.line(4+sign, 6, z, 4+sign*3 if alt else 4, 10, z, STEEL)
    for y in ((6, 10) if alt else (6, 8, 10)):
        radius = 4 if alt else 4-(y-6)//2
        c.fill(4-radius, y, 2, 4+radius, y, 2, STEEL)
        for x in (4-radius, 4+radius):
            c.set(x, y-1, 2, "prismarine_wall[up=true]")
    c.set(4, 11, 2, "redstone_block")


def telecom_tower(c, alt):
    x = c.sx//2
    c.disc(x, 0, 2, 2, "stone_bricks")
    for y in range(1, c.sy):
        c.set(x, y, 2, RED if (y//2)%2 else WHITE)
    if alt:
        c.fill(1, 6, 1, 5, 6, 3, STEEL)
        for u in (1, 5):
            c.fill(u-1, 4, 3, u+1, 7, 3, WHITE)
            c.set(u, 6, 4, "gray_concrete")
    else:
        for y in (5, 9):
            c.disc(x, y, 2, 2, STEEL)
            for u in (0, 4):
                c.fill(u, y-1, 2, u, y+1, 2, "quartz_pillar")
    c.set(x, c.sy-1, 2, LIGHT)


def solar_panel(c, alt):
    for x in range(c.sx):
        for z in range(c.sz):
            y = 2+abs(x-4)//2 if alt else 4-z//2
            if x in (1, c.sx-2) and z in (1, 3):
                c.fill(x, 0, z, x, y-1, z, STEEL)
            c.set(x, y, z, "blue_stained_glass" if (x+z)%2 else "daylight_detector")
