# Data Engineering Project Stacks (PBL)

> [!NOTE]
> Học theo Stack giúp bạn hiểu cách các hệ thống "nói chuyện" với nhau, thay vì chỉ biết dùng công cụ lẻ tẻ.

## Stack 1: Modern Lakehouse (Dành cho Reporting & Analytics)
- **Ingestion:** Airbyte hoặc Python Scripts
- **Orchestration:** Airflow / Dagster
- **Transformation:** dbt (Cực kỳ quan trọng)
- **Storage:** Apache Iceberg / Delta Lake trên MinIO (S3)
- **Query Engine:** Trino / Presto
- **BI:** Apache Superset

## Stack 2: Real-time Analytics (Dành cho Monitoring & Alerts)
- **Source:** CDC (Debezium) từ Postgres/MySQL
- **Message Broker:** Apache Kafka
- **Stream Processing:** Apache Flink (Stateful)
- **Sink:** ClickHouse (Nếu cần query nhanh) hoặc Iceberg (Nếu cần lưu trữ lâu dài)
- **Monitoring:** Prometheus & Grafana

## Stack 3: The Local DE Lab (Học nhanh, gọn, nhẹ)
- **Engine:** DuckDB (Tốc độ xử lý cực nhanh trên máy cá nhân)
- **Transformation:** dbt-duckdb
- **Storage:** Local Parquet files
- **UI:** Streamlit (Dùng Python để làm Dashboard)

---

## Lời khuyên khi chọn Stack làm dự án:
1. **Bắt đầu nhỏ:** Đừng cố cài hết 10 công cụ cùng lúc. Hãy chạy được Docker của Kafka và Postgres trước.
2. **Focus vào "Data Quality":** Trong dự án, hãy thêm một bước kiểm tra dữ liệu (Data Testing). Ví dụ: Dùng `dbt test` để check xem cột ID có bị NULL không. Nhà tuyển dụng rất thích điều này.
3. **Document "Why":** Luôn ghi lại tại sao bạn chọn công cụ này mà không phải công cụ kia vào file README của dự án.
