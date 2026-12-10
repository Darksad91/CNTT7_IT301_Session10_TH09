"""Đo bộ nhớ đỉnh (tracemalloc) của workload trên SlowEditor và FastEditor."""
import tracemalloc
from soan_van_ban import SlowEditor, FastEditor, workload


def measure_peak_memory(editor_cls, n):
    """Đo bộ nhớ đỉnh (KB) khi chạy workload(editor_cls, n)."""
    tracemalloc.start()
    workload(editor_cls, n)
    _, peak_bytes = tracemalloc.get_traced_memory()
    tracemalloc.stop()
    return peak_bytes / 1024


def main():
    """Chạy đo bộ nhớ đỉnh với n = 1.000 và n = 2.000 rồi in kết quả so sánh."""
    sizes = (1000, 2000)
    print("n | SlowEditor đỉnh (KB) | FastEditor đỉnh (KB)")
    for n_size in sizes:
        slow_kb = measure_peak_memory(SlowEditor, n_size)
        fast_kb = measure_peak_memory(FastEditor, n_size)
        print(f"{n_size} | {slow_kb:.1f} | {fast_kb:.1f}")


if __name__ == "__main__":
    main()
