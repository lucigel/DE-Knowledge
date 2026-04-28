# Medium Project: Real-time Crypto Analytics Platform

> [!IMPORTANT]
> Dự án này sử dụng dữ liệu thật từ Binance. Yêu cầu máy tính có kết nối Internet ổn định.

## 1. Kiến trúc hệ thống (Architecture)
`Binance WebSocket` -> `Python Ingestor` -> `Kafka` -> `Flink (Processing)` -> `Iceberg (Storage)` -> `Trino` -> `Superset`
*Bổ sung:* `Prometheus` & `Grafana` để giám sát.

## 2. Phase 1: Ingestion (Dữ liệu thật)
Chúng ta sẽ dùng thư viện `websocket-client` trong Python để kết nối tới:
`wss://stream.binance.com:9443/ws/btcusdt@trade`

Dữ liệu thô sẽ có dạng:
```json
{
  "e": "trade",     // Event type
  "E": 123456789,   // Event time
  "s": "BTCUSDT",   // Symbol
  "p": "65000.00",  // Price
  "q": "0.0100",    // Quantity
  "T": 123456785    // Trade time
}
```

## 3. Phase 2: Flink SQL (Complex Logic)
Bạn sẽ viết các câu lệnh Flink SQL để tính toán:
1. **Minutely Candles:** Giá mở, cao, thấp, đóng trong mỗi 1 phút.
2. **Anomaly Detection:** Nếu `Price_current > Price_avg_last_30s * 1.05` -> Đẩy cảnh báo vào một Kafka Topic khác.

## 4. Phase 3: Iceberg Optimization
Học cách dùng:
- `partitioned-by (hour(event_time))`
- `write.format.default = 'parquet'`
- `vacuum` và `snapshot expiration` để dọn dẹp dữ liệu cũ.

---

## 5. Lộ trình thực hiện chi tiết
1. **Bước 1:** Dựng Docker Stack (Bao gồm cả Prometheus/Grafana).
2. **Bước 2:** Chạy script `binance_ingestor.py`.
3. **Bước 3:** Tạo Flink Table kết nối Kafka với Schema của Binance.
4. **Bước 4:** Thực hiện câu lệnh SQL "Phát hiện biến động" (Anomaly Detection).
5. **Bước 5:** Theo dõi qua Grafana Dashboard.
