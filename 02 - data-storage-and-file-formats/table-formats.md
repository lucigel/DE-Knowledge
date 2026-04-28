# Table Formats — Hive, Delta Lake, Iceberg, Hudi

## ❓ Vấn đề

Khi data lake chỉ là tập file Parquet/ORC nằm trên S3 hoặc HDFS, việc quản lý bảng ở quy mô lớn gặp rất nhiều vấn đề:

- khó biết file nào đang là version hợp lệ
- update/upsert rất khó
- schema thay đổi dễ làm pipeline gãy
- list file trên object storage rất chậm khi số lượng file quá lớn
- không có transaction semantics mạnh như database

Nói cách khác: file format thôi là chưa đủ để biến data lake thành một hệ thống phân tích đáng tin cậy.

## 💡 Giải pháp & Tư duy

Table format thêm một **metadata layer** phía trên các file dữ liệu. Data vẫn nằm ở Parquet/ORC/Avro, nhưng một lớp metadata mới sẽ quản lý:

- snapshot nào là trạng thái hiện tại của bảng
- file nào còn hợp lệ, file nào đã bị remove
- schema hiện tại là gì
- partition spec là gì
- version nào cần đọc cho time travel

Tư duy quan trọng là: **không query bằng cách list file mù quáng nữa, mà query qua metadata đã được kiểm soát**.

## 🔧 Công cụ / Khái niệm ra đời

### Hive-style tables

Hive là xuất phát điểm phổ biến: metastore giữ schema và partition metadata, còn query engine list file trong thư mục dữ liệu. Cách này đơn giản nhưng bắt đầu yếu khi data scale lớn và thay đổi thường xuyên.

### Delta Lake

Delta Lake dùng transaction log trong thư mục `_delta_log/`. Mỗi commit thêm một version mới mô tả file nào được add/remove và schema tại thời điểm đó.

### Apache Iceberg

Iceberg dùng metadata files, manifest lists và manifest files. Nó rất mạnh ở khả năng tách metadata khỏi physical layout và hỗ trợ partition evolution tốt.

### Apache Hudi

Hudi tập trung mạnh vào ingestion/upsert và incremental processing. Nó phù hợp khi dữ liệu thay đổi liên tục và cần near-real-time table maintenance.

## 📌 Key Concepts

- **ACID trên data lake**: modern table formats mang lại transaction semantics tốt hơn hẳn Hive-style tables.
- **Time travel**: đọc lại snapshot cũ để audit, debug hoặc reproduce pipeline.
- **Schema evolution**: thêm/xóa/đổi một số thành phần schema an toàn hơn.
- **Upsert / MERGE**: rất quan trọng cho CDC và bronze-to-silver processing.
- **Metadata scalability**: đây là điểm phân biệt rất lớn giữa Hive-style tables và Iceberg/Delta/Hudi.

## 💻 Code Example

```python
# Write Delta table
(df.write
   .format("delta")
   .mode("overwrite")
   .save("/data/orders"))

# Read Delta table
orders = spark.read.format("delta").load("/data/orders")
```

```sql
-- Time travel in Delta Lake
SELECT * FROM orders VERSION AS OF 5;

-- Add a new column
ALTER TABLE orders ADD COLUMNS (discount DOUBLE);
```

```sql
-- Typical merge pattern
MERGE INTO target_orders AS t
USING incoming_orders AS s
ON t.order_id = s.order_id
WHEN MATCHED THEN UPDATE SET *
WHEN NOT MATCHED THEN INSERT *;
```

## 🖼️ Diagram Suggestion

Tìm diagram về chủ đề này với keywords:
- `"hive vs delta lake vs iceberg comparison"`
- `"delta lake transaction log architecture"`
- `"apache iceberg metadata manifest diagram"`
- Nguồn gợi ý: Databricks docs, Iceberg spec, Hudi docs

## 🔗 Related Notes

- [[file-formats]] — table format được xây trên các file format bên dưới.
- [[schema-evolution]] — schema evolution là capability quan trọng của modern table formats.
- [[partitioning-strategy]] — table format quản lý partition thông minh hơn Hive-style layout thuần.
- [[data-change-management]] — CDC sink thường cần MERGE/upsert trên Delta hoặc Iceberg.

## 🧠 Quiz

**Q1: Vì sao chỉ có Parquet thôi vẫn chưa đủ để xây data lake đáng tin cậy?**
<details>
<summary>👁️ Xem đáp án</summary>
Vì Parquet chỉ giải quyết cách lưu một file. Nó không quản lý transaction, snapshot, danh sách file hợp lệ, time travel hay upsert semantics cho cả một bảng.
</details>

**Q2: Lợi ích lớn nhất của metadata layer trong table format là gì?**
<details>
<summary>👁️ Xem đáp án</summary>
Nó cho phép query engine biết chính xác trạng thái hợp lệ của bảng mà không phải list và đoán trạng thái từ toàn bộ file trên object storage.
</details>

**Q3: Vì sao table format đặc biệt quan trọng cho CDC?**
<details>
<summary>👁️ Xem đáp án</summary>
Vì CDC cần update/upsert/delete logic ở mức bảng, không chỉ append file mới. Delta/Iceberg/Hudi hỗ trợ metadata và semantics phù hợp cho các thao tác đó.
</details>

---
**Tags:** #data-engineering #storage #table-format #delta-lake #iceberg #hudi #concept #intermediate
