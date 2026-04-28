# Data Change Management

## ❓ Vấn đề

Trong nhiều hệ thống, dữ liệu không đứng yên. Đơn hàng mới được tạo ra, trạng thái đơn hàng được cập nhật, user đổi email, một số record bị xóa. Nếu downstream systems như data warehouse, lakehouse, search index hay serving database vẫn chỉ cập nhật theo batch full refresh, sẽ có rất nhiều vấn đề:

- độ trễ cao
- xử lý lại quá nhiều dữ liệu không đổi
- tốn tài nguyên compute/network không cần thiết
- khó đồng bộ nhiều hệ thống gần thời gian thực

Cần một cách để chỉ bắt và truyền đi **phần dữ liệu đã thay đổi**.

## 💡 Giải pháp & Tư duy

Đó là tư duy của **Change Data Capture (CDC)** và incremental data movement.

Thay vì hỏi "toàn bộ bảng hiện tại là gì", hệ thống hỏi:

- có row nào mới được insert?
- row nào bị update?
- row nào bị delete?
- thứ tự thay đổi là gì?
- downstream nên apply change này như thế nào?

Tư duy cốt lõi là: trong nhiều pipeline hiện đại, **change stream** quan trọng không kém snapshot state.

## 🔧 Công cụ / Khái niệm ra đời

### 1. Các cách phát hiện thay đổi

- **Polling / high watermark**: định kỳ query `updated_at > last_sync_time`.
- **Trigger-based CDC**: trigger ghi thay đổi vào bảng log trung gian.
- **Log-based CDC**: đọc transaction log / binlog / WAL của database.

Trong ba cách này, log-based CDC thường là cách mạnh và đúng nhất ở quy mô lớn.

### 2. Change event

Một change event thường cần mô tả:

- bảng / entity nào thay đổi
- loại thao tác: insert, update, delete
- dữ liệu trước thay đổi (`before`)
- dữ liệu sau thay đổi (`after`)
- timestamp / ordering metadata

### 3. Downstream apply patterns

Khi nhận change event, downstream có thể:

- append vào raw log
- merge/upsert vào bảng hiện tại
- xây SCD Type 2 để giữ lịch sử
- đẩy sang search index hoặc serving DB

### 4. SCD và incremental processing

CDC thường gắn với các khái niệm:

- **SCD Type 1**: giữ trạng thái mới nhất, ghi đè dữ liệu cũ
- **SCD Type 2**: giữ lịch sử thay đổi bằng versioned rows
- **incremental processing**: chỉ xử lý phần thay đổi mới

## 📌 Key Concepts

- **CDC không chỉ là replication**: nó còn là nền tảng cho event-driven analytics và near-real-time data products.
- **Delete handling rất quan trọng**: polling đơn giản thường dễ bỏ sót delete nếu không có chiến lược rõ ràng.
- **Ordering matters**: downstream cần áp thay đổi đúng thứ tự để không bị sai state.
- **Idempotency rất quan trọng**: cùng một event có thể bị xử lý lại, nhưng kết quả cuối phải đúng.
- **Snapshot + streaming** thường đi cùng nhau: snapshot để bootstrap trạng thái ban đầu, streaming để bắt thay đổi mới.

## 💻 Code Example

```sql
-- High-watermark polling idea
SELECT *
FROM orders
WHERE updated_at > :last_sync_time;
```

```json
{
  "op": "u",
  "before": {
    "id": 1001,
    "status": "pending"
  },
  "after": {
    "id": 1001,
    "status": "shipped"
  },
  "ts_ms": 1713520001000
}
```

```sql
-- Downstream merge idea
MERGE INTO target_orders t
USING staged_changes s
ON t.order_id = s.order_id
WHEN MATCHED THEN UPDATE SET *
WHEN NOT MATCHED THEN INSERT *;
```

## 🖼️ Diagram Suggestion

Tìm diagram với keywords:
- `"change data capture architecture"`
- `"log based cdc vs polling vs trigger"`
- `"cdc pipeline kafka lakehouse merge"`
- Nguồn gợi ý: Debezium docs, AWS CDC guides, lakehouse blogs

## 🔗 Related Notes

- [[debezium-cdc-platform]] — implementation điển hình của log-based CDC.
- [[kafka-overview]] — Kafka thường là transport layer cho CDC events.
- [[table-formats]] — merge/upsert ở downstream thường gắn với Delta Lake hoặc Iceberg.
- [[schema-evolution]] — CDC pipelines rất nhạy với schema changes ở source.

## 🧠 Quiz

**Q1: Vì sao CDC hiệu quả hơn full refresh trong nhiều bài toán hiện đại?**
<details>
<summary>👁️ Xem đáp án</summary>
Vì nó chỉ xử lý phần dữ liệu thay đổi thay vì quét và copy lại toàn bộ bảng. Điều này giảm độ trễ, giảm tải lên hệ thống nguồn và tiết kiệm tài nguyên compute/network đáng kể.
</details>

**Q2: Log-based CDC thường mạnh hơn polling ở điểm nào?**
<details>
<summary>👁️ Xem đáp án</summary>
Nó bám trực tiếp vào transaction log nên bắt thay đổi chính xác hơn, có ordering tốt hơn, ít bỏ sót update/delete hơn và ít gây load lên bảng nguồn hơn polling liên tục.
</details>

**Q3: Vì sao idempotency quan trọng trong CDC downstream processing?**
<details>
<summary>👁️ Xem đáp án</summary>
Vì event có thể bị replay hoặc xử lý lại sau lỗi/restart. Nếu downstream logic không idempotent, dữ liệu có thể bị duplicate hoặc bị áp sai trạng thái.
</details>

---
**Tags:** #data-engineering #cdc #incremental #data-movement #concept #intermediate
