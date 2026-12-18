"""Bridges, stations and street modules. The long axis of a crossing is Z."""

from math import sqrt


def _road(name, ground, first, second, style="taiga"):
    return "road_structure", name, name, ground, style, first, second


CATALOG = [
    _road("arch_bridge", 2, ("lantern", (15, 9, 17)), ("red_moon", (17, 12, 19))),
    _road("stone_bridge", 2, ("balustraded", (15, 7, 15)), ("twin_arch", (19, 10, 19)), "desert"),
    _road("wooden_bridge", 2, ("rope", (13, 7, 15)), ("covered", (15, 10, 19))),
    _road("covered_corridor", 1, ("red_column", (11, 10, 19)), ("arched", (11, 11, 17)), "desert"),
    _road("pedestrian_overpass", 1, ("steel", (21, 10, 15)), ("glass", (23, 13, 17))),
    _road("railway_crossing", 1, ("cottage", (19, 10, 15)), ("signal_box", (21, 12, 17))),
    _road("riverbank_dock", 2, ("sailboat", (19, 11, 17)), ("boathouse", (21, 10, 19))),
    _road("inline_crosswalk", 1, ("striped", (9, 3, 9)), ("illuminated", (15, 7, 11))),
    _road("inline_roundabout", 1, ("rose", (17, 5, 17)), ("obelisk", (21, 11, 21))),
    _road("inline_tunnel", 1, ("masonry", (11, 10, 15)), ("ribbed", (13, 12, 19))),
    _road("inline_underpass", 3, ("sunken", (11, 7, 19)), ("colonnaded", (15, 10, 23))),
    _road("inline_interchange", 1, ("concrete", (19, 10, 19)), ("truss", (23, 13, 23))),
    _road("inline_steps_ramp", 1, ("stone", (9, 8, 13)), ("split", (13, 9, 17))),
]


STONE = "stone_bricks"
BRICK = "bricks"
WOOD = "spruce_planks"
POST = "stripped_spruce_log"
RED = "red_concrete"
STEEL = "iron_block"
LIGHT = "sea_lantern"
GLASS = "light_blue_stained_glass"
DECK = "smooth_stone"
ROAD = "gray_concrete"
SLAB = "stone_brick_slab"
WATER = "water[level=0]"


def _channel(c):
    """A lined, still channel between two grassy banks."""
    c.fill(0, 0, 0, c.sx-1, 0, c.sz-1, "cobblestone")
    c.fill(0, 1, 0, c.sx-1, 1, c.sz-1, "grass_block")
    c.fill(0, 1, 2, c.sx-1, 1, c.sz-3, STONE)
    c.fill(1, 1, 3, c.sx-2, 1, c.sz-4, WATER)
    for z in (1, c.sz-2):
        for x in (1, 2, c.sx-3, c.sx-2):
            c.set(x, 2, z, "fern" if x%2 else "azure_bluet")
    for z in range(4, c.sz-3, 4):
        c.set(2 if z%8 else c.sx-3, 2, z, "lily_pad")


def _lamp(c, x, y, z, pole):
    c.fill(x, y, z, x, y+1, z, pole)
    c.set(x, y+2, z, LIGHT)
    c.set(x, y+3, z, SLAB)


def arch_bridge(c, alt):
    _channel(c)
    m, center = c.sx//2, c.sz//2
    material = "dark_oak_planks" if alt else STONE
    # Flat approaches, half-block rise toward the central keystone.
    for z in range(c.sz):
        inset = min(z, c.sz-1-z)
        height = 1 + max(0, inset-1)//2
        c.fill(m-2, height, z, m+2, height, z, material)
        if 1 < inset < center and inset%2 == 0:
            c.fill(m-1, height+1, z, m+1, height+1, z, "dark_oak_slab" if alt else SLAB)
        for x in (m-2, m+2):
            c.set(x, height+1, z, RED if alt else "chiseled_stone_bricks")
            if inset in (1, center-1):
                _lamp(c, x, height+1, z, RED if alt else STONE)
    if alt:
        for x in (m-3, m+3):
            c.fill(x, 1, center, x, 10, center, RED)
        for x in range(m-4, m+5):
            h = 11-abs(m-x)//2
            c.fill(x, h, center-1, x, h, center+1, "dark_prismarine")


def stone_bridge(c, alt):
    _channel(c)
    m = c.sx//2
    radius = 3 if alt else 2
    c.fill(m-radius, 1, 0, m+radius, 1, c.sz-1, "sandstone" if alt else STONE)
    for x in (m-radius, m+radius):
        for z in range(2, c.sz-2):
            c.set(x, 2, z, "cut_sandstone" if alt else "chiseled_stone_bricks")
            if z % 2 == 0:
                c.set(x, 3, z, "sandstone_slab" if alt else SLAB)
    for z in (3, c.sz-4):
        if alt:
            for x in (m-3, m+3):
                c.fill(x, 2, z-1, x, 7, z+1, "smooth_sandstone")
                c.fill(x, 7, z-1, (x+m)//2, 7, z+1, "cut_sandstone")
            c.fill(m-4, 8, z-1, m+4, 8, z+1, "cut_sandstone")
            c.fill(m-1, 9, z, m+1, 9, z, "cyan_terracotta")
            c.set(m, 7, z, LIGHT)
        else:
            for x in (m-2, m+2):
                _lamp(c, x, 3, z, STONE)


def wooden_bridge(c, alt):
    _channel(c)
    m = c.sx//2
    c.fill(m-2, 1, 0, m+2, 1, c.sz-1, WOOD)
    for x in (m-2, m+2):
        for z in range(1, c.sz-1):
            if alt:
                c.set(x, 2, z, "spruce_fence[north=true,south=true]")
            else:
                c.set(x, 2+abs(z-c.sz//2)//3, z, "chain[axis=z]")
        for z in (1, c.sz-2):
            _lamp(c, x, 3, z, POST)
            c.set(x, 2, z, POST)
        if alt:
            for z in range(2, c.sz-2, 4):
                c.fill(x, 2, z, x, 6, z, POST)
                c.fill(m-2, 6, z, m+2, 6, z, "spruce_log[axis=x]")
    if alt:
        for x in range(m-3, m+4):
            y = 9-abs(x-m)
            c.fill(x, y, 0, x, y, c.sz-1, "dark_oak_planks")


def covered_corridor(c, alt):
    mid = c.sx//2
    c.fill(1, 0, 0, 9, 0, c.sz-1, "sandstone" if alt else STONE)
    for x in (2, 8):
        c.fill(x, 1, 1, x, 1, c.sz-2, "cut_sandstone" if alt else RED)
        c.fill(x, 6, 0, x, 6, c.sz-1, "sandstone" if alt else "dark_oak_log[axis=z]")
        for z in range(0, c.sz, 4 if alt else 6):
            c.fill(x, 1, z, x, 6, z, "quartz_pillar" if alt else RED)
            c.fill(2, 6, z, 8, 6, z, "chiseled_sandstone" if alt else "dark_oak_planks")
            for dz in (-1, 1):
                if 0 <= z+dz < c.sz:
                    c.set(x, 5, z+dz, "sandstone" if alt else "yellow_terracotta")
            c.set(mid, 6, z, LIGHT)
    for x in range(11):
        off = abs(x-mid)
        if alt:
            y = 7 + round(3*sqrt(1-(off/5)**2))
            c.fill(x, y, 0, x, y, c.sz-1, "smooth_sandstone")
        else:
            for z in range(c.sz):
                y = 9-min(off, 3)+int(off==5 and z in (0, c.sz-1))
                c.set(x, y, z, "dark_prismarine" if off else "yellow_terracotta")


def pedestrian_overpass(c, alt):
    m, n = c.sx//2, c.sz//2
    c.fill(0, 0, 0, c.sx-1, 0, c.sz-1, STONE)
    c.fill(m-3, 0, 0, m+3, 0, c.sz-1, "stone")
    for x in (m-7, m+7):
        for z in (n-1, n+1):
            c.fill(x, 1, z, x, 5, z, STEEL)
        sign = 1 if x < m or alt else -1
        for step in range(6):
            z = n+sign*(7-step)
            c.fill(x-1, step+1, z, x+1, step+1, z,
                   "stone_brick_stairs[facing=" + ("north" if sign>0 else "south") + "]")
            for u in (x-2, x+2):
                c.fill(u, step, z, u, step+2, z, "cyan_concrete" if alt else STEEL)
    c.fill(m-8, 6, n-1, m+8, 6, n+1, DECK)
    for z in (n-2, n+2):
        c.fill(m-5, 7, z, m+5, 8 if alt else 7, z, GLASS if alt else "iron_bars[east=true,west=true]")
    if alt:
        for z in range(n-2, n+3):
            y = 12-abs(z-n)
            c.fill(m-9, y, z, m+9, y, z, GLASS)
        for x in range(m-9, m+10, 3):
            for z in (n-2, n+2):
                c.fill(x, 6, z, x, 10, z, STEEL)
    else:
        for x in (m-4, m+4):
            c.fill(x, 7, n-2, x, 8, n-2, STEEL)
            c.set(x, 9, n-2, LIGHT)


def railway_crossing(c, alt):
    m, n = c.sx//2, c.sz//2
    c.fill(0, 0, 0, c.sx-1, 0, c.sz-1, "grass_block")
    for z in ([n-1, n+1] if alt else [n]):
        for x in range(c.sx):
            c.fill(x, 0, z-1, x, 0, z+1, WOOD if x%2 else "cobblestone")
        c.fill(0, 1, z, c.sx-1, 1, z, "rail[shape=east_west]")
    c.fill(m-2, 0, 0, m+2, 0, c.sz-1, STONE)
    for sign in (-1, 1):
        x, z = m+sign*3, n+sign*3
        c.fill(x, 1, z, x, 4, z, STEEL)
        c.fill(x-1, 5, z, x+1, 5, z, "black_concrete")
        c.set(x-1, 5, z, "redstone_block")
        c.set(x+1, 5, z, LIGHT)
        for i in range(6):
            c.set(x-sign, i+2, z, RED if i%2 else "white_concrete")
    h = 8 if alt else 4
    c.fill(1, 0, 1, 6, 0, 4, STONE)
    c.walls(1, 1, 1, 6, h, 4, BRICK if alt else WOOD)
    c.walls(1, h-1, 1, 6, h, 4, GLASS)
    c.fill(3, 1, 4, 3, 2, 4, "air")
    if alt:
        c.fill(0, h+1, 0, 7, h+1, 5, DECK)
        c.fill(4, h+2, 3, 4, h+3, 3, STEEL)
        c.set(4, h+3, 3, LIGHT)
    else:
        for x in range(8):
            y = 5+min(x, 7-x)
            c.fill(x, y, 0, x, y, 5, BRICK)
        c.fill(2, 6, 1, 2, 9, 1, "stone_bricks")


def riverbank_dock(c, alt):
    m, end = c.sx//2, c.sz-1
    c.fill(0, 0, 0, c.sx-1, 0, end, "clay")
    c.fill(0, 1, 0, c.sx-1, 1, end, STONE)
    c.fill(1, 1, 1, c.sx-2, 1, end-3, WATER)
    c.fill(m-1, 1, 3, m+1, 1, end, WOOD)
    c.fill(m-5, 1, 3, m+4, 1, 5, WOOD)
    for z in (3, 5, end-4):
        for x in (m-2, m+2):
            c.fill(x, 1, z, x, 2, z, POST)
            c.set(x, 3, z, "spruce_slab")
    x, z = m-5, 9
    c.fill(x-1, 2, z-2, x+1, 2, z+2, "oak_planks")
    for u in (x-1, x+1):
        c.fill(u, 3, z-2, u, 3, z+2, "dark_oak_slab")
    for v in (z-3, z+3):
        c.fill(x, 2, v, x, 3, v, WOOD)
    if alt:
        c.fill(m+2, 1, 6, m+7, 1, end-1, WOOD)
        for u in (m+2, m+7):
            for v in range(6, end, 5):
                c.fill(u, 2, v, u, 6, v, POST)
        for dx in range(8):
            y = 6+min(dx, 7-dx)
            c.fill(m+1+dx, y, 5, m+1+dx, y, end, "dark_oak_planks")
        c.fill(m+5, 2, end-3, m+6, 3, end-2, "barrel")
    else:
        c.fill(x, 3, z, x, 10, z, POST)
        for y in range(5, 10):
            c.fill(x+1, y, z, x+1+(9-y)//2, y, z, "white_wool")
        c.set(x-1, 10, z, "red_wool")


# The following six families connect to roads via symmetrical jigsaw ports.
# They are intentionally excluded from the roadside sampler.
def inline_crosswalk(c, alt):
    mid, n = c.sx//2, c.sz//2
    c.fill(0, 0, 0, c.sx-1, 0, c.sz-1, "black_concrete")
    for x in range(1, c.sx-1, 2):
        c.fill(x, 0, n-2, x, 0, n+2, "white_concrete")
    for x in (0, c.sx-1):
        c.fill(x, 0, 0, x, 0, c.sz-1, STONE)
        if alt:
            c.fill(x, 1, n, x, 6, n, STEEL)
            c.fill(x, 6, n, (x+mid)//2, 6, n, STEEL)
            c.set((x+mid)//2, 5, n, LIGHT)
        else:
            c.fill(x, 1, n, x, 2, n, "yellow_concrete")


def inline_roundabout(c, alt):
    m = c.sx//2
    c.disc(m, 0, m, m-1, ROAD)
    c.fill(0, 0, m-2, c.sx-1, 0, m+2, ROAD)
    c.fill(m-2, 0, 0, m+2, 0, c.sz-1, ROAD)
    c.disc(m, 0, m, 4, STONE)
    c.disc(m, 1, m, 3, "grass_block")
    for dx, dz in [(0, 2), (2, 0), (0, -2), (-2, 0)]:
        c.set(m+dx, 2, m+dz, "poppy")
    if alt:
        for y in range(2, 10):
            c.disc(m, y, m, int(y<5), "quartz_block")
        c.set(m, 10, m, LIGHT)
    else:
        c.disc(m, 2, m, 1, "oak_leaves[persistent=true]")
        c.set(m, 3, m, LIGHT)
        c.set(m, 4, m, SLAB)


def inline_tunnel(c, alt):
    m = c.sx//2
    c.fill(0, 0, 0, c.sx-1, 0, c.sz-1, ROAD)
    for z in range(c.sz):
        trim = z%3==0 if alt else z in (0, c.sz-1)
        r = m-1 if trim else m
        material = (STEEL if alt else BRICK) if trim else STONE
        for sign in (-1, 1):
            c.fill(m+sign*r, 1, z, m+sign*r, 4, z, material)
        for x in range(-r, r+1):
            low = round(sqrt(r*r-x*x))
            high = round(sqrt((r+1)**2-x*x))
            c.fill(m+x, 4+low, z, m+x, min(4+high, c.sy-1), z, material)
        if z%4 == 0:
            c.set(m, 3+r, z, LIGHT)


def inline_underpass(c, alt):
    # Minimum world surface_y = 10. Carve the submerged road explicitly.
    m, n = c.sx//2, c.sz//2
    for z in range(c.sz):
        y = max(0, 2-min(z, c.sz-1-z)//2)
        c.fill(0, 0, z, c.sx-1, 2, z, STONE)
        c.fill(m-3, y, z, m+3, y, z, ROAD)
        c.fill(m-3, y+1, z, m+3, 4, z, "air")
        if abs(z-n) <= (4 if alt else 2):
            for x in (m-4, m+4):
                if not alt or (z-n)%2==0:
                    c.fill(x, 3, z, x, 5, z, "quartz_pillar" if alt else STONE)
            c.fill(0, 5, z, c.sx-1, 5, z, DECK)
            if z==n:
                c.set(m, 5, z, LIGHT)
    for z in (n-4, n+4) if alt else (n-2, n+2):
        c.fill(0, 6, z, c.sx-1, 6, z, "iron_bars[west=true,east=true]")
        if alt:
            for x in (1, c.sx-2):
                c.fill(x, 6, z, x, 8, z, STEEL)
                c.set(x, 9, z, LIGHT)


def inline_interchange(c, alt):
    m = c.sx//2
    c.fill(m-3, 0, 0, m+3, 0, c.sz-1, ROAD)
    for x in (m-5, m+5):
        c.fill(x-1, 0, m-1, x+1, 5, m+1, DECK)
        c.fill(x-1, 5, m-3, x+1, 5, m+3, DECK)
    c.fill(0, 6, m-3, c.sx-1, 6, m+3, ROAD)
    for z in (m-3, m+3):
        c.fill(0, 7, z, c.sx-1, 7, z, DECK)
        if alt:
            c.fill(0, 12, z, c.sx-1, 12, z, STEEL)
            for x in range(0, c.sx, 4):
                c.line(x, 7 if x%8==0 else 12, z, min(x+4, c.sx-1), 12 if x%8==0 else 7, z, RED)
        else:
            for x in (1, c.sx-2):
                c.set(x, 8, z, STEEL)
                c.set(x, 9, z, LIGHT)


def inline_steps_ramp(c, alt):
    mid = c.sx//2
    for z in range(c.sz):
        rise = max(0, min(8, c.sz-3-z))
        y = rise//2
        c.fill(0, 0, z, c.sx-1, y, z, STONE)
        if rise%2:
            c.fill(1, y+1, z, c.sx-2, y+1, z, SLAB)
        if alt:
            h = min(4, max(0, c.sz-4-z))
            c.fill(mid+2, 0, z, c.sx-2, h, z, WOOD)
            if 0 < h <= 4 and z >= c.sz-8:
                c.fill(mid+2, h, z, c.sx-2, h, z, "spruce_stairs[facing=north]")
            c.fill(mid+1, y+1, z, mid+1, h+1, z, "dark_oak_planks")
        for x in (0, c.sx-1):
            c.fill(x, y+1, z, x, y+2, z, "stone_bricks")
            if z%6 == 0:
                c.set(x, y+3, z, LIGHT)
