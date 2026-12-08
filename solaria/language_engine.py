"""SOLARIA v0.7 language identities and proportional petal assignment."""
from __future__ import annotations

from dataclasses import dataclass
import math
import random


@dataclass(frozen=True)
class LanguageIdentity:
    name: str
    dark: tuple[int, int, int]
    body: tuple[int, int, int]
    light: tuple[int, int, int]
    glint: tuple[int, int, int]
    motif: str


# Colours are purpose-designed for legibility against SOLARIA's indigo night.
IDENTITIES = {
    "python": LanguageIdentity("Python", (31, 75, 112), (48, 116, 165), (91, 174, 211), (192, 231, 247), "constellation"),
    "javascript": LanguageIdentity("JavaScript", (137, 103, 20), (205, 164, 37), (244, 211, 91), (255, 244, 184), "herringbone"),
    "typescript": LanguageIdentity("TypeScript", (30, 75, 145), (45, 111, 202), (105, 166, 239), (207, 230, 255), "chevron"),
    "java": LanguageIdentity("Java", (130, 49, 39), (190, 76, 54), (235, 126, 91), (255, 216, 185), "ladder"),
    "c++": LanguageIdentity("C++", (37, 79, 119), (55, 125, 177), (112, 183, 221), (213, 240, 255), "diamond"),
    "c": LanguageIdentity("C", (46, 88, 126), (68, 137, 181), (126, 190, 222), (220, 242, 255), "trident"),
    "c#": LanguageIdentity("C#", (80, 54, 126), (124, 83, 174), (179, 143, 220), (237, 218, 255), "circuit"),
    "go": LanguageIdentity("Go", (25, 107, 119), (40, 157, 166), (111, 218, 214), (218, 255, 249), "ripple"),
    "rust": LanguageIdentity("Rust", (117, 56, 30), (174, 83, 39), (224, 139, 82), (255, 225, 184), "forge"),
    "ruby": LanguageIdentity("Ruby", (117, 32, 58), (181, 48, 78), (235, 104, 119), (255, 216, 218), "heart"),
    "php": LanguageIdentity("PHP", (69, 66, 130), (105, 101, 184), (160, 159, 225), (229, 230, 255), "wave"),
    "swift": LanguageIdentity("Swift", (137, 57, 24), (210, 92, 39), (255, 157, 85), (255, 231, 192), "flame"),
    "kotlin": LanguageIdentity("Kotlin", (105, 47, 125), (164, 70, 168), (220, 128, 204), (255, 224, 246), "braid"),
    "html": LanguageIdentity("HTML", (139, 54, 27), (205, 83, 40), (245, 139, 84), (255, 226, 198), "bracket"),
    "css": LanguageIdentity("CSS", (42, 70, 145), (59, 105, 203), (116, 163, 244), (218, 232, 255), "spiral"),
    "scss": LanguageIdentity("SCSS", (119, 49, 91), (183, 76, 139), (235, 132, 185), (255, 222, 241), "vine"),
    "shell": LanguageIdentity("Shell", (47, 91, 56), (74, 139, 76), (143, 199, 119), (227, 255, 207), "branch"),
    "makefile": LanguageIdentity("Makefile", (74, 94, 53), (118, 148, 74), (181, 207, 119), (239, 255, 202), "grid"),
    "markdown": LanguageIdentity("Markdown", (69, 83, 105), (103, 129, 160), (164, 190, 215), (235, 246, 255), "star"),
}

ALIASES = {"js": "javascript", "ts": "typescript", "py": "python", " c++": "c++", "cpp": "c++", "cxx": "c++", "cs": "c#", "golang": "go", "yml": "yaml", "sh": "shell", "bash": "shell", "scss": "scss", "sass": "scss", "htm": "html", "md": "markdown"}


def normalize_languages(languages):
    """Accept {'Python': 120} or ['Python', 'JavaScript']; return positive weights."""
    if isinstance(languages, dict):
        items = languages.items()
    else:
        counts = {}
        for item in languages or []:
            counts[str(item)] = counts.get(str(item), 0) + 1
        items = counts.items()
    result = {}
    for name, weight in items:
        key = str(name).strip().lower()
        key = ALIASES.get(key, key)
        try:
            value = float(weight)
        except (TypeError, ValueError):
            continue
        if value > 0 and math.isfinite(value):
            result[key] = result.get(key, 0.0) + value
    return dict(sorted(result.items(), key=lambda pair: (-pair[1], pair[0])))


def get_identity(language):
    key = str(language).strip().lower()
    key = ALIASES.get(key, key)
    if key in IDENTITIES:
        return IDENTITIES[key]
    # Stable, tasteful fallback identity for unlisted languages.
    hue = sum((i + 1) * ord(ch) for i, ch in enumerate(key)) % 360
    import colorsys
    rgb = tuple(round(c * 255) for c in colorsys.hsv_to_rgb(hue / 360, 0.58, 0.78))
    def shade(factor):
        return tuple(max(0, min(255, round(c * factor))) for c in rgb)
    return LanguageIdentity(str(language), shade(0.48), rgb, shade(1.22), shade(1.55), "dots")


def assign_petals(languages, count, seed=707):
    """Allocate exactly count petals by language share using largest remainders."""
    weights = normalize_languages(languages)
    if not weights:
        return [None] * count
    total = sum(weights.values())
    exact = {name: count * value / total for name, value in weights.items()}
    allocation = {name: int(value) for name, value in exact.items()}
    remaining = count - sum(allocation.values())
    ranked = sorted(weights, key=lambda name: (-(exact[name] - allocation[name]), name))
    for name in ranked[:remaining]:
        allocation[name] += 1
    assigned = [name for name, amount in allocation.items() for _ in range(amount)]
    random.Random(seed).shuffle(assigned)
    return assigned
