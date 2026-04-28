# Delta Clone — Shallow vs Deep

## ❓ Vấn đề Tool này giải quyết

Bạn cần bản sao bảng để test/debug/backup mà không muốn ảnh hưởng production table. Nếu luôn copy full data sẽ tốn thời gian và storage rất lớn.

## ⚙️ Cách hoạt động

Delta hỗ trợ hai kiểu clone:

- **Deep Clone**: copy metadata + data files, clone độc lập hoàn toàn
- **Shallow Clone**: copy metadata, data files vẫn tham chiếu source (nhanh, rẻ hơn)

## 💻 Cú pháp / Code Examples

```sql
-- Deep clone
CREATE TABLE finance.dev.transactions_backup
DEEP CLONE finance.silver.transactions;
```

```sql
-- Shallow clone
CREATE TABLE finance.dev.transactions_test
SHALLOW CLONE finance.silver.transactions;
```

```sql
-- Incremental refresh pattern
CREATE OR REPLACE TABLE dev.transactions_backup
DEEP CLONE silver.transactions;
```

## ⚠️ Gotchas & Common Mistakes

- shallow clone phụ thuộc source files; lifecycle operations (ví dụ cleanup) ở source có thể ảnh hưởng clone
- deep clone tốn storage gần tương đương source table
- không theo dõi governance/lineage khi tạo nhiều clones cho testing

## 🔗 Related Notes

- [[time-travel-restore]] — clone vs restore cho các mục tiêu vận hành khác nhau.
- [[optimize-zorder-vacuum]] — cleanup/maintenance có thể ảnh hưởng dữ liệu tham chiếu.
- [[delta-lake-practice]] — thao tác table/view cơ bản trong Databricks.

## 🧠 Quiz

**Q1: Khi nào nên dùng shallow clone?**
<details>
<summary>👁️ Xem đáp án</summary>
Khi cần tạo bản sao nhanh, chi phí thấp cho test ngắn hạn và chấp nhận phụ thuộc source data lifecycle.
</details>

**Q2: Khi nào deep clone phù hợp hơn?**
<details>
<summary>👁️ Xem đáp án</summary>
Khi cần bản sao độc lập cho backup hoặc test dài hạn mà không muốn chịu rủi ro phụ thuộc vào source.
</details>

---
**Tags:** #data-engineering #lakehouse #databricks #delta-lake #clone #tool #intermediate
