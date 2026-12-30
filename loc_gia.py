"""Lọc sản phẩm theo giá của Điện máy Nguyễn Kim: danh mục luôn xếp theo (giá, mã); mọi truy vấn dùng bisect và lát cắt."""
from bisect import bisect_left


def make_catalog():
    """Có sẵn. Dữ liệu mẫu: list (giá, mã, tên) đã xếp theo (giá, mã)."""
    return [(2490000, "NK1007", "Nồi chiên không dầu"), (3990000, "NK1002", "Máy lọc không khí"),
            (3990000, "NK1005", "Lò vi sóng"), (6490000, "NK1001", "Máy giặt 8kg"), (8990000, "NK1004", "Tủ lạnh 300L"),
            (8990000, "NK1008", "Điều hòa 1HP"), (12990000, "NK1003", "Tivi 55 inch"), (24990000, "NK1006", "Laptop văn phòng")]


def money(value):
    """Có sẵn. 3990000 -> "3.990.000đ"."""
    return "{:,}".format(value).replace(",", ".") + "đ"


def check_price(text):
    """Có sẵn. Giá là số nguyên từ 0 đến 200000000, cho phép dấu chấm ngăn cách (3.990.000); trả int."""
    t = text.strip().replace(".", "")
    if not t.isdigit() or int(t) > 200000000:
        raise ValueError("Giá phải là số nguyên từ 0 đến 200000000")
    return int(t)


def in_range(catalog, low, high):
    """Sản phẩm có low <= giá <= high (list MỚI theo thứ tự danh mục). low > high thì báo lỗi. Dùng bisect, không vòng lặp."""
    if low > high:
        raise ValueError("Khoảng giá không hợp lệ: %s - %s" % (money(low), money(high)))
    # (giá,) là bộ NGẮN hơn mọi bộ (giá, mã, tên) nên đứng TRƯỚC tất cả sản phẩm cùng giá: bisect_left cho vị trí đầu của nhóm giá đó.
    start = bisect_left(catalog, (low,))      # sản phẩm đầu tiên có giá >= low
    stop = bisect_left(catalog, (high + 1,))  # sản phẩm đầu tiên có giá >= high + 1, tức giá > high (giá là số nguyên)
    return catalog[start:stop]                # lát cắt tạo list mới; tính cả hai đầu


def below(catalog, price):
    """Sản phẩm có giá < price (list MỚI). Dùng bisect, không vòng lặp."""
    return catalog[:bisect_left(catalog, (price,))]  # mọi sản phẩm đứng trước nhóm giá = price


def at_least(catalog, price):
    """Sản phẩm có giá >= price (list MỚI). Dùng bisect, không vòng lặp."""
    return catalog[bisect_left(catalog, (price,)):]  # từ sản phẩm đầu tiên của nhóm giá = price trở đi


def suggest(catalog, budget):
    """Trả (sản phẩm đắt nhất có giá <= budget hoặc None, sản phẩm rẻ nhất có giá > budget hoặc None). Dùng bisect."""
    cut = bisect_left(catalog, (budget + 1,))  # vị trí đầu tiên có giá > budget
    best = catalog[cut - 1] if cut > 0 else None  # sản phẩm ngay trước mốc: đắt nhất không quá ngân sách
    over = catalog[cut] if cut < len(catalog) else None  # sản phẩm tại mốc: rẻ nhất vượt ngân sách
    return best, over


def add_product(catalog, codes, price_text, code, name):
    """Thêm vào đúng chỗ theo (giá, mã); codes là tập mã đang có (cập nhật luôn). Trả (bộ đã thêm, vị trí đã chèn từ 0)."""
    price = check_price(price_text)
    # Thứ tự kiểm tra: giá, mã (dạng rồi trùng), tên. Dữ liệu sai thì chưa đổi gì.
    code = code.strip().upper()
    if not (len(code) == 6 and code[:2] == "NK" and code[2:].isascii() and code[2:].isdigit()):
        raise ValueError("Mã sản phẩm phải có dạng NK và 4 chữ số")
    if code in codes:  # tập mã: kiểm tra trùng O(1)
        raise ValueError("Mã sản phẩm đã có: " + code)
    name = name.strip()
    if not 1 <= len(name) <= 40:
        raise ValueError("Tên sản phẩm phải có từ 1 đến 40 ký tự")
    product = (price, code, name)
    index = bisect_left(catalog, product)  # mã là duy nhất nên không có bộ nào bằng product; cùng giá thì xếp theo mã
    catalog.insert(index, product)
    codes.add(code)
    return product, index
