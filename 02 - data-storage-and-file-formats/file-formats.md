# File Formats — Avro, Parquet, ORC

## ❓ Vấn đề

Một file trên storage chỉ là chuỗi bytes. Nếu không có quy ước rõ ràng, engine không biết bytes nào là schema, bytes nào là data, bytes nào là metadata. Khi data engineering scale lên hàng tỷ records, câu hỏi không còn là "lưu được hay không" mà là **lưu sao cho đọc đúng, đọc nhanh, và chịu được thay đổi schema**.

## 💡 Giải pháp & Tư duy

Các file format sinh ra để chuẩn hóa cách tổ chức bytes theo nhu cầu workload khác nhau:

- **row-based**: tối ưu cho write path, streaming, exchange record-by-record
- **columnar**: tối ưu cho analytics vì chỉ đọc đúng cột cần thiết

Tư duy chọn format phải đi từ use case:

- event streaming, message exchange → Avro hợp hơn
- BI, analytics, warehouse scan → Parquet hoặc ORC hợp hơn

## 🔧 Công cụ / Khái niệm ra đời

### 1. Avro

Avro là **row-based** format, rất phổ biến trong Kafka ecosystem và data interchange. Điểm mạnh lớn là schema đi kèm data, hỗ trợ schema evolution tốt.

### 2. Parquet

Parquet là **columnar** format. Data được chia thành row groups, rồi mỗi row group lại tách theo từng column chunk. Query chỉ cần vài cột sẽ đọc ít dữ liệu hơn rất nhiều.

### 3. ORC

ORC cũng là **columnar** format, mạnh trong hệ Hadoop/Hive. Nó có statistics và các cơ chế skipping tốt, phù hợp cho analytics engine cần scan lớn.

## 📌 Key Concepts

- **Row-based vs Columnar**: row-based tốt cho ghi toàn record; columnar tốt cho scan vài cột trên tập dữ liệu lớn.
- **Schema-aware formats** như Avro/Parquet/ORC giúp pipeline ít brittle hơn CSV thuần.
- **Compression hiệu quả hơn trên columnar** vì dữ liệu cùng cột thường có pattern lặp.
- **Predicate pushdown** và data skipping là lý do lớn khiến Parquet/ORC nhanh trong analytics.
- **File format không phải table format**: Parquet lưu file, còn Delta/Iceberg quản lý tập file như một bảng có metadata layer.

## 💻 Code Example

```python
# Write Parquet from Spark
(df
    .write
    .mode("overwrite")
    .parquet("s3://bucket/orders/"))

# Read only needed columns
orders = spark.read.parquet("s3://bucket/orders/")
orders.select("order_id", "amount").show()
```

```python
import fastavro

schema = {
    "type": "record",
    "name": "Order",
    "fields": [
        {"name": "order_id", "type": "int"},
        {"name": "amount", "type": "double"},
        {"name": "status", "type": "string"}
    ]
}

records = [{"order_id": 1, "amount": 99.99, "status": "completed"}]

with open("orders.avro", "wb") as f:
    fastavro.writer(f, schema, records)
```

## 🖼️ Diagram Suggestion

Tìm diagram về chủ đề này với keywords:
- `"avro vs parquet vs orc comparison"`
- `"parquet row group column chunk page diagram"`
- `"avro file structure header schema blocks"`
- Nguồn gợi ý: Apache docs, Databricks docs

## 🔗 Related Notes

- [[pages-in-dbms]] — cùng là tư duy chia data thành đơn vị đọc/ghi, dù abstraction khác nhau.
- [[table-formats]] — Delta Lake, Iceberg, Hudi thường quản lý các file Parquet/ORC bên dưới.
- [[schema-evolution]] — file format tự mô tả giúp hệ thống chịu thay đổi schema tốt hơn.
- [[kafka-overview]] — Avro thường xuất hiện trong Kafka với Schema Registry.

## 🧠 Quiz

**Q1: Vì sao Parquet thường nhanh hơn CSV cho analytics?**
<details>
<summary>👁️ Xem đáp án</summary>
Vì Parquet là columnar, engine có thể chỉ đọc đúng các cột cần dùng và tận dụng compression cùng predicate pushdown tốt hơn nhiều so với CSV.
</details>

**Q2: Khi nào Avro hợp hơn Parquet?**
<details>
<summary>👁️ Xem đáp án</summary>
Khi cần serialize/deserialize theo record, write theo kiểu streaming, hoặc trao đổi message qua network và Kafka.
</details>

**Q3: File format khác table format ở điểm nào?**
<details>
<summary>👁️ Xem đáp án</summary>
File format định nghĩa cách tổ chức bytes trong một file. Table format quản lý nhiều file như một bảng hoàn chỉnh với metadata, snapshots, transactions và schema rules.
</details>

---
**Tags:** #data-engineering #storage #file-format #avro #parquet #orc #concept #intermediate
