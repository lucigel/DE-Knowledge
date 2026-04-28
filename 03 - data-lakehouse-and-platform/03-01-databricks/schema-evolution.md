# Schema Evolution & Enforcement

## ❓ Vấn đề Tool này giải quyết

Pipeline upstream thay đổi schema (thêm cột `phone_number`) mà downstream không biết → data ghi vào bảng bị lỗi hoặc gây lỗi im lặng. Cần cơ chế **kiểm soát** khi nào cho phép schema thay đổi, khi nào reject.

## ⚙️ Cách hoạt động

**Schema Enforcement (mặc định):** Delta Lake so sánh schema của data đang ghi với schema bảng. Không khớp → reject, không ghi gì cả.

**Schema Evolution:** Khi bật `mergeSchema`, Delta tự động thêm cột mới vào schema bảng. Records cũ không có cột mới → tự điền NULL.

## 💻 Cú pháp / Code Examples

### Schema Enforcement — Bảo vệ bảng

```python
# Bảng có schema: id, name, email
# Source gửi thêm cột phone_number → LỖI
new_data.write.format("delta") \
    .mode("append") \
    .saveAsTable("silver.customers")
# AnalysisException: schema mismatch detected
```

### Schema Evolution — Tự động thêm cột

```python
# Bật mergeSchema → Delta tự thêm cột phone_number
new_data.write.format("delta") \
    .mode("append") \
    .option("mergeSchema", "true") \
    .saveAsTable("silver.customers")
# Kết quả: schema = id, name, email, phone_number
# Records cũ: phone_number = NULL
```

### Những thay đổi ĐƯỢC và KHÔNG ĐƯỢC phép

```python
# ✅ ĐƯỢC với mergeSchema=true:
# - Thêm cột mới
# - NOT NULL → nullable

# ❌ KHÔNG ĐƯỢC dù bật evolution:
# - Đổi kiểu: STRING → INT
# - Xóa cột
# - Đổi tên cột (trừ khi bật column mapping)

# Muốn đổi kiểu → phải overwrite toàn bộ (NGUY HIỂM)
new_data.write.format("delta") \
    .mode("overwrite") \
    .option("overwriteSchema", "true") \
    .saveAsTable("silver.customers")
# Xóa hết data cũ + thay schema mới hoàn toàn
```

## ⚠️ Gotchas & Common Mistakes

- **Enforcement là mặc định** — bảo vệ bảng khỏi schema changes không mong muốn.
- **mergeSchema** chỉ cho phép **thêm** cột, không cho phép đổi type hoặc xóa cột.
- **overwriteSchema** xóa hết data cũ — chỉ dùng khi thực sự muốn thay đổi schema hoàn toàn.

## 🔗 Related Notes

- [[delta-lake-practice]] — Nền tảng tạo table
- [[merge-into-upsert]] — MERGE có thể trigger schema evolution
- [[table-formats]] — Schema evolution là feature chung của modern table formats

## 🧠 Quiz

**Q1: Schema enforcement và schema evolution khác nhau thế nào?**

<details>
<summary>👁️ Xem đáp án</summary>

Enforcement (mặc định): reject data nếu schema không khớp — bảo vệ bảng. Evolution (bật mergeSchema): tự động thêm cột mới từ source vào schema bảng — linh hoạt hơn. Hai chế độ đối lập: enforcement chặt chẽ, evolution linh hoạt.

</details>

---
**Tags:** #data-engineering #lakehouse #databricks #delta-lake #schema #tool #intermediate
