# Schema Evolution

## ❓ Vấn đề

Trong hệ thống data thực tế, schema hiếm khi đứng yên. Hôm nay event có các cột `id`, `name`, `email`; ngày mai upstream thêm `age`, đổi kiểu dữ liệu, hoặc bỏ một field cũ.

Nếu pipeline, file format, hoặc table layer không chịu được thay đổi này, hệ thống sẽ gãy ngay khi gặp dữ liệu mới. Đây là bài toán **schema drift** rất phổ biến trong data engineering.

## 💡 Giải pháp & Tư duy

Thay vì cố ép upstream không bao giờ đổi schema, hệ thống tốt phải phân biệt được:

- thay đổi nào là compatible
- thay đổi nào là breaking
- thay đổi nào cần migration hoặc versioning rõ ràng

Schema evolution là khả năng cho phép schema thay đổi có kiểm soát mà vẫn giữ pipeline hoạt động ổn định.

## 🔧 Công cụ / Khái niệm ra đời

### Các kiểu compatibility cơ bản

- **Backward compatible**: code mới vẫn đọc được data cũ.
- **Forward compatible**: code cũ vẫn đọc được data mới ở mức chấp nhận được.
- **Full compatible**: hỗ trợ cả hai chiều.

### Những lớp thường tham gia vào schema evolution

- **File format**: Avro, Parquet có metadata/schema tốt hơn CSV.
- **Schema Registry**: kiểm tra compatibility ở message layer.
- **Table format**: Delta Lake, Iceberg, Hudi quản lý schema ở mức bảng.

## 📌 Key Concepts

- **Thêm cột nullable** thường là thay đổi an toàn hơn xóa cột hoặc đổi type.
- **Schema drift** không chỉ là thêm/xóa field, mà còn có thể là đổi ý nghĩa nghiệp vụ của field.
- **CSV/JSON raw** dễ linh hoạt nhưng cũng dễ làm downstream fragile nếu không có governance.
- **Schema enforcement** và **schema evolution** phải đi cùng nhau: vừa phải chặn thay đổi nguy hiểm, vừa phải cho phép thay đổi an toàn.
- **Column mapping / field IDs** trong modern table formats giúp rename an toàn hơn cách dựa vào position đơn thuần.

## 💻 Code Example

```python
# Spark schema merge for Parquet
(df := spark.read
    .option("mergeSchema", "true")
    .parquet("s3://data-lake/users/"))

df.printSchema()
```

```sql
-- Add a new column at table level
ALTER TABLE users ADD COLUMNS (age INT);
```

```json
{
  "type": "record",
  "name": "UserEvent",
  "fields": [
    {"name": "id", "type": "string"},
    {"name": "email", "type": ["null", "string"], "default": null}
  ]
}
```

## 🖼️ Diagram Suggestion

Tìm diagram về chủ đề này với keywords:
- `"schema evolution backward forward compatibility"`
- `"schema registry compatibility modes"`
- `"delta lake schema evolution architecture"`
- Nguồn gợi ý: Confluent docs, Databricks docs, Iceberg docs

## 🔗 Related Notes

- [[file-formats]] — Avro và Parquet là nền tảng quan trọng để xử lý schema tốt hơn CSV thô.
- [[table-formats]] — Delta Lake và Iceberg quản lý schema ở mức bảng thay vì chỉ file đơn lẻ.
- [[data-change-management]] — CDC và event evolution luôn gắn chặt với schema management.
- [[kafka-overview]] — event streaming thường cần Schema Registry để enforce compatibility.

## 🧠 Quiz

**Q1: Schema evolution khác gì schema enforcement?**
<details>
<summary>👁️ Xem đáp án</summary>
Schema enforcement là kiểm tra dữ liệu mới có khớp schema hiện tại không. Schema evolution là cho phép schema thay đổi có kiểm soát khi cần thiết. Một hệ thống tốt cần cả hai.
</details>

**Q2: Vì sao thêm cột nullable thường an toàn hơn đổi type một cột đang có?**
<details>
<summary>👁️ Xem đáp án</summary>
Vì thêm cột nullable ít ảnh hưởng đến dữ liệu cũ. Đổi type có thể làm dữ liệu hiện tại không còn parse được hoặc làm downstream logic bị sai.
</details>

**Q3: Tại sao schema drift nguy hiểm ngay cả khi pipeline vẫn chạy?**
<details>
<summary>👁️ Xem đáp án</summary>
Vì schema có thể thay đổi về mặt ý nghĩa nghiệp vụ. Pipeline vẫn chạy nhưng kết quả có thể sai semantically, gây lỗi âm thầm khó phát hiện hơn crash ngay lập tức.
</details>

---
**Tags:** #data-engineering #storage #schema-evolution #concept #intermediate
