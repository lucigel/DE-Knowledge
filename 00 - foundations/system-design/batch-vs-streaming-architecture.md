# Batch vs Streaming Architecture

## ❓ Vấn đề

Nhiều team chọn kiến trúc chỉ theo trend ("phải realtime") thay vì theo nhu cầu business thực tế. Kết quả:

- hệ thống phức tạp quá mức
- chi phí vận hành tăng
- khó debug và maintain

## 💡 Giải pháp & Tư duy

Chọn batch hay streaming dựa trên:

- latency requirement
- correctness requirement
- operational complexity budget

Batch rất mạnh cho workload ổn định, chi phí dễ kiểm soát. Streaming mạnh khi cần near real-time decisions.

## 🔧 Công cụ / Khái niệm ra đời

- **Batch architecture**: scheduled jobs, data freshness theo chu kỳ
- **Streaming architecture**: event-by-event hoặc micro-batch processing
- **Hybrid patterns**: batch + streaming serving cùng tồn tại

## 📌 Key Concepts

- **SLA-driven design**: nếu SLA là 15 phút, chưa chắc cần streaming thuần
- **Stateful streaming complexity**: watermark, late data, exactly-once semantics
- **Backfill/replay strategy**: batch dễ backfill hơn trong nhiều case
- **Observability cost**: streaming cần monitoring chi tiết hơn

## 💻 Code Example

```sql
-- Batch aggregation (hourly)
INSERT INTO mart.hourly_revenue
SELECT DATE_TRUNC('hour', event_time) AS hour_bucket,
       SUM(amount) AS revenue
FROM fact_transactions
WHERE event_time >= :start_ts AND event_time < :end_ts
GROUP BY 1;
```

```text
Streaming flow:
source events -> Kafka -> Flink window aggregation -> sink table/dashboard
```

## 🔗 Related Notes

- [[flink-overview]] — stream-first processing fundamentals.
- [[etl-pipelines]] — batch/ELT design ở practical level.
- [[data-change-management]] — CDC là cầu nối batch và streaming.

## 🧠 Quiz

**Q1: Khi nào batch vẫn là lựa chọn đúng dù có dữ liệu realtime?**
<details>
<summary>👁️ Xem đáp án</summary>
Khi business không cần latency quá thấp, và ưu tiên simplicity/cost/reliability hơn real-time complexity.
</details>

---
**Tags:** #data-engineering #system-design #batch #streaming #concept #intermediate
