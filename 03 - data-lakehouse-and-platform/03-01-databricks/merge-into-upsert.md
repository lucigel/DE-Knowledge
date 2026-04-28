# MERGE INTO (Upsert)

## ❓ Vấn đề Tool này giải quyết

Hệ thống nguồn liên tục gửi records mới lẫn records đã thay đổi. Ví dụ: bảng customers nhận 1000 records — 700 khách mới + 300 khách cũ đổi địa chỉ. Dùng INSERT → 300 records bị duplicate. DELETE rồi INSERT → tốn kém và không an toàn. Cần 1 lệnh duy nhất: **update existing + insert new = upsert**.

## ⚙️ Cách hoạt động

MERGE INTO so khớp từng record trong source với target theo điều kiện ON. Nếu match → UPDATE. Không match → INSERT. Toàn bộ operation là **atomic** — thành công toàn bộ hoặc rollback hoàn toàn.

## 💻 Cú pháp / Code Examples

### Basic MERGE

```sql
MERGE INTO finance.silver.customers AS target
USING finance.bronze.customers_raw AS source
ON target.customer_id = source.customer_id

WHEN MATCHED THEN
  UPDATE SET target.name = source.name, target.email = source.email

WHEN NOT MATCHED THEN
  INSERT (customer_id, name, email) VALUES (source.customer_id, source.name, source.email);
```

### Conditional Update — chỉ update khi source mới hơn

```sql
MERGE INTO finance.silver.customers AS target
USING finance.bronze.customers_raw AS source
ON target.customer_id = source.customer_id

WHEN MATCHED AND source.updated_at > target.updated_at THEN
  UPDATE SET target.email = source.email, target.address = source.address,
             target.updated_at = source.updated_at

WHEN NOT MATCHED THEN INSERT *;
-- INSERT * = insert tất cả cột (source và target phải cùng schema)
```

### Soft Delete pattern

```sql
MERGE INTO finance.silver.customers AS target
USING finance.bronze.customers_raw AS source
ON target.customer_id = source.customer_id

WHEN MATCHED AND source.is_deleted = true THEN
  UPDATE SET target.is_active = false    -- soft delete

WHEN MATCHED AND source.is_deleted = false THEN UPDATE SET *

WHEN NOT MATCHED AND source.is_deleted = false THEN INSERT *;
```

### NOT MATCHED BY SOURCE — Full snapshot sync

```sql
MERGE INTO target USING source ON target.id = source.id

WHEN MATCHED THEN UPDATE SET *
WHEN NOT MATCHED BY TARGET THEN INSERT *           -- new in source → insert
WHEN NOT MATCHED BY SOURCE THEN DELETE;            -- missing in source → delete
-- ⚠️ CHỈ dùng khi source là FULL SNAPSHOT
-- Nếu source là incremental → sẽ xóa nhầm records cũ!
```

## ⚠️ Gotchas & Common Mistakes

- **Atomic operation:** MERGE hoặc thành công toàn bộ, hoặc rollback — không bao giờ ở trạng thái nửa chừng.
- **1 source : 1 target match:** Mỗi source record chỉ match tối đa 1 target record. Nhiều matches → lỗi.
- **INSERT * yêu cầu cùng schema:** Source và target phải có cùng tên cột.
- **NOT MATCHED BY SOURCE** chỉ có trong Delta Lake, không có trong SQL chuẩn.
- **Incremental vs Full snapshot:** Hiểu rõ source là gì trước khi dùng NOT MATCHED BY SOURCE.

## 🔗 Related Notes

- [[delta-lake-practice]] — Nền tảng tạo table/view trước khi MERGE
- [[data-change-management]] — CDC events thường được MERGE vào Silver/Gold
- [[schema-evolution]] — MERGE có thể trigger schema evolution nếu bật mergeSchema
- [[table-formats]] — MERGE là killer feature của modern table formats

## 🧠 Quiz

**Q1: MERGE INTO khác gì INSERT + UPDATE riêng lẻ?**

<details>
<summary>👁️ Xem đáp án</summary>

MERGE INTO là 1 atomic operation — match → update, not match → insert trong cùng 1 transaction. INSERT + UPDATE riêng lẻ là 2 operations → có thể inconsistent nếu fail giữa chừng. MERGE cũng tránh duplicate vì check match condition trước khi insert.

</details>

---

**Q2: Khi nào KHÔNG nên dùng NOT MATCHED BY SOURCE THEN DELETE?**

<details>
<summary>👁️ Xem đáp án</summary>

Khi source là **incremental load** (chỉ chứa records thay đổi, không phải full snapshot). NOT MATCHED BY SOURCE sẽ delete tất cả records trong target mà không có trong source batch hiện tại → xóa nhầm records cũ vẫn hợp lệ. Chỉ dùng khi source là full snapshot.

</details>

---
**Tags:** #data-engineering #lakehouse #databricks #delta-lake #merge #upsert #cdc #tool #intermediate
