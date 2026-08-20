#!/usr/bin/env python3
"""Create an exact before/after comparison without regenerating the source photo."""

from __future__ import annotations

import argparse
from pathlib import Path
from PIL import Image


def contain(img: Image.Image, width: int, height: int) -> Image.Image:
    out = img.copy()
    out.thumbnail((width, height), Image.Resampling.LANCZOS)
    canvas = Image.new("RGB", (width, height), "white")
    x = (width - out.width) // 2
    y = (height - out.height) // 2
    canvas.paste(out, (x, y))
    return canvas


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--before", required=True)
    parser.add_argument("--after", required=True)
    parser.add_argument("--out", required=True)
    parser.add_argument(
        "--layout",
        choices=["horizontal", "vertical", "auto"],
        default="auto",
    )
    parser.add_argument("--gap", type=int, default=24)
    args = parser.parse_args()

    before = Image.open(args.before).convert("RGB")
    after = Image.open(args.after).convert("RGB")

    layout = args.layout
    if layout == "auto":
        # Default to side-by-side unless both images are strongly portrait.
        portrait = before.height > before.width * 1.15 and after.height > after.width * 1.15
        layout = "vertical" if portrait else "horizontal"

    if layout == "horizontal":
        target_h = max(before.height, after.height)
        target_w = max(before.width, after.width)
        b = contain(before, target_w, target_h)
        a = contain(after, target_w, target_h)
        canvas = Image.new("RGB", (target_w * 2 + args.gap, target_h), "white")
        canvas.paste(b, (0, 0))
        canvas.paste(a, (target_w + args.gap, 0))
    else:
        target_w = max(before.width, after.width)
        target_h = max(before.height, after.height)
        b = contain(before, target_w, target_h)
        a = contain(after, target_w, target_h)
        canvas = Image.new("RGB", (target_w, target_h * 2 + args.gap), "white")
        canvas.paste(b, (0, 0))
        canvas.paste(a, (0, target_h + args.gap))

    Path(args.out).parent.mkdir(parents=True, exist_ok=True)
    canvas.save(args.out, quality=95)


if __name__ == "__main__":
    main()
