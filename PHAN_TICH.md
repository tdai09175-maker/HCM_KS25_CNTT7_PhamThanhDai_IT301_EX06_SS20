# Phân tích và thiết kế: danh sách chờ nâng hạng Vietnam Airlines

## 1. Input / Output

| Chức năng | Dữ liệu nhập (kiểu) | Kết quả in ra khi hợp lệ | Thông báo trong các bẫy |
|---|---|---|---|
| Xem danh sách ưu tiên | Không nhập thêm | In từng hành khách theo thứ tự ưu tiên, đánh số từ 1 | Không có lỗi nghiệp vụ |
| Thêm hành khách chờ | Mã, tên, hạng thẻ, điểm, giờ check-in (chuỗi) | `Đã thêm VNxxxx` và thêm vào cuối danh sách gốc | In `Lỗi: ` cộng một trong sáu thông báo kiểm tra |
| Cấp ghế Thương gia | Số ghế trống (chuỗi) | In `Được nâng hạng:`, danh sách người được cấp, rồi `Còn <n> hành khách chờ` | `Số ghế phải từ 1 đến <n>` hoặc `Danh sách chờ đang trống` |
| Thoát | Chọn `4` | In `Tạm biệt!` rồi kết thúc | Chọn khác 1-4: `Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 4.` |

Các trường hợp thường:

- Xem: `priority_list()` tạo một danh sách mới, không thay đổi thứ tự đăng ký gốc.
- Thêm: kiểm tra mã trước, rồi trùng mã, tên, hạng, điểm, giờ; chỉ khi tất cả hợp lệ mới thêm.
- Cấp ghế: lấy `k` người đầu danh sách ưu tiên, xóa họ khỏi danh sách gốc nhưng giữ thứ tự đăng ký của những người còn lại.
- Thoát: kết thúc vòng lặp menu.

Các bẫy:

- Mã sai hoặc trùng mã được báo ngay theo thứ tự kiểm tra.
- Tên rỗng, hạng không thuộc `TIERS`, điểm không phải số nguyên trong phạm vi, hoặc giờ không hợp lệ đều không làm thay đổi danh sách.
- Số ghế là 0, âm, không phải số, rỗng hoặc lớn hơn số hành khách hiện có thì bị từ chối.
- Khi danh sách rỗng, cấp ghế báo danh sách đang trống trước.

## 2. Luồng chương trình

1. Tạo danh sách mẫu bằng `make_waitlist()`.
2. Lặp: in menu và đọc lựa chọn.
3. Chọn `1`: gọi `priority_list()` rồi `show_rows()`.
4. Chọn `2`: đọc lần lượt sáu dữ liệu, gọi `add_passenger()`; bắt `ValueError` để in lỗi hoặc in mã vừa thêm.
5. Chọn `3`: đọc số ghế, gọi `upgrade()`; bắt `ValueError` để in lỗi hoặc in người được nâng hạng và số người còn lại.
6. Chọn `4`: in `Tạm biệt!` và thoát.
7. Chọn khác: in thông báo lựa chọn không hợp lệ và quay lại menu.

Hàm nghiệp vụ chỉ trả dữ liệu hoặc ném `ValueError`; nhập/xuất nằm trong `main()`.

## 3. Khóa tuple, chạy tay

`priority_list()` dùng đúng một lần `sorted(..., key=...)` với khóa:

```python
(TIER_RANK[row[2]], -row[3], row[4], row[0])
```

Python so tuple từ trái sang phải: nếu phần đầu bằng nhau thì so phần kế tiếp; phần đầu khác nhau quyết định ngay. `TIER_RANK` biến hạng thành số 0-4, nên hạng cao có số nhỏ hơn. Dùng `-điểm` để điểm cao đứng trước. Giờ `HH:MM` được so theo chuỗi vì cùng định dạng nên thứ tự từ điển trùng thứ tự thời gian. Mã được so cuối cùng để phá hòa.

Khóa của 7 hành khách mẫu:

| Mã | Khóa |
|---|---|
| VN1001 | `(4, -52000, "06:40", "VN1001")` |
| VN1002 | `(1, -88000, "06:55", "VN1002")` |
| VN1003 | `(0, -150000, "07:20", "VN1003")` |
| VN1004 | `(1, -88000, "06:30", "VN1004")` |
| VN1005 | `(3, -61000, "06:10", "VN1005")` |
| VN1006 | `(4, 0, "06:05", "VN1006")` |
| VN1007 | `(1, -120000, "07:05", "VN1007")` |

Thứ tự kết quả: `VN1003, VN1007, VN1004, VN1002, VN1005, VN1001, VN1006`.

## 4. Hai cách làm sai và kết quả sai

So tên hạng như chuỗi:

```python
key=lambda row: (row[2], -row[3], row[4], row[0])
```

Theo thứ tự từ điển Unicode, `"Bạc"` đứng trước `"Bạch kim"`; `"Thường"` đứng trước `"Vàng"`. Kết quả sai có thể là `VN1001` (Bạc) đứng trước `VN1003` (Bạch kim), và `VN1006` (Thường) đứng trước các hành khách Vàng.

Dùng khóa `(hạng, điểm, giờ)` kèm `reverse=True`:

```python
key=lambda row: (TIER_RANK[row[2]], row[3], row[4], row[0])
```

Khi đảo toàn bộ tuple, hạng Thường (`4`) đứng trước Bạch kim (`0`), điểm thấp đứng trước điểm cao, giờ muộn đứng trước giờ sớm, và mã lớn đứng trước mã nhỏ. Vì vậy không dùng `reverse=True`; chỉ đổi dấu điểm để đảo riêng tiêu chí đó.

## 5. Big-O

`priority_list()` tạo một danh sách mới và dùng `sorted` nên độ phức tạp là `O(n log n)`, bộ nhớ phụ của việc xếp là `O(n)`. Không sửa danh sách gốc.

`upgrade()` gọi `priority_list()` là `O(n log n)`, sau đó tạo tập mã `O(k)`, lọc danh sách gốc `O(n)` và cắt danh sách `O(k)`. Vì vậy tổng là `O(n log n)`; phần lọc giữ thứ tự đăng ký của người còn lại.

`TIER_RANK` là dictionary ánh xạ hạng thẻ tới số thứ tự. Tra một khóa trong dictionary là thời gian kỳ vọng `O(1)`, không cần duyệt tuần tự `TIERS`.
