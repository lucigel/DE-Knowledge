# Chiến lược tiếp cận để có Job Data Engineer

> [!TIP]
> Đừng nói "Em biết dùng Kafka", hãy nói "Em biết cách thiết kế hệ thống có khả năng chịu lỗi (Fault-tolerant) bằng Kafka".

## 1. Thu hẹp khoảng cách Tutorial vs. Thực tế (The "Gap")

| Công cụ | Tutorial nói gì? | Thực tế (Production) yêu cầu gì? |
| :--- | :--- | :--- |
| **SQL** | Viết JOIN, Aggregation đơn giản. | **Performance & Cost:** Viết sao cho không "scan" toàn bộ bảng, dùng Partitioning, tránh Data Skew. |
| **Kafka** | Producer gửi message, Consumer nhận. | **Reliability:** Cấu hình `acks=all`, xử lý Retries, Monitoring Lag, Idempotent Producer. |
| **Storage** | Lưu file vào S3/HDFS là xong. | **Optimization:** File format (Parquet), Compression (Snappy/Zstd), Small files merging. |
| **Airflow** | Tạo DAG chạy mỗi ngày. | **Dependency & Backfill:** Xử lý khi job ngày hôm qua bị fail, cơ chế "Rerun" mà không gây duplicate dữ liệu. |

---

## 2. Cách xây dựng Portfolio gây ấn tượng

Thay vì chỉ đưa Code lên Github, hãy tạo một trang README cho dự án Capstone của bạn theo cấu trúc:
1.  **The Problem:** Bài toán là gì? (Ví dụ: Hệ thống phân tích giao dịch 10k eps).
2.  **The Solution:** Vẽ sơ đồ kiến trúc (Dùng Excalidraw hoặc Lucidchart).
3.  **The "Trade-offs" (Quan trọng nhất):** Tại sao chọn Trino mà không chọn Spark SQL? Tại sao chọn Iceberg thay vì Parquet thuần?
4.  **Challenges:** Em đã gặp lỗi OOM (Out of Memory) và em đã sửa nó bằng cách tăng memory cho Flink TaskManager như thế nào.

---

## 3. Lộ trình nộp đơn (Job Hunting)

### Giai đoạn 1: Chuẩn bị (2-4 tuần)
- Hoàn thành dự án Capstone (Cố gắng chạy được trên môi trường Docker).
- Viết Blog/Post LinkedIn chia sẻ về quá trình fix bug trong dự án đó.

### Giai đoạn 2: Tiếp cận (Networking)
- Đừng chỉ nộp trên LinkedIn/TopCV.
- Hãy tìm các DE Senior/Lead tại các công ty bạn thích, kết nối và hỏi: "Em đang làm một dự án về Iceberg + Flink, anh có thể cho em xin ít review về kiến trúc này được không?". Đây là cách mở đầu câu chuyện cực tốt để được Refer (giới thiệu).

### Giai đoạn 3: Phỏng vấn
- Tập trung vào **Data Modeling** và **System Design**.
- Hiểu rõ "Under the hood": Ví dụ, thay vì nói "Em dùng Index", hãy giải thích "Index trong DB hoạt động dựa trên cơ chế B-Tree giúp giảm số lượng IOPS...". (Kiến thức bạn đang có trong folder `00-Foundations` rất giá trị ở đây).

---

## 4. Checklist để sẵn sàng ứng tuyển
- [ ] Có 1 dự án End-to-End trên Github với README chuyên nghiệp.
- [ ] Giải được ~50 câu SQL trên LeetCode/HackerRank (mức Medium).
- [ ] Giải thích được cơ chế lưu trữ (File format, Table format).
- [ ] Biết cách dùng Docker để tự dựng môi trường Lab.
