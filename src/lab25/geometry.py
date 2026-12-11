"""Hình học box & thống kê. Hệ chuẩn duy nhất: [xmin, ymin, xmax, ymax] trong 0–1000."""
from __future__ import annotations

import math

from .constants import ABSTAIN_REASONS, BOX_AREA_MAX, BOX_AREA_MIN, DECISIONS


def iou(box_a, box_b) -> float:
    """IoU của 2 box [xmin, ymin, xmax, ymax] (cùng hệ toạ độ).

    - Trả 0.0 nếu một trong hai box là None / rỗng / suy biến (diện tích 0).
    - Kết quả nằm trong [0, 1].
    """
    if not box_a or not box_b:
        return 0.0
    ax1, ay1, ax2, ay2 = box_a
    bx1, by1, bx2, by2 = box_b
    area_a = max(0, ax2 - ax1) * max(0, ay2 - ay1)
    area_b = max(0, bx2 - bx1) * max(0, by2 - by1)
    if area_a == 0 or area_b == 0:
        return 0.0
    width = max(0, min(ax2, bx2) - max(ax1, bx1))
    height = max(0, min(ay2, by2) - max(ay1, by1))
    intersection = width * height
    return intersection / (area_a + area_b - intersection)


def box_area_ratio(box) -> float:
    """Tỉ lệ diện tích box (0–1000) so với toàn ảnh."""
    x1, y1, x2, y2 = map(float, box)
    return max(0.0, x2 - x1) * max(0.0, y2 - y1) / 1_000_000.0


def box_errors(box) -> list[str]:
    """Danh sách lỗi của một box chuẩn 0–1000 (rỗng = hợp lệ).

    Quy tắc (theo đề, Bước 5 – quy tắc 2):
      * đúng 4 số (int/float, không phải bool, không NaN)
      * 0 <= xmin < xmax <= 1000 và 0 <= ymin < ymax <= 1000
      * BOX_AREA_MIN < area_ratio < BOX_AREA_MAX
    """
    if not isinstance(box, (list, tuple)) or len(box) != 4:
        return ["Box phải có 4 toạ độ."]
    if any(type(value) not in (int, float) for value in box):
        return ["Toạ độ box phải là số."]
    x1, y1, x2, y2 = box
    if not (0 <= x1 < x2 <= 1000 and 0 <= y1 < y2 <= 1000):
        return ["Toạ độ box sai thứ tự hoặc ngoài miền 0–1000."]
    if not BOX_AREA_MIN < box_area_ratio(box) < BOX_AREA_MAX:
        return ["Diện tích box nằm ngoài khoảng hợp lệ."]
    return []


def prediction_errors(pred: dict) -> list[str]:
    """Kiểm tra schema + nhất quán abstain/box của 1 dòng prediction (rỗng = hợp lệ).

    Quy tắc 1: abstain == True  -> decision == "ABSTAIN", abstain_reason ∈ ABSTAIN_REASONS,
                                   box_norm1000 là None hoặc [].
    Quy tắc 2: abstain == False -> decision ∈ {APPROVE, REJECT}, abstain_reason là None,
                                   box_norm1000 hợp lệ theo box_errors().
    Cũng yêu cầu: image_id (str), category (str), latency_ms > 0, model_name (str).
    """
    errors = []
    for field in ("image_id", "category", "model_name"):
        value = pred.get(field)
        if not isinstance(value, str) or not value.strip():
            errors.append(f"{field} phải là chuỗi có nội dung.")
    latency = pred.get("latency_ms")
    if type(latency) not in (int, float) or not 0 < latency < math.inf:
        errors.append("latency_ms phải là số hữu hạn lớn hơn 0.")

    decision = pred.get("decision")
    abstain = pred.get("abstain")
    reason = pred.get("abstain_reason")
    box = pred.get("box_norm1000")
    if abstain is True:
        if decision != "ABSTAIN" or not isinstance(reason, str) or reason not in ABSTAIN_REASONS:
            errors.append("ABSTAIN cần decision và abstain_reason hợp lệ.")
        if box is not None and box != []:
            errors.append("ABSTAIN phải có box rỗng.")
    elif abstain is False:
        if not isinstance(decision, str) or decision not in DECISIONS or decision == "ABSTAIN":
            errors.append("Decision phải là APPROVE hoặc REJECT.")
        if reason is not None:
            errors.append("abstain_reason phải là null khi có quyết định.")
        errors.extend(box_errors(box))
    else:
        errors.append("abstain phải là boolean.")
    return errors


def wilson_ci(k: int, n: int, z: float = 1.96) -> tuple[float, float]:
    """Khoảng tin cậy Wilson score cho tỉ lệ k/n. n == 0 -> (0.0, 1.0)."""
    if n == 0:
        return 0.0, 1.0
    proportion = k / n
    z2 = z * z
    denominator = 1 + z2 / n
    center = (proportion + z2 / (2 * n)) / denominator
    radius = z * math.sqrt(proportion * (1 - proportion) / n + z2 / (4 * n * n)) / denominator
    return max(0.0, center - radius), min(1.0, center + radius)
