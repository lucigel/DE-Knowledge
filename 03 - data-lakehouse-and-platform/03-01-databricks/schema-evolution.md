# Schema Evolution & Enforcement (Delta Lake)

## ❓ Vấn đề Tool này giải quyết

Upstream schema thường xuyên thay đổi (thêm cột, đổi type...). Nếu downstream không kiểm soát tốt, pipeline có thể:

- fail ngay khi ghi dữ liệu
- hoặc tệ hơn: sai dữ liệu một cách im lặng

Cần cơ chế rõ ràng để biết khi nào reject schema change, khi nào cho phép evolve.

## ⚙️ Cách hoạt động

Delta Lake có hai hành vi quan trọng:

- **Schema Enforcement** (mặc định): schema mismatch sẽ bị reject
- **Schema Evolution** (khi bật `mergeSchema`): cho phép thêm cột mới tương thích

## 💻 Cú pháp / Code Examples

```python
# Enforcement: mismatch -> error
new_data.write.format("delta") \
    .mode("append") \
    .saveAsTable("silver.customers")
```

```python
# Evolution: add compatible columns
new_data.write.format("delta") \
    .mode("append") \
    .option("mergeSchema", "true") \
    .saveAsTable("silver.customers")
```

```python
# Overwrite schema (high impact)
new_data.write.format("delta") \
    .mode("overwrite") \
    .option("overwriteSchema", "true") \
    .saveAsTable("silver.customers")
```

## ⚠️ Gotchas & Common Mistakes

- nghĩ `mergeSchema` xử lý được mọi kiểu schema change (thực tế chỉ hỗ trợ một số trường hợp tương thích)
- dùng `overwriteSchema` mà không đánh giá impact downstream
- không version/contract schema giữa teams, khiến evolve thiếu kiểm soát

## 🔗 Related Notes

- [[delta-lake-practice]] — thao tác table cơ bản trước khi đi sâu schema behavior.
- [[merge-into-upsert]] — MERGE workflows thường đi kèm schema changes.
- [[schema-evolution]] — note nền tảng cross-platform về schema compatibility.

## 🧠 Quiz

**Q1: Enforcement và Evolution khác nhau như thế nào?**
<details>
<summary>👁️ Xem đáp án</summary>
Enforcement ưu tiên an toàn: schema lệch thì reject. Evolution ưu tiên linh hoạt: cho phép một số thay đổi tương thích (như thêm cột) khi bật cấu hình phù hợp.
</details>

---
**Tags:** #data-engineering #lakehouse #delta-lake #schema #tool #intermediate
