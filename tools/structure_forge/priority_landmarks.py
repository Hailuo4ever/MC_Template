"""Tower silhouettes, gateways, and smaller civic landmarks."""

from math import cos, pi, sin, sqrt

from .priority_details import (BEAM, BLUE, BRICK, GLASS, GOLD, IRON, LAMP, QUARTZ, RED,
                               SLATE, STONE, WHITE, WOOD, arch, bench, clock,
                               flared_roof, gable, lantern, shaft)


def _sails(c, x, y, z, r, design):
    """Pinwheel sails: angled cloth vanes, open grid sails, or a short straight cross."""
    for dx, dy in ((1, 1), (-1, 1), (-1, -1), (1, -1)):
        if design == 2:
            dx, dy = (dx + dy) // 2, (dy - dx) // 2
        for i in range(1, r + 1):
            px, py = x + i * dx, y + i * dy
            c.set(px, py, z, BEAM)
            if i >= 2:
                for k in (1, 2):
                    if design == 1 and k == 1 and i % 2:
                        continue
                    block = "white_wool" if design != 1 else ("oak_planks" if k == 2 else "birch_planks")
                    c.set(px + k * dy, py - k * dx, z, block)
    c.set(x, y, z, GOLD)


def windmill(c, v):
    x, z, h = c.sx // 2, c.sz // 2 - 1, c.sy - 1
    if v == 0:
        c.disc(x, 0, z, 6, STONE)
        for y in range(1, 20):
            r = 5 if y <= 6 else (4 if y <= 12 else 3)
            c.disc(x, y, z, r, STONE if y <= 6 else WOOD, hollow=True)
            for a, b in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                c.set(x + r * a, y, z + r * b, GLASS if y in (4, 5, 10, 11, 16, 17) else BEAM)
        c.disc(x, 7, z, 6, "dark_oak_planks")
        c.disc(x, 8, z, 6, "oak_fence", hollow=True)
        for i in range(5):
            c.disc(x, 20 + i, z, 4 - i, SLATE)
        c.walls(x - 2, 1, z + 4, x + 2, 4, c.sz - 2, STONE)
        c.fill(x - 2, 4, c.sz - 4, x + 2, 4, c.sz - 2, WOOD)
        axle = 15
    elif v == 1:
        c.disc(x, 0, z, 5, STONE)
        shaft(c, x, z, 1, 16, 4, BRICK)
        for y in (1, 8, 16):
            c.disc(x, y, z, 4, "polished_andesite", hollow=True)
        for y in (4, 10):
            for s in (-1, 1):
                c.fill(x + s * 4, y, z, x + s * 4, y + 2, z, GLASS)
        for i in range(6):
            c.disc(x, 17 + i, z, 5 - i, "dark_oak_planks")
        # A deep loading bay at the left of the mill.
        c.fill(0, 0, 2, 5, 0, 11, "oak_planks")
        for p in (1, 4):
            for q in (3, 10):
                c.fill(p, 1, q, p, 5, q, BEAM)
        gable(c, 0, 2, 6, 11, 5, 2, WOOD, "oak_planks")
        c.fill(1, 1, 4, 2, 2, 6, "hay_block")
        c.set(2, 1, 8, "barrel")
        c.walls(x - 2, 1, z + 3, x + 2, 4, c.sz - 2, "polished_andesite")
        c.fill(x - 2, 4, z + 3, x + 2, 4, c.sz - 2, "brick_slab")
        axle = 14
    else:
        c.fill(1, 0, 1, 11, 0, 11, "cobblestone")
        for p in (2, 10):
            for q in (1, 9):
                c.fill(p, 1, q, p, 16, q, BEAM)
            c.line(p, 1, 1, p, 9, 9, "spruce_log")
            c.line(p, 1, 9, p, 9, 1, "spruce_log")
        c.fill(1, 9, 0, 11, 9, 10, WOOD)
        c.walls(2, 10, 1, 10, 16, 9, "stripped_spruce_wood")
        for y in (10, 16):
            c.walls(2, y, 1, 10, y, 9, BEAM)
        for p in (2, 10):
            c.fill(p, 12, 4, p, 14, 6, GLASS)
        gable(c, 1, 0, 11, 10, 17, 5, SLATE, WOOD, trim="oak_planks")
        c.walls(4, 1, 5, 8, 5, 11, WOOD)
        c.fill(4, 6, 5, 8, 6, 11, "dark_oak_slab")
        axle = 14
    c.fill(x - 1, 0, z, x + 1, 0, c.sz - 1, STONE)
    c.fill(x, 1, z, x, 2, c.sz - 3, "air")
    c.door(x, 1, c.sz - 2, "spruce")
    c.fill(x, axle, z, x, axle, c.sz - 1, "dark_oak_log[axis=z]")
    _sails(c, x, axle, c.sz - 1, (6, 6, 5)[v], v)


def clock_tower(c, v):
    x, z = (5, 5) if v == 2 else (6, 6)
    body = (STONE, "smooth_sandstone", BRICK)[v]
    trim = (SLATE, "cut_sandstone", QUARTZ)[v]
    dial = (21, 19, 18)[v]
    c.fill(1, 0, 1, c.sx - 2, 0, c.sz - 1, trim)
    shaft(c, x, z, 1, dial + 4, 4, body, square=True)
    for p in (x - 4, x + 4):
        for q in (z - 4, z + 4):
            c.fill(p, 1, q, p, dial + 4, q, trim)
    for y in (6, dial - 4, dial + 4):
        c.fill(x - 5, y, z - 5, x + 5, y, z + 5, trim)
    for i in (-2, 0, 2):
        for a, b in ((i, 4), (i, -4), (4, i), (-4, i)):
            c.fill(x + a, 8, z + b, x + a, dial - 6, z + b, GLASS)
    for side, a, b in (("south", 0, 4), ("north", 0, -4), ("east", 4, 0), ("west", -4, 0)):
        clock(c, x + a, dial, z + b, side)
    if v == 0:
        for i in range(9):
            c.fill(x - 4 + i // 2, 26 + i, z - 4 + i // 2,
                   x + 4 - i // 2, 26 + i, z + 4 - i // 2, SLATE if i < 8 else GOLD)
        for a in (-5, 5):
            for b in (-5, 5):
                c.fill(x + a, 26, z + b, x + a, 28, z + b, STONE)
                c.set(x + a, 29, z + b, GOLD)
        c.set(x, 5, z - 1, "bell[attachment=ceiling,facing=south]")
    elif v == 1:
        for i, r in enumerate((5, 4, 4, 3, 1)):
            c.disc(x, 24 + i, z, r, "green_terracotta" if i < 4 else GOLD)
        for p in (1, 3, 9, 11):
            for q in (1, 11):
                c.fill(p, 1, q, p, 5, q, "quartz_pillar")
                c.set(p, 5, q, QUARTZ)
    else:
        c.fill(1, 1, 8, 13, 5, 11, BRICK)
        c.fill(9, 1, 2, 13, 5, 9, BRICK)
        for p in (3, 11):
            arch(c, p, 1, 8, 11, 1, 4, QUARTZ)
        c.fill(0, 6, 8, 14, 6, 12, trim)
        gable(c, 0, 0, 10, 10, 23, 4, "dark_oak_planks", BRICK)
    arch(c, c.entry_x, 1, z, 11, 1, 4, trim)


def water_tower(c, v):
    x, z = 6, 6
    c.disc(x, 0, z, 6, STONE)
    if v < 2:
        beam = IRON if v else BEAM
        for a in (3, 9):
            for b in (3, 9):
                c.fill(a, 1, b, a, 13, b, beam)
                c.fill(a, 1, b, a, 2, b, "polished_andesite")
            for y in (2, 8):
                for p, q in ((3, 9), (9, 3)):
                    c.line(a, y, p, a, y + 5, q, beam)
                    c.line(p, y, a, q, y + 5, a, beam)
        c.disc(x, 13, z, 5, STONE)
        if v == 0:
            shaft(c, x, z, 14, 20, 5, WOOD)
            for y in (14, 17, 20):
                c.disc(x, y, z, 5, SLATE, hollow=True)
            for i in range(4):
                c.disc(x, 21 + i, z, 5 - i, "dark_oak_planks")
            c.fill(3, 1, 10, 3, 12, 10, "ladder[facing=south]")
            c.fill(x, 1, z, x, 12, z, IRON)
            c.disc(x, 1, z, 2, STONE, hollow=True)
            c.set(x, 2, z + 1, RED)
        else:
            for i in range(-5, 6):
                c.disc(x, 18 + i, z, round(sqrt(25 - i*i)), BLUE if i == 0 else IRON)
            c.fill(0, 0, 2, 5, 0, 10, STONE)
            c.walls(0, 1, 2, 5, 5, 10, BRICK)
            c.fill(0, 6, 2, 5, 6, 10, "smooth_stone")
            c.fill(1, 2, 10, 3, 3, 10, GLASS)
            c.fill(6, 1, 6, 6, 12, 6, "polished_andesite")
    else:
        for y in range(1, 26):
            r = 5 if y < 4 or y >= 16 else (4 if y <= 8 else 3)
            material = STONE if y in (3, 8, 16, 22) else (BRICK if y < 16 else WOOD)
            c.disc(x, y, z, r, material, hollow=True)
            if y in (10, 11, 12, 18, 19):
                for a, b in ((0, r), (r, 0), (-r, 0), (0, -r)):
                    c.set(x + a, y, z + b, GLASS)
        c.disc(x, 16, z, 5, STONE)
        c.disc(x, 23, z, 5, STONE)
        for a in range(0, 360, 30):
            c.fill(x + round(5 * cos(a*pi/180)), 24, z + round(5 * sin(a*pi/180)),
                   x + round(5 * cos(a*pi/180)), 26, z + round(5 * sin(a*pi/180)), STONE)
        arch(c, x, 1, 8, 11, 1, 4, STONE)


def lighthouse(c, v):
    x, z = c.sx // 2, c.sz // 2
    deck = c.sy - 8
    for y in range(deck):
        if v == 0:
            radius = max(2, 5 - y // 7)
            block = RED if (y // 4) % 2 else WHITE
        elif v == 1:
            radius = 6 if y <= 5 else 4 if y < 15 else 3
            block = STONE if y <= 5 else ("black_concrete" if y // 5 % 2 else QUARTZ)
        else:
            radius = 5 - 2 * y // 16
            block = "smooth_sandstone" if y not in (7, 15) else "cut_sandstone"
        shaft(c, x, z, y, y, radius, block, square=v == 2, hollow=y > 0)
        if y % 5 in (2, 3):
            for sign in (-1, 1):
                c.set(x + sign * radius, y, z, GLASS)
    c.disc(x, deck, z, 5, "polished_blackstone" if v < 2 else "sandstone")
    c.disc(x, deck + 1, z, 5, "iron_bars", hollow=True)
    shaft(c, x, z, deck + 1, deck + 4, 3, "glass", square=v == 2)
    for a, b in ((3, 0), (-3, 0), (0, 3), (0, -3)):
        c.fill(x + a, deck + 1, z + b, x + a, deck + 4, z + b, SLATE)
    c.fill(x - 1, deck + 1, z - 1, x + 1, deck + 3, z + 1, LAMP)
    for i, radius in enumerate((4, 3, 1)):
        c.disc(x, deck + 5 + i, z, radius, (RED, SLATE, "orange_terracotta")[v])
    if v == 0:
        c.fill(1, 0, 8, 10, 0, 15, STONE)
        c.walls(1, 1, 9, 10, 5, 15, QUARTZ)
        c.fill(2, 2, 15, 5, 3, 15, GLASS)
        gable(c, 0, 8, 11, 16, 6, 3, BRICK, QUARTZ)
        c.fill(x, 1, 9, x, 2, 14, "air")
        c.door(x, 1, 15, "dark_oak")
    else:
        c.fill(x - 2, 0, z, x + 2, 0, c.sz - 1, STONE)
        arch(c, x, 1, c.sz - 2, c.sz - 2, 1, 4, QUARTZ)
        for s in (-1, 1):
            c.fill(x + s * 2, 1, c.sz - 2, x + s * 2, 4, c.sz - 2, QUARTZ)


def pavilion(c, v):
    x, z = c.sx // 2, c.sz // 2
    c.fill(1, 0, 1, c.sx - 2, 0, c.sz - 2, "polished_andesite")
    if v == 0:
        pillars = [(a, b) for a in (-3, 3) for b in (-3, 3)]
        for a in (-5, 5):
            c.fill(x - 1, 0, z + a, x + 1, 0, z + a, STONE)
            c.fill(x + a, 0, z - 1, x + a, 0, z + 1, STONE)
        flared_roof(c, x, 6, z, 5, 5, 5, SLATE, "polished_blackstone")
        c.set(x, 11, z, GOLD)
        c.set(x, 1, z, "stone_brick_wall")
        c.set(x, 2, z, "polished_andesite_slab")
        for a, b in ((2, 0), (-2, 0), (0, 2), (0, -2)):
            c.set(x + a, 1, z + b, "stone_brick_slab")
    elif v == 1:
        pillars = [(a, b) for a in (-4, -2, 2, 4) for b in (-4, -2, 2, 4)
                   if abs(a) + abs(b) == 6]
        c.disc(x, 6, z, 5, "dark_oak_planks")
        flared_roof(c, x, 6, z, 6, 6, 3, "yellow_terracotta", "orange_terracotta", cut=3)
        shaft(c, x, z, 8, 10, 3, "red_terracotta")
        flared_roof(c, x, 10, z, 4, 4, 4, "yellow_terracotta", "orange_terracotta", cut=1)
        c.set(x, 14, z, GOLD)
        for a, b in pillars:
            c.set(x + a, 6, z + b, WOOD)
    else:
        pillars = [(a, b) for a in (-4, 4) for b in (-3, 3)]
        c.fill(0, 0, 0, 12, 0, 10, STONE)
        c.walls(1, 0, 1, 11, 0, 9, "water[level=0]")
        c.fill(x - 1, 0, 8, x + 1, 0, 10, "oak_planks")
        for sign in (-1, 1):
            c.fill(x + sign * 4, 1, 3, x + sign * 4, 1, 7, "oak_stairs[facing=" +
                   ("east" if sign > 0 else "west") + "]")
            c.fill(x + sign * 4, 2, 3, x + sign * 4, 2, 7, "dark_oak_fence")
        bench(c, 3, 1, 2, 7)
        flared_roof(c, x, 6, z, 6, 5, 4, "dark_prismarine", "prismarine_bricks")
    for a, b in pillars:
        p, q = x + a, z + b
        c.fill(p, 1, q, p, 5, q, "red_terracotta")
        c.set(p, 1, q, QUARTZ)
        c.fill(p - 1, 5, q, p + 1, 5, q, "dark_oak_planks")
        c.fill(p, 5, q - 1, p, 5, q + 1, "dark_oak_planks")
        c.set(p, 4, q + 1, "lantern[hanging=true]")


def archway(c, v):
    x, z = c.sx // 2, c.sz // 2
    marble = QUARTZ if v == 0 else (RED if v == 1 else "chiseled_stone_bricks")
    tile = SLATE if v != 1 else "green_terracotta"
    trim = "polished_andesite" if v != 1 else "yellow_terracotta"
    c.fill(0, 0, z - 2, c.sx - 1, 0, z + 2, STONE)
    c.fill(x - 1, 0, 0, x + 1, 0, c.sz - 1, STONE)
    outer = (-6, -3, 3, 6) if v < 2 else (-3, 3)
    for a in outer:
        p = x + a
        peak = (13 if v == 0 else 11) if abs(a) == 3 else 9
        c.fill(p, 1, z, p, peak, z, marble)
        c.fill(p - 1, 1, z - 1, p + 1, 1, z + 1, trim)
        for level in (2, 6, peak):
            c.set(p, level, z, "chiseled_quartz_block" if v != 1 else GOLD)
        if v == 2:
            for q in (1, 5):
                c.set(p, 1, q, STONE)
                c.set(p, 2, q, "chiseled_quartz_block")
                c.set(p, 3, q, "quartz_stairs[facing=north]")
    c.fill(x - 3, 6, z, x + 3, 9, z, marble)
    c.fill(x - 2, 7, z + 1, x + 2, 8, z + 1, BLUE if v == 1 else SLATE)
    for i in (-1, 0, 1):
        c.set(x + i, 8, z + 1, GOLD)
    flared_roof(c, x, 10, z, 4, 3, 2, tile, trim)
    if v < 2:
        for s in (-1, 1):
            c.fill(x + 3*s, 5, z, x + 6*s, 6, z, marble)
            flared_roof(c, x + 5*s, 7, z, 2, 2, 2, tile, trim)
            if v == 1:
                c.fill(x + 3*s, 9, z, x + 3*s, 11, z, "red_terracotta")
                flared_roof(c, x + 3*s, 11, z, 2, 2, 1, tile, trim)
                c.set(x + 3*s, 10, z + 1, LAMP)
    if v == 1:
        c.fill(x - 1, 12, z - 1, x + 1, 12, z + 1, BRICK)
        flared_roof(c, x, 13, z, 3, 2, 2, tile, trim)


def city_gate(c, v):
    x, z = c.sx // 2, c.sz // 2
    c.fill(0, 0, 1, c.sx - 1, 0, c.sz - 2, STONE)
    if v == 0:
        c.fill(0, 1, 3, 18, 8, 9, STONE)
        c.walls(0, 8, 3, 18, 8, 9, SLATE)
        for p in range(0, 19, 2):
            for q in (3, 9):
                c.set(p, 9, q, STONE)
        c.walls(3, 9, 4, 15, 14, 8, "red_terracotta")
        for p in range(4, 15, 2):
            for q in (4, 8):
                c.fill(p, 10, q, p, 12, q, "dark_oak_fence")
        flared_roof(c, x, 13, z, 8, 5, 2, BRICK, "nether_bricks")
        c.fill(4, 14, 4, 14, 16, 8, "red_terracotta")
        flared_roof(c, x, 16, z, 7, 4, 4, BRICK, "nether_bricks")
        arch(c, x, 1, 3, 9, 2, 6, "polished_andesite")
        for p in (5, 13):
            c.fill(p, 9, 10, p, 12, 10, "red_terracotta")
            c.set(p, 10, 10, LAMP)
    elif v == 1:
        c.fill(4, 1, 4, 16, 10, 8, STONE)
        arch(c, x, 1, 4, 8, 2, 7, "cracked_stone_bricks")
        c.fill(x - 2, 6, 8, x + 2, 7, 8, "iron_bars")
        for p in (4, 16):
            shaft(c, p, z, 1, 15, 3, STONE)
            for y in (1, 7, 14, 15):
                c.disc(p, y, z, 4, SLATE)
            for a in range(0, 360, 30):
                dx, dz = round(4*cos(a*pi/180)), round(4*sin(a*pi/180))
                c.fill(p + dx, 16, z + dz, p + dx, 17, z + dz, STONE)
            for y in (4, 10):
                c.fill(p, y, z + 3, p, y + 2, z + 3, "iron_bars")
        for p in range(6, 15, 2):
            c.set(p, 11, 8, STONE)
    else:
        c.fill(0, 1, 2, 20, 10, 8, "smooth_sandstone")
        for level, color in ((8, "cyan_terracotta"), (10, "orange_terracotta")):
            c.walls(0, level, 2, 20, level, 8, color)
        for p in (6, 14):
            arch(c, p, 1, 2, 8, 2, 6, "cut_sandstone")
            for i in (-2, 0, 2):
                c.set(p + i, 9, 8, "yellow_glazed_terracotta")
        for p in (0, 17):
            c.fill(p, 1, 1, p + 3, 13, 9, "cut_sandstone")
            c.fill(p, 14, 1, p + 3, 14, 9, "cyan_terracotta")
            for q in (1, 9):
                c.set(p, 15, q, "chiseled_sandstone")
                c.set(p + 3, 15, q, "chiseled_sandstone")
    for p in ((6, 14) if v == 2 else (x,)):
        c.fill(p - 2, 0, 0, p + 2, 0, c.sz - 1, STONE)


def statue(c, v):
    x, z = c.sx // 2, c.sz // 2
    c.fill(0, 0, 0, c.sx - 1, 0, c.sz - 1, STONE)
    c.fill(x - 2, 1, z - 2, x + 2, 1, z + 2, SLATE)
    c.fill(x - 1, 2, z - 1, x + 1, 3, z + 1, QUARTZ)
    if v == 0:
        for p in (2, 4):
            c.fill(p, 4, 3, p, 5, 3, "polished_andesite")
        c.fill(2, 6, 3, 4, 8, 3, STONE)
        c.fill(2, 9, 3, 4, 10, 3, "polished_andesite")
        c.set(3, 9, 3, SLATE)
        c.fill(1, 6, 3, 1, 8, 3, STONE)
        c.fill(4, 5, 4, 5, 7, 4, "chiseled_stone_bricks")
        c.fill(1, 4, 4, 1, 9, 4, IRON)
        c.fill(0, 7, 4, 2, 7, 4, GOLD)
        for p in (0, 6):
            for q in (0, 6):
                c.fill(p, 1, q, p, 2, q, "stone_brick_wall")
                lantern(c, p, 3, q)
    elif v == 1:
        for a in range(32):
            u, w = round(2.6 * cos(a*pi/16)), round(2.6 * sin(a*pi/16))
            c.set(x + u, 6 + w, z, "cyan_concrete")
            c.set(x, 6 + w, z + u, "orange_concrete")
        c.set(x, 5, z, QUARTZ)
        c.set(x, 4, z, QUARTZ)
        c.set(x, 6, z, LAMP)
    else:
        c.fill(4, 4, 4, 6, 7, 6, "chiseled_stone_bricks")
        c.set(x, 5, 7, GOLD)
        for p in (4, 6):
            c.fill(p, 8, z, p, 9, z, GOLD)
        c.fill(4, 10, 4, 6, 12, 6, "orange_terracotta")
        c.fill(5, 12, 6, 5, 13, 7, QUARTZ)
        c.set(x, 12, 8, GOLD)
        c.line(x, 10, 4, x, 9, 1, "brown_terracotta")
        for s in (-1, 1):
            for i in range(2, 6):
                p = x + i*s
                c.fill(p, 8 + i, 4, p, 10 + i, 5, "brown_terracotta")
                c.set(p, 10 + i, 6, "orange_terracotta")
                c.set(p, 8 + i, 3, "black_terracotta")


def flower_bed(c, v):
    x, z = c.sx // 2, c.sz // 2
    c.fill(0, 0, 0, c.sx - 1, 0, c.sz - 1, "grass_block")
    leaves = "oak_leaves[persistent=true]"
    if v == 0:
        flowers = ("orange_tulip", "pink_tulip", "red_tulip", "white_tulip")
        for p in range(7):
            for q in range(7):
                a, b = abs(p - x), abs(q - z)
                if a + b == 4 or (a + b == 3 and not a*b):
                    c.set(p, 1, q, "stone_brick_slab")
                elif a + b < 3:
                    color = 0 if p < x else 1 if p > x else 2 if q < z else 3
                    c.set(p, 1, q, flowers[color])
        c.fill(x - 1, 1, z - 1, x + 1, 1, z + 1, STONE)
        c.set(x, 1, z, "water[level=0]")
        for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            c.set(x + dx, 2, z + dz, "glass")
        c.set(x, 2, z, "water[level=0]")
        c.set(x, 3, z, "glass")
    elif v == 1:
        for q in (1, 2, 3):
            y = 4 - q
            c.fill(0, 1, q, 8, y, q, WOOD)
            c.fill(1, y, q, 7, y, q, "dirt")
            for p in range(1, 8):
                if q == 1 and p % 2:
                    for dy, half in ((1, "lower"), (2, "upper")):
                        c.set(p, y + dy, q, f"rose_bush[half={half}]")
                elif q != 2 or p % 2 == 0:
                    c.set(p, y + 1, q, leaves if q < 3 else "cornflower")
        for p in range(1, 8):
            c.set(p, 1, 4, "spruce_trapdoor[open=true,facing=south]")
    else:
        c.walls(1, 1, 1, 7, 1, 7, leaves)
        for p in range(2, 7):
            for q in range(2, 7):
                c.set(p, 1, q, leaves if p == q or p + q == 8 else ("dandelion" if p < q else "poppy"))
        for p, q in ((0, 8), (8, 0)):
            c.fill(p, 1, q, p, 3, q, "dark_oak_fence")
            lantern(c, p, 4, q)


def monument(c, v):
    x, z = c.sx // 2, c.sz // 2
    c.fill(0, 0, 0, c.sx - 1, 0, c.sz - 1, STONE)
    if v == 0:
        for y in range(c.sy):
            r = 5-y if y < 4 else (2 if y < 9 else 1 if y < 24 else 0)
            material = (GOLD if y == 26 else SLATE if y in (1, 4, 7) else QUARTZ)
            c.fill(x - r, y, z - r, x + r, y, z + r, material)
        for a in (1, 11):
            for b in (1, 11):
                c.fill(a, 1, b, a, 2, b, "chiseled_stone_bricks")
                c.set(a, 3, b, "campfire[lit=true]")
    elif v == 1:
        c.fill(1, 1, 3, 13, 15, 7, "smooth_sandstone")
        arch(c, x, 1, 3, 7, 3, 10, QUARTZ)
        for p in (1, 3, 11, 13):
            for q in (2, 8):
                c.fill(p, 1, q, p, 13, q, "quartz_pillar")
                for y in (1, 13):
                    c.set(p, y, q, "chiseled_quartz_block")
        c.fill(0, 14, 1, 14, 14, 9, QUARTZ)
        c.fill(0, 16, 1, 14, 16, 9, "cut_sandstone")
        for i in range(3):
            c.fill(3 + i, 17 + i, 3, 11 - i, 17 + i, 7, "chiseled_sandstone")
        c.fill(5, 12, 8, 9, 13, 8, GOLD)
    else:
        for i in range(13):
            p = x + round(6*cos(pi*i/12))
            q = z - round(6*sin(pi*i/12))
            c.fill(p, 1, q, p, 10, q, "quartz_pillar")
            c.set(p, 10, q, "chiseled_quartz_block")
        for i in range(49):
            p = x + round(6*cos(pi*i/48))
            q = z - round(6*sin(pi*i/48))
            c.set(p, 11, q, SLATE)
        for y, r in ((1, 4), (2, 3), (3, 2)):
            c.disc(x, y, z, r, QUARTZ)
        shaft(c, x, z, 4, 14, 1, STONE, hollow=False)
        for i, r in enumerate((2, 3, 2, 2, 1, 1, 0)):
            c.disc(x, 15 + i, z, r, "orange_terracotta" if i < 2 else LAMP)
