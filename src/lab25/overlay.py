"""Bước 6 — Visual overlay: Gold box (xanh lá) + Predicted box (đỏ)."""
from __future__ import annotations

from pathlib import Path

from PIL import Image, ImageDraw, ImageFont, ImageOps

GOLD_COLOR = (0, 200, 0)
PRED_COLOR = (230, 0, 0)


def norm1000_to_pixels(box, img_w: int, img_h: int) -> list[int]:
    """[xmin, ymin, xmax, ymax] 0–1000 -> pixel của ảnh kích thước (img_w, img_h)."""
    x1, y1, x2, y2 = box
    return [round(x1 * img_w / 1000), round(y1 * img_h / 1000),
            round(x2 * img_w / 1000), round(y2 * img_h / 1000)]


def draw_overlay(image_path, gold_box, pred_box, out_path, caption: str = "") -> Path:
    """Vẽ gold (xanh lá) và pred (đỏ) lên ảnh gốc, lưu PNG vào out_path.

    - gold_box / pred_box: box 0–1000 hoặc None (bỏ qua box None).
    - Độ dày nét tỉ lệ với kích thước ảnh (≥ 3 px), có nhãn "GOLD"/"PRED".
    - caption (tuỳ chọn) in ở góc trên trái trên nền đen.
    """
    with Image.open(image_path) as source:
        image = ImageOps.exif_transpose(source).convert("RGB")

    draw = ImageDraw.Draw(image)
    stroke = max(3, round(min(image.size) / 200))
    font = ImageFont.load_default(size=max(12, stroke * 3))
    boxes = ((gold_box, GOLD_COLOR, "GOLD"), (pred_box, PRED_COLOR, "PRED"))
    for index, (box, color, _) in enumerate(boxes):
        if box is None:
            continue
        x1, y1, x2, y2 = norm1000_to_pixels(box, *image.size)
        # Khi hai box trùng nhau, vẽ viền đỏ lùi vào trong để thấy cả hai.
        inset = stroke if index == 1 and gold_box == pred_box and min(x2 - x1, y2 - y1) > 2 * stroke else 0
        draw.rectangle((x1 + inset, y1 + inset, x2 - inset, y2 - inset), outline=color, width=stroke)

    for index, (box, color, label) in enumerate(boxes):
        if box is None:
            continue
        x, y, _, _ = norm1000_to_pixels(box, *image.size)
        if gold_box == pred_box and index == 1:
            y += max(12, stroke * 3) + 4
        draw.text((x + stroke, y + stroke), label, fill=color, font=font, stroke_width=1, stroke_fill="black")
    if caption:
        left, top, right, bottom = draw.textbbox((4, 4), caption, font=font)
        draw.rectangle((left - 2, top - 2, right + 2, bottom + 2), fill="black")
        draw.text((4, 4), caption, fill="white", font=font)

    out_path = Path(out_path)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    image.save(out_path, format="PNG")
    return out_path
