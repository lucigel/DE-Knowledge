# Python for DE — DataFrames (Pandas vs Polars)

## ❓ Vấn đề

Pandas rất phổ biến, nhưng không phải lúc nào cũng phù hợp khi dữ liệu lớn hoặc workload cần throughput cao. Nếu dùng một tool cho mọi bài toán, pipeline dễ chậm và khó scale.

## 💡 Giải pháp & Tư duy

Chọn dataframe engine theo constraints:

- **Pandas**: ecosystem rộng, tiện cho phân tích ad-hoc và dataset vừa
- **Polars**: engine nhanh, memory-efficient, mạnh khi transform lớn và có lazy execution

Không chọn theo “trend”, mà chọn theo **data size**, **latency**, **memory** và **team skill**.

## 🔧 Công cụ / Khái niệm ra đời

- **Vectorized execution**: thao tác theo cột thay vì loop từng row
- **Lazy execution (Polars)**: optimizer có thể pushdown filter/projection trước khi chạy
- **Columnar mindset**: phù hợp với Parquet/lakehouse workloads

## 📌 Key Concepts

- **Vectorized operations > row-by-row loops**: giảm overhead Python interpreter
- **Lazy execution**: có thể tối ưu query plan trước khi compute
- **Data types ảnh hưởng RAM mạnh**: chọn kiểu phù hợp (`int32`, `category`, `datetime`) để giảm footprint
- **Interop thực tế**: Pandas cho ecosystem; Polars cho heavy transforms

## 💻 Code Example

```python
import pandas as pd
import polars as pl

# Pandas quick transformation
pdf = pd.DataFrame({"city": ["HCM", "HN", "HCM"], "amount": [10, 20, 30]})
pandas_result = pdf.groupby("city", as_index=False)["amount"].sum()

# Polars lazy pipeline
pldf = pl.DataFrame({"city": ["HCM", "HN", "HCM"], "amount": [10, 20, 30]})
polars_result = (
    pldf.lazy()
    .group_by("city")
    .agg(pl.col("amount").sum().alias("total_amount"))
    .collect()
)

print(pandas_result)
print(polars_result)
```

## 🔗 Related Notes

- [[python-for-de-file-io]] — ingest layer trước khi transform.
- [[python-for-de-runtime-concurrency]] — khi transform cần phối hợp I/O concurrency hoặc process parallel.
- [[python-for-de-performance-patterns]] — checklist tối ưu khi dataframe job chậm.

## 🧠 Quiz

**Q1: Khi nào Polars thường có lợi thế hơn Pandas?**
<details>
<summary>👁️ Xem đáp án</summary>
Khi transform dữ liệu lớn cần tốc độ và memory efficiency cao, đặc biệt khi tận dụng lazy execution và optimizer của Polars.
</details>

**Q2: Vì sao loop từng dòng trong dataframe thường là anti-pattern?**
<details>
<summary>👁️ Xem đáp án</summary>
Vì mỗi vòng lặp chịu overhead Python interpreter. Vectorized operations đẩy compute sang engine optimized nên nhanh và ổn định hơn.
</details>

---
**Tags:** #data-engineering #python #pandas #polars #concept #intermediate
