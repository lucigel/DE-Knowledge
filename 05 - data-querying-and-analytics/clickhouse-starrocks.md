# ClickHouse & StarRocks

## ❓ Vấn đề

Presto và Trino rất linh hoạt cho ad-hoc analytics trên data lake, nhưng chúng thường phải đọc data qua network từ object storage hoặc external systems. Với các bài toán user-facing analytics, dashboard sub-second, hoặc real-time OLAP trong app, mức latency vài giây là quá chậm.

Cần một lớp engine tối ưu mạnh cho **low-latency analytical serving** chứ không chỉ ad-hoc SQL.

## 💡 Giải pháp & Tư duy

ClickHouse và StarRocks là hai đại diện tiêu biểu của nhóm **real-time OLAP engines**. Chúng thường tối ưu theo hướng:

- lưu data gần compute hơn
- columnar storage nội bộ rất mạnh
- vectorized execution
- pre-aggregation/materialized views
- query latency thấp hơn cho dashboard và interactive serving

Tư duy khác biệt quan trọng là:

- **Presto/Trino** mạnh ở query federation và lake query flexibility
- **ClickHouse/StarRocks** mạnh ở serving analytics nhanh trên dữ liệu đã ingest vào chính engine

## 🔧 Công cụ / Khái niệm ra đời

### ClickHouse

Rất mạnh cho event analytics, logs, time-series, observability, ad-tech, product analytics. Thiết kế columnar rất tối ưu cho scan, compression và vectorized processing.

### StarRocks

Cũng nhắm vào analytical serving nhanh, với khả năng SQL analytics và realtime ingestion tốt, thường được nhắc tới trong bối cảnh cloud-native OLAP serving và dashboard acceleration.

### Tư duy chung của nhóm này

- data thường được ingest vào engine thay vì query trực tiếp từ external lake là chính
- engine tối ưu để trả lời query rất nhanh
- materialized views và precomputation có vai trò rất quan trọng

## 📌 Key Concepts

- **Columnar local serving**: giảm phụ thuộc vào network/object storage latency so với external query engines.
- **Vectorized execution**: CPU xử lý theo batch/vector thay vì row-by-row.
- **Pre-aggregation**: nhiều metric được chuẩn bị sẵn để dashboard trả lời nhanh.
- **Không phải OLTP database**: đây vẫn là analytical engines.
- **Trade-off linh hoạt vs tốc độ**: càng tối ưu serving nhanh, thường càng bớt linh hoạt hơn so với query federation general-purpose.

## 💻 Code Example

```sql
CREATE TABLE clicks_raw (
    click_time DateTime,
    user_id UInt32,
    url String
) ENGINE = MergeTree()
ORDER BY (click_time, user_id);
```

```sql
CREATE MATERIALIZED VIEW clicks_per_hour
ENGINE = SummingMergeTree()
ORDER BY click_hour AS
SELECT
    toStartOfHour(click_time) AS click_hour,
    count() AS total_clicks
FROM clicks_raw
GROUP BY click_hour;
```

```sql
SELECT *
FROM clicks_per_hour
WHERE click_hour >= today();
```

## 🖼️ Diagram Suggestion

Tìm diagram với keywords:
- `"clickhouse architecture vectorized execution"`
- `"clickhouse materialized view pre aggregation"`
- `"starrocks vs trino vs clickhouse comparison"`
- Nguồn gợi ý: ClickHouse docs, StarRocks docs

## 🔗 Related Notes

- [[presto-overview]] — Presto linh hoạt hơn cho data lake SQL, nhưng thường không tối ưu bằng cho sub-second serving.
- [[trino-overview]] — Trino và ClickHouse/StarRocks giải quyết hai kiểu analytics workload khác nhau.
- [[file-formats]] — columnar storage là nền tảng tư duy quan trọng đằng sau nhóm engine này.
- [[superset-overview]] — BI dashboards rất thường ngồi phía trên ClickHouse hoặc StarRocks.

## 🧠 Quiz

**Q1: Vì sao ClickHouse/StarRocks thường nhanh hơn Presto/Trino cho dashboard latency thấp?**
<details>
<summary>👁️ Xem đáp án</summary>
Vì chúng tối ưu analytical serving với data được ingest và tổ chức ngay trong engine, thường gần compute hơn, tận dụng columnar local storage, vectorized execution và pre-aggregation tốt hơn.
</details>

**Q2: Nhóm engine này khác Presto/Trino về triết lý chính ở điểm nào?**
<details>
<summary>👁️ Xem đáp án</summary>
Presto/Trino thiên về query engine linh hoạt trên nhiều nguồn dữ liệu. ClickHouse/StarRocks thiên về low-latency analytics serving trên dữ liệu đã được chuẩn bị và ingest vào engine.
</details>

**Q3: Vì sao materialized views quan trọng trong real-time OLAP?**
<details>
<summary>👁️ Xem đáp án</summary>
Vì nhiều dashboard hỏi lặp đi lặp lại cùng nhóm metrics. Precompute giúp giảm rất nhiều chi phí query tại thời điểm người dùng truy cập.
</details>

---
**Tags:** #data-engineering #clickhouse #starrocks #olap #analytics #concept #intermediate
