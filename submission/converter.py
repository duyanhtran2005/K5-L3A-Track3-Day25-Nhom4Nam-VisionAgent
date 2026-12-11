"""converter.py — quy đổi box thô của model về chuẩn DUY NHẤT của Lab 25:
[xmin, ymin, xmax, ymax] trong hệ 0–1000.

Điền 2 hằng số theo KẾT QUẢ convention_probe.json (đừng đoán!), rồi hoàn thiện to_standard_box.
Script chấm của TA import file này và kiểm tra nó khớp với convention_probe.json.
"""

import math

# Kết quả thăm dò trên Qwen3-VL-4B (xem convention_probe.json -> inferred_scale / inferred_order)
INFERRED_SCALE = 'norm1000'
INFERRED_ORDER = 'xyxy'


def to_standard_box(raw_box, img_w, img_h):
    """raw_box (4 số theo quy ước của model) -> [xmin, ymin, xmax, ymax] 0–1000 (float).

    - Đổi thứ tự trục theo INFERRED_ORDER, đổi thang đo theo INFERRED_SCALE
      (absolute_pixels: chia cho img_w / img_h rồi × 1000).
    - Sắp xếp lại để xmin <= xmax, ymin <= ymax; clip vào [0, 1000].
    """
    if INFERRED_SCALE not in ("norm1000", "relative01", "absolute_pixels") or INFERRED_ORDER not in ("xyxy", "yxyx"):
        raise ValueError("Hãy điền INFERRED_SCALE và INFERRED_ORDER theo kết quả probe thật.")
    a, b, c, d = map(float, raw_box)
    if not all(map(math.isfinite, (a, b, c, d))):
        return None
    x1, y1, x2, y2 = (a, b, c, d) if INFERRED_ORDER == "xyxy" else (b, a, d, c)
    x_factor = y_factor = 1
    if INFERRED_SCALE == "relative01":
        x_factor = y_factor = 1000
    elif INFERRED_SCALE == "absolute_pixels":
        if img_w <= 0 or img_h <= 0:
            raise ValueError("Kích thước ảnh phải lớn hơn 0.")
        x_factor, y_factor = 1000 / img_w, 1000 / img_h
    left, right = sorted((x1 * x_factor, x2 * x_factor))
    top, bottom = sorted((y1 * y_factor, y2 * y_factor))
    return [round(min(1000.0, max(0.0, value)), 1) for value in (left, top, right, bottom)]
