"""Schools, shops, public services, sports and industry. Coordinates are local XYZ."""

from math import sqrt

from .priority_details import (BEAM, BLUE, BRICK, GLASS, GOLD, IRON, LAMP, QUARTZ, RED,
                               SLATE, STONE, WHITE, WOOD, arch, bench, clock, gable,
                               lantern, shaft)


def _wing(c, x1, z1, x2, z2, floors, wall, trim, glass=GLASS, bay=4):
    """Five blocks per floor, staggered glass bays between the corner piers."""
    c.fill(x1, 0, z1, x2, 0, z2, STONE)
    for i in range(floors):
        y = 5*i
        c.walls(x1, y+1, z1, x2, y+4, z2, wall)
        for p in range(x1+1, x2):
            if (p-x1) % bay:
                for q in (z1, z2):
                    c.fill(p, y+2, q, p, y+3, q, glass)
        for q in range(z1+1, z2):
            if (q-z1) % bay:
                for p in (x1, x2):
                    c.fill(p, y+2, q, p, y+3, q, glass)
        c.fill(x1, y+5, z1, x2, y+5, z2, trim)
        c.set((x1+x2)//2, y+5, (z1+z2)//2, LAMP)


def _lobby(c, x, z, trim, door="oak"):
    """Recessed entrance and projecting cornice at the street edge."""
    c.fill(x-2, 0, z-1, x+2, 0, z+1, STONE)
    c.fill(x-2, 1, z, x+2, 4, z, GLASS)
    for p in (x-2, x+2):
        c.fill(p, 1, z, p, 4, z, trim)
    c.fill(x-2, 4, z, x+2, 4, z+1, trim)
    c.set(x, 4, z+1, LAMP)
    if door:
        c.door(x, 1, z, door)
    else:
        c.fill(x-1, 1, z, x+1, 3, z, "air")


def _flag(c, x, y, z, height, color):
    c.fill(x, y, z, x, y+height, z, "iron_bars")
    c.fill(x+1, y+height-1, z, x+3, y+height, z, color)
    c.set(x+3, y+height-2, z, color)


def school(c, v):
    x, front = c.entry_x, c.sz - 2
    if v == 0:
        # A brick courtyard, the open part of the U faces south.
        _wing(c, 1, 1, 23, 8, 2, BRICK, QUARTZ)
        for a in (1, 17):
            _wing(c, a, 8, a+6, 18, 2, BRICK, QUARTZ, bay=3)
            c.walls(a, 11, 8, a+6, 11, 18, "brick_slab")
            bench(c, a+1, 1, 14, 4)
            c.fill(a+1, 2, 9, a+5, 3, 9, "green_concrete")
        c.fill(8, 0, 9, 16, 0, 20, "grass_block")
        c.fill(11, 0, 8, 13, 0, 20, "polished_andesite")
        c.fill(8, 1, 15, 10, 1, 17, STONE)
        _flag(c, 9, 2, 16, 10, "red_wool")
        c.fill(9, 6, 8, 15, 13, 8, BRICK)
        c.fill(9, 14, 7, 15, 14, 9, QUARTZ)
        clock(c, x, 10, 9)
        _lobby(c, x, 8, QUARTZ, None)
    elif v == 1:
        _wing(c, 1, 1, 21, 9, 2, WHITE, "cyan_terracotta")
        _wing(c, 1, 9, 8, 17, 2, WHITE, BLUE)
        gable(c, 0, 0, 22, 10, 11, 4, BLUE, WHITE, trim="light_blue_concrete")
        gable(c, 0, 8, 9, 18, 11, 3, BLUE, WHITE)
        c.walls(8, 1, 8, 14, 15, 14, "cyan_stained_glass")
        for y in range(1, 15):
            c.fill(9, y, 9+(y % 5), 11, y, 9+(y % 5), QUARTZ)
        c.fill(7, 16, 7, 15, 16, 15, WHITE)
        c.fill(8, 0, 14, 14, 0, 18, "polished_andesite")
        c.walls(8, 1, 14, 14, 4, 17, GLASS)
        c.fill(9, 1, 8, 13, 3, 16, "air")
        c.fill(7, 5, 13, 15, 5, 18, BLUE)
        _lobby(c, x, front, WHITE, "birch")
    else:
        _wing(c, 1, 2, 21, 12, 2, "sandstone", QUARTZ, bay=5)
        c.fill(0, 0, 12, 22, 0, 16, QUARTZ)
        for a in (2, 5, 8, 14, 17, 20):
            c.fill(a, 1, 14, a, 9, 14, "quartz_pillar")
            c.set(a, 9, 14, "chiseled_quartz_block")
        c.fill(0, 10, 1, 22, 10, 15, QUARTZ)
        gable(c, 2, 9, 20, 16, 10, 3, "cut_sandstone", QUARTZ)
        c.fill(9, 11, 5, 13, 12, 9, "cut_sandstone")
        for a in (9, 13):
            for b in (5, 9):
                c.fill(a, 13, b, a, 15, b, QUARTZ)
        c.fill(8, 16, 4, 14, 16, 10, "dark_prismarine")
        c.set(x, 15, 7, "bell[attachment=ceiling,facing=south]")
        _lobby(c, x, 12, "cut_sandstone", None)


def _medical_cross(c, x, y, z):
    c.fill(x-2, y-2, z, x+2, y+2, z, QUARTZ)
    c.fill(x, y-2, z, x, y+2, z, RED)
    c.fill(x-2, y, z, x+2, y, z, RED)
    for a in (-2, 2):
        for b in (-2, 2):
            c.set(x+a, y+b, z, LAMP)


def hospital(c, v):
    x, front = c.entry_x, c.sz-2
    if v == 0:
        _wing(c, 1, 1, 19, 12, 3, WHITE, QUARTZ, bay=5)
        c.walls(7, 1, 12, 13, 15, front, WHITE)
        c.fill(8, 1, 11, 12, 3, front-1, "air")
        for p in (7, 13):
            c.fill(p, 5, front, p, 14, front, "cyan_stained_glass")
        c.fill(1, 4, 12, 19, 4, front+1, RED)
        for p in (2, 18):
            c.fill(p, 1, front, p, 3, front, QUARTZ)
        c.disc(x, 16, 7, 5, "gray_concrete")
        for p in (x-2, x+2):
            c.fill(p, 16, 4, p, 16, 10, WHITE)
        c.fill(x-2, 16, 7, x+2, 16, 7, WHITE)
    elif v == 1:
        _wing(c, 1, 1, 21, 8, 2, QUARTZ, "cyan_terracotta", "cyan_stained_glass", 7)
        _wing(c, 7, 7, 15, front, 3, WHITE, QUARTZ, "cyan_stained_glass")
        for y in (5, 10):
            c.fill(0, y, 0, 22, y, 9, "cyan_terracotta")
        c.fill(7, 16, 7, 15, 16, 17, "cyan_terracotta")
        c.fill(9, 17, 10, 13, 17, 13, "smooth_stone")
        c.fill(6, 0, 15, 16, 0, 18, "polished_andesite")
        c.fill(6, 4, 15, 16, 4, 18, "light_blue_stained_glass")
        for p in (6, 16):
            c.fill(p, 1, front, p, 3, front, IRON)
    else:
        _wing(c, 1, 2, 17, 11, 2, WHITE, "white_terracotta", bay=3)
        gable(c, 0, 1, 18, 12, 11, 4, "red_terracotta", WHITE, trim=RED)
        _wing(c, 6, 10, 12, front, 2, QUARTZ, WHITE)
        c.fill(1, 0, 12, 5, 0, 16, "gray_concrete")
        for p in (1, 5):
            c.fill(p, 0, 12, p, 0, 16, WHITE)
        # Ambulance bay markings.
        c.fill(2, 0, 14, 4, 0, 14, RED)
        c.fill(3, 0, 13, 3, 0, 15, RED)
    _medical_cross(c, x, 8 if v == 2 else 10, front+1)
    _lobby(c, x, front, QUARTZ, None)


def _vehicle(c, x, z, length, color):
    """Compact parked vehicle, windshield and headlights at +Z."""
    c.fill(x-1, 2, z, x+1, 3, z+length-1, color)
    c.fill(x-1, 3, z+length-1, x+1, 3, z+length-1, "black_stained_glass")
    for p in (x-1, x+1):
        for q in (z, z+length-2):
            c.set(p, 1, q, "black_concrete")
        c.set(p, 2, z+length-1, LAMP)
        c.fill(p, 3, z+1, p, 3, z+length-3, "gray_stained_glass")
    c.fill(x-1, 4, z, x+1, 4, z+length-1, color)


def fire_station(c, v):
    x, front = c.entry_x, c.sz-2
    wall = (RED, "gray_concrete", BRICK)[v]
    c.fill(0, 0, 0, c.sx-1, 0, c.sz-1, "smooth_stone")
    _wing(c, 1, 1, c.sx-2, front, 2, wall, WHITE)
    if v == 0:
        _wing(c, 13, 7, 19, front, 4, RED, QUARTZ, bay=3)
        c.walls(12, 21, 6, 20, 21, front+1, "iron_bars")
        c.fill(12, 20, 6, 20, 20, front+1, WHITE)
        for p in (4, 10):
            c.fill(p-2, 1, front, p+2, 6, front, RED)
            for y in (3, 5):
                c.fill(p-2, y, front, p+2, y, front, "gray_stained_glass")
            for a in (-3, 3):
                c.fill(p+a, 1, front, p+a, 6, front, QUARTZ)
            for a in range(-2, 3):
                c.set(p+a, 7, front+1, WHITE if a % 2 else RED)
        c.fill(x-1, 6, front, x+1, 8, front, WHITE)
        c.set(x, 7, front+1, "bell[attachment=single_wall,facing=south]")
    elif v == 1:
        c.fill(1, 1, front, 12, 7, front, RED)
        c.fill(2, 1, front-9, 11, 5, front, "air")
        c.fill(1, 7, front, 12, 10, front, "air")
        c.fill(1, 7, front-2, 12, 10, front-2, GLASS)
        c.fill(1, 7, front, 12, 7, front, "iron_bars")
        c.fill(13, 10, 3, 17, 14, 8, RED)
        c.fill(12, 15, 2, 18, 15, 9, WHITE)
        _vehicle(c, 6, front-7, 7, RED)
        c.fill(5, 5, front-1, 7, 5, front-1, "blue_stained_glass")
        c.fill(6, 5, front-7, 6, 5, front-2, IRON)
    else:
        for p in (5, 15):
            arch(c, p, 1, front-1, front, 3, 6, QUARTZ)
            c.fill(p-2, 1, front-1, p+2, 5, front-1, RED)
            c.fill(p-2, 3, front-1, p+2, 3, front-1, GLASS)
            c.fill(p-2, 1, front-1, p+2, 1, front-1, "dark_oak_planks")
        gable(c, 0, 0, 20, 16, 10, 6, SLATE, BRICK)
        for p in (5, 15):
            c.fill(p-1, 10, 12, p+1, 13, 15, BRICK)
            c.fill(p, 11, 15, p, 12, 15, GLASS)
            gable(c, p-2, 12, p+2, 16, 13, 2, SLATE, BRICK, trim=QUARTZ)
    _lobby(c, x, front, QUARTZ, "dark_oak")


def supermarket(c, v):
    x, front = c.entry_x, c.sz-2
    end = front if v != 1 else front-3
    width = c.sx-2 if v < 2 else c.sx-6
    _wing(c, 1, 1, width, end, 1, WHITE, QUARTZ, bay=6)
    c.fill(2, 1, end, width-1, 4, end, GLASS)
    if v == 0:
        c.walls(1, 6, 1, width, 8, front, BLUE)
        c.fill(1, 9, 1, width, 9, front, "yellow_concrete")
        c.fill(0, 5, front, width+1, 5, front+1, "yellow_concrete")
        # Illuminated shopping basket logo on the blue fascia.
        c.fill(x-2, 6, front+1, x+2, 6, front+1, LAMP)
        for p in (x-3, x, x+3):
            c.fill(p, 7, front+1, p, 8, front+1, "yellow_concrete")
        c.fill(x-2, 9, front+1, x+2, 9, front+1, "yellow_concrete")
        c.fill(x-1, 10, front+1, x+1, 10, front+1, "yellow_concrete")
    elif v == 1:
        _wing(c, 1, end-3, 6, front, 1, "orange_terracotta", "cut_sandstone")
        c.fill(7, 0, end, width, 0, front+1, STONE)
        for p in range(1, width+1):
            color = WHITE if p % 2 else "green_concrete"
            e = front if p <= 6 else end
            c.fill(p, 5, e, p, 5, e+1, color)
            c.set(p, 4, e+1, color)
        for p in range(12, 17):
            c.set(p, 1, front, "barrel")
            c.set(p, 2, front, "melon" if p % 2 else "pumpkin")
        c.fill(1, 6, 1, 6, 8, 9, "cut_sandstone")
        c.fill(0, 9, 0, 7, 9, 10, "orange_terracotta")
    else:
        c.walls(1, 5, 1, width, 7, end, "spruce_planks")
        gable(c, 0, 0, width+1, front+1, 7, 5, SLATE, WOOD, trim="red_terracotta")
        c.fill(width+1, 0, 6, width+5, 0, 16, "polished_andesite")
        for p in (width+1, width+4):
            for q in (7, 15):
                c.fill(p, 0, q, p, 4, q, IRON)
        c.fill(width, 5, 6, width+5, 5, 16, "cyan_stained_glass")
        for q in (8, 10, 12, 14):
            c.fill(width+2, 1, q, width+3, 1, q, "iron_bars")
            c.set(width+2, 2, q, "iron_bars")
    _lobby(c, x, end, QUARTZ, None)
    for p in range(3, width, 3):
        if abs(p-x) <= 1:
            continue
        for y in (1, 2, 3):
            c.fill(p, y, 3, p, y, end-4, ("bookshelf", "barrel", WOOD)[y-1])
    c.fill(x+2, 1, end-2, x+4, 1, end-2, QUARTZ)
    c.set(x+2, 2, end-2, "black_concrete")


def gas_station(c, v):
    x, front = c.entry_x, c.sz-2
    color = (RED, BLUE, "red_terracotta")[v]
    c.fill(0, 0, 0, c.sx-1, 0, c.sz-1, "smooth_stone")
    _wing(c, 1, 1, c.sx-2, 5, 1, BRICK if v == 2 else WHITE, color)
    _lobby(c, x, 5, QUARTZ, None)
    if v == 0:
        c.fill(0, 7, 6, 20, 7, front, WHITE)
        c.walls(0, 8, 6, 20, 8, front, RED)
        c.fill(1, 9, 7, 19, 9, front-1, "smooth_stone_slab")
        pumps = [(p, q) for p in (5, 15) for q in (9, 13)]
        supports = ((5, 11), (15, 11))
    elif v == 1:
        _wing(c, 1, 5, 6, 11, 1, "light_gray_concrete", BLUE)
        c.fill(2, 1, 11, 5, 3, 11, "gray_concrete")
        c.fill(6, 6, 5, 17, 6, 15, BLUE)
        c.fill(1, 6, 12, 17, 6, 15, BLUE)
        c.fill(7, 7, 6, 16, 7, 14, WHITE)
        c.fill(2, 1, 16, 2, 11, 16, IRON)
        for y in range(6, 12):
            c.fill(1, y, 16, 4, y, 16, BLUE if y%2 else LAMP)
        pumps = ((5, 13), (13, 8), (13, 13))
        supports = ((12, 10), (7, 13))
    else:
        gable(c, 0, 0, 16, 6, 6, 4, "dark_oak_planks", BRICK)
        gable(c, 3, 6, 13, 13, 6, 3, "red_terracotta", WOOD)
        pumps = ((7, 10), (9, 10))
        supports = ((4, 10), (12, 10))
    for p, q in supports:
        c.fill(p, 1, q, p, 7 if not v else 6, q, QUARTZ if v < 2 else BEAM)
        c.set(p, 5, q, LAMP)
    for p, q in pumps:
        c.fill(p-1, 0, q-1, p+1, 0, q+1, "polished_andesite")
        c.fill(p, 1, q, p, 3, q, color)
        c.set(p, 2, q, "black_stained_glass")
        c.set(p, 3, q, LAMP)
        if v < 2:
            c.fill(p+1, 1, q, p+1, 2, q, "chain")


def bus_stop(c, v):
    c.fill(0, 0, 0, c.sx-1, 0, c.sz-1, "smooth_stone")
    if v == 0:
        c.fill(0, 1, 0, 6, 3, 0, GLASS)
        c.fill(0, 1, 0, 0, 3, 2, GLASS)
        for p in (0, 3, 6):
            c.fill(p, 1, 0, p, 4, 0, IRON)
        c.fill(0, 4, 0, 6, 4, 3, GLASS)
        c.fill(0, 4, 3, 6, 4, 3, BLUE)
        c.fill(1, 5, 2, 5, 5, 3, LAMP)
        bench(c, 1, 1, 1, 4)
        c.fill(8, 1, 3, 8, 5, 3, "iron_bars")
        c.fill(7, 4, 3, 8, 5, 3, "yellow_concrete")
        c.set(8, 4, 3, BLUE)
    elif v == 1:
        c.fill(1, 1, 1, 7, 3, 1, WOOD)
        for p in (1, 7):
            for q in (1, 4):
                c.fill(p, 1, q, p, 3, q, BEAM)
        gable(c, 0, 0, 8, 5, 4, 1, "dark_oak_planks", WOOD)
        c.fill(3, 2, 1, 5, 3, 1, "birch_planks")
        bench(c, 2, 1, 2, 4)
        c.fill(8, 1, 4, 8, 2, 4, RED)
        c.set(8, 3, 4, "brick_slab")
    else:
        for p in (0, 11):
            c.fill(p, 0, 0, p+5, 0, 12, STONE)
            c.fill(p, 5, 0, p+5, 5, 11, IRON)
            c.fill(p, 6, 0, p+5, 6, 11, BLUE)
            for q in (1, 6, 10):
                c.fill(p+2, 1, q, p+2, 4, q, IRON)
                c.set(p+3, 5, q, LAMP)
            bench(c, p+1, 1, 8, 4)
        _wing(c, 0, 0, 5, 5, 1, BLUE, QUARTZ)
        c.fill(1, 7, 4, 4, 8, 4, LAMP)
        for q in range(1, 13, 3):
            c.set(9, 0, q, WHITE)
        _vehicle(c, 7, 1, 7, "yellow_concrete")


def _hoop(c, x, z, sign):
    # Frame the rim in backboard red, with a translucent net below.
    c.fill(x, 1, z, x, 6, z, IRON)
    c.fill(x-2, 5, z, x+2, 7, z, WHITE)
    c.fill(x-1, 5, z+sign, x+1, 5, z+sign, RED)
    for p in (x-1, x+1):
        c.set(p, 5, z+sign*2, RED)
    c.set(x, 4, z+sign*2, "cobweb")
    c.fill(x-1, 5, z+sign*3, x+1, 5, z+sign*3, RED)


def basketball_court(c, v):
    x, z = c.entry_x, c.sz//2
    surface = ("green_concrete", BLUE, "oak_planks")[v]
    paint = (RED, "orange_concrete", BLUE)[v]
    c.fill(0, 0, 0, c.sx-1, 0, c.sz-1, surface)
    c.walls(2, 0, 2, c.sx-3, 0, c.sz-3, WHITE)
    c.fill(2, 0, z, c.sx-3, 0, z, WHITE)
    c.disc(x, 0, z, 3, WHITE, hollow=True)
    for p in (0, c.sx-1):
        c.fill(p, 1, 0, p, 4, c.sz-1, "iron_bars")
        for q in (2, c.sz-3):
            c.fill(p, 1, q, p, 7, q, IRON if v != 2 else BEAM)
            c.set(p, 8, q, LAMP)
        for q in range(6, c.sz-6):
            c.set(1 if p == 0 else p-1, 1, q, "oak_stairs[facing=" +
                  ("west" if p == 0 else "east") + "]")
    c.fill(0, 1, 0, c.sx-1, 4, 0, "iron_bars")
    if v == 1:
        for p in range(c.sx):
            c.fill(p, 1, 0, p, 3+p%4, 0, "orange_concrete" if p%4 <= 1 else BLUE)
        bench(c, 3, 1, c.sz-3, 4)
    for q, sign in ((3, 1), (c.sz-4, -1)):
        if sign == -1 and v == 1:
            break
        c.fill(x-2, 0, q+sign, x+2, 0, q+6*sign, paint)
        c.disc(x, 0, q+sign*6, 2, WHITE, hollow=True)
        _hoop(c, x, q, sign)
    if v == 2:
        for p in range(c.sx):
            y = 8 + round(3 * sqrt(1 - ((p-x)/x)**2))
            c.fill(p, y, 0, p, y, c.sz-1, "glass")
            for q in (2, z, c.sz-3):
                c.set(p, y, q, "spruce_planks")
    else:
        for p in (0, c.sx-1):
            c.fill(p, 1, c.sz-1, 2 if p == 0 else p-2, 3, c.sz-1, "iron_bars")
    # The near hoop is inside the baseline. Leave a three-wide street gate.
    c.fill(x-1, 0, c.sz-2, x+1, 0, c.sz-1, STONE)


def greenhouse(c, v):
    x, front = c.entry_x, c.sz-2
    trim = (SLATE, QUARTZ, "spruce_planks")[v]
    c.fill(1, 0, 1, c.sx-2, 0, front, STONE)
    c.walls(1, 1, 1, c.sx-2, 1, front, STONE)
    c.walls(1, 2, 1, c.sx-2, 5, front, "glass")
    for q in range(1, front+1, 4):
        for p in (1, c.sx-2):
            c.fill(p, 1, q, p, 5, q, trim)
    for p in range(c.sx):
        a = abs(p-x)
        if v == 0:
            y = 5 + round(5 * (1 - a/x))
        elif v == 1:
            y = 5 + round(6 * sqrt(1 - (a/x)**2))
        else:
            y = 5 + min(p % 8, 8 - p % 8)
        material = trim if p == x or a == x else "glass"
        c.fill(p, y, 0, p, y, c.sz-1, material)
        if v == 1 and a == x-1:
            c.fill(p, 6, 0, p, y-1, c.sz-1, "glass")
        if 0 < p < c.sx-1:
            for q in (1, front):
                c.fill(p, 5, q, p, y, q, trim if p % 4 == 0 else "glass")
        for q in range(1, front+1, 4):
            c.set(p, y, q, trim)
    for a in (-1, 1):
        p = x+3*a
        c.fill(p-1, 1, 3, p+1, 1, front-3, "dirt")
        c.walls(p-2, 1, 2, p+2, 1, front-2, WOOD if v == 2 else "stone_bricks")
        for q in range(3, front-2):
            if v == 1:
                c.fill(p, 2, q, p, 3 + q%4, q, "bamboo[age=1,stage=1]")
                c.set(p+a, 2, q, "oak_leaves[persistent=true]")
            else:
                c.set(p, 2, q, "cornflower" if q % 2 else "poppy")
                c.set(p+a, 1, q, "farmland[moisture=7]")
                c.set(p+a, 2, q, "wheat[age=7]")
        if v == 1:
            c.fill(p-1, 1, 6, p-1, 1, 10, "water[level=0]")
        elif v == 2:
            c.set(p, 1, front-1, "barrel")
    if v == 0:
        for q in (4, 8, 12):
            c.fill(x, 7, q, x, 9, q, "chain")
            c.set(x, 6, q, "lantern[hanging=true]")
    _lobby(c, x, front, trim, "spruce")


def barn(c, v):
    x, front = c.entry_x, c.sz-2
    side = c.sx-2 if v == 0 else 13
    wall = ("red_terracotta", "oak_planks", "white_terracotta")[v]
    trim = QUARTZ if v == 0 else BEAM
    c.fill(1, 0, 1, side, 0, front, "oak_planks")
    c.walls(1, 1, 1, side, 8, front, wall)
    for y in (1, 7, 8):
        c.walls(1, y, 1, side, y, front, "cobblestone" if y == 1 else trim)
    for p in (1, side):
        for q in range(1, front+1, 4):
            c.fill(p, 1, q, p, 8, q, trim)
            if q + 2 < front:
                c.fill(p, 3, q+1, p, 4, q+2, GLASS)
    gable(c, 0, 0, side+1, front+1, 8, (6, 5, 5)[v], SLATE if v != 2 else WOOD,
          wall, gambrel=v == 0, trim=trim)
    c.fill(x-3, 1, front, x+3, 6, front, RED if v == 0 else WOOD)
    for p in (x-3, x+3):
        c.fill(p, 1, front, p, 6, front, trim)
    c.line(x-3, 1, front, x+3, 6, front, trim)
    c.line(x-3, 6, front, x+3, 1, front, trim)
    c.fill(x-1, 8, front, x+1, 10, front, "dark_oak_planks")
    c.set(x, 9, front, "hay_block")
    c.fill(2, 1, 2, 5, 3, 6, "hay_block")
    c.fill(9, 1, 2, 12, 2, 9, "hay_block[axis=x]")
    if v == 1:
        shaft(c, 15, 6, 0, 12, 3, "light_gray_concrete", hollow=False)
        for y in (2, 8, 12):
            c.disc(15, y, 6, 3, IRON, hollow=True)
        for i in range(3):
            c.disc(15, 13+i, 6, 3-i, "red_terracotta")
    elif v == 2:
        for q in (3, 9, 15):
            c.fill(17, 0, q, 17, 5, q, BEAM)
            c.fill(13, 2, q, 17, 2, q, "oak_fence")
        for p in range(13, 19):
            y = 7-(p-13)//2
            c.fill(p, y, 2, p, y, 16, WOOD)
        c.fill(x-1, 1, front, x+1, 4, front, "air")
        c.fill(14, 1, 4, 15, 1, 5, "hay_block")
    if v != 2:
        c.door(x, 1, front, "dark_oak")


def factory(c, v):
    x, front = c.entry_x, c.sz-2
    body = (BRICK, "light_gray_concrete", STONE)[v]
    trim = ("polished_andesite", "cyan_terracotta", SLATE)[v]
    c.fill(0, 0, 0, c.sx-1, 0, c.sz-1, "polished_andesite")
    _wing(c, 1, 3, c.sx-2, front, 2, body, trim)
    for p in range(2, c.sx-2, 5):
        if abs(p-x) > 3:
            c.fill(p, 1, front, p+1, 8, front, "gray_stained_glass")
    c.fill(x-3, 1, front, x+3, 6, front, "iron_block")
    c.fill(x-2, 1, front, x+2, 4, front, "gray_concrete")
    c.fill(x-2, 3, front, x+2, 3, front, "yellow_concrete")
    c.door(x, 1, front, "spruce")
    for p in (x-4, x+4):
        c.fill(p, 1, 7, p+1, 2, 14, "blast_furnace[facing=south]")
    if v == 0:
        for section in (1, 8, 15):
            for dx in range(7):
                p = section+dx
                y = 11 + dx//2
                c.fill(p, y, 2, p, y, front+1, trim)
                for q in (3, front):
                    c.fill(p, 11, q, p, y, q, body)
                if dx == 6:
                    c.fill(p, 11, 3, p, y-1, front, GLASS)
        shaft(c, 3, 3, 1, 24, 2, BRICK)
        for y in (15, 20, 24):
            c.disc(3, y, 3, 2, WHITE, hollow=True)
    elif v == 1:
        for p in (0, 12):
            gable(c, p, 2, p+12, front+1, 10, 3, "smooth_stone", body, trim=trim)
        shaft(c, 3, 4, 1, 15, 3, IRON, hollow=False)
        c.disc(3, 16, 4, 2, IRON)
        c.disc(3, 17, 4, 1, trim)
        c.fill(3, 15, 4, 17, 15, 4, "yellow_concrete")
        c.fill(17, 10, 4, 17, 15, 4, "yellow_concrete")
        for q in (7, 13):
            c.fill(7, 12, q, 10, 14, q+2, IRON)
            c.fill(8, 15, q, 9, 15, q+1, "iron_trapdoor")
    else:
        for p in (4, 13):
            shaft(c, p, 5, 1, 22, 2, SLATE)
            for y in (12, 16, 20):
                c.disc(p, y, 5, 2, "red_terracotta", hollow=True)
            c.fill(p, 10, 7, p, 13, 14, "polished_blackstone")
            c.fill(p, 11, 14, p, 13, 14, "iron_bars")
        c.fill(18, 1, 1, 21, 5, front, "air")
        c.fill(20, 1, 0, 20, 1, front+1, "rail[shape=north_south]")
        c.fill(18, 1, 9, 19, 1, front, "stone_brick_slab")
        c.fill(19, 2, 10, 19, 2, 13, "barrel")
