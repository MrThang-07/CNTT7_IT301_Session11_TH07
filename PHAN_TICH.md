# Phân tích và thiết kế: cáp treo Vinpearl

## 1. Input / Output

| Chức năng | Dữ liệu nhập (kiểu) | Kết quả in ra khi hợp lệ | Thông báo trong các bẫy |
|---|---|---|---|
| 1. Xem hàng chờ | Số `1` | Dòng các vé từ đầu tới cuối hàng, rồi `Đang chờ <k>/<sức chứa> khách` (thêm ` (đầy)` khi đầy). Ví dụ: `Đang chờ 8/12 khách` | Không có bẫy riêng (hàng trống in `(không có khách)`) |
| 2. Khách xếp hàng | Số `2`, rồi `Số khách:` nhập một chuỗi `str` (số nguyên 1 đến 10) | `Đã cấp vé CT0009 đến CT0012.` (nhóm 1 khách: `Đã cấp vé CT0009.`) | Ngoài 1-10, không phải số, rỗng: `Lỗi: Số khách phải từ 1 đến 10`. Không đủ chỗ cho cả nhóm: `Lỗi: Hàng chờ chỉ còn <r> chỗ` (không ai được thêm, không cấp vé) |
| 3. Cabin rời ga | Số `3` | `Cabin chở: CT0001, ..., CT0006` (tối đa 6 khách đầu hàng) | Hàng trống: `Lỗi: Không có khách đang chờ` |
| 4. Chọn giải pháp | Số `4`, rồi `Chọn giải pháp:` nhập `1` hoặc `2` | `Đang dùng giải pháp 2, giữ 8 khách.` (khách và thứ tự giữ nguyên) | Nhập khác `1`, `2`: `Lựa chọn không hợp lệ.` |
| 5. Đo so sánh | Số `5` | Bảng `n \| giải pháp 1 (ms) \| giải pháp 2 (ms)` với n = 20000, 40000, 80000 | Không có bẫy riêng |
| 6. Thoát | Số `6` | `Cáp treo dừng hoạt động. Tạm biệt!` | Không có bẫy riêng |
| Lựa chọn khác | Chuỗi bất kỳ ngoài `1`-`6` | Không có | `Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 6.` |

Ở tầng hàng đợi: `enqueue` khi đầy báo `ValueError("Hàng chờ đã đầy")`; `dequeue`, `peek` khi rỗng báo `IndexError("hàng đợi rỗng")`.

## 2. Luồng chương trình

```
tạo ga mẫu (sức chứa 12, 8 khách, dùng giải pháp 1)
lặp mãi:
    in menu; đọc lựa chọn
    thử:
        "1": in các vé + "Đang chờ k/capacity khách" (+ " (đầy)" nếu is_full)
        "2": đọc số khách -> join:
                 kiểm tra 1..10, sai -> ValueError
                 r = capacity - size; n > r -> ValueError("Hàng chờ chỉ còn r chỗ")
                 lặp n lần: issued += 1; vé = "CT" + 4 chữ số; enqueue(vé)
             in "Đã cấp vé <đầu> đến <cuối>."
        "3": board: size == 0 -> ValueError; lấy min(6, size) khách bằng dequeue; in "Cabin chở: ..."
        "4": menu phụ 1/2 -> switch: tạo hàng chờ mới cùng capacity,
                 enqueue lần lượt items() của hàng cũ, gán lại station.queue
        "5": benchmark((20000, 40000, 80000)) rồi in bảng
        "6": in lời chào, thoát vòng lặp
        khác: in "Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 6."
    bắt ValueError: in "Lỗi: <thông báo>" rồi quay lại menu
```

## 3. Hai giải pháp

### Giải pháp 1

**Ý tưởng:** lưu khách trong một list `_items`, đầu hàng ở vị trí 0, cuối hàng ở cuối list. `enqueue` dùng `append` (O(1)), `dequeue` dùng `pop(0)`.

**Mã giả:**

```
enqueue(x): nếu len == capacity -> lỗi đầy; append(x)
dequeue():  nếu rỗng -> lỗi; trả về pop(0)     # dời toàn bộ phần tử còn lại sang trái
```

**Vùng lưu trữ sau từng thao tác của Bẫy 1** (sức chứa 3):

| Thao tác | Vùng lưu trữ (list) | Số phần tử bị dời |
|---|---|---|
| enqueue a | `[a]` | 0 |
| enqueue b | `[a, b]` | 0 |
| enqueue c | `[a, b, c]` | 0 |
| dequeue (ra a) | `[b, c]` | 2 (b, c dời sang trái) |
| enqueue d | `[b, c, d]` | 0 |

Mỗi lần lấy dời n - 1 phần tử, vậy `dequeue` là O(n).

### Giải pháp 2

**Ý tưởng:** hàng đợi vòng (circular buffer). Tạo một list cố định `capacity` ô đúng một lần, giữ `head` (vị trí đầu hàng) và `count` (số phần tử). Cuối hàng nằm ở ô `(head + count) % capacity`. Lấy khách chỉ nhích `head` lên một ô (quay vòng bằng `%`), không dời phần tử nào.

**Mã giả:**

```
enqueue(x): nếu count == capacity -> lỗi đầy
            data[(head + count) % capacity] = x; count += 1
dequeue():  nếu count == 0 -> lỗi
            x = data[head]; data[head] = rỗng
            head = (head + 1) % capacity; count -= 1; trả về x
items():    [data[(head + k) % capacity] với k = 0..count-1]
```

**Vùng lưu trữ sau từng thao tác của Bẫy 1** (sức chứa 3, `_` là ô trống):

| Thao tác | `_data` | head | count | Số phần tử bị dời |
|---|---|---|---|---|
| enqueue a | `[a, _, _]` | 0 | 1 | 0 |
| enqueue b | `[a, b, _]` | 0 | 2 | 0 |
| enqueue c | `[a, b, c]` | 0 | 3 | 0 |
| dequeue (ra a) | `[_, b, c]` | 1 | 2 | 0 |
| enqueue d | `[d, b, c]` | 1 | 3 | 0 (d vào ô `(1+2) % 3 = 0`, quay vòng) |

Hàng đọc từ `head`: b, c, d, đúng như kết quả mong đợi. Mọi thao tác trừ `items()` là O(1).

## 4. So sánh

| Tiêu chí | Giải pháp 1 | Giải pháp 2 |
|---|---|---|
| Tốc độ (Big-O, số đo) | `enqueue` O(1), `dequeue` O(n) do `pop(0)` dời n - 1 phần tử. Đo n = 80.000: khoảng 950 ms, gấp đôi n thì thời gian gấp khoảng 4 lần (O(n²) cho cả vòng thêm đầy, lấy hết) | `enqueue`, `dequeue`, `peek`, `size`, `is_full` đều O(1). Đo n = 80.000: khoảng 34 ms, gấp đôi n thì thời gian gấp khoảng 2 lần (tuyến tính) |
| Bộ nhớ | O(số khách đang chờ), list tự co giãn | O(capacity) cấp sẵn một lần, kể cả khi hàng gần trống (100.000 chỗ là 100.000 ô) |
| Độ dễ đọc | Rất dễ: chỉ `append` và `pop(0)` | Khó hơn: phải hiểu `head`, `count` và phép `%` quay vòng |
| Dễ bảo trì | Ít chỗ sai, ít mã | Dễ sai chỉ số (ô cuối, quay vòng); cần kiểm thử kỹ (bẫy 1) |
| Phù hợp ngày lễ | Không: hàng chờ hàng chục nghìn chỗ làm `dequeue` chậm dần | Có: thời gian mỗi thao tác không phụ thuộc kích thước hàng |

Phiên bản Python, máy đo: Python 3.12.3, đo bằng `timeit` (một lần mỗi cỡ) trong môi trường Linux khi làm bài; khi nộp nên chạy lại chức năng 5 trên máy của mình và thay số cho đúng.

| n | Giải pháp 1 (ms) | Giải pháp 2 (ms) |
|---|---|---|
| 20.000 | 60,8 | 8,7 |
| 40.000 | 239,9 | 16,8 |
| 80.000 | 950,1 | 33,6 |

Lựa chọn và lý do: chọn **giải pháp 2** cho hệ thống ngày lễ. Khu chờ lớn của hệ thống đặt vé trực tuyến có hàng chục nghìn chỗ, giải pháp 1 chậm dần theo kích thước (n = 80.000 chậm gấp khoảng 28 lần giải pháp 2), còn giải pháp 2 giữ thời gian mỗi thao tác không đổi. Cái giá là mã khó đọc hơn và tốn bộ nhớ cấp sẵn, nhưng với số chỗ cố định như ga cáp treo thì cái giá đó nhỏ. Với khu chờ nhỏ (vài chục chỗ, như ga mẫu 12 chỗ), giải pháp 1 vẫn đủ nhanh và đơn giản hơn nên có thể giữ.
