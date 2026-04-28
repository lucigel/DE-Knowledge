# File Formats — Avro, Parquet, ORC

## ❓ Vấn đề

Khi mở một file bất kỳ, nó chỉ là một chuỗi bytes. Không có quy tắc nào để đọc chuỗi bytes đó — **file format chính là quy tắc để đọc bytes theo quy luật có ý nghĩa.**

Trong data engineering, câu hỏi cốt lõi là: lưu hàng tỷ records dưới format nào để **đọc nhanh nhất** cho use case cụ thể?

- Nếu cần **ghi nhanh, streaming** (Kafka, Flink): đọc/ghi toàn bộ record → cần row-based format
- Nếu cần **analytics** (query chỉ vài cột trên bảng triệu dòng): chỉ đọc cột cần → cần columnar format

## 💡 Giải pháp & Tư duy

Hai triết lý lưu trữ:

**Row-based (Avro):** Lưu từng hàng liên tiếp. Ghi 1 record = 1 lần write liên tục → nhanh cho streaming. Nhưng query `SELECT col_A` phải đọc toàn bộ hàng rồi mới lọc cột.

**Columnar (Parquet, ORC):** Lưu từng cột liên tiếp. Query `SELECT col_A` chỉ đọc đúng cột A → I/O giảm hàng chục lần. Nén tốt hơn vì data cùng cột có pattern tương tự. Nhưng ghi chậm hơn vì phải tách row ra nhiều cột.

```
Row-based (Avro):                Columnar (Parquet):

row1: [id=1, name=An, sal=10]   col id:   [1, 2, 3, 4]
row2: [id=2, name=Bình,sal=12]  col name: [An, Bình, Chi, Dũng]
row3: [id=3, name=Chi, sal=9]   col sal:  [10, 12, 9, 15]

→ Read 1 row = 1 disk read       → Read 1 column = 1 disk read
→ Good for write/stream          → Good for analytics
```

## 🔧 Công cụ / Khái niệm ra đời

### 1. Avro — Row-based, schema kèm theo

Được thiết kế bởi Hadoop cho **streaming write**. Schema lưu kèm trong file dưới dạng JSON.

**Cấu trúc file Avro:**
- **Header:** Magic bytes (`Obj1`) + Metadata (chứa `avro.schema` và `avro.codec`) + Sync marker (16 bytes ngẫu nhiên)
- **Data Blocks:** Mỗi block = count + size + serialized rows + sync marker

**Sync marker** giải quyết bài toán đọc song song: worker scan byte-by-byte tìm chuỗi 16 bytes → khớp = đầu block mới. Không cần quay lại đọc Header → streaming-friendly.

**Tại sao không lưu offset vào Header?** Vì Avro thiết kế cho streaming write — tại thời điểm ghi, chưa biết sẽ có bao nhiêu block. Nếu crash giữa chừng, sync marker đảm bảo các block trước vẫn đọc được.

### 2. Parquet — Columnar, footer ở cuối

Cấu trúc 3 tầng:
- **Row Group (~128MB):** chia data thành từng cục hàng ngang, đọc song song được
- **Column Chunk:** trong mỗi row group, dữ liệu tách ra theo cột, nằm liền nhau trên disk
- **Page (~1MB):** đơn vị nhỏ nhất để đọc và nén

**Footer ở cuối file** chứa toàn bộ metadata: schema, offset từng row group, statistics (min/max). Reader đọc 8 bytes cuối → lấy footer_length → seek ngược → biết chính xác cần đọc ở đâu trước khi đọc 1 byte data.

### 3. ORC — Columnar, built-in index

Tương tự Parquet nhưng tối ưu cho **Hive/Hadoop**. Khác biệt:
- **Index nằm trong từng Stripe** (không phải footer) → đọc đến Stripe nào có index luôn
- **Bloom filter tích hợp sẵn:** trả lời "chắc chắn không có" hoặc "có thể có" → skip toàn bộ Stripe không liên quan
- **Postscript** ở cuối cùng, **không bao giờ bị nén** — vì reader cần đọc nó trước để biết dùng codec gì giải nén Footer (chicken-and-egg problem)

## 📌 Key Concepts

- **Avro schema evolution:** thêm/xóa cột mà không phá vỡ file cũ. Schema cũ và mới được reconcile tự động. Rất quan trọng cho streaming pipelines thay đổi liên tục.
- **Parquet predicate pushdown:** filter được áp dụng tại tầng storage dựa trên row group statistics (min/max). Query `WHERE year = 2024` → skip toàn bộ row groups có max(year) < 2024.
- **ORC Bloom filter:** cho phép skip Stripe khi tìm exact value. Query `WHERE name = 'X'` → kiểm tra bloom filter trước khi đọc data.
- **Encoding schemes:** Parquet dùng dictionary encoding (giá trị lặp encode 1 lần), run-length encoding, delta encoding → giảm size đáng kể.
- **Compression codecs:** Snappy (nhanh, nén vừa), Gzip/Zlib (chậm, nén tốt), LZ4 (rất nhanh, nén vừa), Zstandard (cân bằng tốt nhất).

## 💻 Code Example

### Đọc/ghi Parquet với PySpark

```python
# Write DataFrame to Parquet (columnar, compressed)
df = spark.read.csv("raw_data.csv", header=True, inferSchema=True)
df.write.parquet("s3://bucket/data/orders.parquet", mode="overwrite")

# Read specific columns only — Spark reads only those column chunks
df = spark.read.parquet("s3://bucket/data/orders.parquet")
df.select("order_id", "amount") \
  .filter(df.year == 2024) \
  .show()
# Spark reads only 2 column chunks + skips row groups where max(year) < 2024
```

### Đọc/ghi Avro với Python

```python
import fastavro

# Define Avro schema
schema = {
    "type": "record",
    "name": "Order",
    "fields": [
        {"name": "order_id", "type": "int"},
        {"name": "amount", "type": "double"},
        {"name": "status", "type": "string"}
    ]
}

# Write Avro file — streaming append
records = [{"order_id": 1, "amount": 99.99, "status": "completed"}]
with open("orders.avro", "wb") as f:
    fastavro.writer(f, schema, records, codec="snappy")

# Read Avro file
with open("orders.avro", "rb") as f:
    for record in fastavro.reader(f):
        print(record)  # {'order_id': 1, 'amount': 99.99, 'status': 'completed'}
```

## Summary

|                  | Avro             | Parquet          | ORC                        |
| ---------------- | ---------------- | ---------------- | -------------------------- |
| Lưu trữ          | Row-based        | Columnar         | Columnar                   |
| Metadata         | Header (đầu)     | Footer (cuối)    | Footer + Postscript (cuối) |
| Index/statistics | Không có         | Footer           | Trong từng Stripe          |
| Bloom filter     | Không            | Có (optional)    | Có (mặc định)              |
| Phù hợp          | Streaming write  | Analytics rộng   | Hive/analytics             |
| Read parallel    | Sync marker scan | Offset từ Footer | Offset từ Footer           |

## 🖼️ Diagram Suggestion

Tìm diagram về chủ đề này với keywords:
- `"parquet file format internals row groups column chunks"`
- `"avro file structure header data block sync marker"`
- `"ORC file format stripe index bloom filter"`
- Nguồn gợi ý: Databricks docs, Apache Parquet spec, dbt blog

## 🔗 Related Notes

- [[table-formats]] — Table Format (Delta Lake, Iceberg) được xây dựng **trên** File Format (thường là Parquet)
- [[pages-in-dbms]] — concept "Page" trong Parquet tương tự Page trong DBMS
- [[indexes-and-indexing-strategy]] — ORC có built-in index và Bloom filter ngay trong file
- [[kafka-overview]] — Kafka messages thường serialize bằng Avro

## 🧠 Quiz

**Q1: Tại sao Parquet đặt metadata ở Footer (cuối file) thay vì Header (đầu file)?**

<details>
<summary>👁️ Xem đáp án</summary>

Parquet biết trước sẽ ghi bao nhiêu data (batch write), nên có thể tính statistics sau khi ghi xong rồi đặt Footer ở cuối. Footer chứa schema + offset + stats của mọi row group → reader đọc Footer trước, biết chính xác cần seek đến đâu. Avro không làm được vì streaming write không biết trước khi nào kết thúc.

</details>

---

**Q2: Tại sao Postscript trong ORC không bao giờ được nén?**

<details>
<summary>👁️ Xem đáp án</summary>

Postscript chứa thông tin về codec nén (zlib, snappy...) và độ dài Footer. Reader phải đọc Postscript trước để biết dùng thuật toán gì giải nén Footer. Nếu Postscript cũng bị nén → không biết dùng gì để giải nén nó → chicken-and-egg problem.

</details>

---

**Q3: Query `SELECT SUM(revenue) WHERE country='VN'` trên bảng 1 tỷ dòng 50 cột. Parquet cần đọc bao nhiêu cột?**

<details>
<summary>👁️ Xem đáp án</summary>

Chỉ cần đọc 2 cột: `revenue` và `country`. Parquet là columnar → 48 cột còn lại bị bỏ qua hoàn toàn. Thêm vào đó, nếu data được partition theo `country`, Spark chỉ đọc đúng partition `country=VN` (partition pruning). Nếu không partition, row group statistics (min/max) giúp skip row groups không chứa 'VN'.

</details>

---
**Tags:** #data-engineering #storage #file-format #avro #parquet #orc #columnar #concept #intermediate
