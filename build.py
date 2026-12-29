#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
# Copyright (c) 2026 Chris <goabonga@pm.me>

"""Write every file of the brand from the shapes and the colors below.

Requires rsvg-convert and ImageMagick.
"""

import os
import re
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parent
OUT = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else ROOT

NAVY = "#0c192b"
LIGHT = "#f9f9f9"
GRAY = "#9da6b5"
TEAL = "#2dd4bf"
ROWS = ("#99f6e4", TEAL, "#0f766e")

# The symbol: three machines, in a box of 40 x 38.
SYMBOL_WIDTH, SYMBOL_HEIGHT = 40, 38

# The side of a square of the grid.
GRID = 48


def rounded(x, y, w, h, r):
    return (
        f"M{x + r} {y}h{w - 2 * r}a{r} {r} 0 0 1 {r} {r}v{h - 2 * r}"
        f"a{r} {r} 0 0 1 {-r} {r}h{2 * r - w}a{r} {r} 0 0 1 {-r} {-r}"
        f"v{2 * r - h}a{r} {r} 0 0 1 {r} {-r}z"
    )


def symbol(mono=None):
    """Return the symbol in its colors, or in one color with holes."""
    parts = []
    for i, color in enumerate(ROWS):
        y = i * 13.5
        row = rounded(0, y, 40, 11, 3)
        details = rounded(5, y + 3.5, 4, 4, 2) + rounded(22, y + 4.25, 12, 2.5, 1.25)
        if mono:
            parts.append(
                f'<path fill="{mono}" fill-rule="evenodd" d="{row}{details}"/>'
            )
        else:
            parts.append(
                f'<path fill="{color}" d="{row}"/><path fill="{NAVY}" d="{details}"/>'
            )
    return "".join(parts)


def text(name, size, color):
    """Return an outlined text whose capitals have this height, and its width.

    Its origin is the left of the text, on the baseline.
    """
    source = (ROOT / "src" / f"{name}.svg").read_text()
    left, _, width, _ = map(int, re.search(r'viewBox="([^"]+)"', source)[1].split())
    path = re.search(r' d="([^"]+)"', source)[1]
    scale = size / 700
    return (
        f'<path fill="{color}" transform="scale({scale:.5f}) translate({-left})" d="{path}"/>',
        width * scale,
    )


def full(color, mono=False):
    """Return the symbol followed by the name, and the size of both."""
    name, width = text("wordmark", 23, color)
    body = (
        symbol(color if mono else None)
        + f'<g transform="translate(51 30.5)">{name}</g>'
    )
    return body, round(51 + width, 2), 39


def svg(width, height, body, background=None):
    if background:
        body = f'<path fill="{background}" d="M0 0h{width}v{height}H0z"/>' + body
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}">'
        f"<title>OpenTofa</title>{body}</svg>\n"
    )


def centered(width, height, body, body_width, body_height, scale):
    x = (width - body_width * scale) / 2
    y = (height - body_height * scale) / 2
    return f'<g transform="translate({x:.2f} {y:.2f}) scale({scale:g})">{body}</g>'


def convert(source, target, width=None):
    target.parent.mkdir(parents=True, exist_ok=True)
    command = ["rsvg-convert", "-f", target.suffix[1:], "-o", target, source]
    if width:
        command[1:1] = ["-w", str(width)]
    # A PDF holds its date: a fixed one gives the same file each time.
    subprocess.run(command, check=True, env={**os.environ, "SOURCE_DATE_EPOCH": "0"})


def write(path, content):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content)
    return path


def variants(directory, images, width):
    """Write each image as SVG, PDF, and PNG of this width and of its double."""
    jobs = []
    for name, content in images.items():
        source = write(OUT / directory / "SVG" / f"{name}.svg", content)
        jobs += [
            (source, OUT / directory / "PDF" / f"{name}.pdf"),
            (source, OUT / directory / "PNG" / f"{name}.png", width),
            (source, OUT / directory / "PNG" / f"{name}@2x.png", 2 * width),
        ]
    return jobs


def symbols():
    size = (SYMBOL_WIDTH, SYMBOL_HEIGHT)
    themes = {
        "on-dark": (symbol(), NAVY),
        "on-dark-mono": (symbol(LIGHT), NAVY),
        "on-light": (symbol(), LIGHT),
        "on-light-mono": (symbol(NAVY), LIGHT),
    }
    on_teal = {"on-teal": (symbol(NAVY), TEAL)}
    return variants(
        "symbol-only/transparent",
        {name: svg(*size, body) for name, (body, _) in themes.items()},
        512,
    ) + variants(
        "symbol-only/with-bg",
        {
            name: svg(64, 64, centered(64, 64, body, *size, 1), background)
            for name, (body, background) in (themes | on_teal).items()
        },
        1000,
    )


def logos():
    themes = {
        "on-dark": (full(LIGHT), NAVY),
        "on-dark-mono": (full(LIGHT, mono=True), NAVY),
        "on-light": (full(NAVY), LIGHT),
        "on-light-mono": (full(NAVY, mono=True), LIGHT),
    }
    return variants(
        "full/transparent",
        {name: svg(w, h, body) for name, ((body, w, h), _) in themes.items()},
        1000,
    ) + variants(
        "full/with-bg",
        {
            name: svg(260, 94, centered(260, 94, body, w, h, 1), background)
            for name, ((body, w, h), background) in themes.items()
        },
        1300,
    )


def favicons(temporary):
    directory = OUT / "favicon"
    size = (SYMBOL_WIDTH, SYMBOL_HEIGHT)
    icon = write(
        directory / "favicon.svg", svg(48, 48, centered(48, 48, symbol(), *size, 1))
    )
    # The systems of Apple put a transparent icon on black.
    apple = write(
        temporary / "apple.svg",
        svg(180, 180, centered(180, 180, symbol(), *size, 2.9), NAVY),
    )
    return [
        *((icon, directory / f"favicon-{n}x{n}.png", n) for n in (16, 32, 48)),
        *((icon, directory / f"android-chrome-{n}x{n}.png", n) for n in (192, 512)),
        (apple, directory / "apple-touch-icon.png", 180),
    ]


def favicon_ico():
    directory = OUT / "favicon"
    images = [directory / f"favicon-{n}x{n}.png" for n in (16, 32, 48)]
    subprocess.run(["magick", *images, directory / "favicon.ico"], check=True)


def grid(width, height, color=LIGHT):
    """Return the grid, which goes on when images of whole squares are repeated."""
    lines = "".join(f"M{x} 0h1v{height}h-1z" for x in range(0, width, GRID))
    lines += "".join(f"M0 {y}h{width}v1H0z" for y in range(0, height, GRID))
    return f'<path fill="{color}" fill-opacity=".05" d="{lines}"/>'


def backgrounds():
    directory = OUT / "misc" / "backgrounds"
    images = {
        "background-widescreen": (1920, 1080, LIGHT, NAVY),
        "background-portrait": (1080, 1920, LIGHT, NAVY),
        "tile-on-dark": (GRID, GRID, LIGHT, None),
        "tile-on-light": (GRID, GRID, NAVY, None),
    }
    jobs = []
    for name, (width, height, color, background) in images.items():
        content = svg(width, height, grid(width, height, color), background)
        source = write(directory / f"{name}.svg", content)
        jobs.append((source, directory / f"{name}.png", width))
    return jobs


def social():
    """Write the image that a shared link shows."""
    directory = OUT / "misc" / "social"
    logo, _, _ = full(LIGHT)
    tagline, _ = text("tagline", 32, GRAY)
    body = (
        grid(1200, 630)
        + f'<g transform="translate(110 170) scale(4.4)">{logo}</g>'
        + f'<g transform="translate(110 470)">{tagline}</g>'
    )
    source = write(directory / "og.svg", svg(1200, 630, body, NAVY))
    return [(source, directory / "og.png", 1200)]


def main():
    with tempfile.TemporaryDirectory() as temporary:
        run(symbols() + logos() + favicons(Path(temporary)) + backgrounds() + social())
    favicon_ico()


def run(jobs):
    with ThreadPoolExecutor(min(8, os.cpu_count() or 1)) as pool:
        list(pool.map(lambda job: convert(*job), jobs))


if __name__ == "__main__":
    main()
