# Phân tích và thiết kế: lọc sản phẩm theo giá (Nguyễn Kim)

Danh mục là list các bộ `(giá, mã, tên)` **luôn xếp theo (giá, mã)**. Giá là số nguyên đồng, nhập được viết có dấu chấm (`3.990.000`), kiểm tra bằng `check_price`. Mọi truy vấn dùng `bisect_left` và lát cắt, không có vòng lặp.

## 1. Input / Output

| Chức năng | Dữ liệu nhập (kiểu) | Kết quả in ra khi hợp lệ | Thông báo trong các bẫy |
|---|---|---|---|
| Menu chính | Lựa chọn: `str` | Chạy chức năng 1 đến 5 | Khác 1-5: `Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.` |
| 1. Xem danh mục | không có | `1. NK1007 \| Nồi chiên không dầu \| 2.490.000đ` ... và `Có 8 sản phẩm` | Danh mục rỗng: chỉ `Có 0 sản phẩm` |
| 2. Lọc theo giá | Menu phụ `str`; giá `str` | 1: trong khoảng [từ, đến]; 2: dưới mức giá (nhỏ hơn hẳn); 3: từ mức giá trở lên; 4: quay lại. Mỗi danh sách kết thúc `Có <n> sản phẩm` | Bẫy 1: khoảng 3.990.000 đến 8.990.000 có đủ 5 sản phẩm, gồm cả hai đầu. Bẫy 2: từ > đến → `Lỗi: Khoảng giá không hợp lệ: 9.000.000đ - 3.000.000đ`; khoảng không có sản phẩm → `Có 0 sản phẩm`. Giá sai (âm, thập phân, chữ, trên 200 triệu, rỗng) → `Lỗi: Giá phải là số nguyên từ 0 đến 200000000`. Menu phụ ngoài 1-4 → `Lỗi: Lựa chọn lọc phải từ 1 đến 4` |
| 3. Gợi ý theo ngân sách | Ngân sách: `str` | `Vừa túi tiền nhất: NK1008 \| Điều hòa 1HP \| 8.990.000đ` (đắt nhất không quá ngân sách) và `Rẻ nhất vượt ngân sách: NK1003 \| Tivi 55 inch \| 12.990.000đ` | Bẫy 3: ngân sách nhỏ hơn mọi giá → `Vừa túi tiền nhất: không có`; lớn hơn mọi giá → `Rẻ nhất vượt ngân sách: không có`; danh mục rỗng → cả hai `không có`. Giá sai → lỗi như trên |
| 4. Thêm sản phẩm | Giá, mã, tên: đều `str` | `Đã thêm NK1009 ở vị trí 4` (vị trí đếm từ 1) | Bẫy 4: NK1009 giá 3.990.000 đứng sau NK1002, NK1005. Dữ liệu sai thì không thêm gì: giá sai → lỗi giá; mã không dạng `NK` + 4 chữ số → `Lỗi: Mã sản phẩm phải có dạng NK và 4 chữ số`; mã trùng (kể cả `nk1001`) → `Lỗi: Mã sản phẩm đã có: NK1001`; tên không có 1 đến 40 ký tự → `Lỗi: Tên sản phẩm phải có từ 1 đến 40 ký tự`. Thứ tự kiểm tra: giá, mã (dạng rồi trùng), tên |
| 5. Thoát | không có | `Danh mục có 9 sản phẩm. Tạm biệt!` | Hết dữ liệu nhập (EOF) cũng thoát gọn |

## 2. Luồng chương trình và menu phụ

```
catalog = make_catalog()             # xếp theo (giá, mã)
codes = tập các mã đang có            # kiểm tra trùng mã O(1)
lặp mãi:
    in menu; đọc lựa chọn
    thử:
        "1": in cả danh mục
        "2": menu phụ: in "1. Trong khoảng giá / 2. Dưới mức giá / 3. Từ mức giá trở lên / 4. Quay lại"; đọc "Chọn cách lọc (1-4)"
               "1": đọc giá từ, giá đến -> in_range    "2": đọc mức giá -> below    "3": đọc mức giá -> at_least
               "4": quay lại menu chính             khác: báo "Lựa chọn lọc phải từ 1 đến 4"
        "3": đọc ngân sách -> suggest -> in hai dòng gợi ý (hoặc "không có")
        "4": đọc giá, mã, tên -> add_product -> in "Đã thêm <mã> ở vị trí <i + 1>"
        "5": in "Danh mục có <n> sản phẩm. Tạm biệt!"; dừng
        khác: in "Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5."
    bắt ValueError: in "Lỗi: " + thông báo
    bắt EOFError: thoát gọn
```

Hàm nghiệp vụ không `input()`/`print()`; lỗi là `ValueError`, `main` bắt lại nên chương trình không dừng.

## 3. Mốc tìm cho `bisect_left` và bảng vị trí

**Vì sao bộ `(giá,)` đứng trước mọi sản phẩm cùng giá:** Python so tuple từng phần tử từ trái sang phải; khi các phần tử đầu bằng nhau mà một bên **hết phần tử** thì bên ngắn hơn nhỏ hơn. Vậy `(3990000,)` nhỏ hơn mọi bộ `(3990000, mã, tên)`, nhưng lớn hơn mọi bộ có giá nhỏ hơn 3.990.000. Do đó `bisect_left(catalog, (giá,))` cho vị trí **đầu tiên có giá >= giá đó**.

| Truy vấn | Mốc tìm | Lát cắt / kết quả |
|---|---|---|
| `in_range(từ, đến)` | `bisect_left(catalog, (từ,))` và `bisect_left(catalog, (đến + 1,))` | `catalog[mốc_từ : mốc_đến]` |
| `below(giá)` | `bisect_left(catalog, (giá,))` | `catalog[:mốc]` |
| `at_least(giá)` | `bisect_left(catalog, (giá,))` | `catalog[mốc:]` |
| `suggest(ngân sách)` | `cut = bisect_left(catalog, (ngân sách + 1,))` (vị trí đầu tiên có giá > ngân sách) | đắt nhất không quá ngân sách: `catalog[cut - 1]` (không có nếu `cut = 0`); rẻ nhất vượt ngân sách: `catalog[cut]` (không có nếu `cut = len`) |
| `add_product` | `bisect_left(catalog, (giá, mã, tên))` | chèn tại vị trí đó; cùng giá thì xếp theo mã |

Vị trí các mốc trên danh mục mẫu (8 sản phẩm, chỉ số từ 0; kiểm chứng bằng chạy thật):

| Mức giá | `bisect_left(catalog, (giá,))` | `bisect_left(catalog, (giá + 1,))` |
|---|---|---|
| 3.990.000 | 1 (NK1002 là sản phẩm đầu tiên có giá >= mức này) | 3 |
| 4.000.000 | 3 | 3 (không có sản phẩm giá đúng 4.000.000) |
| 8.990.000 | 4 | 6 |
| 9.000.000 | 6 | 6 |

Ví dụ: khoảng [3.990.000, 8.990.000] cắt `catalog[1:6]` = NK1002, NK1005, NK1001, NK1004, NK1008: đủ **5** sản phẩm. Khoảng [4.000.000, 6.000.000] cắt `catalog[3:3]` = rỗng, in `Có 0 sản phẩm`.

## 4. Vì sao "giá đến" dùng mốc `giá đến + 1`

Cần dừng **ngay sau** sản phẩm cuối cùng có giá <= đến, tức tại vị trí đầu tiên có giá > đến. Vì giá là số nguyên, "giá > đến" tức "giá >= đến + 1", nên mốc là `bisect_left(catalog, (đến + 1,))`.

`bisect_right(catalog, (đến,))` **sai**: do `(đến,)` nhỏ hơn mọi bộ `(đến, mã, tên)` nên `bisect_right` coi cả nhóm giá `đến` là "lớn hơn" mốc và trả về **đúng vị trí của `bisect_left`**, tức đầu nhóm giá `đến`. Lát cắt kết thúc ở đó sẽ **loại cả nhóm sản phẩm giá đúng bằng `đến`**. Với khoảng [3.990.000, 8.990.000] nó cắt `catalog[1:4]` chỉ còn NK1002, NK1005, NK1001 (3 sản phẩm), mất NK1004 và NK1008 giá 8.990.000 (mình đã chạy kiểm chứng). Đây chính là lỗi "loại sản phẩm đúng bằng mức khách nhập" của bản cũ.

## 5. Big-O

n là số sản phẩm trong danh mục, k là số sản phẩm trả về.

| Hàm | Thời gian | Lý do |
|---|---|---|
| `in_range`, `below`, `at_least` | **O(log n + k)** | hai lần (hoặc một lần) `bisect_left` O(log n), cộng sao chép k phần tử của lát cắt |
| `suggest` | **O(log n)** | một lần `bisect_left`, đọc hai phần tử, không cắt lát |
| `add_product` | **O(n)** | `bisect_left` O(log n), kiểm tra trùng mã O(1) (tập `codes`), nhưng `insert` phải **dời các phần tử sau vị trí chèn** O(n) (phần dời chạy bằng C, nhanh) |

So với bản cũ duyệt cả danh mục mỗi lần lọc (O(n) cho mỗi truy vấn), truy vấn bằng `bisect` chỉ tốn O(log n) cộng phần kết quả. Bộ nhớ phụ: O(k) cho list kết quả (lát cắt tạo list mới), O(1) cho `suggest`.

## 6. Bộ dữ liệu thử (chạy thật)

| Dữ liệu | Kết quả |
|---|---|
| Khoảng 3.990.000 đến 8.990.000 | NK1002, NK1005, NK1001, NK1004, NK1008 (5 sản phẩm) |
| Khoảng 4.000.000 đến 6.000.000; 0 đến 0 | rỗng (`Có 0 sản phẩm`) |
| Khoảng 0 đến 200.000.000 | cả 8 sản phẩm (list mới, không phải chính `catalog`) |
| Khoảng 9.000.000 đến 3.000.000 | `Khoảng giá không hợp lệ: 9.000.000đ - 3.000.000đ` |
| Dưới 3.990.000; dưới 2.490.000; dưới 0 | NK1007; rỗng; rỗng |
| Từ 12.990.000 trở lên; từ 24.990.000; từ 30.000.000 | NK1003 và NK1006; NK1006; rỗng |
| Ngân sách 8.990.000 | vừa túi tiền nhất NK1008; rẻ nhất vượt ngân sách NK1003 |
| Ngân sách 9.000.000 | NK1008; NK1003 |
| Ngân sách 2.000.000 | không có; NK1007 |
| Ngân sách 30.000.000; danh mục rỗng | NK1006 và không có; cả hai không có |
| Thêm NK1009 giá `3.990.000`, tên ` Quạt điều hòa ` | `Đã thêm NK1009 ở vị trí 4` (sau NK1002, NK1005), tên được bỏ khoảng trắng |
| Thêm giá `0` | đứng đầu danh mục |
| Thêm giá `-1`; mã `NK10`; mã `nk1001`; tên rỗng; tên 41 ký tự | lỗi giá; lỗi dạng mã; `Mã sản phẩm đã có: NK1001`; lỗi tên; lỗi tên (không thêm gì) |
| 100.000 sản phẩm: 2.000 lần lọc khoảng và 20.000 lần gợi ý | khoảng 0,5 giây (giới hạn 2 giây) |

`python kiem_tra.py` đạt cả 4 mục.
