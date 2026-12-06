
from pathlib import Path
from PIL import Image, ImageDraw
import math
import random


# ==================================================
# SOLARIA — ENCHANTED BLOOM v0.3
# ==================================================

WIDTH = 128
HEIGHT = 128
SCALE = 4

CENTER_X = 64
CENTER_Y = 43

COLORS = {
    "sky_top": (13, 19, 40),
    "sky_bottom": (29, 43, 70),

    "star": "#FFF0B0",
    "star_dim": "#AEBAD1",

    "petal_shadow": "#A64F20",
    "petal_dark": "#C66D24",
    "petal": "#E99A31",
    "petal_light": "#FFD05D",
    "petal_highlight": "#FFE9A0",

    "core_outline": "#291A18",
    "core_shadow": "#40271D",
    "core": "#68442B",
    "seed_dark": "#80552F",
    "seed": "#A87542",
    "seed_light": "#D0A16A",

    "stem_dark": "#203E2D",
    "stem": "#39734A",
    "stem_light": "#659B5A",

    "leaf_shadow": "#244B36",
    "leaf_dark": "#326344",
    "leaf": "#4B8250",
    "leaf_light": "#79A95E",
    "leaf_highlight": "#A9C978",
}


# ==================================================
# BACKGROUND
# ==================================================

def draw_background(image):
    """Create a midnight sky with a soft golden atmosphere."""

    pixels = []

    for y in range(HEIGHT):
        for x in range(WIDTH):

            vertical = y / HEIGHT

            top = COLORS["sky_top"]
            bottom = COLORS["sky_bottom"]

            base = [
                int(top[i] * (1 - vertical) + bottom[i] * vertical)
                for i in range(3)
            ]

            # Smooth radial glow, without a visible boundary
            distance = math.sqrt(
                ((x - CENTER_X) / 1.15) ** 2
                + ((y - CENTER_Y) / 1.0) ** 2
            )

            glow = max(0, 1 - distance / 65) ** 2
            glow *= 0.20

            golden = (190, 123, 48)

            color = tuple(
                min(255, int(base[i] * (1 - glow) + golden[i] * glow))
                for i in range(3)
            )

            pixels.append(color)

    image.putdata(pixels)

    draw = ImageDraw.Draw(image)

    # Distant stars
    random.seed(42)

    for _ in range(42):
        x = random.randint(3, WIDTH - 4)
        y = random.randint(3, HEIGHT - 5)

        # Keep the central flower area relatively clear
        if (x - CENTER_X) ** 2 + (y - CENTER_Y) ** 2 < 43 ** 2:
            continue

        color = (
            COLORS["star"]
            if random.random() > 0.3
            else COLORS["star_dim"]
        )

        draw.rectangle(
            (x, y, x + 1, y + 1),
            fill=color
        )

    # A few larger stars
    for x, y in [(17, 23), (105, 15), (110, 91), (13, 94)]:
        draw.rectangle(
            (x, y, x + 2, y + 2),
            fill=COLORS["star"]
        )


# ==================================================
# PETALS
# ==================================================

def petal_point(cx, cy, angle, radius, offset):
    """Convert radial coordinates into pixel coordinates."""

    radians = math.radians(angle)

    return (
        round(cx + math.cos(radians) * radius
              - math.sin(radians) * offset),

        round(cy + math.sin(radians) * radius
              + math.cos(radians) * offset)
    )


def draw_single_petal(draw, cx, cy, angle, length, width, shade):
    """Draw one organically shaped sunflower petal."""

    base = 18

    # Main silhouette
    points = [
        petal_point(cx, cy, angle, base, -width * 0.45),
        petal_point(cx, cy, angle, base + 5, -width * 0.85),
        petal_point(cx, cy, angle, length * 0.70, -width * 0.65),
        petal_point(cx, cy, angle, length - 5, -width * 0.30),
        petal_point(cx, cy, angle, length, 0),
        petal_point(cx, cy, angle, length - 5, width * 0.30),
        petal_point(cx, cy, angle, length * 0.70, width * 0.65),
        petal_point(cx, cy, angle, base + 5, width * 0.85),
        petal_point(cx, cy, angle, base, width * 0.45),
    ]

    draw.polygon(
        points,
        fill=shade
    )

    # Inner illuminated area
    highlight = [
        petal_point(cx, cy, angle, base + 4, -width * 0.25),
        petal_point(cx, cy, angle, length * 0.72, -width * 0.25),
        petal_point(cx, cy, angle, length - 5, 0),
        petal_point(cx, cy, angle, length * 0.72, width * 0.20),
        petal_point(cx, cy, angle, base + 4, width * 0.25),
    ]

    draw.polygon(
        highlight,
        fill=COLORS["petal_light"]
    )

    # Fine central vein
    start = petal_point(cx, cy, angle, base + 4, 0)
    end = petal_point(cx, cy, angle, length - 8, 0)

    draw.line(
        (start, end),
        fill=COLORS["petal_highlight"],
        width=1
    )


def draw_petals(draw, cx, cy):
    """Build two irregular, overlapping layers of petals."""

    rng = random.Random(2026)

    # Rear layer: longer petals
    for index in range(18):
        angle = index * 20 + rng.randint(-3, 3)

        draw_single_petal(
            draw,
            cx,
            cy,
            angle,
            length=rng.randint(35, 43),
            width=rng.randint(7, 11),
            shade=COLORS["petal_dark"]
        )

    # Front layer: shorter petals filling the gaps
    for index in range(18):
        angle = index * 20 + 10 + rng.randint(-3, 3)

        draw_single_petal(
            draw,
            cx,
            cy,
            angle,
            length=rng.randint(32, 39),
            width=rng.randint(8, 12),
            shade=COLORS["petal"]
        )


# ==================================================
# FLOWER CORE
# ==================================================

def draw_core(draw, cx, cy):
    """Create a detailed seed core using a Fibonacci spiral."""

    # Outer dark rim
    draw.ellipse(
        (cx - 22, cy - 22, cx + 22, cy + 22),
        fill=COLORS["core_outline"]
    )

    draw.ellipse(
        (cx - 20, cy - 20, cx + 20, cy + 20),
        fill=COLORS["core_shadow"]
    )

    draw.ellipse(
        (cx - 18, cy - 18, cx + 18, cy + 18),
        fill=COLORS["core"]
    )

    # Fibonacci / Vogel spiral seed distribution
    golden_angle = 137.5

    for i in range(125):
        angle = i * golden_angle
        radius = 17 * math.sqrt((i + 0.5) / 125)

        x = round(cx + math.cos(math.radians(angle)) * radius)
        y = round(cy + math.sin(math.radians(angle)) * radius)

        if (x - cx) ** 2 + (y - cy) ** 2 > 17 ** 2:
            continue

        if i % 9 == 0:
            color = COLORS["seed_light"]
        elif i % 3 == 0:
            color = COLORS["seed"]
        else:
            color = COLORS["seed_dark"]

        draw.rectangle(
            (x, y, x + 1, y + 1),
            fill=color
        )

    # Gentle upper-left highlight
    draw.line(
        [(cx - 12, cy - 14), (cx - 7, cy - 17), (cx - 2, cy - 17)],
        fill=COLORS["seed_light"],
        width=1
    )


# ==================================================
# STEM AND LEAVES
# ==================================================

def draw_leaf(draw, points, vein, highlights):
    """Draw a layered leaf with natural texture."""

    draw.polygon(
        points,
        fill=COLORS["leaf_shadow"]
    )

    draw.line(
        points[1:-1],
        fill=COLORS["leaf"],
        width=1
    )

    draw.line(
        vein,
        fill=COLORS["leaf_light"],
        width=2
    )

    for point in highlights:
        x, y = point

        draw.rectangle(
            (x, y, x + 1, y + 1),
            fill=COLORS["leaf_highlight"]
        )


def draw_stem_and_leaves(draw):
    """Create a slightly curved stem and asymmetrical foliage."""

    # Stepped, curved stem
    draw.line(
        [(63, 62), (62, 77), (64, 94), (63, 120)],
        fill=COLORS["stem_dark"],
        width=7
    )

    draw.line(
        [(63, 65), (63, 79), (65, 94), (64, 117)],
        fill=COLORS["stem"],
        width=3
    )

    draw.line(
        [(62, 82), (63, 91), (64, 100)],
        fill=COLORS["stem_light"],
        width=1
    )

    # Larger left leaf
    draw_leaf(
        draw,
        [
            (63, 86),
            (54, 78),
            (44, 73),
            (34, 74),
            (30, 79),
            (36, 86),
            (48, 92),
            (61, 93),
        ],
        [(60, 90), (46, 82), (33, 77)],
        [(39, 79), (48, 85), (53, 87)]
    )

    # Smaller right leaf
    draw_leaf(
        draw,
        [
            (64, 100),
            (72, 91),
            (84, 85),
            (95, 86),
            (98, 91),
            (91, 98),
            (79, 103),
            (66, 105),
        ],
        [(67, 101), (81, 95), (95, 89)],
        [(79, 92), (87, 94)]
    )


# ==================================================
# MAIN RENDERER
# ==================================================

def create_sunflower():
    """Generate SOLARIA Enchanted Bloom v0.3."""

    image = Image.new(
        "RGB",
        (WIDTH, HEIGHT)
    )

    draw_background(image)

    draw = ImageDraw.Draw(image)

    # Foliage behind the flower
    draw_stem_and_leaves(draw)

    # Flower construction
    draw_petals(draw, CENTER_X, CENTER_Y)
    draw_core(draw, CENTER_X, CENTER_Y)

    # Preserve pixel edges during upscaling
    image = image.resize(
        (WIDTH * SCALE, HEIGHT * SCALE),
        Image.Resampling.NEAREST
    )

    output_path = Path(
        "output/previews/solaria_v03.png"
    )

    output_path.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    image.save(output_path)

    print("SOLARIA is blooming...")
    print(f"Preview saved: {output_path}")
    print("Enchanted Bloom v0.3 complete!")


if __name__ == "__main__":
    create_sunflower()
