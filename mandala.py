#!/usr/bin/env python3
# This Source Code Form is subject to the terms of the Mozilla Public
# License, v. 2.0. If a copy of the MPL was not distributed with this
# file, You can obtain one at https://mozilla.org/MPL/2.0/.
# Copyright (c) Isaac Moraga (withinthevacuum)

"""W8W Mandala Algorithm - reference implementation (Python / Pillow).

Takes an input image (dark strokes or text on a light background), removes the
background, rotates N copies around a common center and mirrors alternate copies
for bilateral symmetry. The web generator (web/mandala-generator.html) is a
JavaScript port of the same idea.

Usage:
    python mandala.py input.png -o mandala.png
    python mandala.py input.png --copies 24 --seed 42 --colorize
"""
import argparse
import math
import random

import numpy as np
from PIL import Image, ImageOps


def remove_background(img, threshold=220):
    """Make near-white pixels transparent."""
    data = np.array(img.convert("RGBA"))
    white = (data[..., 0] > threshold) & (data[..., 1] > threshold) & (data[..., 2] > threshold)
    data[white, 3] = 0
    return Image.fromarray(data)


def colorize(img):
    """Site palette: green with amber bands; darker source pixels are more opaque."""
    data = np.array(img.convert("RGBA")).astype(np.float32)
    h = data.shape[0]
    brightness = data[..., :3].mean(axis=2)
    t = brightness / 255.0
    rows = np.arange(h)[:, None]
    amber = ((rows // 3) % 3 == 0) & np.ones_like(t, dtype=bool)
    visible = data[..., 3] >= 10
    out = data.copy()
    out[..., 0] = np.where(amber, 200, 78)
    out[..., 1] = np.where(amber, 169, 203)
    out[..., 2] = np.where(amber, 110, 113)
    out[..., 3] = np.where(visible, np.round((1 - t) * 210 + 20), 0)
    return Image.fromarray(out.clip(0, 255).astype(np.uint8))


def create_mandala(image, size=1200, num_copies=None, copies_range=(8, 36),
                   threshold=220, seed=None, style="plain", background="dark",
                   max_scale=None):
    rng = random.Random(seed)
    if num_copies is None:
        num_copies = rng.randint(*copies_range)

    block = remove_background(image, threshold)
    if style == "site":
        block = colorize(block)

    base_angle = 360.0 / num_copies
    variation = rng.uniform(-5, 5)  # small random wobble, in degrees

    # Safe scale: after rotation the worst case is the half-diagonal,
    # which must fit inside the canvas radius.
    margin = size * 0.03
    safe_radius = size / 2 - margin
    half_diag = math.hypot(block.width, block.height) / 2
    scale = safe_radius / half_diag
    if max_scale is not None:
        scale = min(scale, max_scale)
    block = block.resize((max(1, round(block.width * scale)),
                          max(1, round(block.height * scale))), Image.LANCZOS)

    if background == "dark":
        canvas = Image.new("RGBA", (size, size), (3, 12, 6, 255))
    elif background == "white":
        canvas = Image.new("RGBA", (size, size), (255, 255, 255, 255))
    else:
        canvas = Image.new("RGBA", (size, size), (0, 0, 0, 0))

    cx = cy = size / 2
    for i in range(num_copies):
        copy = block
        if i % 2 == 1:
            copy = ImageOps.flip(copy)  # mirror alternate copies
        angle = base_angle * i + rng.uniform(-1, 1) * abs(variation)
        rotated = copy.rotate(-angle, expand=True, resample=Image.BICUBIC)
        ox = rng.uniform(-0.5, 0.5) * size * 0.003  # tiny organic offset
        oy = rng.uniform(-0.5, 0.5) * size * 0.003
        pos = (round(cx + ox - rotated.width / 2), round(cy + oy - rotated.height / 2))
        layer = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
        layer.paste(rotated, pos, rotated)
        canvas = Image.alpha_composite(canvas, layer)

    return canvas, num_copies


def main():
    p = argparse.ArgumentParser(description="W8W Mandala Algorithm")
    p.add_argument("input", help="input image (strokes/text on light background)")
    p.add_argument("-o", "--output", default="mandala.png")
    p.add_argument("--size", type=int, default=1200, help="output size in px (square)")
    p.add_argument("--copies", type=int, help="fixed number of copies (default: random 8-36)")
    p.add_argument("--min-copies", type=int, default=8)
    p.add_argument("--max-copies", type=int, default=36)
    p.add_argument("--threshold", type=int, default=220, help="pixels brighter than this become transparent")
    p.add_argument("--seed", type=int, help="seed for reproducible results")
    p.add_argument("--style", choices=["plain", "site"], default="plain",
                   help="'site' applies the green/amber palette used on the website")
    p.add_argument("--background", choices=["dark", "white", "transparent"], default="dark")
    args = p.parse_args()

    img = Image.open(args.input).convert("RGBA")
    out, n = create_mandala(img, size=args.size, num_copies=args.copies,
                            copies_range=(args.min_copies, args.max_copies),
                            threshold=args.threshold, seed=args.seed,
                            style=args.style, background=args.background)
    out.save(args.output, "PNG")
    print(f"Mandala saved to {args.output} ({n} copies)")


if __name__ == "__main__":
    main()
