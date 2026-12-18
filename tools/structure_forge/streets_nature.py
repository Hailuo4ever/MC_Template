"""Compact green plots. Water below the walk plane is enclosed on all sides."""

from math import cos, sin, sqrt


def _plot(name, first, second, style="taiga", ground=1):
    return "nature", name, name, ground, style, first, second


CATALOG = [
    _plot("pond", ("willow", (17, 11, 15)), ("twin_lily", (21, 9, 17)), ground=2),
    _plot("waterfall_rockery", ("cascading", (17, 12, 17)), ("split", (21, 11, 15)), ground=2),
    _plot("knoll", ("lookout", (17, 11, 17)), ("terraced", (21, 10, 17))),
    _plot("boulder_cluster", ("mossy", (15, 8, 15)), ("standing", (19, 10, 17)), "savanna"),
    _plot("mini_forest", ("winding", (17, 11, 19)), ("birch", (21, 13, 21))),
    _plot("bamboo_grove", ("lantern", (15, 11, 17)), ("gated", (17, 13, 21))),
    _plot("orchard", ("apple", (17, 9, 17)), ("terraced", (21, 11, 19)), "savanna"),
    _plot("pocket_park", ("flower", (15, 8, 15)), ("pergola", (19, 10, 17))),
    _plot("beach_oasis", ("palm", (19, 12, 17)), ("lagoon", (21, 12, 21)), "desert", ground=2),
]

STONE = "stone_bricks"
WOOD = "spruce_planks"
POST = "stripped_spruce_log"
GRASS = "grass_block"
WATER = "water[level=0]"
LEAVES = "oak_leaves[persistent=true]"
FLOWERS = ("poppy", "azure_bluet", "allium", "blue_orchid", "oxeye_daisy", "dandelion")


def _base(c, surface=GRASS):
    if c.ground == 2:
        c.fill(0, 0, 0, c.sx-1, 0, c.sz-1, "clay")
    c.fill(0, c.ground-1, 0, c.sx-1, c.ground-1, c.sz-1, surface)


def _pool(c, x, z, rx, rz):
    for dx in range(-rx, rx+1):
        for dz in range(-rz, rz+1):
            d = (dx/rx)**2 + (dz/rz)**2
            if d <= 1:
                c.set(x+dx, 1, z+dz, WATER)
            elif d < 1.4:
                c.set(x+dx, 1, z+dz, "mossy_cobblestone" if (dx+dz)%4 else "stone")


def _tree(c, x, y, z, h=4, species="oak", fruit=False):
    leaves = f"{species}_leaves[persistent=true]"
    for dy, r in enumerate((2, 2, 1, 0)):
        c.disc(x, y+h-2+dy, z, r, leaves)
    c.fill(x, y, z, x, y+h-1, z, species+"_log")
    if fruit:
        c.set(x-2, y+h-2, z, "red_wool")
        c.set(x+1, y+h-1, z+2, "red_wool")
        c.set(x, y+h-2, z-2, "red_wool")


def _willow(c, x, z, h):
    c.fill(x, 2, z, x, h, z, "dark_oak_log")
    for dx, dz in ((0, 1), (1, 0), (-1, 0), (0, -1)):
        c.line(x, h-3, z, x+2*dx, h, z+2*dz, "dark_oak_log")
    for y, r in enumerate((3, 3, 2, 1), h-1):
        c.disc(x, y, z, r, LEAVES)
    for dx, dz in ((-3, 1), (-2, 2), (3, -1), (2, 2), (1, -3), (-1, 3)):
        c.fill(x+dx, 3+(dx+dz)%3, z+dz, x+dx, h-1, z+dz, LEAVES)


def _bench(c, x, y, z):
    c.fill(x-1, y, z, x+1, y, z, "oak_stairs[facing=north]")
    for u in (x-2, x+2):
        c.set(u, y, z, POST)
        c.set(u, y+1, z, "spruce_slab")


def _path(c, alt):
    m = c.sx//2
    for z in range(c.sz):
        x = m + (0 if alt else round(2*sin((c.sz-1-z)*0.4)))
        c.fill(x-1, c.ground-1, z, x+1, c.ground-1, z, "stone" if alt else "coarse_dirt")


def pond(c, alt):
    _base(c)
    m, n = c.sx//2, c.sz//2
    if alt:
        for side in (-1, 1):
            _pool(c, m+side*5, n, 4, 5)
        _willow(c, 3, 3, 6)
        _willow(c, c.sx-4, 3, 6)
        c.fill(m-1, 1, 0, m+1, 1, c.sz-1, WOOD)
        for x in (m-1, m+1):
            for z in (n-4, n, n+4):
                c.set(x, 2, z, POST)
                c.set(x, 3, z, "lantern")
    else:
        _pool(c, m, n, 6, 4)
        _pool(c, m+3, n-2, 3, 3)
        _willow(c, 3, 3, 8)
        _bench(c, 12, 2, 12)
        c.fill(m-1, 1, n+3, m+1, 1, c.sz-1, "oak_planks")
    for (x, y, z), material in list(c.blocks.items()):
        if material == WATER and (5*x+7*z)%11==0 and (x, y+1, z) not in c.blocks:
            c.set(x, 2, z, "lily_pad")


def _boulder(c, x, y, z, radius, height, moss):
    # A tapered, uneven silhouette with a broad, planted base.
    for dy in range(height):
        r = radius*sqrt(1-(dy/height)**2)
        for dx in range(-radius, radius+1):
            for dz in range(-radius, radius+1):
                if (dx+0.3*sin(dy))**2 + (dz+0.4*cos(dy))**2 <= (r+0.1)**2:
                    i = (x+dx+3*dz+dy)%5
                    stone = ("mossy_cobblestone" if moss else "granite", "andesite", "stone", "stone", "cobblestone")[i]
                    c.set(x+dx, y+dy, z+dz, stone)


def waterfall_rockery(c, alt):
    _base(c)
    mid = c.sx//2
    _pool(c, mid, 9, mid-2, 4)
    for x in range(3, c.sx-3, 3):
        _boulder(c, x, 2, 3, 3, 5+(x+1)%5, True)
    # Glass lips retain the sources. Each step has a full stone floor and sides.
    for x in ((mid-4, mid+4) if alt else (mid,)):
        for level in range(3):
            y = 3+level*2
            z = 8-level*2
            c.fill(x-2, 2, z-1, x+2, y, z, "mossy_stone_bricks")
            c.fill(x-1, y, z, x+1, y, z, WATER)
            c.fill(x-1, 2, z+1, x+1, y, z+1, "light_blue_stained_glass")
            c.set(x, y-1, z, "sea_lantern")
    if alt:
        _tree(c, mid, 2, 3, 5, "birch")
        c.fill(mid, 1, 8, mid, 1, c.sz-1, STONE)
    else:
        _boulder(c, 3, 2, 10, 2, 3, True)
        _boulder(c, c.sx-4, 2, 7, 2, 4, True)
        _bench(c, mid+4, 2, 14)


def knoll(c, alt):
    _base(c)
    m = c.sx//2
    if alt:
        for level in range(1, 5):
            c.fill(level, level, level, c.sx-1-level, level, 13-level, GRASS)
            c.fill(level, level, 13-level, c.sx-1-level, level, 13-level, "mossy_stone_bricks")
        _tree(c, m-4, 5, 6, 3)
        _tree(c, m+4, 5, 6, 3)
        _bench(c, m, 5, 6)
    else:
        for level in range(1, 5):
            c.disc(m, level, 6, 7-level, GRASS)
        c.fill(m-2, 4, 4, m+2, 4, 8, WOOD)
        for x in (m-2, m+2):
            for z in (4, 8):
                c.fill(x, 5, z, x, 8, z, POST)
        for dx in range(-3, 4):
            y = 10-abs(dx)//2
            c.fill(m+dx, y, 3, m+dx, y, 9, "spruce_planks")
    for y in range(1, 5):
        z = 13-y
        c.fill(m-1, y, z, m+1, y, z, "stone_brick_stairs[facing=north]")
    c.fill(m-1, 0, 13, m+1, 0, c.sz-1, "coarse_dirt")


def boulder_cluster(c, alt):
    _base(c)
    if alt:
        for x, z in ((3, 6), (8, 3), (13, 4), (15, 10), (4, 12)):
            _boulder(c, x, 1, z, 2, 6+x%4, False)
        c.fill(8, 7, 3, 13, 7, 4, "granite")
        c.disc(9, 0, 9, 3, "coarse_dirt")
    else:
        for x, z, r, h in ((4, 4, 3, 5), (9, 5, 3, 7), (10, 10, 2, 3), (3, 10, 2, 2)):
            _boulder(c, x, 1, z, r, h, True)
        for x, z in ((2, 7), (6, 9), (7, 11), (12, 7), (5, 12)):
            c.set(x, 1, z, "fern")


def mini_forest(c, alt):
    _base(c)
    _path(c, alt)
    if alt:
        for x in (2, 6, 14, 18):
            for z in (3, 8, 13, 18):
                _tree(c, x, 1, z, 5+(3*x+z)%5, "birch" if (x+z)%4 else "oak")
        _bench(c, 6, 1, 10)
        c.fill(7, 0, 11, 13, 0, 11, "coarse_dirt")
    else:
        for i, (x, z) in enumerate(((3, 2), (13, 3), (2, 7), (11, 8), (3, 12), (14, 14), (4, 16))):
            _tree(c, x, 1, z, 4+i%4, "oak" if i%2 else "birch")
        for x in (1, 15):
            c.fill(x, 1, 9, x, 1, 12, "oak_log[axis=z]")
            c.set(x, 2, 10, LEAVES)
    for x in range(1, c.sx-1):
        for z in range(1, c.sz-1):
            if (x*7+z)%9 == 0 and c.blocks[x, 0, z] == GRASS and (x, 1, z) not in c.blocks:
                c.set(x, 1, z, "fern" if (x+z)%2 else "red_tulip")


def bamboo_grove(c, alt):
    _base(c)
    _path(c, alt)
    # Reserve the full eave span so the roof cannot split a bamboo stalk.
    half_width = 4 if alt else 3
    for x in range(1, c.sx-1):
        for z in range(1, c.sz-1):
            if (x*3+z*5)%7 > 1 or c.blocks[x, 0, z] != GRASS:
                continue
            if abs(x-c.sx//2) <= half_width and z >= c.sz-5:
                continue
            height = c.sy-1 - (x+z*3)%6
            for y in range(1, height+1):
                leaves = "large" if y >= height-1 else ("small" if y==height-2 else "none")
                c.set(x, y, z, f"bamboo[age=1,leaves={leaves},stage=1]")
    if alt:
        mid, z = c.sx//2, c.sz-3
        for x in (mid-2, mid+2):
            c.fill(x, 1, z, x, 6, z, "red_terracotta")
        c.fill(mid-3, 5, z, mid+3, 5, z, "dark_oak_log[axis=x]")
        c.fill(mid-half_width, 7, z-1, mid+half_width, 7, z+1, "dark_prismarine")
    else:
        for z in (2, 6, 10, 14):
            x = c.sx//2+round(2*sin((c.sz-1-z)*0.4))+2
            c.set(x, 1, z, "mossy_cobblestone")
            c.set(x, 2, z, "lantern")
            # Clear stalks at lantern locations, including the upper sections.
            c.fill(x, 3, z, x, c.sy-1, z, "air")


def orchard(c, alt):
    _base(c)
    mid = c.sx//2
    if alt:
        for i, z in enumerate((14, 9, 4)):
            c.fill(1, 0, z-2, c.sx-2, i, z+2, GRASS)
            for x in (3, 8, 13, 18):
                _tree(c, x, i+1, z, 4+i, "acacia", fruit=True)
            if i:
                c.fill(mid-1, i, z+2, mid+1, i, z+2, "oak_stairs[facing=north]")
    else:
        for x in (3, 8, 13):
            for z in (2, 7, 12):
                _tree(c, x, 1, z, 4, fruit=True)
        c.fill(0, 0, 14, c.sx-1, 0, 15, "coarse_dirt")
    for x in (2, 3, c.sx-4):
        c.set(x, 1, c.sz-2, "barrel")
    c.set(3, 2, c.sz-2, "melon")


def pocket_park(c, alt):
    _base(c)
    m, n = c.sx//2, c.sz//2
    c.fill(m-1, 0, 0, m+1, 0, c.sz-1, STONE)
    c.fill(0, 0, n-1, c.sx-1, 0, n+1, STONE)
    for x in (m-4, m+4):
        _bench(c, x, 1, n-2)
        for dx in range(-1, 2):
            for z in range(n+3, n+6):
                c.set(x+dx, 1, z, FLOWERS[(x+dx+z)%len(FLOWERS)])
    if alt:
        for x in (m-3, m+3):
            for z in (1, 5, 9):
                c.fill(x, 1, z, x, 5, z, POST)
            c.fill(x, 5, 0, x, 5, 10, "spruce_log[axis=z]")
        for z in range(0, 11, 2):
            c.fill(m-4, 6, z, m+4, 6, z, "spruce_log[axis=x]")
            c.fill(m-3, 7, z, m-1, 7, z, LEAVES)
        for x in (2, c.sx-3):
            _tree(c, x, 1, 2, 6)
    else:
        c.disc(m, 0, n, 4, "coarse_dirt")
        c.disc(m, 1, n, 2, "bricks")
        c.disc(m, 1, n, 1, GRASS)
        for dx in range(-1, 2):
            for dz in range(-1, 2):
                c.set(m+dx, 2, n+dz, FLOWERS[(dx+dz)%len(FLOWERS)])
        for x in (2, c.sx-3):
            _tree(c, x, 1, 2, 4)


def _palm(c, x, z, sign):
    c.line(x-sign, 2, z, x, 8, z, "jungle_log")
    for dx, dz in ((1, 0), (-1, 0), (0, -1), (0, 1), (1, 1), (-1, -1), (1, -1), (-1, 1)):
        length = 2 if dx and dz else 3
        for i in range(length+1):
            c.set(x+dx*i, 10-abs(i-1), z+dz*i, "jungle_leaves[persistent=true]")
    c.set(x, 10, z, "jungle_leaves[persistent=true]")
    c.set(x, 11, z, "jungle_leaves[persistent=true]")
    c.set(x+1, 8, z, "brown_wool")


def beach_oasis(c, alt):
    _base(c, "sand")
    m, n = c.sx//2, c.sz//2
    if alt:
        _pool(c, m, n, 8, 7)
        c.disc(m, 1, n, 3, "sand")
        _palm(c, m, n, 1)
        c.fill(m-1, 1, n+3, m+1, 1, c.sz-1, "jungle_planks")
        _palm(c, 4, 4, -1)
    else:
        _pool(c, m-1, n-1, 6, 4)
        _palm(c, 4, 4, 1)
        _palm(c, c.sx-4, n, -1)
        c.fill(m-1, 1, n+5, m+1, 1, c.sz-1, "sandstone")
        for x in (5, 12):
            c.set(x, 2, n+5, "birch_stairs[facing=north]")
            c.fill(x, 2, n+6, x, 2, n+7, "birch_slab")
