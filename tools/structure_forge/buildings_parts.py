"""Small architectural elements shared by the second collection.

Coordinates are inclusive. Levels rise in four-block increments measured from
the finished floor. A room's front always faces positive Z.
"""

from math import sqrt

WHITE = "smooth_quartz"
GLASS = "light_blue_stained_glass"
DARK = "gray_concrete"
STONE = "stone_bricks"
WOOD = "spruce_planks"
BEAM = "dark_oak_log"
LIGHT = "sea_lantern"
RED = "red_concrete"
BLUE = "blue_concrete"
GOLD = "gold_block"
IRON = "iron_block"
GREEN = "dark_prismarine"
TILE = "polished_blackstone_bricks"
LEAVES = "oak_leaves[persistent=true]"
WATER = "water[level=0]"
BRICK = "bricks"
BARS_X = "iron_bars[east=true,west=true]"
BARS_Z = "iron_bars[north=true,south=true]"


def pillar(c, x, z, y1, y2, block):
    c.fill(x, y1, z, x, y2, z, block)


def brace(c, x1, y1, z1, x2, y2, z2, block):
    """Draw a face-connected beam between two supports, including steep diagonals."""
    steps = max(abs(x2-x1), abs(y2-y1), abs(z2-z1), 1)
    x, y, z = x1, y1, z1
    c.set(x, y, z, block)
    for i in range(1, steps+1):
        x = x1 + round(i*(x2-x1)/steps)
        c.set(x, y, z, block)
        y = y1 + round(i*(y2-y1)/steps)
        c.set(x, y, z, block)
        z = z1 + round(i*(z2-z1)/steps)
        c.set(x, y, z, block)


def room(c, x1, z1, x2, z2, floors, wall, trim=WHITE, glass=GLASS, y=0, spacing=3):
    """Fenestrated bay elevations with separate spandrels, floor plates and lights."""
    c.fill(x1, y, z1, x2, y, z2, trim)
    for h in range(y, y + 4*floors, 4):
        # Explicit indoor air remains necessary in rooms with open shop fronts.
        c.fill(x1+1, h+1, z1+1, x2-1, h+3, z2-1, "air")
        c.walls(x1, h+1, z1, x2, h+3, z2, wall)
        if glass:
            for x in range(x1+1, x2):
                if (x-x1) % spacing:
                    for z in (z1, z2):
                        pillar(c, x, z, h+2, h+3, glass)
            for z in range(z1+1, z2):
                if (z-z1) % spacing:
                    for x in (x1, x2):
                        pillar(c, x, z, h+2, h+3, glass)
        c.fill(x1, h+4, z1, x2, h+4, z2, trim)
        for x in range(x1+2, x2, 5):
            for z in range(z1+2, z2, 5):
                c.set(x, h+4, z, LIGHT)


def portal(c, x, z, trim=WHITE, y=1, door=None):
    for dx in (-2, 2):
        pillar(c, x+dx, z, y, y+2, trim)
        c.set(x+dx, y+2, z, LIGHT)
    c.fill(x-1, y, z, x+1, y+1, z, "glass" if door else "air")
    c.fill(x-2, y+2, z+1, x+2, y+2, z+1, trim)
    if door:
        c.door(x, y, z, door)


def roof(c, x1, z1, x2, z2, y, rise, block, *, arch=False, infill=GLASS):
    """Ridge on Z with filled stepped or vaulted front and rear gables."""
    mid = (x1+x2)/2
    previous = y
    for x in range(x1, x2+1):
        d = abs(x-mid)/(mid-x1)
        h = y + round(rise*(sqrt(max(0, 1-d*d)) if arch else 1-d))
        if h > y:
            for z in z1, z2:
                pillar(c, x, z, y, h-1, infill)
        c.fill(x, h, z1, x, h, z2, block)
        if h != previous:
            # Close risers between courses in a stepped glass vault.
            side = x if h > previous else x-1
            c.fill(side, min(h, previous), z1, side, max(h, previous)-1, z2, block)
        previous = h


def shell(c, x, y, z, span, previous, block):
    """Lap successive rings so a change in radius cannot leave diagonal cracks."""
    for dx in range(-max(span, previous), max(span, previous)+1):
        for dz in range(-max(span, previous), max(span, previous)+1):
            distance = round(sqrt(dx**2+dz**2))
            if min(span, previous) <= distance <= max(span, previous):
                c.set(x+dx, y, z+dz, block)


def dome(c, x, y, z, r, block, ribs=WHITE):
    previous = r
    for h in range(r+1):
        span = round(sqrt(r*r-h*h))
        shell(c, x, y+h, z, span, previous, block)
        previous = span
        for side in (-span, span):
            c.set(x+side, y+h, z, ribs)
            c.set(x, y+h, z+side, ribs)
    c.set(x, y+r+1, z, GOLD)


def portico(c, x, z, h, width=5, face="quartz_pillar", peak=3):
    """Classical temple front with four columns and a recessed tympanum."""
    for dx in (-width+1, -2, 2, width-1):
        pillar(c, x+dx, z, 1, h-1, face)
        for y in (1, h-1):
            c.set(x+dx, y, z, WHITE)
    c.fill(x-width, h, z-2, x+width, h, z, WHITE)
    for dx in range(-width, width+1):
        top = h+1+round((1-abs(dx)/width)*peak)
        pillar(c, x+dx, z, h+1, top, "smooth_sandstone")
        c.fill(x+dx, top, z-2, x+dx, top, z, WHITE)
    c.set(x, h+2, z, GOLD)


def umbrella(c, x, y, z, color=RED):
    pillar(c, x, z, y, y+3, BEAM)
    c.fill(x-1, y+3, z-1, x+1, y+3, z+1, color)
    for side in (-1, 1):
        c.set(x+side, y+3, z, WHITE)
        c.set(x, y+3, z+side, WHITE)
        c.set(x+side, y, z, WOOD)
    c.set(x, y+4, z, color)


def car(c, x, z, body, police=False):
    for side in (-1, 1):
        for dz in (-1, 1):
            c.set(x+side, 1, z+dz, "black_concrete")
        c.set(x+side, 2, z+2, LIGHT)
    c.fill(x-1, 2, z-2, x+1, 2, z+1, body)
    c.set(x, 2, z+2, DARK)
    c.fill(x-1, 3, z-1, x+1, 3, z, "black_stained_glass")
    c.fill(x-1, 4, z-1, x+1, 4, z, WHITE if police else body)
    if police:
        c.set(x-1, 5, z, RED)
        c.set(x+1, 5, z, BLUE)


def tree(c, x, y, z, crown=LEAVES):
    pillar(c, x, z, y, y+3, "oak_log")
    c.disc(x, y+3, z, 2, crown)
    c.fill(x-1, y+4, z-1, x+1, y+4, z+1, crown)
    c.set(x, y+5, z, crown)


def glyph(c, x, y, z, rows, block):
    """Read a small sign bitmap from its lower centre baseline."""
    for dy, row in enumerate(reversed(rows)):
        for dx, pixel in enumerate(row):
            if pixel != ".":
                c.set(x+dx-len(row)//2, y+dy, z, block)
