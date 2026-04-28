# Hướng dẫn chi tiết: Dự án E-commerce Data Pipeline

> [!IMPORTANT]
> Đây là hướng dẫn Step-by-Step. Hãy làm xong bước 1 rồi mới sang bước 2. Đừng vội vàng!

## Phase 1: Chuẩn bị môi trường (Mất khoảng 10-15 phút)

1. Tạo thư mục dự án: `d:\DE_2026\11 - First Project - Ecommerce`
2. Tạo file `docker-compose.yml` (Tôi sẽ cung cấp nội dung file này ở bước sau).
3. Mở Terminal (PowerShell/CMD) tại thư mục đó và gõ:
   ```bash
   docker-compose up -d
   ```
4. **Kiểm tra:** Mở trình duyệt, truy cập `localhost:9000` (Giao diện MinIO). Nếu vào được là thành công.

---

## Phase 2: Tạo nguồn dữ liệu (Source)

1. Chúng ta cần một bảng ở Postgres để chứa đơn hàng.
2. Truy cập vào Postgres:
   ```bash
   docker exec -it postgres psql -U user -d ecommerce
   ```
3. Chạy lệnh SQL tạo bảng:
   ```sql
   CREATE TABLE orders (
       id SERIAL PRIMARY KEY,
       customer_name VARCHAR(100),
       product_name VARCHAR(100),
       price DECIMAL(10, 2),
       order_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP
   );
   ```
4. Chạy script Python `generator.py` (Tôi sẽ viết cho bạn) để đổ dữ liệu vào.

---

## Phase 3: Cấu hình "Ống dẫn" Debezium

1. Debezium sẽ theo dõi bảng `orders`.
2. Gửi lệnh cấu hình cho Debezium (Dùng Postman hoặc Curl):
   ```bash
   curl -i -X POST -H "Accept:application/json" -H "Content-Type:application/json" localhost:8083/connectors/ -d '{
     "name": "ecommerce-connector",
     "config": {
       "connector.class": "io.debezium.connector.postgresql.PostgresConnector",
       "database.hostname": "postgres",
       "database.port": "5432",
       "database.user": "user",
       "database.password": "password",
       "database.dbname" : "ecommerce",
       "database.server.name": "dbserver1",
       "table.include.list": "public.orders"
     }
   }'
   ```

---

## Phase 4: Xử lý với Flink SQL

1. Mở Flink SQL Client:
   ```bash
   docker exec -it flink-jobmanager ./bin/sql-client.sh
   ```
2. Tạo bảng ảo kết nối với Kafka.
3. Tạo bảng kết nối với Iceberg.
4. Chạy lệnh: `INSERT INTO iceberg_table SELECT * FROM kafka_table;`

---

## Phase 5: Tận hưởng thành quả

1. Mở Trino CLI hoặc DBeaver.
2. Kết nối Trino (port 8080).
3. Gõ: `SELECT product_name, SUM(price) FROM iceberg.db.orders GROUP BY 1;`
4. Xem doanh thu nhảy số thời gian thực!
