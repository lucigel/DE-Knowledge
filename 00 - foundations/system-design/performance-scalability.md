# Performance & Scalability Foundations

## ❓ Vấn đề

Một script xử lý tốt trên laptop chưa chắc chạy nổi khi dữ liệu tăng gấp 10-100 lần. Khi scale lên, pipeline thường vỡ ở các điểm:

- OOM vì load quá nhiều data vào memory
- CPU quá tải vì transformations nặng
- I/O bottleneck vì đọc/ghi network/storage chậm

Data engineering không chỉ là "đúng logic", mà còn là giữ SLA khi volume tăng mạnh.

## 💡 Giải pháp & Tư duy

Có hai hướng scale chính:

1. **Vertical scaling (scale-up)**: tăng CPU/RAM cho một máy
2. **Horizontal scaling (scale-out)**: chia workload ra nhiều máy xử lý song song

Bước quan trọng nhất là xác định bottleneck trước khi tối ưu:

- CPU-bound?
- I/O-bound?
- hay skew/partitioning chưa hợp lý?

## 🔧 Công cụ / Khái niệm ra đời

Để scale-out cho data workloads, hệ sinh thái distributed systems tập trung vào:

- **Partitioning**: chia dữ liệu thành nhiều phần nhỏ
- **Distributed compute engines**: Spark, Trino/Presto
- **Storage layout**: định dạng và partition strategy ảnh hưởng trực tiếp scan cost

## 📌 Key Concepts

- **CPU-bound vs I/O-bound**:
  - CPU-bound: nặng tính toán
  - I/O-bound: chờ đọc/ghi/network là chính
- **Partitioning** giúp giảm full scans và tăng song song hóa
- **Throughput vs Latency**:
  - throughput: records/second
  - latency: thời gian hoàn tất cho một request/task
- **Scalability != chỉ thêm máy**: còn phụ thuộc data model, skew, query plan, và orchestration

## 💻 Code Example

```python
from pyspark.sql import SparkSession

spark = SparkSession.builder.appName("scalability_example").getOrCreate()

df = spark.read.parquet("s3://data-lake/logs/")

# Repartition to improve parallelism (value depends on cluster/resources)
df_repartitioned = df.repartition(500)

result = df_repartitioned.groupBy("user_id").count()

result.write.partitionBy("year", "month").parquet(
    "s3://data-lake/processed_logs/"
)
```

## 🖼️ Diagram Suggestion

Tìm diagram với keywords:
- `"vertical vs horizontal scaling architecture"`
- `"cpu bound vs io bound workloads"`
- `"distributed data partition parallel processing"`

## 🔗 Related Notes

- [[partitioning-strategy]] — partition pruning và trade-offs trong thiết kế partition key.
- [[etl-pipelines]] — design pipeline chịu tải ở batch/ELT workflows.
- [[flink-overview]] — góc nhìn throughput/latency trong stream processing.
- [[spark-basics]] — cách Spark phân tán compute theo partitions.

## 🧠 Quiz

**Q1: Khi nào scale-up không còn bền vững?**
<details>
<summary>👁️ Xem đáp án</summary>
Khi workload tiếp tục tăng và một máy không thể nâng tài nguyên mãi (giới hạn phần cứng, chi phí tăng phi tuyến, single-node bottleneck).
</details>

**Q2: Vì sao partitioning ảnh hưởng lớn đến hiệu năng?**
<details>
<summary>👁️ Xem đáp án</summary>
Vì partitioning quyết định phạm vi dữ liệu cần đọc và mức độ song song khi xử lý. Partition tốt giúp giảm scan, giảm shuffle và tăng throughput đáng kể.
</details>

---
**Tags:** #data-engineering #performance #scalability #distributed-systems #concept #intermediate
