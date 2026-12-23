"""Thứ tự lên máy bay của Vietjet Air: theo nhóm ưu tiên, rồi hàng ghế từ cuối máy bay lên."""

import unicodedata

GROUPS = ["Hỗ trợ đặc biệt", "SkyBoss", "Thường"]


def make_passengers():
    """Có sẵn. Dữ liệu mẫu: list hành khách [mã vé, nhóm, ghế] theo thứ tự check-in."""
    return [["VJ1001", "Thường", "12C"], ["VJ1002", "SkyBoss", "2A"], ["VJ1003", "Thường", "31F"],
            ["VJ1004", "Hỗ trợ đặc biệt", "18B"], ["VJ1005", "Thường", "31A"], ["VJ1006", "SkyBoss", "1C"]]


def parse_seat(text):
    """Ghế dạng <hàng 1-40><chữ A-F>, ví dụ 31F; trả (hàng, chữ); sai thì ValueError."""
    seat = text.strip().upper()
    error = "Ghế phải gồm hàng 1-40 và chữ A-F, ví dụ 31F"
    row_text, letter = seat[:-1], seat[-1:]
    # Phần đầu là số hàng, ký tự cuối là chữ ghế
    if not (row_text.isascii() and row_text.isdigit()) or letter not in list("ABCDEF"):
        raise ValueError(error)
    if not 1 <= int(row_text) <= 40:
        raise ValueError(error)
    return int(row_text), letter


def group_rank(name):
    """Hạng của nhóm (0, 1, 2), không phân biệt hoa thường; sai thì ValueError."""
    # Chuẩn hóa Unicode để chữ có dấu gõ kiểu tổ hợp vẫn khớp
    wanted = unicodedata.normalize("NFC", name.strip()).casefold()
    for rank, group in enumerate(GROUPS):
        if group.casefold() == wanted:
            return rank
    raise ValueError("Nhóm phải là một trong: " + ", ".join(GROUPS))


def check_in(passengers, ticket, group, seat):
    """Thêm hành khách; trả mã vé đã viết hoa."""
    code = ticket.strip().upper()
    digits = code[2:]
    if not (len(code) == 6 and code.startswith("VJ") and digits.isascii() and digits.isdigit()):
        raise ValueError("Mã vé phải có dạng VJ và 4 chữ số")
    if any(person[0] == code for person in passengers):
        raise ValueError(f"Hành khách đã check-in: {code}")
    group_name = GROUPS[group_rank(group)]  # lưu tên nhóm dạng chuẩn
    row, letter = parse_seat(seat)
    seat_code = f"{row}{letter}"            # lưu ghế dạng chuẩn
    if any(person[2] == seat_code for person in passengers):
        raise ValueError(f"Ghế {seat_code} đã có người")
    passengers.append([code, group_name, seat_code])
    return code


def boarding_key(passenger):
    """Khóa so sánh: (hạng nhóm, -hàng ghế, chữ ghế). Khóa nhỏ hơn thì lên trước."""
    row, letter = parse_seat(passenger[2])
    return group_rank(passenger[1]), -row, letter


def boarding_order(passengers):
    """List MỚI theo thứ tự lên máy bay; Insertion sort, không sửa passengers."""
    order = passengers[:]  # bản chép, không sửa danh sách check-in
    for i in range(1, len(order)):
        current = order[i]
        key = boarding_key(current)
        j = i - 1
        # Dời các khách phải lên sau current sang phải một ô
        while j >= 0 and key < boarding_key(order[j]):
            order[j + 1] = order[j]
            j -= 1
        order[j + 1] = current
    return order


def board(passengers, k_text):
    """Mời k khách đầu theo thứ tự lên máy bay (k từ 1 đến số khách đang chờ); xóa họ khỏi danh sách; trả list mã vé."""
    total = len(passengers)
    k = k_text.strip()
    if not (k.isascii() and k.isdigit()) or not 1 <= int(k) <= total:
        raise ValueError(f"Số khách phải từ 1 đến {total}")
    invited = boarding_order(passengers)[:int(k)]
    for person in invited:
        passengers.remove(person)  # xóa khỏi danh sách chờ
    return [person[0] for person in invited]
