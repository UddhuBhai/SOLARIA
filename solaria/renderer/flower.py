
from pathlib import Path
from PIL import Image, ImageDraw
import math
import random


# ==========================================
# SOLARIA — ENCHANTED BLOOM v0.2
# ==========================================

WIDTH = 128
HEIGHT = 128
SCALE = 4

COLORS = {
    "sky_top": "#11182F",
    "sky_bottom": "#202D4D",
    "star": "#FFF0B0",
    "glow": "#73512F",

    "petal_shadow": "#A95720",
    "petal_dark": "#CD7925",
    "petal": "#EBA638",
    "petal_light": "#FFD15C",
    "petal_highlight": "#FFE99B",

    "core_shadow": "#301D19",
    "core_dark": "#493020",
    "core": "#68452D",
    "seed": "#A87542",
    "seed_light": "#C99A5D",

    "stem_dark": "#23432F",
    "stem": "#39734A",
    "stem_light": "#59945A",

    "leaf_dark": "#28533B",
    "leaf": "#438052",
    "leaf_light": "#75A963",
    "leaf_highlight": "#A2C879",
}


def draw_background(image):
    """Create a continuous midnight gradient."""

    draw = ImageDraw.Draw(image)

    for y in range(HEIGHT):
        ratio = y / HEIGHT

        top = (17, 24, 47)
        bottom = (32, 45, 77)

        color = tuple(
            int(top[i] * (1 - ratio) + bottom[i] * ratio)
            for i in range(3)
        )

        draw.line(
            (0, y, WIDTH, y),
            fill=color
        )

    # Atmospheric glow behind the flower
    glow = Image.new("RGBA", image.size, (0, 0, 0, 0))
    glow_draw = ImageDraw.Draw(glow)

    for radius, alpha in [
        (43, 12),
        (35, 18),
        (27, 24),
    ]:
        glow_draw.ellipse(
            (
                64 - radius,
                45 - radius,
                64 + radius,
                45 + radius
            ),
            fill=(255, 183, 75, alpha)
        )

    image.paste(
        Image.alpha_composite(
            image.convert("RGBA"),
            glow
        ).convert("RGB")
    )

    draw = ImageDraw.Draw(image)

    # Stars
    random.seed(42)

    for _ in range(42):
        x = random.randint(3, WIDTH - 4)
        y = random.randint(3, 110)

        # Keep the brightest stars away from the flower
        if (x - 64) ** 2 + (y - 45) ** 2 < 48 ** 2:
            continue

        draw.rectangle(
            (x, y, x + 1, y + 1),
            fill=COLORS["star"]
        )

    # A few larger distant stars
    for x, y in [(17, 23), (105, 16), (109, 91), (13, 88)]:
        draw.rectangle(
            (x, y, x + 2, y + 2),
            fill=COLORS["star"]
        )


def radial_point(cx, cy, angle, radius, offset=0):
    """Convert polar coordinates into pixel coordinates."""

    angle = math.radians(angle)

    return (
        int(cx + math.cos(angle) * radius - math.sin(angle) * offset),
        int(cy + math.sin(angle) * radius + math.cos(angle) * offset)
    )


def draw_single_petal(draw, cx, cy, angle, length, width):
    """Draw one shaped petal pointing outward."""

    inner = 14

    points = [
        radial_point(cx, cy, angle, inner, -width // 2),
        radial_point(cx, cy, angle, inner + 5, -width),
        radial_point(cx, cy, angle, length - 7, -width // 2),
        radial_point(cx, cy, angle, length, 0),
        radial_point(cx, cy, angle, length - 7, width // 2),
        radial_point(cx, cy, angle, inner + 5, width),
        radial_point(cx, cy, angle, inner, width // 2),
    ]

    draw.polygon(
        points,
        fill=COLORS["petal_dark"]
    )

    # Inner petal highlight
    highlight_points = [
        radial_point(cx, cy, angle, inner + 3, -width // 2 + 2),
        radial_point(cx, cy, angle, length - 9, -2),
        radial_point(cx, cy, angle, length - 5, 0),
        radial_point(cx, cy, angle, inner + 4, 2),
    ]

    draw.polygon(
        highlight_points,
        fill=COLORS["petal_light"]
    )


def draw_petals(draw, cx, cy):
    """Build two overlapping layers of golden petals."""

    # Rear layer
    for angle in range(0, 360, 30):
        draw_single_petal(
            draw,
            cx,
            cy,
            angle,
            length=39,
            width=10
        )

    # Front layer, rotated to fill the gaps
    for angle in range(15, 360, 30):
        draw_single_petal(
            draw,
            cx,
            cy,
            angle,
            length=35,
            width=11
        )

    # Tiny highlights near the petal tips
    for angle in range(0, 360, 45):
        x, y = radial_point(cx, cy, angle, 29)

        draw.rectangle(
            (x, y, x + 1, y + 1),
            fill=COLORS["petal_highlight"]
        )


def draw_core(draw, cx, cy):
    """Create the sunflower's textured seed centre."""

    draw.ellipse(
        (cx - 21, cy - 21, cx + 21, cy + 21),
        fill=COLORS["core_shadow"]
    )

    draw.ellipse(
        (cx - 19, cy - 19, cx + 19, cy + 19),
        fill=COLORS["core_dark"]
    )

    draw.ellipse(
        (cx - 16, cy - 16, cx + 16, cy + 16),
        fill=COLORS["core"]
    )

    # Deterministic seed arrangement
    random.seed(2026)

    for i in range(155):
        angle = i * 137.5
        radius = 16 * math.sqrt(i / 155)

        x = int(cx + math.cos(math.radians(angle)) * radius)
        y = int(cy + math.sin(math.radians(angle)) * radius)

        color = (
            COLORS["seed_light"]
            if i % 5 == 0
            else COLORS["seed"]
        )

        draw.rectangle(
            (x, y, x + 1, y + 1),
            fill=color
        )

    # Small central highlight
    draw.rectangle(
        (cx - 2, cy - 5, cx, cy - 3),
        fill=COLORS["seed_light"]
    )


def draw_leaf(draw, points, vein_points):
    """Draw a textured leaf with a visible vein."""

    draw.polygon(
        points,
        fill=COLORS["leaf_dark"]
    )

    # Inner leaf
    draw.polygon(
        points[1:-1],
        fill=COLORS["leaf"]
    )

    draw.line(
        vein_points,
        fill=COLORS["leaf_light"],
        width=2
    )

    # Tiny highlights
    x, y = vein_points[1]

    draw.rectangle(
        (x, y - 2, x + 2, y - 1),
        fill=COLORS["leaf_highlight"]
    )


def draw_stem_and_leaves(draw):
    """Create the stem and foliage."""

    # Curved-looking stepped stem
    draw.line(
        [(63, 62), (62, 78), (64, 94), (63, 119)],
        fill=COLORS["stem_dark"],
        width=7
    )

    draw.line(
        [(63, 65), (63, 80), (65, 95), (64, 116)],
        fill=COLORS["stem"],
        width=3
    )

    draw.line(
        [(62, 80), (63, 92)],
        fill=COLORS["stem_light"],
        width=1
    )

    # Left leaf
    draw_leaf(
        draw,
        [
            (63, 85),
            (54, 78),
            (42, 75),
            (34, 77),
            (38, 85),
            (49, 91),
            (61, 91),
        ],
        [(61, 88), (48, 82), (38, 78)]
    )

    # Right leaf
    draw_leaf(
        draw,
        [
            (64, 98),
            (73, 89),
            (84, 85),
            (94, 87),
            (91, 95),
            (81, 101),
            (67, 103),
        ],
        [(66, 99), (80, 94), (91, 89)]
    )


def create_sunflower():
    """Generate the SOLARIA enchanted bloom."""

    image = Image.new(
        "RGB",
        (WIDTH, HEIGHT),
        COLORS["sky_top"]
    )

    draw_background(image)

    draw = ImageDraw.Draw(image)

    # Foliage behind the flower
    draw_stem_and_leaves(draw)

    # Flower head
    cx, cy = 64, 43

    draw_petals(draw, cx, cy)
    draw_core(draw, cx, cy)

    # Upscale while preserving hard pixel edges
    image = image.resize(
        (WIDTH * SCALE, HEIGHT * SCALE),
        Image.Resampling.NEAREST
    )

    output_path = Path(
        "output/previews/solaria_v02.png"
    )

    output_path.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    image.save(output_path)

    print(f"First enchanted bloom saved: {output_path}")


if __name__ == "__main__":
    create_sunflower()
