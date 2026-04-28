# Capstone Project: Modern Financial Data Platform

> [!IMPORTANT]
> Đây là dự án thực chiến giúp chuyển đổi từ kiến thức Tutorial sang Production-grade. Mục tiêu là xây dựng một Data Lakehouse hoàn chỉnh.

## 1. Mục tiêu kỹ thuật (Technical Goals)
- [ ] **CDC Pipeline:** Triển khai Debezium để bắt sự kiện từ DB nguồn không gây ảnh hưởng performance (Zero-impact ingestion).
- [ ] **Stream Processing:** Sử dụng Flink SQL hoặc DataStream API để xử lý Windowing và State management.
- [ ] **Table Format:** Cấu hình Apache Iceberg để quản lý ACID transaction trên S3.
- [ ] **Optimization:** Tinh chỉnh Presto/Trino để truy vấn dữ liệu hàng tỷ dòng với độ trễ < 2s.

---

## 2. Cấu trúc hệ thống (Mechanism Deep-dive)

### 2.1. Tầng Ingestion (Debezium + Kafka)
- **Cơ chế:** Debezium đọc `binlog` của MySQL/Postgres và đẩy JSON message vào Kafka topic.
- **Thực tế dự án:** Cần xử lý việc "Schema Evolution" khi database nguồn thay đổi thêm/bớt cột.

### 2.2. Tầng Processing (Apache Flink)
- **Cơ chế:** Stateful Stream Processing.
- **Key Task:** 
    - Deduplication: Đảm bảo không xử lý trùng giao dịch (Exactly-once semantics).
    - Windowing: Tính tổng giao dịch trong mỗi 5 phút của từng user.

### 2.3. Tầng Storage (Iceberg + MinIO)
- **Cơ chế:** Snapshot-based storage. 
- **Key Task:** Cấu hình "Compaction strategy" để gom các file nhỏ lại (tránh vấn đề Small Files Problem trong HDFS/S3).

---

## 3. Lộ trình thực hiện (Roadmap)

### Giai đoạn 1: Cơ sở hạ tầng (Docker Compose)
Dựng các service lên bằng Docker để có môi trường làm việc:
- Kafka Cluster, Postgres, MinIO, Trino.

### Giai đoạn 2: Data Ingestion & CDC
- Setup Postgres table `transactions`.
- Cấu hình Debezium Connector.
- Kiểm tra message trên Kafka UI.

### Giai đoạn 3: Flink & Iceberg Integration
- Viết Flink Job đọc từ Kafka.
- Khởi tạo Iceberg Table với Partitioning theo `event_date`.
- Sink dữ liệu từ Flink vào Iceberg.

### Giai đoạn 4: Analytics & Visualization
- Kết nối Trino vào Iceberg Catalog.
- Viết SQL tối ưu hóa trên Trino.
- Xây dựng Dashboard trên Superset.

---

## 4. Các câu hỏi phỏng vấn sẽ gặp từ Project này
1. Tại sao em dùng CDC thay vì JDBC Ingestion truyền thống?
2. Em xử lý "Late Data" (dữ liệu đến muộn) trong Flink như thế nào?
3. Iceberg giúp giải quyết vấn đề gì mà Hive Table truyền thống không làm được? (Answer: ACID, Schema Evolution, Partition Evolution).
4. Làm sao để monitor xem Pipeline của em đang bị "backpressure"?
