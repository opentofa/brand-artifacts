#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
# Copyright (c) 2026 Chris <goabonga@pm.me>

"""Write every file of the brand from the shapes and the colors below.

Requires rsvg-convert.
"""

import os
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parent
OUT = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else ROOT

NAVY = "#0c192b"
LIGHT = "#f9f9f9"
TEAL = "#2dd4bf"
ROWS = ("#99f6e4", TEAL, "#0f766e")

# The symbol: three machines, in a box of 40 x 38.
SYMBOL_WIDTH, SYMBOL_HEIGHT = 40, 38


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


def main():
    jobs = symbols()
    run(jobs)


def run(jobs):
    with ThreadPoolExecutor(min(8, os.cpu_count() or 1)) as pool:
        list(pool.map(lambda job: convert(*job), jobs))


if __name__ == "__main__":
    main()
