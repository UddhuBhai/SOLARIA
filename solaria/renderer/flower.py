
from pathlib import Path
from PIL import Image, ImageDraw
import math
import random


# ============================================================
# SOLARIA — THE SIGNATURE BLOOM v0.5
# ============================================================

WIDTH = 144
HEIGHT = 144
SCALE = 4

CX = 72
CY = 49

OUTPUT = Path("output/previews/solaria_v05.png")


# ============================================================
# COLOUR PALETTE
# ============================================================

PALETTE = {
    # Atmosphere
    "night_top": (12, 18, 38),
    "night_bottom": (27, 42, 69),
    "gold_glow": (181, 113, 43),
    "star": (255, 235, 166),
    "star_dim": (137, 158, 190),
    "firefly": (255, 211, 105),

    # Petals — v0.4
    "petal_outline": "#A84F20",
    "petal_shadow": "#C56C24",
    "petal_base": "#E9972F",
    "petal_light": "#F8B943",
    "petal_highlight": "#FFDA72",
    "petal_cream": "#FFEBAA",

    # Flower core — v0.3
    "core_outline": "#281A19",
    "core_shadow": "#3C261D",
    "core_mid": "#68442B",
    "seed_dark": "#70472D",
    "seed_mid": "#A87543",
    "seed_light": "#D1A16C",

    # Stem
    "stem_outline": "#1D3B2D",
    "stem_base": "#39744A",
    "stem_light": "#669A58",

    # Leaves
    "leaf_outline": "#203F31",
    "leaf_shadow": "#2D5B3E",
    "leaf_base": "#438052",
    "leaf_light": "#6F9F5C",
    "leaf_highlight": "#A6C777",
}


# ============================================================
# HELPER FUNCTIONS
# ============================================================

def mix_color(a, b, amount):
    """Blend two RGB colours."""

    return tuple(
        int(a[i] * (1 - amount) + b[i] * amount)
        for i in range(3)
    )


def rotate_point(cx, cy, angle, x, y):
    """Rotate a point around a central origin."""

    radians = math.radians(angle)

    cosine = math.cos(radians)
    sine = math.sin(radians)

    return (
        round(cx + x * cosine - y * sine),
        round(cy + x * sine + y * cosine),
    )


def cubic_bezier(p0, p1, p2, p3, steps=12):
    """Generate points along a cubic Bezier curve."""

    points = []

    for i in range(steps + 1):
        t = i / steps
        u = 1 - t

        x = (
            u**3 * p0[0]
            + 3 * u**2 * t * p1[0]
            + 3 * u * t**2 * p2[0]
            + t**3 * p3[0]
        )

        y = (
            u**3 * p0[1]
            + 3 * u**2 * t * p1[1]
            + 3 * u * t**2 * p2[1]
            + t**3 * p3[1]
        )

        points.append((round(x), round(y)))

    return points


# ============================================================
# BACKGROUND AND ATMOSPHERE
# ============================================================

def draw_background(image):
    """Create a midnight gradient with soft golden illumination."""

    pixels = []

    for y in range(HEIGHT):
        vertical = y / (HEIGHT - 1)

        for x in range(WIDTH):

            base = mix_color(
                PALETTE["night_top"],
                PALETTE["night_bottom"],
                vertical
            )

            # Soft radial golden glow
            dx = (x - CX) / 1.15
            dy = y - CY

            distance = math.sqrt(dx * dx + dy * dy)

            glow = max(0, 1 - distance / 76) ** 2
            glow *= 0.25

            color = mix_color(
                base,
                PALETTE["gold_glow"],
                glow
            )

            pixels.append(color)

    image.putdata(pixels)

    draw = ImageDraw.Draw(image)
    rng = random.Random(410)

    # Distant stars
    for _ in range(48):

        x = rng.randint(4, WIDTH - 5)
        y = rng.randint(5, HEIGHT - 5)

        # Keep the central flower area clear
        if (x - CX) ** 2 + (y - CY) ** 2 < 49 ** 2:
            continue

        color = (
            PALETTE["star"]
            if rng.random() > 0.35
            else PALETTE["star_dim"]
        )

        size = 2 if rng.random() > 0.85 else 1

        draw.rectangle(
            (x, y, x + size - 1, y + size - 1),
            fill=color
        )

    # Decorative cross-shaped stars
    for x, y in [
        (20, 28),
        (119, 22),
        (17, 104),
        (124, 99)
    ]:

        draw.point(
            (x, y),
            fill=PALETTE["star"]
        )

        draw.point(
            (x - 1, y),
            fill=PALETTE["star_dim"]
        )

        draw.point(
            (x + 1, y),
            fill=PALETTE["star_dim"]
        )

        draw.point(
            (x, y - 1),
            fill=PALETTE["star_dim"]
        )

        draw.point(
            (x, y + 1),
            fill=PALETTE["star_dim"]
        )


def draw_fireflies(draw):
    """Add subtle magical particles around the flower."""

    particles = [
        (22, 68, 1),
        (116, 77, 1),
        (29, 116, 2),
        (111, 112, 1),
        (13, 82, 1),
        (130, 55, 1),
    ]

    for x, y, size in particles:

        draw.rectangle(
            (x, y, x + size, y + size),
            fill=PALETTE["firefly"]
        )

        if size == 2:
            draw.point(
                (x - 1, y + 1),
                fill=PALETTE["star_dim"]
            )


# ============================================================
# PETALS — VERSION 0.4 DESIGN
# ============================================================

def make_petal_outline(length, half_width):
    """Construct a broad organic petal using Bezier curves."""

    base_x = 14
    tip_x = length

    upper = cubic_bezier(
        (base_x, -half_width * 0.55),
        (base_x + 5, -half_width * 1.15),
        (tip_x - 8, -half_width * 0.85),
        (tip_x, 0),
        steps=10
    )

    lower = cubic_bezier(
        (tip_x, 0),
        (tip_x - 7, half_width * 0.85),
        (base_x + 5, half_width * 1.10),
        (base_x, half_width * 0.55),
        steps=10
    )

    return upper + lower[1:]


def transform_petal(points, angle):
    """Rotate a petal around the flower centre."""

    return [
        rotate_point(CX, CY, angle, x, y)
        for x, y in points
    ]


def draw_petal(draw, angle, length, width):
    """Draw one broad, layered and illuminated sunflower petal."""

    outline = make_petal_outline(
        length,
        width
    )

    # Outer petal silhouette
    draw.polygon(
        transform_petal(outline, angle),
        fill=PALETTE["petal_outline"]
    )

    # Main petal surface
    inner = make_petal_outline(
        length - 2,
        width * 0.79
    )

    draw.polygon(
        transform_petal(inner, angle),
        fill=PALETTE["petal_base"]
    )

    # Darker base where petals meet the core
    base_points = [
        rotate_point(CX, CY, angle, 15, -width * 0.48),
        rotate_point(CX, CY, angle, 24, -width * 0.36),
        rotate_point(CX, CY, angle, 24, width * 0.36),
        rotate_point(CX, CY, angle, 15, width * 0.48),
    ]

    draw.polygon(
        base_points,
        fill=PALETTE["petal_shadow"]
    )

    # Golden upper highlight
    highlight = cubic_bezier(
        (19, -1),
        (25, -width * 0.48),
        (length - 11, -width * 0.37),
        (length - 5, -1),
        steps=8
    )

    draw.line(
        transform_petal(highlight, angle),
        fill=PALETTE["petal_highlight"],
        width=1
    )

    # Small highlight near the tip
    tip = rotate_point(
        CX,
        CY,
        angle,
        length - 5,
        -1
    )

    draw.point(
        tip,
        fill=PALETTE["petal_cream"]
    )


def draw_petals(draw):
    """Create overlapping rear and front petal layers."""

    rng = random.Random(804)

    # Rear layer: longer and slightly narrower petals
    rear_count = 20

    for i in range(rear_count):

        angle = (
            i * (360 / rear_count)
            + rng.uniform(-3, 3)
        )

        draw_petal(
            draw,
            angle,
            length=rng.randint(39, 45),
            width=rng.randint(6, 8)
        )

    # Front layer: shorter and broader petals
    front_count = 18

    for i in range(front_count):

        angle = (
            i * (360 / front_count)
            + 10
            + rng.uniform(-3, 3)
        )

        draw_petal(
            draw,
            angle,
            length=rng.randint(34, 40),
            width=rng.randint(7, 10)
        )


# ============================================================
# FLOWER CORE — VERSION 0.3 DESIGN
# ============================================================

def draw_core(draw):
    """Restore the softer, less crowded v0.3 seed arrangement."""

    # Outer dark rim
    draw.ellipse(
        (CX - 22, CY - 22, CX + 22, CY + 22),
        fill=PALETTE["core_outline"]
    )

    # Inner shadow
    draw.ellipse(
        (CX - 20, CY - 20, CX + 20, CY + 20),
        fill=PALETTE["core_shadow"]
    )

    # Main seed surface
    draw.ellipse(
        (CX - 18, CY - 18, CX + 18, CY + 18),
        fill=PALETTE["core_mid"]
    )

    # Fibonacci-inspired seed distribution
    golden_angle = 137.5

    for i in range(125):

        angle = i * golden_angle

        radius = 17 * math.sqrt(
            (i + 0.5) / 125
        )

        x = round(
            CX + math.cos(math.radians(angle)) * radius
        )

        y = round(
            CY + math.sin(math.radians(angle)) * radius
        )

        # Keep seeds inside the circular surface
        if (x - CX) ** 2 + (y - CY) ** 2 > 17 ** 2:
            continue

        if i % 9 == 0:
            color = PALETTE["seed_light"]

        elif i % 3 == 0:
            color = PALETTE["seed_mid"]

        else:
            color = PALETTE["seed_dark"]

        draw.rectangle(
            (x, y, x + 1, y + 1),
            fill=color
        )

    # Gentle upper-left reflection
    draw.line(
        [
            (CX - 12, CY - 14),
            (CX - 7, CY - 17),
            (CX - 2, CY - 17)
        ],
        fill=PALETTE["seed_light"],
        width=1
    )


# ============================================================
# STEM AND FOLIAGE — VERSION 0.4 DESIGN
# ============================================================

def draw_stem(draw):
    """Create a gently curved and shaded stem."""

    stem_points = [
        (72, 67),
        (71, 81),
        (72, 98),
        (70, 119),
        (70, 137),
    ]

    # Dark outer silhouette
    draw.line(
        stem_points,
        fill=PALETTE["stem_outline"],
        width=8
    )

    # Main stem
    draw.line(
        stem_points,
        fill=PALETTE["stem_base"],
        width=4
    )

    # Light along the stem
    draw.line(
        [
            (70, 83),
            (71, 98),
            (69, 117)
        ],
        fill=PALETTE["stem_light"],
        width=1
    )


def draw_leaf(draw, points, vein_points, highlight_points):
    """Draw a layered leaf with veins and highlights."""

    # Outer silhouette
    draw.polygon(
        points,
        fill=PALETTE["leaf_outline"]
    )

    # Inner leaf surface
    draw.polygon(
        points[1:-1],
        fill=PALETTE["leaf_shadow"]
    )

    # Main green edge
    draw.line(
        points[1:-1],
        fill=PALETTE["leaf_base"],
        width=2
    )

    # Central vein
    draw.line(
        vein_points,
        fill=PALETTE["leaf_light"],
        width=2
    )

    # Smaller vein highlights
    for point in highlight_points:

        draw.line(
            point,
            fill=PALETTE["leaf_highlight"],
            width=1
        )


def draw_foliage(draw):
    """Create two asymmetrical leaves."""

    # Left leaf: broad and slightly drooping
    draw_leaf(
        draw,
        [
            (71, 91),
            (61, 82),
            (48, 76),
            (36, 76),
            (29, 82),
            (35, 91),
            (48, 98),
            (63, 98),
        ],
        [
            (68, 94),
            (53, 87),
            (39, 80),
            (33, 80),
        ],
        [
            ((51, 85), (47, 82)),
            ((44, 88), (40, 85)),
            ((58, 92), (54, 89)),
        ]
    )

    # Right leaf: narrower and angled upwards
    draw_leaf(
        draw,
        [
            (71, 108),
            (80, 98),
            (94, 92),
            (106, 93),
            (112, 99),
            (105, 106),
            (91, 112),
            (75, 114),
        ],
        [
            (73, 109),
            (88, 103),
            (103, 97),
            (109, 97),
        ],
        [
            ((88, 101), (84, 99)),
            ((96, 105), (92, 103)),
        ]
    )


# ============================================================
# MAIN RENDERER
# ============================================================

def create_sunflower():
    """Generate the SOLARIA Signature Bloom v0.5."""

    image = Image.new(
        "RGB",
        (WIDTH, HEIGHT),
        PALETTE["night_top"]
    )

    # Background first
    draw_background(image)

    draw = ImageDraw.Draw(image)

    # Draw from back to front
    draw_stem(draw)
    draw_foliage(draw)
    draw_petals(draw)
    draw_core(draw)
    draw_fireflies(draw)

    # Crisp pixel-art enlargement
    image = image.resize(
        (WIDTH * SCALE, HEIGHT * SCALE),
        Image.Resampling.NEAREST
    )

    # Save preview
    OUTPUT.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    image.save(OUTPUT)

    print()
    print("========================================")
    print("       SOLARIA — SIGNATURE BLOOM")
    print("========================================")
    print(f"Version: v0.5")
    print(f"Canvas: {WIDTH} x {HEIGHT}")
    print(f"Final size: {WIDTH * SCALE} x {HEIGHT * SCALE}")
    print(f"Preview: {OUTPUT}")
    print("========================================")
    print("SOLARIA is blooming!")
    print()


if __name__ == "__main__":
    create_sunflower()
