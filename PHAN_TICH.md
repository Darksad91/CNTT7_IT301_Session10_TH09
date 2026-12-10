# Phân tích và thiết kế: soạn văn bản VNPT Smart Office

## 1. Input / Output

| Chức năng | Dữ liệu nhập (kiểu) | Kết quả in ra khi hợp lệ | Thông báo trong các bẫy |
|---|---|---|---|
| 1. Xem văn bản | Chọn `1` (`str`) | Các dòng dạng `<stt>\| <nội dung>` hoặc `(văn bản trống)` | Bẫy 1, 2: hiển thị đúng nội dung và vị trí sau sửa/xóa/hoàn tác |
| 2. Thêm dòng | Chọn `2`, `Nội dung dòng` (`str`, 1–80 ký tự) | `Đã thêm dòng <k>.` | Bẫy 3: xóa nhánh làm lại cũ. Bẫy 5 (rỗng hoặc > 80 ký tự): `Lỗi: Nội dung dòng phải có từ 1 đến 80 ký tự` |
| 3. Sửa dòng | Chọn `3`, `Dòng số` (`str`), `Nội dung mới` (`str`) | `Đã sửa dòng <i>.` | Bẫy 4 (kiểm tra dòng trước nội dung): văn bản rỗng báo `Lỗi: Văn bản chưa có dòng nào`; sai số dòng báo `Lỗi: Dòng phải từ 1 đến <n>`; sai nội dung báo `Lỗi: Nội dung dòng phải có từ 1 đến 80 ký tự` |
| 4. Xóa dòng | Chọn `4`, `Dòng số` (`str`) | `Đã xóa dòng <i>.` | Bẫy 5: văn bản rỗng báo `Lỗi: Văn bản chưa có dòng nào`; sai số dòng báo `Lỗi: Dòng phải từ 1 đến <n>` |
| 5. Hoàn tác | Chọn `5` (`str`) | `Đã hoàn tác: <mô tả>.` | Bẫy 2: khôi phục đúng dòng xóa/sửa. Bẫy 5 (hết lịch sử): `Lỗi: Không có thao tác để hoàn tác` |
| 6. Làm lại | Chọn `6` (`str`) | `Đã làm lại: <mô tả>.` | Bẫy 3 (sau thao tác mới): `Lỗi: Không có thao tác để làm lại` |
| 7. Đo hiệu năng | Chọn `7` (`str`) | Bảng `n \| bản cũ (ms) \| bản mới (ms)` cho `n = 500, 1000, 2000` | Bẫy 1: `FastEditor` chạy `workload(50000)` trong < 1 giây |
| 8. Thoát / Menu sai | Chọn `8` hoặc khác (`str`) | `Đã lưu văn bản. Tạm biệt!` | Bẫy 5 (menu sai): `Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 8.` |

**Luồng chương trình (`main.py`)**:
1. Khởi tạo văn bản mẫu 3 dòng: `editor = make_editor(FastEditor)`.
2. Lặp menu 8 chức năng:
   - Đọc lựa chọn `1..8`, gọi phương thức tương ứng của `editor`.
   - Bọc các thao tác chỉnh sửa/hoàn tác/làm lại trong `try ... except ValueError` để in `Lỗi: <thông báo>` mà không làm dừng chương trình.
   - Chọn `7` gọi `benchmark((500, 1000, 2000))`; chọn `8` in lời chào và thoát.

## 2. Phân tích SlowEditor

| Thao tác | Số phần tử bị chép (văn bản $n$ dòng) | Bộ nhớ giữ lại |
|---|---|---|
| `add_line` | $n$ phần tử (chép toàn bộ `lines()` rồi thêm 1) | Giữ thêm 1 bản chụp $n + 1$ phần tử |
| `edit_line` | $n$ phần tử (chép toàn bộ `lines()` rồi sửa 1) | Giữ thêm 1 bản chụp $n$ phần tử |
| `delete_line` | $n$ phần tử (chép toàn bộ `lines()` rồi xóa 1) | Giữ thêm 1 bản chụp $n - 1$ phần tử |
| `undo` | $0$ phần tử (chỉ giảm chỉ số `_at`) | Không tăng thêm |
| `redo` | $0$ phần tử (chỉ tăng chỉ số `_at`) | Không tăng thêm |

Sau $m$ thao tác sửa đổi trên văn bản $n$ dòng, `_snapshots` giữ tới $m + 1$ bản chụp, tiêu tốn $O(m \cdot n)$ bộ nhớ.

**Tổng cho `workload(n)` (thêm $n$, sửa $n$, hoàn tác $n$, làm lại $n/2$), Big-O**:
- Giai đoạn thêm $n$ dòng: chép $0 + 1 + \dots + (n - 1) = \frac{n(n - 1)}{2}$ phần tử.
- Giai đoạn sửa $n$ dòng: chép $n \times n = n^2$ phần tử.
- Hoàn tác $n$ lần và làm lại $n/2$ lần: chỉ dịch `_at` ($O(1)$ mỗi lần).
- **Tổng thời gian**: chép $\frac{3n^2 - n}{2}$ phần tử $\implies \mathbf{O(n^2)}$.
- **Tổng bộ nhớ**: lưu $2n + 1$ bản chụp với tổng $\approx \frac{3n^2}{2}$ tham chiếu dòng $\implies \mathbf{O(n^2)}$.

## 3. Thiết kế FastEditor và số đo

**Ý tưởng**: Lưu duy nhất một danh sách `_lines` hiện tại và hai ngăn xếp: `_undo_stack` (thao tác đã làm) và `_redo_stack` (thao tác đã hoàn tác). Mỗi phần tử trong ngăn xếp chỉ lưu **thông tin tối thiểu của đúng thao tác đó** (mẫu Command):
- `add_line`: `("add", text, mô tả)` $\rightarrow$ `undo` gọi `pop()`, `redo` gọi `append(text)`.
- `edit_line`: `("edit", index, old_text, new_text, mô tả)` $\rightarrow$ `undo` gán `old_text`, `redo` gán `new_text`.
- `delete_line`: `("delete", index, old_text, mô tả)` $\rightarrow$ `undo` gọi `insert(index, old_text)`, `redo` gọi `pop(index)`.
- Khi thực hiện thao tác mới (`add_line`, `edit_line`, `delete_line`), xóa sạch `_redo_stack`.

**Minh họa hai ngăn xếp sau các thao tác mẫu**:
1. `make_editor`: `_undo_stack = [add(1), add(2), add(3)]`, `_redo_stack = []`
2. `edit_line("2", "Kính gửi: Phòng Kỹ thuật")`: `_undo_stack = [add(1), add(2), add(3), edit(2)]`, `_redo_stack = []`
3. `delete_line("1")`: `_undo_stack = [add(1), add(2), add(3), edit(2), del(1)]`, `_redo_stack = []`
4. `undo()`: `_undo_stack = [add(1), add(2), add(3), edit(2)]`, `_redo_stack = [del(1)]`
5. `redo()`: `_undo_stack = [add(1), add(2), add(3), edit(2), del(1)]`, `_redo_stack = []`
6. `undo()` rồi `add_line("Trân trọng.")`: `_undo_stack = [add(1), add(2), add(3), edit(2), add(4)]`, `_redo_stack = []` *(nhánh `del(1)` bị xóa)*.

**Độ phức tạp Big-O của `FastEditor`**:
- `add_line`, `edit_line`, `undo`, `redo`: $O(1)$ (hoặc $O(n)$ riêng khi `undo`/`redo` của `delete_line` phải chèn/xóa giữa list).
- `workload(FastEditor, n)` chỉ có `add_line` và `edit_line` nên đạt **$O(n)$** thời gian và **$O(n)$** bộ nhớ.

Phiên bản Python, máy đo: Python 3.15.2, Windows 64-bit (Intel64).

| n | Bản cũ (ms) | Bản mới (ms) |
|---|---|---|
| 500 | 7.3 | 1.5 |
| 1.000 | 23.6 | 2.5 |
| 2.000 | 86.4 | 5.9 |

## Nghiên cứu mở rộng

**Memento và Command**:
- **Memento (lưu trạng thái, giống `SlowEditor`)**:
  - *Ưu điểm*: Cài đặt đơn giản, không cần viết logic đảo ngược cho từng loại thao tác, dễ khôi phục khi trạng thái phức tạp.
  - *Nhược điểm*: Rất tốn bộ nhớ và chậm khi dữ liệu lớn vì phải nhân bản trạng thái liên tục.
- **Command (lưu thao tác, giống `FastEditor`)**:
  - *Ưu điểm*: Tiết kiệm bộ nhớ và thời gian ($O(1)$ thông tin thay đổi mỗi lệnh), dễ gắn mô tả từng thao tác và hỗ trợ lịch sử dài.
  - *Nhược điểm*: Phải thiết kế cặp hành động xuôi/ngược (`redo`/`undo`) chính xác cho mọi thao tác.
- **Cách trình soạn văn bản thật kết hợp**: Dùng **Command** làm cơ chế chính (gom các phím gõ liên tiếp thành 1 lệnh theo từ hoặc khoảng thời gian), đồng thời kết hợp **Memento** (tạo bản chụp mốc/checkpoint định kỳ hoặc dùng cấu trúc dữ liệu chia sẻ bất biến) để nhảy nhanh nhiều bước hoặc tự phục hồi khi gặp sự cố.

**Kết quả `nghien_cuu.py`** (đo bằng `tracemalloc`):

| n | `SlowEditor` đỉnh (KB) | `FastEditor` đỉnh (KB) |
|---|---|---|
| 1.000 | 12.783,0 | 472,0 |
| 2.000 | 49.857,8 | 818,8 |

*Nhận xét*: Khi `n` tăng gấp đôi từ 1.000 lên 2.000, bộ nhớ đỉnh của `SlowEditor` tăng gần **3,9 lần** ($\approx 2^2$, đúng quy luật $O(n^2)$), trong khi `FastEditor` chỉ tăng **1,73 lần** ($\le 2$, đúng quy luật tuyến tính $O(n)$).

**Nguồn đã đọc**:

1. Refactoring.Guru — *Command Design Pattern* & *Memento Design Pattern* (https://refactoring.guru/design-patterns/command, https://refactoring.guru/design-patterns/memento)
2. Python Software Foundation — *tracemalloc — Trace memory allocations* (https://docs.python.org/3/library/tracemalloc.html)
