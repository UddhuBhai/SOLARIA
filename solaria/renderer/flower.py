
from pathlib import Path
import math
import random

from PIL import Image, ImageDraw, ImageFilter


# ============================================================
# SOLARIA v0.6 — THE CELESTIAL BLOOM
# ============================================================

WIDTH = 160
HEIGHT = 160
SCALE = 4

CX = 80
CY = 51

OUTPUT = Path("output/previews/solaria_v06.png")

SEED = 604


# ============================================================
# PALETTE
# ============================================================

P = {
    # Night atmosphere
    "sky_top": (10, 15, 34),
    "sky_mid": (19, 29, 54),
    "sky_bottom": (30, 45, 70),
    "halo": (174, 105, 38),
    "halo_soft": (91, 66, 55),

    # Stars and magic
    "star": (255, 239, 183),
    "star_white": (218, 231, 255),
    "star_blue": (133, 160, 201),
    "pollen": (255, 202, 91),
    "pollen_light": (255, 229, 145),

    # Petal shadows and outlines
    "petal_outline": (117, 54, 26),
    "petal_deep": (153, 69, 26),
    "petal_shadow": (190, 91, 26),

    # Petal body
    "petal_dark": (211, 112, 29),
    "petal_base": (232, 143, 39),
    "petal_gold": (248, 174, 54),
    "petal_light": (255, 202, 91),
    "petal_highlight": (255, 224, 137),
    "petal_cream": (255, 239, 178),

    # Flower centre
    "core_outline": (39, 25, 22),
    "core_outer": (64, 39, 27),
    "core_shadow": (82, 51, 31),
    "core_base": (112, 73, 41),
    "core_mid": (139, 94, 53),
    "core_light": (166, 119, 69),

    "seed_dark": (91, 55, 32),
    "seed_mid": (137, 91, 52),
    "seed_bright": (177, 124, 73),
    "seed_glint": (218, 166, 105),

    # Stem
    "stem_outline": (23, 53, 39),
    "stem_shadow": (35, 79, 51),
    "stem_base": (54, 111, 64),
    "stem_light": (83, 145, 76),
    "stem_glint": (133, 175, 99),

    # Leaves
    "leaf_outline": (23, 55, 41),
    "leaf_shadow": (34, 82, 53),
    "leaf_dark": (46, 105, 62),
    "leaf_base": (65, 135, 73),
    "leaf_light": (105, 164, 88),
    "leaf_highlight": (158, 193, 115),
}


# ============================================================
# GEOMETRY HELPERS
# ============================================================

def rotate_point(angle, x, y):
    radians = math.radians(angle)

    cosine = math.cos(radians)
    sine = math.sin(radians)

    return (
        round(CX + x * cosine - y * sine),
        round(CY + x * sine + y * cosine),
    )


def radial_polygon(points, angle):
    return [
        rotate_point(angle, x, y)
        for x, y in points
    ]


def bezier(p0, p1, p2, p3, steps=12):
    result = []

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

        result.append((round(x), round(y)))

    return result


def interpolate_color(a, b, t):
    return tuple(
        round(a[i] * (1 - t) + b[i] * t)
        for i in range(3)
    )


# ============================================================
# BACKGROUND
# ============================================================

def draw_background():
    image = Image.new(
        "RGB",
        (WIDTH, HEIGHT)
    )

    pixels = []

    for y in range(HEIGHT):
        t = y / (HEIGHT - 1)

        if t < 0.55:
            base = interpolate_color(
                P["sky_top"],
                P["sky_mid"],
                t / 0.55
            )
        else:
            base = interpolate_color(
                P["sky_mid"],
                P["sky_bottom"],
                (t - 0.55) / 0.45
            )

        for x in range(WIDTH):
            dx = (x - CX) / 1.1
            dy = y - CY

            distance = math.sqrt(dx * dx + dy * dy)

            glow = max(0, 1 - distance / 83) ** 2
            glow *= 0.29

            pixels.append(
                interpolate_color(
                    base,
                    P["halo"],
                    glow
                )
            )

    image.putdata(pixels)

    # Add a second, soft atmospheric halo.
    glow_layer = Image.new(
        "RGBA",
        (WIDTH, HEIGHT),
        (0, 0, 0, 0)
    )

    glow_draw = ImageDraw.Draw(glow_layer)

    glow_draw.ellipse(
        (CX - 54, CY - 54, CX + 54, CY + 54),
        fill=(255, 163, 57, 28)
    )

    glow_layer = glow_layer.filter(
        ImageFilter.GaussianBlur(12)
    )

    image = Image.alpha_composite(
        image.convert("RGBA"),
        glow_layer
    ).convert("RGB")

    return image


def draw_stars(draw):
    rng = random.Random(610)

    for _ in range(68):
        x = rng.randint(3, WIDTH - 4)
        y = rng.randint(4, HEIGHT - 4)

        if (x - CX) ** 2 + (y - CY) ** 2 < 54 ** 2:
            continue

        color = rng.choice([
            P["star"],
            P["star_blue"],
            P["star_white"],
        ])

        size = rng.choices(
            [1, 2],
            weights=[8, 2]
        )[0]

        draw.rectangle(
            (x, y, x + size - 1, y + size - 1),
            fill=color
        )

    # A handful of brighter celestial stars.
    for x, y in [
        (23, 31),
        (132, 29),
        (15, 111),
        (144, 104),
        (29, 135),
        (125, 128),
    ]:
        draw.line(
            (x - 2, y, x + 2, y),
            fill=P["star_blue"]
        )

        draw.line(
            (x, y - 2, x, y + 2),
            fill=P["star_blue"]
        )

        draw.point(
            (x, y),
            fill=P["star_white"]
        )


# ============================================================
# PETAL CONSTRUCTION
# ============================================================

def petal_shape(length, width):
    """
    Local petal shape.
    The centre of the flower is at local coordinate 0, 0.
    """

    root = 15

    upper = bezier(
        (root, -width * 0.45),
        (root + 5, -width * 1.05),
        (length - 10, -width * 0.95),
        (length, 0),
        12
    )

    lower = bezier(
        (length, 0),
        (length - 9, width * 0.95),
        (root + 5, width * 1.05),
        (root, width * 0.45),
        12
    )

    return upper + lower[1:]


def draw_single_petal(draw, angle, length, width, layer, variation, identity=None):
    shape = petal_shape(length, width)

    # A language identity recolours the complete petal, not just a surface overlay.
    outline = identity.dark if identity else P["petal_outline"]
    body_base = identity.body if identity else P["petal_base"]
    draw.polygon(
        radial_polygon(shape, angle),
        fill=outline
    )

    # Inset body.
    inner_shape = petal_shape(
        length - 2,
        width * 0.83
    )

    draw.polygon(
        radial_polygon(inner_shape, angle),
        fill=body_base
    )

    # Inner body colour varies slightly by layer.
    if identity:
        body = identity.dark if layer == 0 else identity.body
        light = identity.light
    elif layer == 0:
        body = P["petal_dark"]
        light = P["petal_gold"]
    elif layer == 1:
        body = P["petal_base"]
        light = P["petal_light"]
    else:
        body = P["petal_gold"]
        light = P["petal_highlight"]

    draw.polygon(
        radial_polygon(
            petal_shape(length - 5, width * 0.58),
            angle
        ),
        fill=body
    )

    # Dark base shadow.
    base = [
        (15, -width * 0.48),
        (23, -width * 0.42),
        (26, 0),
        (23, width * 0.42),
        (15, width * 0.48),
    ]

    draw.polygon(
        radial_polygon(base, angle),
        fill=identity.dark if identity else P["petal_shadow"]
    )

    # Central ridge.
    ridge = bezier(
        (19, 0),
        (27, -width * 0.13),
        (length - 13, -width * 0.13),
        (length - 5, 0),
        9
    )

    draw.line(
        radial_polygon(ridge, angle),
        fill=light,
        width=1
    )

    # Upper edge highlight.
    upper_ridge = bezier(
        (21, -width * 0.32),
        (31, -width * 0.72),
        (length - 15, -width * 0.62),
        (length - 7, -1),
        8
    )

    draw.line(
        radial_polygon(upper_ridge, angle),
        fill=identity.glint if identity else P["petal_highlight"],
        width=1
    )

    # Small pixel clusters near the tip.
    tip_details = [
        (length - 7, -1),
        (length - 11, -2),
        (length - 14, -1),
    ]

    for index, point in enumerate(tip_details):
        transformed = rotate_point(
            angle,
            point[0],
            point[1]
        )

        color = (
            (identity.glint if index == 0 else identity.light)
            if identity else
            (P["petal_cream"] if index == 0 else P["petal_light"])
        )

        draw.point(
            transformed,
            fill=color
        )

    # Fine decorative side veins.
    if layer != 0:
        vein_a = bezier(
            (24, -1),
            (32, -width * 0.2),
            (length - 18, -width * 0.25),
            (length - 10, -2),
            7
        )

        draw.line(
            radial_polygon(vein_a, angle),
            fill=identity.light if identity else P["petal_gold"],
            width=1
        )

    # Language-specific pixel grammar. Each language has a distinct motif,
    # rendered as deliberate pixel clusters rather than tiny generic marks.
    if identity:
        motif = identity.motif
        mid = round(length * 0.60)
        span = max(2, round(width * 0.34))
        points = []
        lines = []
        polygons = []

        if motif == "constellation":
            points = [(mid - 3, -span), (mid + 2, -1), (mid - 2, span)]
            lines = [[(mid - 3, -span), (mid + 2, -1), (mid - 2, span)]]
        elif motif == "herringbone":
            lines = [[(mid - 3, -span), (mid, 0), (mid - 3, span)],
                     [(mid + 1, -span), (mid + 4, 0), (mid + 1, span)]]
        elif motif == "chevron":
            lines = [[(mid - 4, -span), (mid, 0), (mid - 4, span),
                      (mid + 1, 0), (mid - 4, -span)]]
        elif motif == "ladder":
            lines = [[(mid - 3, -span), (mid - 3, span)],
                     [(mid + 3, -span), (mid + 3, span)],
                     [(mid - 3, -span + 1), (mid + 3, -span + 1)],
                     [(mid - 3, 0), (mid + 3, 0)],
                     [(mid - 3, span - 1), (mid + 3, span - 1)]]
        elif motif == "diamond":
            polygons = [[(mid, -span), (mid + 3, 0), (mid, span), (mid - 3, 0)]]
        elif motif == "trident":
            lines = [[(mid - 3, -span), (mid, 0), (mid + 3, -span)],
                     [(mid, 0), (mid, span)]]
        elif motif == "circuit":
            lines = [[(mid - 4, -span), (mid - 1, -span), (mid - 1, 0),
                      (mid + 4, 0), (mid + 4, span)],
                     [(mid - 1, 0), (mid - 4, span)]]
        elif motif == "ripple":
            lines = [[(mid - 4, -span), (mid - 2, -1), (mid, span),
                      (mid + 2, -1), (mid + 4, -span)]]
        elif motif == "forge":
            polygons = [[(mid - 3, -span), (mid + 3, -span),
                         (mid + 1, 0), (mid + 3, span), (mid - 3, span),
                         (mid - 1, 0)]]
        elif motif == "heart":
            points = [(mid - 2, -span), (mid + 2, -span), (mid - 3, 0),
                      (mid + 3, 0), (mid, span)]
            lines = [[(mid - 2, -span), (mid - 3, 0), (mid, span),
                      (mid + 3, 0), (mid + 2, -span)]]
        elif motif == "wave":
            lines = [[(mid - 4, 0), (mid - 2, -span), (mid, 0),
                      (mid + 2, span), (mid + 4, 0)]]
        elif motif == "flame":
            polygons = [[(mid, -span), (mid + 3, -1), (mid + 1, span),
                         (mid - 3, 1)]]
        elif motif == "braid":
            lines = [[(mid - 3, -span), (mid + 3, 0), (mid - 3, span)],
                     [(mid + 3, -span), (mid - 3, 0), (mid + 3, span)]]
        elif motif == "bracket":
            lines = [[(mid + 2, -span), (mid - 2, -span), (mid - 2, span),
                      (mid + 2, span)]]
        elif motif == "spiral":
            lines = [[(mid + 3, -span), (mid - 2, -span), (mid - 3, 0),
                      (mid + 2, 0), (mid + 2, span), (mid - 3, span)]]
        elif motif == "vine":
            lines = [[(mid - 3, span), (mid - 1, 0), (mid + 2, -span)],
                     [(mid - 1, 0), (mid + 3, 1)]]
        elif motif == "branch":
            lines = [[(mid, span), (mid, -span)],
                     [(mid, -1), (mid - 3, -span)],
                     [(mid, 1), (mid + 3, span)]]
        elif motif == "grid":
            polygons = [[(mid - 3, -span), (mid + 3, -span),
                         (mid + 3, span), (mid - 3, span)]]
            lines = [[(mid, -span), (mid, span)],
                     [(mid - 3, 0), (mid + 3, 0)]]
        elif motif == "star":
            lines = [[(mid, -span), (mid, span)],
                     [(mid - 3, -1), (mid + 3, 1)],
                     [(mid - 3, 1), (mid + 3, -1)]]

        for polygon in polygons:
            draw.polygon(radial_polygon(polygon, angle),
                         fill=identity.body)
        for line in lines:
            draw.line(radial_polygon(line, angle), fill=identity.light, width=1)
        for point in points:
            draw.point(rotate_point(angle, *point), fill=identity.glint)

        # A tiny glint anchors each motif to the petal's central ridge.
        draw.point(rotate_point(angle, mid, 0), fill=identity.glint)

    # Natural shadow notch along one side.
    if variation % 3 == 0:
        notch = rotate_point(
            angle,
            length - 12,
            width * 0.38
        )

        draw.point(
            notch,
            fill=P["petal_deep"]
        )


def draw_petal_layer(draw, count, angle_offset, length_range,
                     width_range, layer, seed, identities=None):

    rng = random.Random(seed)

    for i in range(count):
        angle = (
            i * (360 / count)
            + angle_offset
            + rng.uniform(-3.5, 3.5)
        )

        length = rng.randint(*length_range)
        width = rng.randint(*width_range)

        draw_single_petal(
            draw,
            angle,
            length,
            width,
            layer,
            i,
            identities[i] if identities else None
        )


def draw_petals(draw, language_weights=None):
    # In Spectrum Bloom, the language distribution determines the number of
    # petals assigned to each identity. Signature mode leaves v0.6 untouched.
    assignments = None
    if language_weights:
        from solaria.language_engine import assign_petals, get_identity
        names = assign_petals(language_weights, 22 + 19 + 15, seed=707)
        assignments = [get_identity(name) if name else None for name in names]
    cursor = 0

    # Layer 1: long outer petals.
    draw_petal_layer(
        draw,
        count=22,
        angle_offset=0,
        length_range=(44, 49),
        width_range=(7, 9),
        layer=0,
        seed=601,
        identities=assignments[cursor:cursor + 22] if assignments else None
    )
    cursor += 22

    # Layer 2: overlapping middle petals.
    draw_petal_layer(
        draw,
        count=19,
        angle_offset=9,
        length_range=(38, 44),
        width_range=(8, 10),
        layer=1,
        seed=602,
        identities=assignments[cursor:cursor + 19] if assignments else None
    )
    cursor += 19

    # Layer 3: smaller inner petals.
    draw_petal_layer(
        draw,
        count=15,
        angle_offset=18,
        length_range=(31, 37),
        width_range=(6, 8),
        layer=2,
        seed=603,
        identities=assignments[cursor:cursor + 15] if assignments else None
    )


# ============================================================
# SUNFLOWER CORE
# ============================================================

def draw_core(draw):
    # Layered circular silhouette.
    draw.ellipse(
        (CX - 24, CY - 24, CX + 24, CY + 24),
        fill=P["core_outline"]
    )

    draw.ellipse(
        (CX - 22, CY - 22, CX + 22, CY + 22),
        fill=P["core_outer"]
    )

    draw.ellipse(
        (CX - 20, CY - 20, CX + 20, CY + 20),
        fill=P["core_shadow"]
    )

    draw.ellipse(
        (CX - 18, CY - 18, CX + 18, CY + 18),
        fill=P["core_base"]
    )

    # Inner warm surface.
    draw.ellipse(
        (CX - 15, CY - 15, CX + 15, CY + 15),
        fill=P["core_mid"]
    )

    # Dense sunflower seed distribution.
    golden_angle = 137.507764
    seed_count = 330

    for i in range(seed_count):
        angle = math.radians(i * golden_angle)

        radius = 17.3 * math.sqrt(
            (i + 0.5) / seed_count
        )

        x = round(
            CX + math.cos(angle) * radius
        )

        y = round(
            CY + math.sin(angle) * radius
        )

        distance_squared = (
            (x - CX) ** 2
            + (y - CY) ** 2
        )

        if distance_squared > 17 ** 2:
            continue

        if i % 17 == 0:
            color = P["seed_glint"]

        elif i % 7 == 0:
            color = P["seed_bright"]

        elif i % 3 == 0:
            color = P["seed_mid"]

        else:
            color = P["seed_dark"]

        # Vary seed shape to create more organic texture.
        if i % 5 == 0:
            draw.rectangle(
                (x, y, x + 2, y + 1),
                fill=color
            )
        else:
            draw.point(
                (x, y),
                fill=color
            )

    # Additional scattered light flecks.
    rng = random.Random(615)

    for _ in range(55):
        angle = rng.uniform(0, math.tau)
        radius = rng.uniform(3, 16)

        x = round(CX + math.cos(angle) * radius)
        y = round(CY + math.sin(angle) * radius)

        if rng.random() > 0.5:
            color = P["seed_glint"]
        else:
            color = P["seed_bright"]

        draw.point(
            (x, y),
            fill=color
        )

    # Small spiral accents around the seed surface.
    for direction in (-1, 1):
        points = []

        for i in range(30):
            t = i / 29
            angle = direction * (t * 3.8) + 0.4
            radius = 3 + t * 13

            x = round(CX + math.cos(angle) * radius)
            y = round(CY + math.sin(angle) * radius)

            points.append((x, y))

        draw.line(
            points,
            fill=P["core_light"],
            width=1
        )

    # Highlight on the upper-left rim.
    draw.line(
        [
            (CX - 14, CY - 17),
            (CX - 9, CY - 20),
            (CX - 3, CY - 20),
        ],
        fill=P["seed_glint"],
        width=1
    )


# ============================================================
# STEM
# ============================================================

def draw_stem(draw):
    points = [
        (80, 70),
        (79, 84),
        (80, 101),
        (78, 121),
        (78, 144),
    ]

    # Dark outer structure.
    draw.line(
        points,
        fill=P["stem_outline"],
        width=9
    )

    # Main green stem.
    draw.line(
        points,
        fill=P["stem_base"],
        width=5
    )

    # Shaded left side.
    draw.line(
        [
            (78, 76),
            (77, 94),
            (78, 114),
            (76, 138),
        ],
        fill=P["stem_shadow"],
        width=2
    )

    # Bright right edge.
    draw.line(
        [
            (81, 80),
            (81, 100),
            (79, 120),
            (79, 139),
        ],
        fill=P["stem_light"],
        width=1
    )

    # Tiny stem highlights.
    for x, y in [
        (80, 91),
        (79, 106),
        (78, 126),
    ]:
        draw.point(
            (x, y),
            fill=P["stem_glint"]
        )


# ============================================================
# LEAVES
# ============================================================

def draw_leaf(draw, points, vein, branches, highlights):
    # Outer silhouette.
    draw.polygon(
        points,
        fill=P["leaf_outline"]
    )

    # Main body.
    draw.polygon(
        points[1:-1],
        fill=P["leaf_dark"]
    )

    # Lower shadow.
    draw.polygon(
        [
            points[0],
            points[-2],
            points[-1],
            points[0],
        ],
        fill=P["leaf_shadow"]
    )

    # Main surface highlight.
    draw.line(
        points[1:-1],
        fill=P["leaf_base"],
        width=2
    )

    # Main vein.
    draw.line(
        vein,
        fill=P["leaf_light"],
        width=2
    )

    # Branching veins.
    for branch in branches:
        draw.line(
            branch,
            fill=P["leaf_base"],
            width=1
        )

    # Bright vein details.
    for highlight in highlights:
        draw.line(
            highlight,
            fill=P["leaf_highlight"],
            width=1
        )


def draw_foliage(draw):
    # Left leaf.
    draw_leaf(
        draw,
        points=[
            (78, 100),
            (68, 91),
            (54, 83),
            (42, 82),
            (32, 87),
            (34, 96),
            (45, 104),
            (61, 108),
            (75, 108),
        ],
        vein=[
            (77, 105),
            (61, 98),
            (45, 89),
            (36, 87),
        ],
        branches=[
            [(60, 98), (58, 91)],
            [(53, 95), (48, 91)],
            [(47, 91), (45, 86)],
            [(66, 101), (62, 104)],
        ],
        highlights=[
            [(39, 88), (45, 88)],
            [(49, 94), (55, 97)],
            [(58, 100), (64, 103)],
        ]
    )

    # Right leaf.
    draw_leaf(
        draw,
        points=[
            (79, 119),
            (89, 109),
            (103, 102),
            (117, 102),
            (126, 108),
            (121, 117),
            (108, 124),
            (92, 127),
            (81, 126),
        ],
        vein=[
            (81, 122),
            (98, 115),
            (115, 108),
            (123, 109),
        ],
        branches=[
            [(96, 116), (92, 110)],
            [(105, 113), (103, 107)],
            [(112, 110), (113, 105)],
            [(99, 117), (102, 123)],
        ],
        highlights=[
            [(116, 108), (122, 108)],
            [(103, 116), (110, 112)],
            [(94, 120), (100, 118)],
        ]
    )


# ============================================================
# MAGICAL PARTICLES
# ============================================================

def draw_magic(draw):
    rng = random.Random(630)

    particles = [
        (18, 69),
        (136, 73),
        (23, 118),
        (131, 124),
        (37, 135),
        (116, 137),
        (13, 92),
        (146, 92),
    ]

    for x, y in particles:
        size = rng.choice([1, 1, 2])

        draw.rectangle(
            (x, y, x + size, y + size),
            fill=P["pollen"]
        )

        if size == 2:
            draw.point(
                (x, y),
                fill=P["pollen_light"]
            )

    # A few floating golden motes near the petals.
    motes = [
        (39, 53),
        (122, 45),
        (31, 76),
        (130, 82),
        (53, 24),
        (105, 22),
    ]

    for x, y in motes:
        draw.point(
            (x, y),
            fill=P["pollen_light"]
        )

        draw.point(
            (x + 1, y),
            fill=P["pollen"]
        )


# ============================================================
# MAIN RENDERER
# ============================================================

def create_sunflower(mode="classic", languages=None, output=None):
    """Render classic v0.6, Signature Bloom, or proportionally coloured Spectrum Bloom."""
    mode = (mode or "classic").lower()
    if mode not in {"classic", "signature", "spectrum"}:
        raise ValueError("mode must be classic, signature, or spectrum")
    language_weights = languages if mode == "spectrum" else None
    image = draw_background()

    draw = ImageDraw.Draw(image)

    # Draw distant atmosphere first.
    draw_stars(draw)

    # Draw the plant from back to front.
    draw_stem(draw)
    draw_foliage(draw)

    # Three layers of detailed petals.
    draw_petals(draw, language_weights=language_weights)

    # Intricate seed head.
    draw_core(draw)

    # Foreground magical particles.
    draw_magic(draw)

    # Nearest-neighbour enlargement preserves pixel edges.
    image = image.resize(
        (WIDTH * SCALE, HEIGHT * SCALE),
        Image.Resampling.NEAREST
    )

    target = Path(output) if output else OUTPUT
    if mode == "signature" and output is None:
        target = Path("output/previews/solaria_v07_signature.png")
    elif mode == "spectrum" and output is None:
        target = Path("output/previews/solaria_v07_spectrum.png")
    target.parent.mkdir(parents=True, exist_ok=True)
    image.save(target)

    print()
    print("========================================")
    print("       SOLARIA — CELESTIAL BLOOM")
    print("========================================")
    print(f"Version: v0.7 ({mode})" if mode != "classic" else "Version: v0.6 compatibility mode")
    print(f"Base canvas: {WIDTH} x {HEIGHT}")
    print(f"Final canvas: {WIDTH * SCALE} x {HEIGHT * SCALE}")
    print(f"Output: {target}")
    print("========================================")
    print("A new bloom has awakened.")
    print()


if __name__ == "__main__":
    create_sunflower()
