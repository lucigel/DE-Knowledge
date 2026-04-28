## ❓ Vấn đề Tool này giải quyết

Các công cụ query phân tán như Apache Presto hay Trino rất tuyệt vời để thực hiện các câu query Ad-hoc cực kỳ phức tạp trên Data Lake (S3). Tuy nhiên, kiến trúc của Presto là tách biệt compute và storage (đọc qua network), dẫn đến việc truy vấn thường mất vài giây đến vài chục giây. 

Nếu bạn muốn làm **User-Facing Analytics** (ví dụ: màn hình Dashboard trong app Shopee hiển thị "Shop của bạn đã bán được bao nhiêu trong hôm nay", với hàng triệu user đang F5 cùng lúc), độ trễ (latency) tính bằng giây của Presto sẽ làm chết app. Người ta cần những Database có khả năng trả về kết quả trong vòng tính bằng **mili-giây (Sub-second OLAP)** ngay cả với dữ liệu khổng lồ.

## ⚙️ Cách hoạt động (cơ chế cốt lõi)

ClickHouse và StarRocks sinh ra để làm Real-time OLAP nhanh khủng khiếp nhờ các cơ chế:
1. **Lưu trữ Cục bộ & Dạng Cột (Columnar Local Storage):** Thay vì đọc data từ S3 qua mạng, data được lưu và nén cực mạnh ngay trên đĩa cứng (SSD) của các node tính toán. 
2. **Vectorized Execution Engine:** Thay vì CPU xử lý từng record (row by row), engine của ClickHouse gom một "mảng" giá trị (Vector) và dùng các tập lệnh CPU đặc biệt (SIMD - Single Instruction Multiple Data) để xử lý mảng đó trong 1 chu kỳ CPU duy nhất.
3. **Materialized Views cực mạnh:** ClickHouse hỗ trợ tính toán trước (pre-aggregate) dữ liệu ngay trong lúc đang Ingest (Streaming) thông qua AggregatingMergeTree engine.

## 💻 Cú pháp / Code Examples

Minh họa tư duy tính toán trước (Pre-aggregation) của ClickHouse dùng Materialized View để Dashboard luôn load tức thì.

```sql
-- 1. Bảng raw lưu chi tiết từng click chuột (hàng tỉ dòng)
CREATE TABLE clicks_raw (
    click_time DateTime,
    user_id UInt32,
    url String
) ENGINE = MergeTree()
ORDER BY (click_time, user_id);

-- 2. Tạo Materialized View: Tự động gom nhóm số lượng click theo từng giờ.
-- Khi có data mới nhét vào clicks_raw, View này tự động trigger để update kết quả đếm.
CREATE MATERIALIZED VIEW clicks_per_hour
ENGINE = SummingMergeTree()
ORDER BY click_hour AS
SELECT 
    toStartOfHour(click_time) AS click_hour,
    count() AS total_clicks
FROM clicks_raw
GROUP BY click_hour;

-- 3. Query Dashboard: Nhanh tức thì vì chỉ query vào View đã đếm sẵn.
SELECT * FROM clicks_per_hour WHERE click_hour = today();
```

## ⚠️ Gotchas & Common Mistakes

- **Không phải để thay thế OLTP:** Đừng dùng ClickHouse/StarRocks làm backend database cho website (không support Transaction, UPDATE/DELETE rất khó khăn và tốn tài nguyên). Nó là OLAP thuần túy.
- **JOINs yếu hơn so với Trino:** Mặc dù StarRocks đã cải thiện JOIN rất nhiều, nhưng sức mạnh cốt lõi của ClickHouse nằm ở query trên Bảng Đơn (Single Table) hoặc các bảng đã được denormalize (phẳng hóa).
- **Tốn chi phí cấu hình cụm:** Do lưu trữ cục bộ, việc scale storage và compute đi liền với nhau, khó linh hoạt bằng kiến trúc decouple như Snowflake hay Athena.

## 🔗 Related Notes

- [[presto]] — So sánh với Presto (Decoupled Compute/Storage) để hiểu tại sao Presto chậm hơn nhưng linh hoạt hơn.
- [[file-formats]] — Hiểu về Columnar storage (Lưu trữ dạng cột) - bí quyết tạo nên tốc độ của ClickHouse.

## 🧠 Quiz

**Q1: Tại sao ClickHouse lại nhanh hơn Presto/Trino trong các query có độ trễ mili-giây?**

<details>
<summary>👁️ Xem đáp án</summary>

Vì ClickHouse lưu trữ dữ liệu dạng cột (được nén cao) ngay trên đĩa cục bộ (Local SSD) của compute node, loại bỏ độ trễ network. Cùng với đó, nó dùng Vectorized Execution (SIMD) để tính toán nhiều record trong 1 nhịp CPU. Trong khi Presto phải gọi qua network để đọc file từ S3.

</details>

**Q2: Vectorized Execution Engine là gì?**

<details>
<summary>👁️ Xem đáp án</summary>

Là kỹ thuật thực thi query thay vì xử lý từng record một (kiểu truyền thống), hệ thống sẽ đóng gói dữ liệu thành từng cụm/mảng (Vector) và đẩy qua CPU. Nhờ tận dụng tập lệnh phần cứng SIMD (Single Instruction Multiple Data), CPU xử lý toàn bộ mảng đó cùng 1 lúc, tăng tốc độ lên gấp nhiều lần.

</details>
