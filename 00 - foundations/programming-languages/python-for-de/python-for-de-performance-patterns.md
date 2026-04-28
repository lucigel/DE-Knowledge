## ❓ Vấn đề

Pipeline Python có thể chạy đúng nhưng vẫn tốn thời gian và RAM quá lớn khi dữ liệu tăng. Nếu không có performance checklist rõ ràng, bạn dễ tối ưu sai chỗ.

## 💡 Giải pháp & Tư duy

Áp dụng vòng lặp tối ưu chuẩn:
1) Đo đạc bottleneck.
2) Chọn pattern tối ưu phù hợp.
3) Verify lại bằng metrics trước/sau.

Không tối ưu theo cảm giác; luôn tối ưu theo bằng chứng runtime.

## 🔧 Công cụ / Khái niệm ra đời

Nhóm pattern quan trọng cho DE:
- **Profiling-first:** `cProfile`, memory profiling, timing checkpoints.
- **Vectorization/chunking:** giảm Python loops và kiểm soát memory.
- **Pushdown/offload:** đẩy phép toán sang SQL, Polars engine, hoặc distributed engine khi cần.

## 📌 Key Concepts

- **Đo trước khi sửa:** tránh tối ưu nhầm đoạn code không phải bottleneck.
- **Schema-aware processing:** ép kiểu sớm để giảm RAM và lỗi chuyển kiểu về sau.
- **Chunk pipeline:** đọc/transform/ghi theo batch nhỏ để hệ thống ổn định.
- **Avoid unnecessary copies:** copy dataframe vô ý là nguồn tăng memory phổ biến.
- **Offload đúng tầng:** phép join/aggregate lớn nên ưu tiên engine mạnh hơn Python row-wise.

## 💻 Code Example

```python
import time
import pandas as pd

start = time.perf_counter()

agg = {}
for chunk in pd.read_csv("events.csv", chunksize=200_000):
    # Keep only needed columns to reduce memory pressure
    chunk = chunk[["country", "amount"]]
    grouped = chunk.groupby("country", as_index=False)["amount"].sum()

    for row in grouped.itertuples(index=False):
        agg[row.country] = agg.get(row.country, 0) + row.amount

elapsed = time.perf_counter() - start
print("Countries:", len(agg))
print("Elapsed seconds:", round(elapsed, 2))
```

## 🔗 Related Notes

- [[python-for-de-file-io]] — nguồn gốc bottleneck I/O và format strategy.
- [[python-for-de-dataframes]] — tối ưu trực tiếp ở layer transform.
- [[python-for-de-runtime-concurrency]] — kết hợp thread/process/async theo loại bottleneck.

## 🧠 Quiz

**Q1: Vì sao "profiling-first" là nguyên tắc bắt buộc trước khi tối ưu?**
<details>
<summary>👁️ Xem đáp án</summary>
Vì nó chỉ ra bottleneck thật sự (CPU, memory, I/O). Nếu tối ưu không dựa trên đo đạc, bạn có thể tốn công mà hiệu năng không cải thiện đáng kể.
</details>

**Q2: Dấu hiệu nào cho thấy cần chuyển từ xử lý full dataframe sang chunked processing?**
<details>
<summary>👁️ Xem đáp án</summary>
Khi job có nguy cơ OOM, swap nhiều, hoặc thời gian GC tăng mạnh do dataset vượt khả năng RAM an toàn của máy/chạy container.
</details>

---
**Tags:** #data-engineering #python #performance #intermediate #concept
