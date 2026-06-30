from __future__ import annotations

from pathlib import Path
from typing import Sequence

from PIL import Image
from PIL import ImageDraw


def render_grounding_image(
    image_path: str | Path,
    bbox: Sequence[float] | None,
    output_path: str | Path,
) -> str:
    source_path = Path(image_path)
    destination_path = Path(output_path)
    if destination_path.suffix.lower() != ".png":
        destination_path = destination_path.with_suffix(".png")
    destination_path.parent.mkdir(parents=True, exist_ok=True)

    with Image.open(source_path) as image:
        rgba_image = image.convert("RGBA")
        if bbox is None:
            rgba_image.convert("RGB").save(destination_path)
            return str(destination_path)

        overlay = Image.new("RGBA", rgba_image.size, (255, 255, 255, 0))
        draw = ImageDraw.Draw(overlay)
        left, top, right, bottom = _bbox_to_pixels(bbox, rgba_image.size)
        draw.rectangle(
            [left, top, right, bottom],
            outline=(220, 38, 38, 255),
            fill=(220, 38, 38, 48),
            width=4,
        )
        Image.alpha_composite(rgba_image, overlay).convert("RGB").save(destination_path)

    return str(destination_path)


def _bbox_to_pixels(bbox: Sequence[float], image_size: tuple[int, int]) -> tuple[int, int, int, int]:
    if len(bbox) != 4:
        raise ValueError("bbox must contain exactly four coordinates")

    x0, y0, x1, y1 = (float(value) for value in bbox)
    width, height = image_size

    if max(x0, y0, x1, y1) <= 1.5:
        scale_x = width
        scale_y = height
    elif max(x0, y0, x1, y1) <= 1000.0:
        scale_x = width / 1000.0
        scale_y = height / 1000.0
    else:
        scale_x = 1.0
        scale_y = 1.0

    left = int(round(min(x0, x1) * scale_x))
    top = int(round(min(y0, y1) * scale_y))
    right = int(round(max(x0, x1) * scale_x))
    bottom = int(round(max(y0, y1) * scale_y))

    return (
        max(0, min(width - 1, left)),
        max(0, min(height - 1, top)),
        max(0, min(width - 1, right)),
        max(0, min(height - 1, bottom)),
    )
