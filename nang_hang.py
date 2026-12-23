"""Danh sách chờ nâng hạng ghế của Vietnam Airlines: xếp ưu tiên theo nhiều tiêu chí bằng một khóa tuple."""

import re

TIERS = ("Bạch kim", "Vàng", "Titan", "Bạc", "Thường")  # thứ tự ưu tiên giảm dần
TIER_RANK = {name: k for k, name in enumerate(TIERS)}    # Bạch kim -> 0, ..., Thường -> 4


def make_waitlist():
    """Có sẵn. Dữ liệu mẫu: list (mã, tên, hạng thẻ, điểm tích lũy, giờ check-in) theo thứ tự đăng ký chờ."""
    return [("VN1001", "An", "Bạc", 52000, "06:40"), ("VN1002", "Bình", "Vàng", 88000, "06:55"),
            ("VN1003", "Chi", "Bạch kim", 150000, "07:20"), ("VN1004", "Dũng", "Vàng", 88000, "06:30"),
            ("VN1005", "Giang", "Titan", 61000, "06:10"), ("VN1006", "Hà", "Thường", 0, "06:05"),
            ("VN1007", "Khánh", "Vàng", 120000, "07:05")]


def check_tier(text):
    """Chuẩn hóa hạng thẻ (không phân biệt hoa thường, bỏ khoảng trắng thừa); trả tên đúng trong TIERS."""
    normalized = " ".join(text.split()).casefold()
    for tier in TIERS:
        if normalized == tier.casefold():
            return tier
    raise ValueError("Hạng thẻ phải là một trong: Bạch kim, Vàng, Titan, Bạc, Thường")


def add_passenger(waitlist, code, name, tier_text, points_text, time_text):
    """Thêm hành khách vào cuối danh sách chờ; trả mã. Kiểm tra theo thứ tự: mã, trùng mã, tên, hạng, điểm, giờ."""
    code = code.strip().upper()
    if re.fullmatch(r"VN\d{4}", code) is None:
        raise ValueError("Mã hành khách phải có dạng VN và 4 chữ số")

    if any(row[0] == code for row in waitlist):
        raise ValueError("Hành khách đã trong danh sách chờ: " + code)

    name = name.strip()
    if not name:
        raise ValueError("Tên hành khách không được để trống")

    tier = check_tier(tier_text)

    try:
        points = int(points_text.strip())
    except (AttributeError, ValueError):
        raise ValueError("Điểm tích lũy phải là số nguyên từ 0 đến 10000000")
    if not 0 <= points <= 10_000_000:
        raise ValueError("Điểm tích lũy phải là số nguyên từ 0 đến 10000000")

    time = time_text.strip()
    match = re.fullmatch(r"(\d{2}):(\d{2})", time)
    if match is None or int(match.group(1)) > 23 or int(match.group(2)) > 59:
        raise ValueError("Giờ check-in phải có dạng HH:MM")

    waitlist.append((code, name, tier, points, time))
    return code


def priority_list(waitlist):
    """List MỚI theo thứ tự ưu tiên: hạng thẻ cao trước, điểm cao trước, check-in sớm trước, mã nhỏ trước.

    Một lần sorted với khóa tuple; hạng thẻ so bằng TIER_RANK, không so chuỗi tên hạng; không sửa waitlist.
    """
    return sorted(
        waitlist,
        key=lambda row: (TIER_RANK[row[2]], -row[3], row[4], row[0]),
    )


def upgrade(waitlist, seats_text):
    """Cấp k ghế hạng Thương gia cho k người đầu danh sách ưu tiên: xóa họ khỏi waitlist, trả list người được cấp."""
    if not waitlist:
        raise ValueError("Danh sách chờ đang trống")

    try:
        seats = int(seats_text.strip())
    except (AttributeError, ValueError):
        raise ValueError("Số ghế phải từ 1 đến %d" % len(waitlist))
    if not 1 <= seats <= len(waitlist):
        raise ValueError("Số ghế phải từ 1 đến %d" % len(waitlist))

    upgraded = priority_list(waitlist)[:seats]
    upgraded_codes = {row[0] for row in upgraded}
    waitlist[:] = [row for row in waitlist if row[0] not in upgraded_codes]
    return upgraded
