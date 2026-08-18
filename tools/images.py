#!/usr/bin/env python3
"""Small deterministic image operations for visual design agents."""

from __future__ import annotations

import argparse
import json
import math
import sys
from collections.abc import Iterable, Sequence
from pathlib import Path

from PIL import Image, ImageChops, ImageColor, ImageDraw, ImageFont, ImageOps


IMAGE_EXTENSIONS = {
    ".avif",
    ".bmp",
    ".gif",
    ".jpeg",
    ".jpg",
    ".png",
    ".tif",
    ".tiff",
    ".webp",
}


class ToolError(Exception):
    """Expected user-facing tool error."""


def load_image(path: Path) -> Image.Image:
    if not path.is_file():
        raise ToolError(f"Image not found: {path}")

    try:
        with Image.open(path) as image:
            image.load()
            return ImageOps.exif_transpose(image).copy()
    except OSError as exc:
        raise ToolError(f"Cannot read image {path}: {exc}") from exc


def collect_images(paths: Iterable[Path]) -> list[Path]:
    images: list[Path] = []
    for path in paths:
        if path.is_dir():
            images.extend(
                child
                for child in sorted(path.iterdir(), key=lambda item: item.name.casefold())
                if child.is_file() and child.suffix.casefold() in IMAGE_EXTENSIONS
            )
        elif path.is_file():
            if path.suffix.casefold() not in IMAGE_EXTENSIONS:
                raise ToolError(f"Unsupported image extension: {path}")
            images.append(path)
        else:
            raise ToolError(f"Path not found: {path}")

    unique = list(dict.fromkeys(path.resolve() for path in images))
    if not unique:
        raise ToolError("No supported images found.")
    return unique


def image_info(path: Path) -> dict[str, object]:
    image = load_image(path)
    alpha = "A" in image.getbands()
    return {
        "path": str(path),
        "width": image.width,
        "height": image.height,
        "mode": image.mode,
        "alpha": alpha,
        "bytes": path.stat().st_size,
    }


def parse_color(value: str) -> tuple[int, int, int]:
    try:
        color = ImageColor.getrgb(value)
        return color[:3]
    except ValueError as exc:
        raise ToolError(f"Invalid color '{value}'. Use a CSS color or #RRGGBB.") from exc


def ensure_output_parent(path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)


def fit_label(text: str, draw: ImageDraw.ImageDraw, max_width: int) -> str:
    if draw.textbbox((0, 0), text)[2] <= max_width:
        return text

    suffix = "..."
    while text and draw.textbbox((0, 0), text + suffix)[2] > max_width:
        text = text[:-1]
    return text + suffix


def create_contact_sheet(
    inputs: Sequence[Path],
    output: Path,
    *,
    columns: int = 4,
    cell_width: int = 320,
    cell_height: int = 240,
    gap: int = 16,
    labels: bool = True,
    background: str = "#202124",
) -> None:
    if columns < 1 or cell_width < 1 or cell_height < 1 or gap < 0:
        raise ToolError("Columns and cell dimensions must be positive; gap cannot be negative.")

    output_resolved = output.resolve()
    paths = [path for path in collect_images(inputs) if path != output_resolved]
    if not paths:
        raise ToolError("No input images remain after excluding the output file.")
    rows = math.ceil(len(paths) / columns)
    label_height = 28 if labels else 0
    width = columns * cell_width + (columns + 1) * gap
    height = rows * (cell_height + label_height) + (rows + 1) * gap
    background_rgb = parse_color(background)

    sheet = Image.new("RGB", (width, height), background_rgb)
    draw = ImageDraw.Draw(sheet)
    font = ImageFont.load_default()

    for index, path in enumerate(paths):
        row, column = divmod(index, columns)
        x = gap + column * (cell_width + gap)
        y = gap + row * (cell_height + label_height + gap)
        image = load_image(path).convert("RGBA")
        contained = ImageOps.contain(image, (cell_width, cell_height), Image.Resampling.LANCZOS)
        image_x = x + (cell_width - contained.width) // 2
        image_y = y + (cell_height - contained.height) // 2
        sheet.paste(contained, (image_x, image_y), contained)

        if labels:
            label = fit_label(path.name, draw, cell_width)
            draw.text(
                (x, y + cell_height + 7),
                label,
                fill="#F1F3F4",
                font=font,
            )

    ensure_output_parent(output)
    try:
        sheet.save(output)
    except (OSError, ValueError) as exc:
        raise ToolError(f"Cannot write contact sheet {output}: {exc}") from exc


def content_bbox(image: Image.Image, tolerance: int) -> tuple[int, int, int, int]:
    if not 0 <= tolerance <= 255:
        raise ToolError("Tolerance must be between 0 and 255.")

    if "A" in image.getbands():
        alpha = image.getchannel("A")
        if alpha.getextrema()[0] < 255:
            mask = alpha.point(lambda value: 255 if value > tolerance else 0)
            bbox = mask.getbbox()
            return bbox or (0, 0, image.width, image.height)

    rgb = image.convert("RGB")
    corners = [
        rgb.getpixel((0, 0)),
        rgb.getpixel((rgb.width - 1, 0)),
        rgb.getpixel((0, rgb.height - 1)),
        rgb.getpixel((rgb.width - 1, rgb.height - 1)),
    ]
    background = tuple(sum(channel) // 4 for channel in zip(*corners))
    difference = ImageChops.difference(rgb, Image.new("RGB", rgb.size, background))
    mask = difference.convert("L").point(lambda value: 255 if value > tolerance else 0)
    bbox = mask.getbbox()
    return bbox or (0, 0, image.width, image.height)


def trim_image(
    source: Path,
    output: Path,
    *,
    padding: int = 0,
    tolerance: int = 8,
) -> None:
    if padding < 0:
        raise ToolError("Padding cannot be negative.")

    image = load_image(source)
    left, top, right, bottom = content_bbox(image, tolerance)
    bbox = (
        max(0, left - padding),
        max(0, top - padding),
        min(image.width, right + padding),
        min(image.height, bottom + padding),
    )
    ensure_output_parent(output)
    try:
        image.crop(bbox).save(output)
    except (OSError, ValueError) as exc:
        raise ToolError(f"Cannot write trimmed image {output}: {exc}") from exc


def convert_image(
    source: Path,
    output: Path,
    *,
    max_width: int | None = None,
    max_height: int | None = None,
    quality: int = 92,
    background: str = "#FFFFFF",
) -> None:
    if max_width is not None and max_width < 1:
        raise ToolError("max-width must be positive.")
    if max_height is not None and max_height < 1:
        raise ToolError("max-height must be positive.")
    if not 1 <= quality <= 100:
        raise ToolError("Quality must be between 1 and 100.")

    image = load_image(source)
    if max_width is not None or max_height is not None:
        bounds = (
            max_width or image.width,
            max_height or image.height,
        )
        image.thumbnail(bounds, Image.Resampling.LANCZOS)

    suffix = output.suffix.casefold()
    save_options: dict[str, object] = {}
    if suffix in {".jpg", ".jpeg"}:
        rgba = image.convert("RGBA")
        flattened = Image.new("RGB", rgba.size, parse_color(background))
        flattened.paste(rgba, mask=rgba.getchannel("A"))
        image = flattened
        save_options = {"quality": quality, "optimize": True}
    elif suffix == ".webp":
        save_options = {"quality": quality, "method": 6}
    elif suffix == ".png":
        save_options = {"optimize": True}

    ensure_output_parent(output)
    try:
        image.save(output, **save_options)
    except (OSError, ValueError) as exc:
        raise ToolError(f"Cannot write image {output}: {exc}") from exc


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Deterministic image helpers for visual design agents."
    )
    subparsers = parser.add_subparsers(dest="command", required=True)

    info = subparsers.add_parser("info", help="Print dimensions, mode, alpha and size.")
    info.add_argument("inputs", nargs="+", type=Path)
    info.add_argument("--json", action="store_true", dest="as_json")

    sheet = subparsers.add_parser("contact-sheet", help="Arrange images for comparison.")
    sheet.add_argument("inputs", nargs="+", type=Path)
    sheet.add_argument("-o", "--output", type=Path, required=True)
    sheet.add_argument("--columns", type=int, default=4)
    sheet.add_argument("--cell-width", type=int, default=320)
    sheet.add_argument("--cell-height", type=int, default=240)
    sheet.add_argument("--gap", type=int, default=16)
    sheet.add_argument("--no-labels", action="store_false", dest="labels")
    sheet.add_argument("--background", default="#202124")

    trim = subparsers.add_parser("trim", help="Remove transparent or near-uniform borders.")
    trim.add_argument("source", type=Path)
    trim.add_argument("output", type=Path)
    trim.add_argument("--padding", type=int, default=0)
    trim.add_argument("--tolerance", type=int, default=8)

    convert = subparsers.add_parser("convert", help="Convert and optionally downscale.")
    convert.add_argument("source", type=Path)
    convert.add_argument("output", type=Path)
    convert.add_argument("--max-width", type=int)
    convert.add_argument("--max-height", type=int)
    convert.add_argument("--quality", type=int, default=92)
    convert.add_argument("--background", default="#FFFFFF")

    return parser


def run(arguments: Sequence[str] | None = None) -> int:
    args = build_parser().parse_args(arguments)

    try:
        if args.command == "info":
            paths = collect_images(args.inputs)
            records = [image_info(path) for path in paths]
            if args.as_json:
                print(json.dumps(records, ensure_ascii=False, indent=2))
            else:
                for record in records:
                    alpha = "alpha" if record["alpha"] else "opaque"
                    print(
                        f'{record["path"]}: {record["width"]}x{record["height"]} '
                        f'{record["mode"]} {alpha} {record["bytes"]} bytes'
                    )
        elif args.command == "contact-sheet":
            create_contact_sheet(
                args.inputs,
                args.output,
                columns=args.columns,
                cell_width=args.cell_width,
                cell_height=args.cell_height,
                gap=args.gap,
                labels=args.labels,
                background=args.background,
            )
        elif args.command == "trim":
            trim_image(
                args.source,
                args.output,
                padding=args.padding,
                tolerance=args.tolerance,
            )
        elif args.command == "convert":
            convert_image(
                args.source,
                args.output,
                max_width=args.max_width,
                max_height=args.max_height,
                quality=args.quality,
                background=args.background,
            )
        else:
            raise ToolError(f"Unknown command: {args.command}")
    except ToolError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2

    return 0


if __name__ == "__main__":
    raise SystemExit(run())
