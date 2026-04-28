# Python for Data Engineering — MOC

> Track này giúp bạn dùng Python theo đúng “mindset của Data Engineer”: ingest → transform → run reliably → tối ưu hiệu năng. Mục tiêu không phải học thuộc syntax, mà là biết **vì sao pipeline chậm/đắt/dễ gãy** và cách chọn đúng kỹ thuật.

## Learning Flow

```text
python-for-de-file-io
→ python-for-de-dataframes
→ python-for-de-runtime-concurrency
→ python-for-de-performance-patterns
→ python-sqlalchemy
→ python-c3-linearization
```

## Core Notes

- [[python-for-de-file-io]] — đọc/ghi CSV/JSON/Parquet, chunking, partitioned datasets.
- [[python-for-de-dataframes]] — Pandas vs Polars, lazy execution, columnar mindset.
- [[python-for-de-runtime-concurrency]] — GIL, threading/multiprocessing/async I/O theo loại workload.
- [[python-for-de-performance-patterns]] — checklist tối ưu memory/CPU/I/O trong pipeline.

## Tool / Ecosystem

- [[python-sqlalchemy]] — query layer an toàn, connection pooling, ORM/Core.

## Advanced Concept

- [[python-c3-linearization]] — MRO/C3 linearization: hữu ích khi đọc framework internals.

## Related Notes

- [[java-for-de-moc]] — JVM track cho các engine như Spark/Flink/Kafka.
- [[sql-fundamentals]] — tư duy relational/SQL cho transformation layer.
- [[performance-scalability]] — nguyên tắc scale từ runtime lên system-level.

## 🧠 Quiz

**Q1: Vì sao learning flow nên đi theo IO → Dataframes → Runtime → Performance?**
<details>
<summary>👁️ Xem đáp án</summary>
Vì pipeline dữ liệu thường đi theo chuỗi ingest (I/O) → transform (dataframes) → execute (runtime/concurrency) → optimize (performance). Học theo flow này giúp bạn “đọc đúng bottleneck” khi pipeline chậm hoặc OOM.
</details>

**Q2: GIL thuộc phần nào và ảnh hưởng ra sao tới parallelism?**
<details>
<summary>👁️ Xem đáp án</summary>
GIL thuộc runtime/concurrency. Nó làm CPU-bound Python bytecode không chạy song song thật sự bằng threads trong CPython, nên bạn thường cần multiprocessing hoặc offload sang native engine cho CPU-heavy workloads.
</details>

---
**Tags:** #data-engineering #python #foundation #moc #intermediate
