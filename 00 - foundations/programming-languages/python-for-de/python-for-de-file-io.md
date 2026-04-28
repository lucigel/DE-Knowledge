# Python for DE — File I/O

## ❓ Vấn đề

Rất nhiều pipeline bắt đầu từ việc đọc/ghi file. Nếu chọn sai format hoặc đọc sai cách (ví dụ load full CSV lớn vào RAM), job sẽ:

- chậm vì parse nặng và I/O lớn
- dễ OOM khi dataset tăng
- khó kiểm soát schema drift giữa các batch/partition

## 💡 Giải pháp & Tư duy

Tư duy “format theo workload”:

- **CSV/JSON**: dễ debug, dễ trao đổi, nhưng parse nặng và thiếu type metadata
- **Parquet**: phù hợp analytics/lakehouse nhờ columnar + compression + predicate pushdown
- **Partitioning**: giảm scan volume nếu filter đúng partition columns

Quan trọng không kém là chiến lược đọc:

- file nhỏ: đọc một lần
- file lớn: **chunk/stream** để giữ memory ổn định

## 🔧 Công cụ / Khái niệm ra đời

- `pandas.read_*`: tiện cho tabular I/O + chunking bằng `chunksize`
- `pyarrow`: đọc/ghi Parquet hiệu năng tốt, phù hợp analytical workloads
- partitioned datasets: layout dữ liệu theo folder partitions (dt=..., country=...)

## 📌 Key Concepts

- **CSV không self-describing**: dễ mismatch types khi ingest qua nhiều nguồn
- **Parquet tối ưu theo cột**: đọc ít cột sẽ nhanh và rẻ hơn nhiều
- **Chunked reading**: kỹ thuật chống OOM khi file lớn
- **Schema consistency**: đặc biệt quan trọng khi bạn append nhiều batch vào data lake

## 💻 Code Example

```python
import pandas as pd

# 1) Read large CSV in chunks (memory-safe)
total_rows = 0
for chunk in pd.read_csv("orders.csv", chunksize=100_000):
    total_rows += len(chunk)

print("Total rows:", total_rows)

# 2) Write Parquet for downstream analytics
df = pd.read_csv("orders_sample.csv")
df.to_parquet("orders_sample.parquet", index=False)
```

## 🔗 Related Notes

- [[python-for-de-dataframes]] — transform layer sau khi ingest.
- [[python-for-de-performance-patterns]] — tối ưu memory/I/O khi dataset scale.
- [[file-formats]] — nền tảng tư duy row vs columnar formats.
- [[partitioning-strategy]] — partition pruning và trade-offs.

## 🧠 Quiz

**Q1: Khi nào nên ưu tiên Parquet thay vì CSV?**
<details>
<summary>👁️ Xem đáp án</summary>
Khi workload thiên về analytics trên dữ liệu lớn và thường chỉ đọc một phần cột. Parquet giúp giảm I/O, tăng tốc scan và nén tốt hơn.
</details>

**Q2: `chunksize` trong `pandas.read_csv` giải quyết vấn đề gì?**
<details>
<summary>👁️ Xem đáp án</summary>
Nó cho phép đọc theo từng phần nhỏ để xử lý streaming-like, tránh phải load toàn bộ file vào RAM và giảm nguy cơ OOM.
</details>

---
**Tags:** #data-engineering #python #io #storage #concept #intermediate
