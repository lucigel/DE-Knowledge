## ❓ Vấn đề

Hãy tưởng tượng bạn viết một đoạn script Python đọc một file log 10GB trên laptop (có 16GB RAM), mất 5 phút. Ngày hôm sau, sếp yêu cầu xử lý file log 500GB mỗi ngày. Cùng một script đó, nó báo lỗi `OutOfMemory` (OOM) hoặc chạy mất vài ngày chưa xong. Vấn đề là: Thiết kế hệ thống dữ liệu không chỉ là viết code chạy đúng logic, mà là phải làm sao để hệ thống vẫn sống sót và duy trì thời gian thực thi (SLA) khi lượng dữ liệu tăng lên gấp 10, gấp 100 lần.

## 💡 Giải pháp & Tư duy

Khi hệ thống chạm ngưỡng giới hạn, chúng ta có 2 hướng tư duy để "scale" (mở rộng):
1. **Vertical Scaling (Scale-up):** Mua cái máy xịn hơn. Từ 16GB RAM lên 256GB RAM, từ 4 CPU lên 64 CPU. Giải pháp này dễ (không phải sửa code nhiều) nhưng có giới hạn vật lý (không có máy tính nào RAM vô cực) và chi phí tăng theo cấp số nhân.
2. **Horizontal Scaling (Scale-out):** Mua thêm nhiều máy cùi. Thay vì 1 máy 256GB RAM, ta dùng 16 máy 16GB RAM kết nối lại. Hướng này scale được gần như vô hạn, chi phí tuyến tính, nhưng độ phức tạp trong việc quản lý và viết code tăng vọt (phải biết cách chia nhỏ dữ liệu).

Để tối ưu, người kỹ sư DE phải xác định được "nút thắt cổ chai" (bottleneck): Hệ thống đang chậm do xử lý toán học (CPU-bound) hay do đọc ghi đĩa/mạng (I/O-bound)?

## 🔧 Công cụ / Khái niệm ra đời

Để hỗ trợ Horizontal Scaling trong xử lý dữ liệu, các **Distributed Systems** (hệ thống phân tán) ra đời.
- **Data Partitioning (Phân mảnh dữ liệu):** Chia file 500GB thành 100 file 5GB.
- **Distributed Compute Engines:** Apache Spark, Presto/Trino. Chúng tự động lấy 100 file nhỏ đó và phân phát (distribute) cho 10 máy (Nodes) xử lý song song.

## 📌 Key Concepts

- **CPU-bound vs I/O-bound:** 
  - *CPU-bound:* Chậm do phải tính toán phức tạp (ví dụ: parse Regex nặng, mã hóa). Giải pháp: Tối ưu thuật toán, thêm CPU core.
  - *I/O-bound:* Chậm do chờ đọc file từ đĩa cứng hoặc chờ phản hồi từ Network/API. Giải pháp: Dùng Async I/O, nén file trước khi đọc, chuyển sang ổ SSD, tối ưu network. (Đa số bài toán Data là I/O bound).
- **Partitioning:** Chia dữ liệu vật lý theo một key (ví dụ: `year=2023/month=01`). Cực kỳ quan trọng để truy vấn không phải quét toàn bộ dữ liệu (tránh Full Table Scan).
- **Throughput vs Latency:**
  - *Latency (Độ trễ):* Thời gian xử lý 1 record (quan trọng trong Streaming).
  - *Throughput (Thông lượng):* Số record xử lý được trong 1 giây (quan trọng trong Batch Processing).

## 💻 Code Example

Minh họa tư duy Partitioning trong Apache Spark để tăng scalability.

```python
from pyspark.sql import SparkSession

spark = SparkSession.builder.appName("Scalability_Example").getOrCreate()

# Đọc file 500GB (nếu engine không hỗ trợ partition, đoạn này đã OOM)
df = spark.read.parquet("s3://data-lake/logs/")

# Để tận dụng cluster 50 node, ta repartition data thành 500 phần nhỏ
# Mỗi node sẽ lấy vài phần xử lý song song
df_repartitioned = df.repartition(500)

# Thực hiện heavy transformation trên các partition
result = df_repartitioned.groupBy("user_id").count()

# Ghi dữ liệu ra bằng partition. 
# Lần sau nếu chỉ muốn query log của năm 2023 tháng 10, hệ thống chỉ cần đọc đúng thư mục đó.
result.write.partitionBy("year", "month").parquet("s3://data-lake/processed_logs/")
```

## 🖼️ Diagram Suggestion

Tìm diagram về chủ đề này với keywords:
- `"horizontal vs vertical scaling diagram"`
- `"cpu bound vs io bound"`
- `"distributed computing partition parallel processing"`

## 🔗 Related Notes

- [[spark-basics]] — (Nếu có) Tìm hiểu cách Spark chia data thành các partition để xử lý ngang (scale-out).
- [[partitioning]] — (Nếu có) Đi sâu vào cơ chế lưu trữ phân mảnh.
- [[etl-pipelines]] — (Sắp tới) Cách design pipeline chịu lỗi.

## 🧠 Quiz

**Q1: Khi database của bạn bị quá tải do lượng truy vấn tăng đột biến, giải pháp Vertical Scaling có nghĩa là gì? Tại sao nó không bền vững?**

<details>
<summary>👁️ Xem đáp án</summary>

Vertical scaling là nâng cấp phần cứng (CPU, RAM) cho server hiện tại. Nó không bền vững vì phần cứng có giới hạn vật lý nhất định (không thể nâng cấp mãi) và chi phí cho các phần cứng high-end thường cực kỳ đắt đỏ.

</details>

**Q2: Việc chia một bảng dữ liệu người dùng thành nhiều folder vật lý theo năm đăng ký (`/2021`, `/2022`, `/2023`) được gọi là kỹ thuật gì và nó giải quyết vấn đề gì về hiệu năng?**

<details>
<summary>👁️ Xem đáp án</summary>

Đây là kỹ thuật **Partitioning** (phân mảnh dữ liệu). Nó giúp tăng hiệu năng khi đọc dữ liệu bằng cách loại bỏ việc phải quét toàn bộ bảng (Full Table Scan). Ví dụ: query tìm user năm 2023 chỉ quét đúng folder `/2023`, bỏ qua các folder khác.

</details>
