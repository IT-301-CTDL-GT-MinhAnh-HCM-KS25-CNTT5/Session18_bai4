# Phân tích và thiết kế: thứ tự lên máy bay Vietjet

## 1. Input / Output

| Chức năng | Dữ liệu nhập (kiểu) | Kết quả in ra khi hợp lệ | Thông báo trong các bẫy |
|---|---|---|---|
| 1. Xem thứ tự | Không | `stt. mã \| nhóm \| ghế x` | Danh sách trống: `Không còn khách chờ` |
| 2. Check-in | Mã vé, nhóm, ghế (chuỗi) | `Đã check-in <mã>` | `Lỗi: Mã vé phải có dạng VJ và 4 chữ số`; `Lỗi: Hành khách đã check-in: <mã>`; `Lỗi: Nhóm phải là một trong: Hỗ trợ đặc biệt, SkyBoss, Thường`; `Lỗi: Ghế phải gồm hàng 1-40 và chữ A-F, ví dụ 31F`; `Lỗi: Ghế <ghế> đã có người` |
| 3. Mời khách | k (chuỗi) | `Mời lên máy bay: <mã>, <mã>` | `Lỗi: Số khách phải từ 1 đến n`; danh sách trống: `Không còn khách chờ` |
| 4. Thoát | Không | `Còn n khách chờ. Tạm biệt!` | Chọn ngoài 1-4: `Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 4.` |

Xử lý các bẫy:

| Bẫy | Input ví dụ | Output |
|---|---|---|
| Ba khóa xếp | `31A` và `31F` cùng nhóm | `31A` trước; hàng 31 trước hàng 12 |
| Viết khác kiểu | `vj1007`, `thường`, `25d` | Lưu `VJ1007`, `Thường`, `25D` |
| Trùng | Mã đã check-in; ghế `31f` đã có người | Báo lỗi, danh sách giữ nguyên |
| Mời quá số khách | `0`, số lớn hơn n, chữ | `Lỗi: Số khách phải từ 1 đến n` |
| Chỉ xem thứ tự | Chức năng 1 | Danh sách check-in không đổi |

Phạm vi: danh sách chỉ giữ khách đang chờ, nên khách đã lên máy bay không còn được dùng để kiểm tra trùng mã hoặc ghế.

## 2. Luồng chương trình

```text
passengers = make_passengers()
lặp mãi:
    in menu, đọc lựa chọn
    thử:
        nếu "1": in boarding_order(passengers)
        nếu "2": đọc mã vé, nhóm, ghế -> check_in
        nếu "3": nếu danh sách trống: báo "Không còn khách chờ"
                 ngược lại: đọc k -> board, in các mã được mời
        nếu "4": in số khách còn chờ, dừng
        ngược lại: báo lựa chọn không hợp lệ
    nếu ValueError: in "Lỗi: <thông báo>"
    nếu hết dữ liệu nhập hoặc Ctrl+C: in lời chào, dừng
```

## 3. Khóa so sánh ba tiêu chí

`boarding_key(khách) = (hạng nhóm, -hàng, chữ ghế)`; khóa nhỏ hơn thì lên trước.

- Hạng nhóm: Hỗ trợ đặc biệt = 0, SkyBoss = 1, Thường = 2 (tăng dần).
- Hàng cần giảm dần trong khi hai tiêu chí kia tăng dần: **đổi dấu số hàng**. Hàng 31 thành -31, nhỏ hơn -12 nên đứng trước.
- Chữ ghế A đến F: so sánh chuỗi tăng dần.

Python so sánh tuple lần lượt từng phần tử, nên tiêu chí sau chỉ được xét khi các tiêu chí trước bằng nhau.

## 4. Insertion sort: giải thuật, lưu đồ, chạy tay

Giải thuật:

1. Chép danh sách gốc thành `order`.
2. Với `i` từ 1 đến hết: lấy `current = order[i]`.
3. Đặt `j = i - 1`; khi `j >= 0` và `current` phải đứng trước `order[j]` thì dời `order[j]` sang phải, giảm `j`.
4. Chèn `current` vào `order[j + 1]`.
5. Trả `order`.

```mermaid
flowchart TD
    A([Bắt đầu]) --> B["order = bản chép, i = 1"]
    B --> C{"i < len(order)?"}
    C -- Sai --> Z([Trả order])
    C -- Đúng --> D["current = order[i], j = i - 1"]
    D --> E{"j >= 0 và khóa current < khóa order[j]?"}
    E -- Đúng --> F["order[j+1] = order[j], j -= 1"]
    F --> E
    E -- Sai --> G["order[j+1] = current, i += 1"]
    G --> C
```

Chạy tay trên 6 khách mẫu (ghi 4 số cuối của mã vé).

Ban đầu: `1001, 1002, 1003, 1004, 1005, 1006`.

| i | Khách chèn (khóa) | Số lần dời | List sau khi chèn |
|---|---|---|---|
| 1 | 1002 (1, -2, A) | 1 | 1002, 1001, 1003, 1004, 1005, 1006 |
| 2 | 1003 (2, -31, F) | 1 | 1002, 1003, 1001, 1004, 1005, 1006 |
| 3 | 1004 (0, -18, B) | 3 | 1004, 1002, 1003, 1001, 1005, 1006 |
| 4 | 1005 (2, -31, A) | 2 | 1004, 1002, 1005, 1003, 1001, 1006 |
| 5 | 1006 (1, -1, C) | 3 | 1004, 1002, 1006, 1005, 1003, 1001 |

Danh sách gần như đã xếp thì vòng `while` hầu như không chạy, nên Insertion sort gần O(n); trường hợp xấu nhất là O(n²).
