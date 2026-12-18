"""Paired freestanding civic, industrial, agricultural and recreation sites."""

from functools import partial
from math import cos, pi, sin

from .buildings_parts import (
    BARS_X, BARS_Z, BEAM, BLUE, BRICK, DARK, GLASS, GOLD, GREEN, IRON, LEAVES,
    LIGHT, RED, STONE, TILE, WATER, WHITE, WOOD, brace, car, dome, glyph, pillar, portal,
    roof, room, shell, tree, umbrella,
)
from .primitives import Model


def ring(c, x, y, z, r, material, spokes=0, axis="x"):
    """A vertical wheel, optionally with spokes. Axis names the axle direction."""
    def point(i, count):
        theta = 2*pi*i/count
        d = round(r*sin(theta))
        return (x+(d if axis == "z" else 0), y+round(r*cos(theta)), z+(d if axis == "x" else 0))

    for i in range(12*r):
        brace(c, *point(i, 12*r), *point(i+1, 12*r), material)
    for i in range(spokes):
        brace(c, x, y, z, *point(i, spokes), material)


def rail(c, x1, x2, z):
    c.fill(x1, 0, z-1, x2, 0, z+1, "gravel")
    for x in range(x1, x2+1):
        if not x % 2:
            c.fill(x, 0, z-1, x, 0, z+1, "dark_oak_planks")
        c.set(x, 1, z, "rail[shape=east_west]")


def transport(c, kind, alt):
    x, e, f = c.sx//2, c.sx-2, c.sz-3
    if kind == "train_station":
        rail(c, 0, e+1, 2)
        for cx in range(2, e, 5):
            pillar(c, cx, 4, 1, 5, IRON)
            c.line(cx, 4, 4, cx, 5, 2, IRON)
        c.fill(0, 6, 0, e+1, 6, 5, GLASS)
        room(c, 1, 5, e, f-2, 2, WHITE if alt else BRICK, STONE)
        roof(c, 0, 5, e+1, f-1, 8, 4, GREEN if alt else TILE, arch=alt)
        tx = 5 if alt else x
        room(c, tx-3, f-5, tx+3, f-1, 3, STONE if alt else BRICK, WHITE)
        c.fill(tx-2, 8, f-1, tx+2, 12, f-1, WHITE)
        c.fill(tx, 10, f, tx, 12, f, DARK)
        c.fill(tx, 10, f, tx+1, 10, f, DARK)
        if alt:
            c.fill(tx-4, 13, f-6, tx+4, 13, f, GREEN)
            for dx in (-3, 3):
                pillar(c, tx+dx, f-1, 14, 14, GOLD)
        else:
            for i in range(5):
                c.fill(tx-4+i, 13+i, f-7+i, tx+4-i, 13+i, f+1-i, TILE)
            c.set(tx, 18, f-3, GOLD)
        portal(c, x, f-2)
        if not alt:
            portal(c, x, f-1)
            c.fill(x-1, 1, f-5, x+1, 2, f-5, "air")
        c.fill(x-1, 1, 5, x+1, 2, 5, "air")
        for cx in (3, e-5):
            c.fill(cx, 1, 7, cx+2, 1, 7, "oak_stairs[facing=north]")
            c.fill(cx, 1, 9, cx+2, 1, 9, "oak_stairs[facing=north]")
    elif kind == "subway_station":
        # The stairs stop at the foundation, leaving the entrance at street level.
        c.fill(1, 0, 1, e, 2, f, STONE)
        c.fill(x-2, 1, 2, x+2, 2, f-3, "air")
        for i in range(2):
            c.fill(x-2, i+1, f-5+i, x+2, i+1, f-5+i, "stone_brick_stairs[facing=south]")
        for cx in (2, e-1):
            c.fill(cx, 3, 1, cx, 6, f, GLASS)
            for z in range(1, f+1, 3):
                pillar(c, cx, z, 3, 6, IRON)
        if alt:
            room(c, 0, 1, 4, f-3, 2, DARK, WHITE, y=2)
            for n in range(2):
                roof(c, x-4+4*n, 0, x+4*n, f+1, 7, 2, GLASS, infill="air")
        else:
            roof(c, 1, 0, e, f+1, 7, 3, GLASS, arch=True, infill="air")
        c.fill(x-3, 6, f, x+3, 11, f, BLUE)
        glyph(c, x, 7, f+1, ("#...#","##.##","#.#.#","#...#","#...#"), LIGHT)
        for cx in (x-3, x+3):
            pillar(c, cx, f, 3, 5, IRON)
    else:
        c.fill(0, 0, 0, e+1, 0, f+2, DARK)
        for cx in (0, e+1):
            c.fill(cx, 1, 0, cx, 1, f+1, BARS_Z)
        c.fill(0, 1, 0, e+1, 1, 0, BARS_X)
        for cx in range(1, e+1, 5):
            c.fill(cx, 0, 1, cx, 0, 7, WHITE)
        car(c, 3, 4, RED)
        car(c, 13, 4, BLUE)
        if alt:
            car(c, 18, 4, "yellow_concrete")
            for cx in (1, e):
                for z in (1, 7):
                    pillar(c, cx, z, 1, 5, IRON)
            c.fill(1, 6, 1, e, 6, 7, GLASS)
        room(c, 1, f-4, 5, f, 1, WHITE, BLUE)
        pillar(c, 3, f, 5, 8, BLUE)
        c.fill(1, 5, f, 5, 9, f, BLUE)
        glyph(c, 3, 5, f+1, ("###","#.#","###","#..","#.."), LIGHT)
        pillar(c, x+3, f, 1, 2, RED)
        for dy in range(6):
            c.set(x+3, 3+dy, f, WHITE if dy%2 else RED)


def farm(c, kind, alt):
    x, e, f = c.sx//2, c.sx-2, c.sz-3
    if kind == "granary":
        bins = [(5, 5, 4, 8), (e-4, 5, 4, 8)] if not alt else [
            (4, 5, 3, 7), (e-3, 5, 3, 7), (x, f-6, 4, 10)]
        for cx, z, r, h in bins:
            for dx in (-2, 2):
                for dz in (-2, 2):
                    pillar(c, cx+dx, z+dz, 1, 2, STONE)
            c.disc(cx, 2, z, r, STONE)
            for y in range(3, h+1):
                c.disc(cx, y, z, r, BEAM if y in (3, h) else WOOD, hollow=True)
            for dy in range(r+2):
                c.disc(cx, h+1+dy, z, r+1-dy, TILE if alt else "dark_oak_planks")
            c.fill(cx-1, 3, z+r, cx+1, 5, z+r, "oak_planks")
            c.set(cx, 6, z+r, LIGHT)
        c.fill(2, 1, f-2, 5, 2, f, "hay_block")
        if not alt:
            c.fill(5, 7, 4, e-4, 7, 6, WOOD)
            c.fill(5, 8, 6, e-4, 8, 6, BARS_X)
        return

    canal = kind == "watermill"
    base = c.ground-1
    lo = 6 if canal else 2
    room(c, lo, 2, e-1, f, 2, "cobblestone", BEAM, y=base)
    if alt:
        room(c, e-5, 1, e, 8, 3, STONE, WOOD, y=base)
        roof(c, e-6, 0, e+1, 9, 12+base, 3, TILE, infill=STONE)
        roof(c, lo-1, 1, e, f+1, 8+base, 2, WOOD, infill=BEAM)
    else:
        roof(c, lo-1, 1, e, f+1, 8+base, 4, WOOD, infill=BEAM)
        c.fill(e-4, base+8, 4, e-3, base+13, 5, BRICK)
    for cx in (lo, e-1):
        pillar(c, cx, f, base+1, base+8, BEAM)
    portal(c, x, f, BEAM, c.ground, "spruce")
    if canal:
        c.fill(0, 0, 0, 6, 1, f+1, STONE)
        c.fill(1, 1, 1, 5, 1, f, WATER)
        wheel = f//2
        for cx in (2, 4):
            ring(c, cx, 6, wheel, 4, BEAM, 8)
        for i in range(12):
            dy, dz = round(4*cos(i*pi/6)), round(4*sin(i*pi/6))
            c.fill(2, 6+dy, wheel+dz, 4, 6+dy, wheel+dz, WOOD)
        c.fill(1, 6, wheel, lo, 6, wheel, "stripped_spruce_log[axis=x]")
        pillar(c, 0, wheel, 2, 6, STONE)
        if alt:
            for z in (3, f-3):
                c.fill(0, 2, z, 5, 2, z, "spruce_slab")
    else:
        c.fill(3, 1, f+1, 5, 1, f+2, "hay_block")
        c.set(4, 2, f+1, "hay_block")
        c.disc(x, 1, 7, 2, "andesite")
        pillar(c, x, 7, 2, 3, BEAM)
        if not alt:
            ring(c, e-3, 3, f+1, 2, "polished_andesite", 4, "z")
        else:
            c.fill(e-4, 1, f+1, e, 1, f+1, WOOD)
            c.fill(e-4, 2, f+1, e-1, 2, f+1, "hay_block")


def industrial(c, kind, alt):
    x, e, f = c.sx//2, c.sx-2, c.sz-4
    if kind == "warehouse":
        room(c, 1, 1, e, f-1, 2, "light_gray_concrete", DARK, glass=None)
        for cx in range(1, e+1, 3):
            pillar(c, cx, f, 1, 8, IRON)
        roof(c, 0, 0, e+1, f, 8, 5, TILE if alt else DARK, arch=not alt)
        for cx in (4, e-3):
            c.fill(cx-2, 1, f-1, cx+2, 5, f, IRON)
            c.fill(cx-2, 6, f, cx+2, 6, f+2, "orange_concrete")
            c.fill(cx-2, 1, f+1, cx+2, 1, f+2, "smooth_stone_slab")
        if alt:
            c.fill(2, 1, f-1, 6, 4, f, "air")
            c.fill(2, 1, f-3, 5, 3, f-1, WOOD)
        else:
            for z in (3, 8):
                roof(c, 0, z, e+1, z+1, 8, 5, GLASS, arch=True, infill=GLASS)
        portal(c, x, f-1)
        c.fill(x-1, 1, f, x+1, 2, f+1, "air")
    elif kind == "power_plant":
        towers = [(6, 6, 5, 14), (e-5, 6, 5, 14)] if alt else [(8, 8, 7, 17)]
        for cx, z, r, h in towers:
            previous = r
            for i in range(h+1):
                span = round((r-2)+2*((i-h*.6)/(h*.6))**2)
                color = "light_gray_concrete" if i != h-1 else RED
                shell(c, cx, i, z, span, previous, color)
                previous = span
        if not alt:
            room(c, e-5, 1, e, 10, 2, DARK, IRON)
            pillar(c, e-2, 4, 9, 15, IRON)
        for cx in (4, e-3):
            c.fill(cx-2, 1, f-3, cx+2, 3, f, "polished_andesite")
            for dx in (-2, 0, 2):
                pillar(c, cx+dx, f-1, 4, 6, IRON)
                c.set(cx+dx, 5, f-1, "cyan_terracotta")
            c.fill(cx-2, 7, f-1, cx+2, 7, f-1, "chain[axis=x]")
    elif kind == "mine_site":
        rail(c, 0, e+1, f-1)
        h = 17 if alt else 14
        frame = IRON if alt else BEAM
        for z in (4, 10):
            for sign in (-1, 1):
                brace(c, x+sign*5, 1, z, x+sign*2, h, z, frame)
            for y in (3, 7, 11):
                a = round(5-3*y/h)
                c.fill(x-a, y, z, x+a, y, z, frame)
                for d in (-1, 1):
                    brace(c, x+d*a, y, z, x-d*(a-1), y+4, z, frame)
        c.fill(x-3, h, 3, x+3, h, 11, WOOD)
        ring(c, x, h+2, 7, 2, DARK, 4)
        c.fill(x-3, h+2, 7, x+3, h+2, 7, frame)
        brace(c, x, h+3, 9, x, 2, f-2, "chain")
        if alt:
            room(c, e-6, 2, e, 8, 2, BRICK, STONE)
            brace(c, x, h+3, 6, e-3, 9, 5, "chain")
        c.fill(1, 1, 8, 4, 2, 12, "coal_ore")
        c.fill(2, 3, 9, 3, 3, 11, "coal_block")
        c.fill(3, 2, f-2, 5, 2, f, IRON)
        c.set(4, 3, f-1, "coal_block")
    else:
        positions = ((4, 5), (e-3, 5)) if alt else ((x, 6),)
        h = c.sy-1
        for cx, z in positions:
            previous = 3 if alt else 4
            for y in range(h+1):
                r = (3 if alt else 4) - (y > 4) - (y > 14)
                color = (RED if y//4%2 else WHITE) if alt else BRICK
                shell(c, cx, y, z, r+(y==h), previous, STONE if y<3 or y==h else color)
                previous = r
            c.fill(cx, 3, z+2, cx, 3, f, IRON)
        if alt:
            c.fill(4, 12, 5, e-3, 12, 5, IRON)
            c.fill(4, 13, 5, e-3, 13, 5, BARS_X)
        room(c, 1, f-3, 5, f, 1, STONE, TILE)


def sports(c, kind, alt):
    x, e, f, z = c.sx//2, c.sx-2, c.sz-3, c.sz//2
    if kind == "gymnasium":
        room(c, 1, 1, e, f, 2, WHITE, BLUE, spacing=5)
        if alt:
            roof(c, 0, 0, e+1, f+1, 8, 5, GLASS, arch=True)
            for zz in range(0, f+2, 4):
                for cx in range(c.sx):
                    h = 8+round(5*(1-((cx-x)/x)**2)**.5)
                    c.set(cx, h, zz, IRON)
        else:
            for side in (-1, 1):
                a, b = sorted((x, x+side*x))
                roof(c, a, 0, b, f+1, 8, 4, DARK, infill=GLASS)
        c.fill(2, 4, 2, e-1, 4, f-1, "air")
        c.fill(3, 0, 3, e-2, 0, f-2, "birch_planks")
        c.disc(x, 0, z, 3, WHITE, hollow=True)
        for i in range(3):
            c.fill(2+i, 1, 3, 2+i, 3-i, f-2, BLUE)
        c.fill(x-5, 4, f, x+5, 4, f+2, DARK)
        portal(c, x, f)
    elif kind == "swimming_pool":
        c.fill(0, 0, 0, e+1, 1, f+2, WHITE)
        c.fill(3, 1, 3, e-4, 1, f-3, WATER)
        for cx in range(4, e-4, 3):
            c.fill(cx, 0, 3, cx, 0, f-3, BLUE)
            c.set(cx, 2, 2, BLUE)
            c.set(cx, 3, 2, "smooth_quartz_slab")
        for zz in (5, f-5):
            umbrella(c, e-1, 2, zz, "light_blue_concrete")
            c.fill(e-3, 2, zz, e-3, 2, zz+2, "oak_slab")
            c.set(e-3, 2, zz-1, "oak_stairs[facing=north]")
        if alt:
            for cx in (1, e):
                for zz in (2, f-3):
                    pillar(c, cx, zz, 2, 7, IRON)
            roof(c, 1, 2, e, f-3, 7, 4, GLASS, arch=True, infill="air")
        else:
            pillar(c, 2, 5, 2, 6, IRON)
            c.fill(2, 6, 5, 6, 6, 5, "light_blue_concrete")
            for i in range(1, 6):
                c.set(1, i+1, 5, "ladder[facing=west]")
    else:
        game = kind == "soccer_field"
        c.fill(0, 0, 0, e+1, 0, f+2, "green_wool")
        if game:
            for zz in range(3, f, 4):
                c.fill(2, 0, zz, e-1, 0, zz+1, "lime_wool")
            c.walls(2, 0, 3, e-1, 0, f-1, WHITE)
            c.fill(2, 0, z, e-1, 0, z, WHITE)
            c.disc(x, 0, z, 3, WHITE, hollow=True)
            for zz, sign in ((3, -1), (f-1, 1)):
                for dx in (-3, 3):
                    pillar(c, x+dx, zz, 1, 3, WHITE)
                    c.fill(x+dx, 1, zz+sign, x+dx, 3, zz+sign, BARS_Z)
                c.fill(x-3, 4, zz, x+3, 4, zz+sign, WHITE)
                c.fill(x-3, 1, zz+sign, x+3, 3, zz+sign, BARS_X)
            for cx in (1, e):
                c.fill(cx, 1, 1, cx, 3, f, BARS_Z)
        else:
            # An oval track with curved turnbacks and straight sprint lanes.
            axle = x-2
            for cx in range(e+1):
                for zz in range(f+2):
                    d = round(((cx-axle)**2 + max(0, abs(zz-z)-4)**2)**.5)
                    if axle-5 <= d < axle:
                        c.set(cx, 0, zz, WHITE if (axle-d)%2 else "red_terracotta")
            c.fill(1, 0, z, 5, 0, z, "yellow_concrete")
        for cx in (1, e):
            for zz in (2, f-1):
                pillar(c, cx, zz, 1, 7, IRON)
                c.fill(cx-1, 8, zz, cx+1, 8, zz, LIGHT)
        if alt or not game:
            start = e-(2 if game else 4)
            for dy in range(e-start):
                c.fill(start+dy, 1, z-5, start+dy, dy+1, z+5, BLUE if dy%2 else WHITE)
            if alt:
                for zz in (z-5, z+5):
                    pillar(c, e, zz, 1, 7, DARK)
                c.fill(start-1, 7, z-5, e+1, 7, z+5, "light_blue_concrete")
            else:
                room(c, e-3, z-3, e, z+3, 1, WHITE, DARK, y=4)
        if game:
            # The south gate is alongside the net, never directly behind it.
            c.fill(c.entry_x, 0, f-2, c.entry_x, 0, f+2, "stone")


def amuse(c, kind, alt):
    x, e, f, z = c.sx//2, c.sx-2, c.sz-3, c.sz//2
    if kind == "ferris_wheel":
        r = 10 if alt else 8
        y = r+4
        for side in (-1, 1):
            cx = x+side*4
            c.fill(cx-1, 0, z-6, cx+1, 1, z+6, STONE)
            for end in (-1, 1):
                brace(c, cx, 1, z+end*6, cx, y, z, IRON if alt else RED)
            c.fill(cx, y//2, z-3, cx, y//2, z+3, BLUE)
            ring(c, x+side*2, y, z, r, WHITE, 12 if alt else 8)
            if alt:
                ring(c, x+side*2, y, z, r-2, BLUE)
        c.fill(x-5, y, z, x+5, y, z, GOLD)
        count = 12 if alt else 8
        for i in range(count):
            cy = y+round(r*cos(2*pi*i/count))
            cz = z+round(r*sin(2*pi*i/count))
            color = (RED, BLUE, "yellow_concrete", "lime_concrete")[i%4]
            c.fill(x-2, cy, cz-1, x+2, cy, cz+1, color)
            c.walls(x-1, cy-1, cz-1, x+1, cy-1, cz+1, GLASS)
            c.fill(x-1, cy-2, cz-1, x+1, cy-2, cz+1, color)
            c.set(x, cy-2, cz, LIGHT)
        if alt:
            room(c, 1, f-4, 5, f, 1, BLUE, WHITE)
    elif kind == "amusement_park":
        r = 8 if alt else 7
        c.disc(x, 0, z, r, WOOD)
        pillar(c, x, z, 1, 10, "stripped_oak_log")
        for i in range(8):
            dx, dz = round((r-2)*cos(i*pi/4)), round((r-2)*sin(i*pi/4))
            cx, cz = x+dx, z+dz
            pillar(c, cx, cz, 1, 7, GOLD)
            color = ("white_wool", "brown_wool", "gray_wool", "pink_wool")[i%4]
            c.fill(cx-1, 2, cz, cx+1, 2, cz, color)
            c.set(cx+1, 3, cz, color)
            c.set(cx+2, 3, cz, color)
            c.set(cx, 3, cz, RED)
            for side in (-1, 1):
                c.set(cx+side, 1, cz, BEAM)
        for dy in range(5):
            span = r-round(dy*r/5)
            if alt:
                c.fill(x-span, 6+dy, z-span, x+span, 6+dy, z+span, BLUE if dy%2 else WHITE)
            else:
                c.disc(x, 6+dy, z, span, RED if dy%2 else WHITE)
        if alt:
            c.disc(x, 10, z, 3, WHITE)
            dome(c, x, 11, z, 3, GOLD, RED)
        else:
            pillar(c, x, z, 11, 13, BEAM)
            c.fill(x+1, 12, z, x+3, 13, z, RED)
    else:
        c.fill(2, 0, 2, e-1, 0, f-4, "grass_block")
        c.walls(1, 1, 1, e, 2, f-3, BARS_X)
        for cx in (1, e):
            c.fill(cx, 1, 1, cx, 2, f-3, BARS_Z)
        for dx, dz, size in ((-4, -4, 4), (0, -3, 5), (3, -2, 3)):
            for dy in range(size+1):
                c.disc(x+dx, dy, z+dz, size-dy, "mossy_cobblestone" if dy%2 else "andesite")
        if alt:
            for cx in (1, e):
                for zz in (1, f-3):
                    pillar(c, cx, zz, 1, 7, BEAM)
            roof(c, 1, 1, e, f-3, 7, 3, GLASS, arch=True, infill="air")
        else:
            c.fill(3, 0, f-8, 8, 1, f-5, "clay")
            c.fill(4, 1, f-7, 7, 1, f-6, WATER)
        tree(c, e-3, 1, 4)
        for cx in (2, x-3, x+3, e-1):
            pillar(c, cx, f-1, 1, 4, BEAM)
        c.fill(1, 5, f-3, e, 5, f+1, WOOD)
        c.fill(1, 0, f-2, e, 0, f+1, "oak_planks")


def eaves(c, x, z, y, rx, rz, rise, tile, octagonal=False):
    """Swept hips. Clipped corners on the octagonal variant form eight turned tips."""
    for i in range(rise+1):
        a, b = rx-i, rz-i
        if min(a, b) < 0:
            break
        cut = min(a, b)//2 if octagonal else 0
        for u in range(-a, a+1):
            span = min(b, a+b-cut-abs(u))
            c.fill(x+u, y+i, z-span, x+u, y+i, z+span, tile)
        if i == 0:
            for dx in (-1, 1):
                for dz in (-1, 1):
                    # Lifting the corner above the main course leaves no diagonal holes.
                    for p, q in ((a, b-cut), (a-cut, b)):
                        c.set(x+dx*p, y+1, z+dz*q, tile)
                        c.set(x+dx*p, y+2, z+dz*q, GOLD)
                        c.set(x+dx*(p-1), y-1, z+dz*(q-1), BEAM)


def chinese(c, kind, alt):
    x, z, e, f = c.sx//2, c.sz//2, c.sx-2, c.sz-3
    if kind == "courtyard_house":
        c.fill(1, 0, 1, e, 0, f, "grass_block")
        c.fill(x-1, 0, 2, x+1, 0, f+2, "stone")
        c.fill(2, 0, z-1, e-1, 0, z+1, "stone")
        for cx in (1, e-5):
            room(c, cx, 7, cx+5, f-4, 1, WHITE, BEAM)
            roof(c, cx-1, 6, cx+6, f-3, 4, 2, TILE, infill=WHITE)
            c.fill(cx+3 if cx == 1 else cx, 1, z-1,
                   cx+5 if cx == 1 else cx+2, 2, z+1, "air")
        floors = 2 if alt else 1
        room(c, 2, 1, e-1, 6, floors, "red_terracotta" if alt else WHITE, BEAM)
        eaves(c, x, 4, floors*4+1, x-1, 4, 3, GREEN if alt else TILE)
        portal(c, x, 6, RED)
        room(c, 1, f-4, e, f, 1, WHITE, BEAM)
        c.fill(x-1, 1, f-4, x+1, 3, f+1, "air")
        eaves(c, x, f-2, 5, x-1, 3, 2, TILE)
        c.fill(x-2, 1, f-6, x+2, 3, f-6, WHITE)
        c.fill(x-2, 4, f-6, x+2, 4, f-6, TILE)
        c.set(x, 2, f-6, RED)
        tree(c, x-3, 1, z-2, "pink_wool")
        if alt:
            tree(c, x+3, 1, z-2, LEAVES)
            eaves(c, x, f-1, 7, 4, 3, 2, GREEN)
    elif kind == "pagoda":
        floors = 5 if alt else 3
        c.disc(x, 0, z, x-1, STONE)
        for storey in range(floors):
            y = 1+storey*6
            width = x-1-storey
            radius = width-2
            for dx in range(-radius, radius+1):
                span = min(radius, radius*2-(radius//2 if alt else 0)-abs(dx))
                for dz in range(-span, span+1):
                    if abs(dx)==radius or abs(dz)==span:
                        bound = abs(dx)==radius and abs(dz)==span
                        pillar(c, x+dx, z+dz, y, y+3, RED if bound or (dx+dz)%3==0 else WHITE)
                        if not bound and (dx+dz)%3:
                            c.set(x+dx, y+1, z+dz, "orange_stained_glass")
            eaves(c, x, z, y+4, width, width, 2, GREEN if alt else TILE, alt)
        portal(c, x, z+x-3, RED)
        for dy in range(5):
            c.disc(x, 6*floors+1+dy, z, (5-dy)//2, GOLD if dy%2==0 else TILE)
    elif kind == "palace":
        c.fill(1, 0, 1, e, 0, f+1, WHITE)
        c.fill(2, 1, 2, e-1, 1, f, "quartz_slab")
        c.fill(x-2, 1, z, x+2, 1, f+1, "air")
        room(c, 4, z-4, e-3, z+4, 2, "red_terracotta", BEAM,
             "orange_stained_glass", spacing=2)
        for cx in range(3, e, 3):
            for zz in (z-5, z+5):
                if abs(cx-x)>1:
                    pillar(c, cx, zz, 1, 7, RED)
                    c.set(cx, 6, zz, GOLD)
        for zz in (z-5, z+5):
            c.fill(3, 7, zz, e-2, 7, zz, "cyan_terracotta")
        eaves(c, x, z, 8, x-1, 7, 3, "yellow_terracotta")
        room(c, 5, z-3, e-4, z+3, 1, RED, GOLD, y=8)
        eaves(c, x, z, 12, x-3, 6, 4, "orange_terracotta")
        c.fill(x-3, 17, z, x+3, 17, z, GOLD)
        if alt:
            for side in (-1, 1):
                cx = x+side*(x-4)
                room(c, cx-2, f-4, cx+2, f, 1, RED, GOLD)
                eaves(c, cx, f-2, 5, 3, 3, 3, "yellow_terracotta")
        portal(c, x, z+4, GOLD)
    elif kind == "gate_tower":
        towers = ((5, z), (e-4, z)) if alt else ((x, z),)
        c.fill(1, 0, z-4, e, 6, z+4, STONE)
        c.fill(x-2, 1, z-4, x+2, 3, z+4, "air")
        c.fill(x-1, 4, z-4, x+1, 5, z+4, "air")
        for cx in range(1, e+1, 2):
            c.set(cx, 7, z+4, STONE)
        for tx, tz in towers:
            outer = 5 if alt else 7
            room(c, tx-3, tz-3, tx+3, tz+3, 2, RED, BEAM, y=6)
            eaves(c, tx, tz, 10, outer, 5, 2, TILE)
            eaves(c, tx, tz, 14, outer-1, 4, 3, GREEN if alt else TILE)
            c.set(tx, 18, tz, GOLD)
    else:
        c.fill(0, 0, 0, e+1, 1, f+2, STONE)
        c.fill(4, 1, 4, e-3, 1, f-4, WATER)
        c.walls(1, 2, 1, e, 6, f, WHITE)
        c.walls(1, 7, 1, e, 7, f, TILE)
        for h in range(2, 7):
            half = 2 if 3 <= h <= 5 else 1
            c.fill(x-half, h, f, x+half, h, f, "air")
            for sign in (-1, 1):
                c.set(x+sign*(half+1), h, f, TILE)
        for zz in range(2, f-2):
            dx = round(3*sin((zz-2)*2*pi/(f-5))) if alt else 0
            c.fill(x+dx-1, 1, zz, x+dx+1, 1, zz, "oak_planks")
        for y in range(5):
            c.disc(6, 1+y, 7, (5-y)//2, "mossy_cobblestone")
        for cx, zz in ((6, z+1), (x+4, z-2), (x+5, 5)):
            if c.blocks[cx, 1, zz] == WATER:
                c.set(cx, 2, zz, "lily_pad")
        if alt:
            c.fill(e-7, 1, f-10, e-1, 1, f-4, STONE)
            for cx in (e-6, e-2):
                for zz in (f-9, f-5):
                    pillar(c, cx, zz, 2, 6, RED)
            eaves(c, e-4, f-7, 7, 4, 4, 4, TILE)
        else:
            tree(c, 3, 2, z+1, "pink_wool")


SITES = (
    ("transport", transport, (
        ("train_station", "central_clock", (23, 19, 21), "taiga", "arched", (25, 15, 23)),
        ("subway_station", "vaulted", (13, 12, 13), "snowy", "double_canopy", (17, 12, 15)),
        ("parking_lot", "open", (19, 10, 17), "desert", "canopied", (23, 10, 19)),
    )),
    ("agriculture", farm, (
        ("watermill", "timber", (19, 15, 15), "taiga", "tower", (19, 17, 19)),
        ("granary", "twin", (21, 15, 15), "savanna", "triple", (21, 17, 21)),
        ("mill", "stone", (15, 14, 15), "taiga", "tower", (19, 16, 17)),
    )),
    ("industrial", industrial, (
        ("warehouse", "arched", (19, 14, 17), "desert", "gabled", (21, 14, 19)),
        ("power_plant", "single_tower", (23, 18, 23), "taiga", "twin_tower", (25, 15, 21)),
        ("mine_site", "timber", (19, 19, 19), "snowy", "steel", (23, 22, 21)),
        ("chimney", "brick", (13, 23, 15), "snowy", "striped_double", (17, 27, 15)),
    )),
    ("sports", sports, (
        ("gymnasium", "folded_roof", (21, 13, 23), "taiga", "glass_roof", (23, 14, 25)),
        ("soccer_field", "floodlit", (19, 9, 25), "savanna", "grandstand", (21, 9, 29)),
        ("swimming_pool", "outdoor", (19, 7, 21), "snowy", "covered", (21, 12, 23)),
        ("sports_field", "pavilion", (23, 9, 25), "desert", "canopied", (25, 9, 27)),
    )),
    ("entertainment", amuse, (
        ("amusement_park", "striped_carousel", (17, 14, 19), "savanna", "golden_carousel", (21, 16, 21)),
        ("zoo", "pond", (19, 8, 19), "taiga", "covered", (23, 11, 21)),
    )),
    ("residential", chinese, (
        ("courtyard_house", "single_storey", (21, 9, 23), "taiga", "double_storey", (25, 13, 25)),
    )),
    ("chinese", chinese, (
        ("pagoda", "three_storey", (15, 24, 15), "taiga", "octagonal", (19, 36, 19)),
        ("palace", "golden_roofed", (21, 18, 19), "desert", "twin_pavilion", (25, 18, 23)),
        ("classical_garden", "moon_gate", (21, 8, 21), "taiga", "pavilion", (25, 12, 25)),
        ("gate_tower", "single", (17, 19, 15), "savanna", "double", (23, 19, 17)),
    )),
    ("landmark", amuse, (
        ("ferris_wheel", "eight_cabin", (13, 21, 21), "savanna", "twelve_cabin", (15, 25, 25)),
    )),
)


def draw_site(c, draw, kind, alt):
    c.fill(c.entry_x-1, c.ground-1, c.sz-6, c.entry_x+1, c.ground-1, c.sz-1, "stone")
    draw(c, kind, alt)


def sites():
    heights = {"subway_station": 3, "swimming_pool": 2, "watermill": 2, "classical_garden": 2}
    for category, draw, catalogue in SITES:
        for kind, first, size, style, second, other_size in catalogue:
            for alt, label, climate, dims in ((False, first, "plains", size), (True, second, style, other_size)):
                entry = 5 if kind == "soccer_field" else None
                yield Model(category, kind, climate, label+"_"+kind, dims, heights.get(kind, 1),
                            partial(draw_site, draw=draw, kind=kind, alt=alt), entry_x=entry)
