## ❓ Vấn đề

Trong Data Engineering, cấu trúc dữ liệu (Schema) hiếm khi đứng yên. Hôm nay, bảng User có 3 cột: `id`, `name`, `email`. Ngày mai, team Backend quyết định thêm cột `age`, hoặc xóa cột `name`, hoặc đổi kiểu dữ liệu `phone` từ `INT` sang `STRING`. 
Nếu chúng ta đang lưu dữ liệu trong Data Lake dưới dạng hàng triệu file CSV hay JSON sinh ra qua từng ngày, thì code đọc dữ liệu sẽ bị "gãy" (crash) ngay lập tức khi đọc tới file có schema khác với mong đợi. Làm thế nào để duy trì hệ thống chạy ổn định khi cấu trúc dữ liệu liên tục tiến hóa (Schema Drift)?

## 💡 Giải pháp & Tư duy

Thay vì bắt ép các team upstream (Backend) không được đổi cấu trúc, Data Engineer phải thiết kế một hệ thống lưu trữ có khả năng **Tương thích (Compatibility)**.
- **Sử dụng định dạng file tự mô tả (Self-describing formats):** Thay vì dùng CSV (schema ngầm định, rất dễ sai), ta dùng Parquet hoặc Avro. Các format này nhúng thẳng lược đồ (schema) vào trong header của file. File nào tự biết schema của file nấy.
- **Quản lý quy luật thay đổi:** Dùng Schema Registry để kiểm tra xem một sự thay đổi là hợp lệ (có thể merge được) hay gây phá vỡ hệ thống (Breaking Change).
- **Table Formats (Iceberg, Hudi, Delta):** Cung cấp các thao tác `ALTER TABLE ADD COLUMN` ngay trên Data Lake giống hệt hệ quản trị CSDL truyền thống mà không phải viết lại (rewrite) toàn bộ các file data cũ.

## 🔧 Công cụ / Khái niệm ra đời

- **Apache Avro & Confluent Schema Registry:** Avro nổi tiếng trong hệ sinh thái streaming (Kafka). Schema Registry đóng vai trò như "người gác cổng", nếu producer gửi 1 message sai kiểu dữ liệu, nó sẽ bị từ chối ngay.
- **Apache Parquet:** Nổi tiếng trong batch processing. Cho phép "Schema Merging" (gộp chung các cột của file cũ và file mới khi đọc bằng Spark).
- **Apache Iceberg / Delta Lake:** Giải quyết schema evolution triệt để bằng cách gán một ID duy nhất cho mỗi cột (Column Tracking). Đổi tên cột hay đổi vị trí cột không làm mất dữ liệu.

## 📌 Key Concepts

- **Backward Compatibility (Tương thích ngược):** Code MỚI có thể đọc được data CŨ. (Ví dụ: Thêm 1 cột mới có giá trị default. Khi đọc file cũ không có cột đó, nó sẽ tự fill giá trị default).
- **Forward Compatibility (Tương thích xuôi):** Code CŨ có thể đọc được data MỚI. (Ví dụ: Xóa 1 cột. File mới không có cột đó, nhưng code cũ lờ đi không đọc cột đó nữa).
- **Full Compatibility:** Đảm bảo được cả 2 chiều trên.
- **Schema Drift:** Hiện tượng schema thực tế bị trôi lệch, khác với schema được định nghĩa ban đầu trong pipeline.

## 💻 Code Example

Minh họa tư duy Schema Merging trong Spark khi làm việc với file Parquet bị thay đổi schema qua các ngày.

```python
from pyspark.sql import SparkSession

spark = SparkSession.builder.appName("Schema_Evolution").getOrCreate()

# Giả sử ngày 1: schema có (id, name)
# Ngày 2: schema có (id, name, age)
# Nếu bạn đọc bằng CSV thông thường, nó sẽ lỗi mismatch cột.
# Parquet lưu schema trong từng file. Bật option mergeSchema để Spark tự gộp chúng.

df = spark.read \
    .option("mergeSchema", "true") \
    .parquet("s3://data-lake/users/")

# Kết quả là: Những dòng của Ngày 1 sẽ có cột age = NULL.
# Không có dữ liệu nào bị vứt bỏ hay báo lỗi.
df.show()
```

## 🖼️ Diagram Suggestion

Tìm diagram về chủ đề này với keywords:
- `"schema evolution backward vs forward compatibility"`
- `"kafka confluent schema registry architecture"`
- `"apache iceberg hidden partitioning and schema evolution"`

## 🔗 Related Notes

- [[file-formats]] — Hiểu tại sao Parquet và Avro lại quan trọng đối với Schema.
- [[table-formats]] — Tìm hiểu Iceberg xử lý schema ở cấp độ Table thay vì File như thế nào.

## 🧠 Quiz

**Q1: Sự khác biệt cơ bản giữa việc lưu file định dạng CSV và Parquet khi đối mặt với Schema Drift là gì?**

<details>
<summary>👁️ Xem đáp án</summary>

CSV không chứa định nghĩa schema (header chỉ là text). Khi cột bị thay đổi vị trí hoặc thêm bớt, code đọc CSV thường bị lỗi (parse sai cột). Parquet nhúng kèm (embed) schema chính xác vào trong file metadata, nên các engine như Spark có thể phát hiện sự thay đổi và tự động gộp (mergeSchema) một cách an toàn.

</details>

**Q2: Tương thích ngược (Backward Compatibility) trong Schema Evolution nghĩa là gì?**

<details>
<summary>👁️ Xem đáp án</summary>

Nghĩa là Hệ thống hoặc Code được cập nhật **mới** vẫn có khả năng đọc và xử lý các bản ghi Dữ liệu **cũ** đã được lưu trữ từ trước. (Ví dụ: Bạn thêm cột mới vào Database, code truy vấn mới vẫn đọc được những record cũ không có cột đó bằng cách gán giá trị mặc định/NULL).

</details>
