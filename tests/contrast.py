"""Measure the contrast of colours written as the theme writes them.

django-mvp's stylesheet declares each theme's colours as custom properties, in
`oklch()`. A value in this package may be one of those, a `var()` reference to
one, or a `color-mix()` of them in the `oklab` space. This reads the installed
stylesheet and resolves such a value to the pair of colours a reader sees, so a
test can state the contrast the package answers for.
"""

import math
import re
from functools import cache
from pathlib import Path

import mvp

STYLESHEET = Path(mvp.__file__).parent / "static" / "css" / "django-mvp.css"

OKLCH = re.compile(r"^oklch\(\s*([\d.]+)(%?)\s+([\d.]+)\s+([\d.]+)\s*\)$")
VAR = re.compile(r"^var\(\s*(--[\w-]+)\s*\)$")
MIX = re.compile(r"^color-mix\(\s*in\s+oklab\s*,(.*)\)$", re.DOTALL)
PERCENTAGE = re.compile(r"^(.*?)\s+([\d.]+)%$", re.DOTALL)


@cache
def theme_properties(theme: str) -> dict[str, str]:
    """Return the custom properties django-mvp's stylesheet sets for a theme."""
    block = re.search(
        rf"\[data-theme={theme}\]\{{(.*?)\}}", STYLESHEET.read_text(), re.DOTALL
    )
    assert block, f"the stylesheet declares no theme named {theme}"
    return dict(re.findall(r"(--[\w-]+):([^;]+)", block[1]))


def split_arguments(text: str) -> list[str]:
    """Split on the commas that are not inside brackets."""
    parts, depth, start = [], 0, 0
    for index, character in enumerate(text):
        depth += character == "("
        depth -= character == ")"
        if character == "," and depth == 0:
            parts.append(text[start:index].strip())
            start = index + 1
    parts.append(text[start:].strip())
    return parts


def resolve(value: str, properties: dict[str, str]) -> tuple[float, float, float]:
    """Return a colour value as OKLab, following `var()` and `color-mix()`."""
    value = value.strip()
    if reference := VAR.match(value):
        return resolve(properties[reference[1]], properties)
    if mix := MIX.match(value):
        first, second = split_arguments(mix[1])
        share = PERCENTAGE.match(first)
        colour, weight = (share[1], float(share[2]) / 100) if share else (first, 0.5)
        mixed = zip(
            resolve(colour, properties), resolve(second, properties), strict=True
        )
        return tuple(a * weight + b * (1 - weight) for a, b in mixed)
    if colour := OKLCH.match(value):
        lightness = float(colour[1]) / (100 if colour[2] else 1)
        chroma, hue = float(colour[3]), math.radians(float(colour[4]))
        return lightness, chroma * math.cos(hue), chroma * math.sin(hue)
    raise ValueError(f"cannot resolve {value!r}")


def luminance(colour: tuple[float, float, float]) -> float:
    """Return the relative luminance WCAG defines, for an OKLab colour."""
    lightness, a, b = colour
    long = (lightness + 0.3963377774 * a + 0.2158037573 * b) ** 3
    medium = (lightness - 0.1055613458 * a - 0.0638541728 * b) ** 3
    short = (lightness - 0.0894841775 * a - 1.2914855480 * b) ** 3
    red = 4.0767416621 * long - 3.3077115913 * medium + 0.2309699292 * short
    green = -1.2684380046 * long + 2.6097574011 * medium - 0.3413193965 * short
    blue = -0.0041960863 * long - 0.7034186147 * medium + 1.7076147010 * short
    red, green, blue = (min(max(channel, 0), 1) for channel in (red, green, blue))
    return 0.2126 * red + 0.7152 * green + 0.0722 * blue


def contrast_ratio(foreground: str, background: str, theme: str) -> float:
    """Return the WCAG contrast of two colour values as a theme draws them."""
    properties = theme_properties(theme)
    lighter, darker = sorted(
        (
            luminance(resolve(foreground, properties)),
            luminance(resolve(background, properties)),
        ),
        reverse=True,
    )
    return (lighter + 0.05) / (darker + 0.05)
