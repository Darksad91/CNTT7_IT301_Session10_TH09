"""Chương trình menu dòng lệnh soạn văn bản VNPT Smart Office. Chạy: python main.py"""
from soan_van_ban import FastEditor, make_editor, benchmark

SIZES = (500, 1000, 2000)


def show_menu():
    """Có sẵn. In menu chính."""
    print()
    print("===== VNPT SMART OFFICE - SOẠN VĂN BẢN =====")
    print("1. Xem văn bản")
    print("2. Thêm dòng")
    print("3. Sửa dòng")
    print("4. Xóa dòng")
    print("5. Hoàn tác")
    print("6. Làm lại")
    print("7. Đo bản cũ và bản mới")
    print("8. Thoát")


def main():
    """Vòng lặp menu: đọc lựa chọn 1-8; lỗi dữ liệu in "Lỗi: <thông báo>"."""
    editor = make_editor(FastEditor)  # Khởi tạo văn bản mẫu 3 dòng dùng FastEditor.

    while True:
        show_menu()
        choice = input("Chọn chức năng (1-8): ").strip()

        if choice == "1":
            current_lines = editor.lines()
            if not current_lines:
                print("(văn bản trống)")
            else:
                for line_number, line_text in enumerate(current_lines, start=1):
                    print(f"{line_number}| {line_text}")

        elif choice == "2":
            new_text = input("Nội dung dòng: ")
            try:
                description = editor.add_line(new_text)
                print(f"Đã {description}.")
            except ValueError as error:
                print(f"Lỗi: {error}")

        elif choice == "3":
            line_input = input("Dòng số: ")
            new_text = input("Nội dung mới: ")
            try:
                description = editor.edit_line(line_input, new_text)
                print(f"Đã {description}.")
            except ValueError as error:
                print(f"Lỗi: {error}")

        elif choice == "4":
            line_input = input("Dòng số: ")
            try:
                description = editor.delete_line(line_input)
                print(f"Đã {description}.")
            except ValueError as error:
                print(f"Lỗi: {error}")

        elif choice == "5":
            try:
                description = editor.undo()
                print(f"Đã hoàn tác: {description}.")
            except ValueError as error:
                print(f"Lỗi: {error}")

        elif choice == "6":
            try:
                description = editor.redo()
                print(f"Đã làm lại: {description}.")
            except ValueError as error:
                print(f"Lỗi: {error}")

        elif choice == "7":
            print("n | bản cũ (ms) | bản mới (ms)")
            for n_size, slow_ms, fast_ms in benchmark(SIZES):
                print(f"{n_size} | {slow_ms:.1f} | {fast_ms:.1f}")

        elif choice == "8":
            print("Đã lưu văn bản. Tạm biệt!")
            break

        else:
            print("Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 8.")


if __name__ == "__main__":
    main()
