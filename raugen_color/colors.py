"""Color conversion, harmony, contrast, and palette extraction."""

from __future__ import annotations

import math
import re

HARMONIES = {
    "Analogous": [0, 30, 60, -60, -30],
    "Complementary": [0, 180],
    "Triadic": [0, 120, 240],
    "Split complementary": [0, 150, 210],
    "Square": [0, 90, 180, 270],
    "Monochrome": [0, 0, 0, 0, 0],
}

_HEX = re.compile(r"^(?:[\da-f]{3}|[\da-f]{6})$", re.I)


def js_round(value: float) -> int:
    """Match JavaScript Math.round for the non-negative channel values used here."""
    return int(math.floor(value + 0.5))


def clamp(value: float, maximum: float = 255) -> float:
    return max(0.0, min(maximum, value))


def hex_color(value: str) -> str | None:
    raw = value.strip().lstrip("#")
    if not _HEX.fullmatch(raw):
        return None
    if len(raw) == 3:
        raw = "".join(ch * 2 for ch in raw)
    return "#" + raw.upper()


def rgb(color: str) -> list[int]:
    return [int(color[i : i + 2], 16) for i in (1, 3, 5)]


def to_hex(values: list[float] | tuple[float, ...]) -> str:
    return "#" + "".join(f"{js_round(clamp(n)):02X}" for n in values)


def hsv(color: str) -> list[float]:
    r, g, b = (channel / 255 for channel in rgb(color))
    value = max(r, g, b)
    delta = value - min(r, g, b)
    if not delta:
        hue = 0.0
    elif value == r:
        hue = (g - b) / delta
    elif value == g:
        hue = (b - r) / delta + 2
    else:
        hue = (r - g) / delta + 4
    return [(hue * 60 + 360) % 360, (delta * 100) / value if value else 0.0, value * 100]


def from_hsv(h: float, s: float, v: float) -> str:
    hue = ((h % 360) + 360) % 360
    channels = []
    for n in (5, 3, 1):
        k = (n + hue / 60) % 6
        channels.append((255 * v / 100) * (1 - (s / 100) * clamp(min(k, 4 - k), 1)))
    return to_hex(channels)


def cmyk(color: str) -> list[float]:
    values = rgb(color)
    peak = max(values)
    return [*(100 * (1 - channel / peak) if peak else 0.0 for channel in values), 100 * (1 - peak / 255)]


def from_cmyk(values: list[float] | tuple[float, ...]) -> str:
    c, m, y, k = values
    return to_hex([255 * (1 - n / 100) * (1 - k / 100) for n in (c, m, y)])


# Machado, Oliveira & Fernandes (2009), linear RGB matrices at severity 1.0.
# https://www.inf.ufrgs.br/~oliveira/pubs_files/CVD_Simulation/CVD_Simulation.html
VISION = {
    "Protan": ((.152286, 1.052583, -.204868), (.114503, .786281, .099216), (-.003882, -.048116, 1.051998)),
    "Deutan": ((.367322, .860646, -.227968), (.280085, .672501, .047413), (-.011820, .042940, .968881)),
    "Tritan": ((1.255528, -.076749, -.178779), (-.078411, .930809, .147602), (.004733, .691367, .303900)),
}


def simulate(color: str, mode: str) -> str:
    def encode(value):
        value = clamp(value, 1)
        return 255 * (12.92 * value if value <= .0031308 else 1.055 * value ** (1 / 2.4) - .055)

    linear = _linear(color)
    return to_hex([encode(sum(w * x for w, x in zip(row, linear))) for row in VISION[mode]])


def _linear(color: str) -> list[float]:
    channels = []
    for channel in rgb(color):
        value = channel / 255
        channels.append(value / 12.92 if value <= 0.04045 else ((value + 0.055) / 1.055) ** 2.4)
    return channels


def luminance(color: str) -> float:
    r, g, b = _linear(color)
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def contrast(a: str, b: str) -> float:
    x = luminance(a)
    y = luminance(b)
    return (max(x, y) + 0.05) / (min(x, y) + 0.05)


def ink(background: str) -> str:
    return "#000000" if luminance(background) > 0.179 else "#FFFFFF"


def steps(start: str, end: str, count: int) -> list[str]:
    if count < 2:
        raise ValueError("A gradient needs at least two steps.")
    first = rgb(start)
    last = rgb(end)
    return [
        to_hex([channel + ((last[i] - channel) * index) / (count - 1) for i, channel in enumerate(first)])
        for index in range(count)
    ]


def harmonize(base: str, mode: str) -> list[str]:
    if mode not in HARMONIES:
        raise ValueError(f"Unknown harmony: {mode}")
    hue, sat, val = hsv(base)
    colors = []
    for index, offset in enumerate(HARMONIES[mode]):
        if index == 0:
            colors.append(base)
        elif mode == "Monochrome":
            next_sat = sat * (1 - index * 0.13)
            next_val = val * (1 - index * 0.18) if val > 50 else val + ((100 - val) * index) / 4
            colors.append(from_hsv(hue, next_sat, next_val))
        else:
            colors.append(from_hsv(hue + offset, sat, val))
    return colors


def distance(a: str, b: str) -> float:
    r, g, blue = rgb(a)
    rr, gg, bb = rgb(b)
    mean = (r + rr) / 2
    return (2 + mean / 256) * (r - rr) ** 2 + 4 * (g - gg) ** 2 + (2 + (255 - mean) / 256) * (blue - bb) ** 2


def dominant(pixels: bytes | bytearray | memoryview, count: int) -> list[str]:
    """Average nearby pixels in 4-bit RGB bins, then favor distinct, frequent shades."""
    bins: dict[int, list[int]] = {}
    data = memoryview(pixels)
    for i in range(0, len(data), 4):
        if data[i + 3] < 128:
            continue
        key = (data[i] >> 4) * 256 + (data[i + 1] >> 4) * 16 + (data[i + 2] >> 4)
        bin_ = bins.get(key)
        if bin_ is None:
            bin_ = [0, 0, 0, 0]
            bins[key] = bin_
        bin_[0] += data[i]
        bin_[1] += data[i + 1]
        bin_[2] += data[i + 2]
        bin_[3] += 1
    colors = [
        to_hex([channel / bin_[3] for channel in bin_[:3]])
        for bin_ in sorted(bins.values(), key=lambda item: item[3], reverse=True)
    ]
    selected: list[str] = []
    for gap in (11000, 2500, 1):
        for color in colors:
            if all(distance(chosen, color) >= gap for chosen in selected):
                selected.append(color)
            if len(selected) >= count:
                return selected
    return selected


def wcag(score: float) -> dict[str, bool]:
    return {
        "normal_aa": score >= 4.5,
        "normal_aaa": score >= 7,
        "large_aa": score >= 3,
        "large_aaa": score >= 4.5,
    }
