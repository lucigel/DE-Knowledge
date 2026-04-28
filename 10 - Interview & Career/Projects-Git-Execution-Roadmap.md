# Lộ trình thực hiện dự án với kỷ luật Git

> [!TIP]
> Mỗi dự án hãy tạo một Repository riêng trên Github. Làm theo trình tự các nhánh dưới đây.

---

## 🟦 Dự án 11: E-commerce Pipeline
1. **Branch:** `feat/infra-setup`
   - **Commit:** `feat: thêm docker-compose chứa postgres, kafka, debezium`
2. **Branch:** `feat/data-generator`
   - **Commit:** `feat: tạo bảng orders và script python generator`
3. **Branch:** `feat/cdc-config`
   - **Commit:** `feat: cấu hình debezium connector để bắt sự kiện từ postgres`
4. **Branch:** `feat/flink-processing`
   - **Commit:** `feat: viết flink sql đẩy dữ liệu từ kafka vào iceberg`
5. **Branch:** `docs/final-readme`
   - **Commit:** `docs: hoàn thiện hướng dẫn chạy dự án và sơ đồ kiến trúc`

---

## 🟧 Dự án 12: Crypto Analytics
1. **Branch:** `feat/monitoring-stack`
   - **Commit:** `feat: bổ sung prometheus và grafana vào docker-compose`
2. **Branch:** `feat/binance-ingestion`
   - **Commit:** `feat: viết script kết nối websocket binance và đẩy vào kafka`
3. **Branch:** `feat/flink-streaming-logic`
   - **Commit:** `feat: triển khai windowing tính OHLC và phát hiện biến động giá`
4. **Branch:** `feat/storage-optimization`
   - **Commit:** `refactor: cấu hình partitioning và compaction cho iceberg`
5. **Branch:** `docs/dashboard-guide`
   - **Commit:** `docs: hướng dẫn setup dashboard grafana`

---

## 🟥 Dự án 13: Cloud Ad-Tech
1. **Branch:** `feat/terraform-base`
   - **Commit:** `feat: khởi tạo terraform để tạo S3 và Kinesis trên AWS`
2. **Branch:** `feat/kinesis-producer`
   - **Commit:** `feat: triển khai script đẩy dữ liệu bidding vào kinesis`
3. **Branch:** `feat/managed-flink-app`
   - **Commit:** `feat: viết ứng dụng flink tích hợp gọi lambda để check fraud`
4. **Branch:** `feat/governance-setup`
   - **Commit:** `feat: cấu hình aws glue schema registry`
5. **Branch:** `feat/finops-optimization`
   - **Commit:** `chore: cấu hình s3 lifecycle và iceberg compaction jobs`

---

## 🛠️ Quy trình chuẩn mỗi khi bắt đầu một Branch mới:
1. `git checkout main` (Quay về nhánh chính)
2. `git pull origin main` (Cập nhật code mới nhất)
3. `git checkout -b <tên-nhánh-mới>` (Tạo nhánh làm việc mới)
4. Làm việc...
5. `git add .`
6. `git commit -m "..."`
7. `git push origin <tên-nhánh-mới>`
8. Lên Github tạo **Pull Request** và **Merge**.
