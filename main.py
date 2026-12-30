"""Chương trình menu dòng lệnh lọc sản phẩm theo giá Nguyễn Kim. Chạy: python main.py"""
from loc_gia import make_catalog, money, check_price, in_range, below, at_least, suggest, add_product


def show_menu():
    """Có sẵn. In menu chính."""
    print()
    print("===== NGUYỄN KIM - LỌC SẢN PHẨM THEO GIÁ =====")
    print("1. Xem danh mục")
    print("2. Lọc theo giá")
    print("3. Gợi ý theo ngân sách")
    print("4. Thêm sản phẩm")
    print("5. Thoát")


def show_rows(rows):
    """Có sẵn. In từng dòng "1. NK1007 | Nồi chiên không dầu | 2.490.000đ" và dòng tổng."""
    for k, (price, code, name) in enumerate(rows, 1):
        print("%d. %s | %s | %s" % (k, code, name, money(price)))
    print("Có %d sản phẩm" % len(rows))


def filter_menu(catalog):
    """Menu phụ lọc giá: 1 trong khoảng, 2 dưới mức giá, 3 từ mức giá trở lên, 4 quay lại."""
    print("1. Trong khoảng giá")
    print("2. Dưới mức giá")
    print("3. Từ mức giá trở lên")
    print("4. Quay lại")
    choice = input("Chọn cách lọc (1-4): ").strip()
    if choice == "1":
        low = check_price(input("Giá từ: "))
        high = check_price(input("Giá đến: "))
        show_rows(in_range(catalog, low, high))
    elif choice == "2":
        show_rows(below(catalog, check_price(input("Mức giá: "))))
    elif choice == "3":
        show_rows(at_least(catalog, check_price(input("Mức giá: "))))
    elif choice != "4":  # 4 là quay lại menu chính, không làm gì
        raise ValueError("Lựa chọn lọc phải từ 1 đến 4")


def main():
    """Vòng lặp menu: đọc lựa chọn 1-5; lỗi dữ liệu in "Lỗi: <thông báo>"."""
    catalog = make_catalog()                 # danh mục luôn xếp theo (giá, mã)
    codes = {row[1] for row in catalog}      # tập mã sản phẩm đang có, để kiểm tra trùng nhanh
    while True:
        show_menu()
        try:
            choice = input("Chọn chức năng (1-5): ").strip()
            if choice == "1":
                show_rows(catalog)
            elif choice == "2":
                filter_menu(catalog)
            elif choice == "3":
                best, over = suggest(catalog, check_price(input("Ngân sách: ")))
                for label, product in (("Vừa túi tiền nhất", best), ("Rẻ nhất vượt ngân sách", over)):
                    if product is None:
                        print("%s: không có" % label)
                    else:
                        print("%s: %s | %s | %s" % (label, product[1], product[2], money(product[0])))
            elif choice == "4":
                price_text = input("Giá: ")
                code = input("Mã sản phẩm: ")
                name = input("Tên sản phẩm: ")
                product, index = add_product(catalog, codes, price_text, code, name)
                print("Đã thêm %s ở vị trí %d" % (product[1], index + 1))
            elif choice == "5":
                print("Danh mục có %d sản phẩm. Tạm biệt!" % len(catalog))
                break
            else:
                print("Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.")
        except ValueError as error:  # lỗi nghiệp vụ: báo rồi quay lại menu, không dừng chương trình
            print("Lỗi: " + str(error))
        except EOFError:  # hết dữ liệu nhập: thoát gọn
            print()
            print("Danh mục có %d sản phẩm. Tạm biệt!" % len(catalog))
            break


if __name__ == "__main__":
    main()
