# Clone — Shallow & Deep

## ❓ Vấn đề Tool này giải quyết

Cần thử nghiệm transformation trên production data mà không ảnh hưởng bảng gốc. Hoặc cần tạo backup nhanh. Copy toàn bộ data thì tốn thời gian và storage. Cần cách tạo bản sao linh hoạt.

## ⚙️ Cách hoạt động

**Deep Clone:** Copy cả metadata lẫn toàn bộ data files → bảng mới **hoàn toàn độc lập**. Tốn storage = bảng gốc.

**Shallow Clone:** Chỉ copy metadata (transaction log), data files **trỏ về bảng gốc**. Tạo gần như instant, không tốn storage. Ghi vào bản clone → tạo files mới riêng (copy-on-write).

## 💻 Cú pháp / Code Examples

```sql
-- DEEP CLONE: copy toàn bộ, độc lập hoàn toàn
CREATE TABLE finance.dev.transactions_backup
DEEP CLONE finance.silver.transactions;
-- → Toàn bộ Parquet files copied sang location mới
-- → Thay đổi ở bảng gốc KHÔNG ảnh hưởng bản clone
-- → Tốn storage = bảng gốc

-- SHALLOW CLONE: chỉ copy metadata
CREATE TABLE finance.dev.transactions_test
SHALLOW CLONE finance.silver.transactions;
-- → Chỉ copy _delta_log
-- → Data files trỏ về bảng GỐC
-- → Tạo instant, không tốn storage
-- → Ghi vào clone → tạo files mới riêng

-- INCREMENTAL SYNC: chỉ copy phần thay đổi
CREATE OR REPLACE TABLE dev.transactions_backup
DEEP CLONE silver.transactions;
-- Delta tự phát hiện version nào chưa được clone → chỉ copy phần mới
```

## ⚠️ Gotchas & Common Mistakes

- **Shallow clone + VACUUM bảng gốc = mất data clone.** Bảng gốc VACUUM xóa files → shallow clone trỏ vào files không tồn tại.
- **Deep clone tốn storage gấp đôi** — cân nhắc khi bảng lớn.
- **Cả hai đều copy schema, constraints, properties** của bảng gốc.
- **CLONE hỗ trợ incremental sync** — chạy lại lệnh chỉ copy phần thay đổi.

## 🔗 Related Notes

- [[time-travel-restore]] — Clone vs RESTORE: clone tạo bảng mới, RESTORE khôi phục bảng hiện tại
- [[optimize-zorder-vacuum]] — VACUUM ảnh hưởng shallow clone
- [[delta-lake-practice]] — Nền tảng table operations

## 🧠 Quiz

**Q1: Deep clone và Shallow clone khác nhau thế nào?**

<details>
<summary>👁️ Xem đáp án</summary>

Deep clone: copy cả data files → độc lập hoàn toàn, tốn storage gấp đôi. Shallow clone: chỉ copy metadata, trỏ về data files gốc → instant, không tốn storage, nhưng phụ thuộc bảng gốc. Shallow clone bị ảnh hưởng nếu bảng gốc chạy VACUUM.

</details>

---
**Tags:** #data-engineering #lakehouse #databricks #delta-lake #clone #backup #tool #intermediate
