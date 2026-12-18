"""Shared architectural details for the first wave of buildings."""

from math import ceil, sqrt

BRICK = "bricks"
STONE = "stone_bricks"
SLATE = "polished_blackstone_bricks"
QUARTZ = "smooth_quartz"
GLASS = "light_blue_stained_glass"
IRON = "iron_block"
WOOD = "spruce_planks"
BEAM = "dark_oak_log"
RED = "red_concrete"
WHITE = "white_concrete"
BLUE = "blue_concrete"
GOLD = "gold_block"
LAMP = "sea_lantern"


def shaft(c, x, z, y1, y2, radius, block, square=False, hollow=True):
    if square:
        method = c.walls if hollow else c.fill
        method(x - radius, y1, z - radius, x + radius, y2, z + radius, block)
    else:
        for y in range(y1, y2 + 1):
            c.disc(x, y, z, radius, block, hollow=hollow)


def lantern(c, x, y, z, size=1):
    c.fill(x, y, z, x, y + size - 1, z, LAMP)
    c.set(x, y + size, z, "dark_oak_slab")


def flared_roof(c, x, y, z, rx, rz, rise, tile, edge, cut=0):
    """Concentric stepped hips with upswept corners and a raised ridge."""
    for i in range(rise):
        a, b = rx - i, rz - i
        for dx in range(-a, a + 1):
            for dz in range(-b, b + 1):
                if abs(dx) + abs(dz) > a + b - cut:
                    continue
                inset = min(a - abs(dx), b - abs(dz), a + b - cut - abs(dx) - abs(dz))
                if inset > 0 and i < rise - 1:
                    continue
                corner = abs(dx) + abs(dz) == a + b - cut
                block = edge if i == 0 or corner else tile
                c.set(x + dx, y + i, z + dz, block)
                if corner and i == 0:
                    c.set(x + dx, y + i + 1, z + dz, edge)
    c.fill(x - rx + rise, y + rise, z, x + rx - rise, y + rise, z, edge)


def gable(c, x1, z1, x2, z2, eaves, rise, tile, infill, *, gambrel=False, trim=None):
    """Slopes run east-west. Front and rear gable ends have matching infill."""
    half = (x2 - x1) / 2
    for x in range(x1, x2 + 1):
        t = min(x - x1, x2 - x) / half
        height = round(rise * (sqrt(t) if gambrel else t))
        y = eaves + height
        if height:
            for z in (z1 + 1, z2 - 1):
                c.fill(x, eaves, z, x, y - 1, z, infill)
        # A steep lower pitch needs an extra closed riser between adjacent roof strips.
        below = max(0, height - ceil(rise / half)) if not gambrel else round(
            rise * sqrt(max(0, t - 1 / half)))
        c.fill(x, eaves + min(height, below + 1), z1, x, y, z2, tile)
        if trim:
            for z in (z1, z2):
                c.set(x, y, z, trim)


def clock(c, x, y, z, side="south"):
    """A seven-block dial on a wall perpendicular to the given direction."""
    for a in range(-3, 4):
        for b in range(-3, 4):
            if a * a + b * b > 12:
                continue
            face = QUARTZ
            if a * a + b * b >= 8:
                face = GOLD if not (a and b) else SLATE
            elif (a == 0 and b >= 0) or (b == 0 and a > 0):
                face = "black_concrete"
            if a == b == 0:
                face = "red_terracotta"
            c.set(x if side in ("west", "east") else x + a,
                  y + b, z if side in ("north", "south") else z + a, face)


def arch(c, x, y, z1, z2, half_width, height, surround):
    """Carve a level passage through the full depth of an existing wall."""
    for dx in range(-half_width, half_width + 1):
        cap = y + height - round((dx / half_width) ** 2 * half_width * 0.75)
        c.fill(x + dx, y, z1, x + dx, cap - 1, z2, "air")
        for z in (z1, z2):
            c.set(x + dx, cap, z, surround)


def bench(c, x, y, z, length, facing="north"):
    for dx in range(length):
        c.set(x + dx, y, z, f"spruce_stairs[facing={facing},half=bottom,shape=straight]")
