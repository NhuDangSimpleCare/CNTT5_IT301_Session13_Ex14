"""Ghép chuyến đi chung (cùng điểm đón, cùng điểm đến) cho dịch vụ đi chung của Xanh SM."""


def route_of(pickup, dropoff):
    """Có sẵn. Tuyến chuẩn hóa: tuple (điểm đón, điểm đến), bỏ khoảng trắng hai đầu, chữ in hoa."""
    return (pickup.strip().upper(), dropoff.strip().upper())


def match_v1(requests):
    """Giải pháp 1: duyệt tuyến tính trên danh sách chờ (list).

    Ý tưởng: lưu các khách đang chờ trong list các cặp (tuyến, mã_khách).
    Mỗi yêu cầu mới duyệt từ đầu danh sách để tìm tuyến trùng; giữ nguyên thứ tự đặt.
    Độ phức tạp: thời gian O(n^2) ở trường hợp xấu nhất, bộ nhớ phụ O(n).
    """
    pairs = []
    waiting_list = []
    for customer, pickup, dropoff in requests:
        route = route_of(pickup, dropoff)
        matched_index = -1
        for idx, (wait_route, _) in enumerate(waiting_list):
            if wait_route == route:
                matched_index = idx
                break
        if matched_index != -1:
            waiting_customer = waiting_list[matched_index][1]
            if waiting_customer != customer:
                pairs.append((waiting_customer, customer))
                waiting_list.pop(matched_index)
        else:
            waiting_list.append((route, customer))
    return pairs, [customer for _, customer in waiting_list]


def match_v2(requests):
    """Giải pháp 2: dùng bảng băm (dict) ánh xạ tuyến -> mã khách đang chờ.

    Ý tưởng: mỗi tuyến có tối đa một khách chờ nên dùng dict lưu {tuyến: mã_khách}.
    Tra cứu, thêm, xóa trung bình O(1); dict Python 3.7+ giữ đúng thứ tự đặt của khách chờ.
    Độ phức tạp: thời gian O(n) trung bình, bộ nhớ phụ O(n).
    """
    pairs = []
    waiting_by_route = {}
    for customer, pickup, dropoff in requests:
        route = route_of(pickup, dropoff)
        if route in waiting_by_route:
            waiting_customer = waiting_by_route[route]
            if waiting_customer != customer:
                pairs.append((waiting_customer, customer))
                del waiting_by_route[route]
        else:
            waiting_by_route[route] = customer
    return pairs, list(waiting_by_route.values())


def match_lines(requests):
    """Các dòng kết quả cho màn hình điều phối (dùng match_v2 đạt O(n) trung bình)."""
    pairs, waiting = match_v2(requests)
    lines = [f"Ghép {first} + {second}" for first, second in pairs]
    if waiting:
        lines.append("Còn chờ: " + ", ".join(waiting))
    else:
        lines.append("Còn chờ: không có")
    return lines


if __name__ == "__main__":
    requests = [("KH01", "Mỹ Đình", "Nội Bài"), ("KH02", "Hoàn Kiếm", "Nội Bài"), ("KH03", "mỹ đình ", "nội bài"),
                ("KH04", "Nội Bài", "Mỹ Đình"), ("KH05", "Hoàn Kiếm", "Nội Bài"), ("KH06", "Mỹ Đình", "Nội Bài"),
                ("KH06", "Mỹ Đình", "Nội Bài"), ("KH07", "Cầu Giấy", "Hà Đông")]
    for line in match_lines(requests):
        print(line)
    print(match_v1(requests) == match_v2(requests))
