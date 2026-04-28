# AWS Glue

## ❓ Vấn đề Tool này giải quyết

Dù AWS EMR đã giúp bạn cài đặt Spark tự động trong 5 phút, nhưng Đội Data vẫn phải đau đầu với các vấn đề quản trị hệ thống (Infrastructure Management):
- Chọn máy `m5.xlarge` hay `r5.2xlarge` thì tốt? Nếu dữ liệu hôm nay bất ngờ to gấp đôi thì có bị Out Of Memory không?
- Phải tự bật cụm EMR lên, đợi 5 phút cho nó khởi động, chạy Job, rồi tự nhớ viết code tắt cụm đi để không mất tiền oan.
- Với các team chỉ có Data Analyst (Không có DevOps/Sysadmin giỏi), việc quản trị một cụm Cluster EMR vẫn là một bức tường kỹ thuật quá lớn.

## 💡 Giải pháp & Tư duy

**AWS Glue** ra đời với tư duy là một công cụ **Serverless Data Integration**.
Chữ "Serverless" ở đây nghĩa là Vô hình hóa máy chủ. AWS Glue giấu toàn bộ dàn máy EC2 đi. Bạn không cần biết máy chủ tên gì, RAM bao nhiêu. 
Bạn CHỈ CẦN đưa cho Glue một đoạn code PySpark và nói: "Tôi cần xử lý cái đống dữ liệu này với lực đẩy là 10 DPUs (Đơn vị tính toán của Glue)". Glue sẽ tự động phân bổ máy tính ngầm ở phía sau, xử lý code của bạn, tính tiền theo SỐ GIÂY (Seconds) máy chạy, và tự động biến mất khi hoàn thành.

Không khởi động cụm. Không quản trị mạng. Không lo tắt máy.

## ⚙️ Cách hoạt động (cơ chế cốt lõi)

AWS Glue không chỉ có tính toán (ETL), nó là một hệ sinh thái trọn gói gồm 3 trụ cột:

### 1. Glue Data Catalog (Siêu từ điển)
Đây là tính năng giá trị nhất của Glue. Nó là một **Hive Metastore**.
Trong Data Lake (S3), dữ liệu chỉ là các file `.csv` hay `.parquet` vô hồn. Cỗ máy Athena/Trino không thể biết cột nào là chữ, cột nào là số. 
Glue Data Catalog đóng vai trò là "Sổ bìa đen", nó ghi chú lại: "Tại đường dẫn `s3://bucket/orders`, có một Bảng tên là `Orders`, có 3 cột: ID (int), Name (string), Price (double)". Nhờ cuốn sổ này, các Tool khác có thể viết lệnh SQL Query thẳng vào đống file trên S3.

### 2. Glue Crawlers (Nhện giăng tơ)
Làm sao để sổ bìa đen Data Catalog tự động có dữ liệu? Glue Crawler là một con bot. Bạn chỉ đường dẫn thư mục S3 cho nó. Nó sẽ tự bò vào đó, mở file Parquet lên xem, tự đoán ra Schema (Tên cột, kiểu dữ liệu), và tự động ghi chép vào Data Catalog. Nếu ngày mai file Parquet có thêm 1 cột mới (Schema Evolution), Crawler sẽ tự cập nhật sổ.

### 3. Glue ETL Jobs (Cỗ máy xử lý)
Đây là môi trường chạy Spark Serverless. Glue cung cấp sẵn thư viện `awsglue` (Bọc ngoài PySpark) để tối ưu việc đọc/ghi từ S3 và giải quyết các lỗi out of memory bằng cơ chế *DynamicFrames* (Thay thế cho DataFrames của Spark truyền thống khi xử lý dữ liệu bẩn rác, không rõ schema).

## 💻 Cú pháp / Code Examples

Code PySpark chạy trên Glue Job có một chút khác biệt so với PySpark chuẩn, vì nó sử dụng đối tượng `GlueContext` và `DynamicFrame`:

```python
import sys
from awsglue.transforms import *
from awsglue.utils import getResolvedOptions
from pyspark.context import SparkContext
from awsglue.context import GlueContext

# Khởi tạo Glue Context
sc = SparkContext()
glueContext = GlueContext(sc)
spark = glueContext.spark_session

# Đọc dữ liệu TỪ Glue Data Catalog (Không cần gọi đường dẫn S3, vì Catalog đã ghi nhớ đường dẫn)
datasource0 = glueContext.create_dynamic_frame.from_catalog(
    database = "ecommerce_db", 
    table_name = "raw_orders"
)

# Chuyển Data Type và Map cột
applymapping1 = ApplyMapping.apply(
    frame = datasource0, 
    mappings = [("order_id", "long", "id", "long"), ("price", "double", "revenue", "double")]
)

# Ghi dữ liệu sạch ngược lại S3 dưới định dạng Parquet
glueContext.write_dynamic_frame.from_options(
    frame = applymapping1,
    connection_type = "s3",
    connection_options = {"path": "s3://my-bucket/clean_orders/"},
    format = "parquet"
)
```

## ⚠️ Gotchas & Common Mistakes

- **Thất vọng về tốc độ khởi động (Cold Start):** Với EMR, khi cụm đã bật, Job chạy ngay lập tức. Nhưng Glue là Serverless, mỗi khi Job bắt đầu, AWS cần thời gian (khoảng 30 giây đến 1 phút đối với Glue v3+) để "kéo" tài nguyên từ kho lên. Do đó, Glue KHÔNG PHÙ HỢP cho các Job yêu cầu độ trễ siêu thấp (< 1 phút). Nó sinh ra cho các Batch Job nặng nề.
- **Lock-in thư viện ngầm:** Nếu bạn viết code bằng `DynamicFrame` của Glue, bạn bị khóa chặt vào hệ sinh thái AWS. Bạn không thể copy đoạn code đó đem sang Google Cloud hay máy tính cá nhân để chạy. Best practice: Trong Glue Job, bạn hoàn toàn có quyền viết code bằng `DataFrame` thuần túy của PySpark chuẩn để giữ sự tự do, trừ khi gặp dữ liệu quá lộn xộn mới phải dùng `DynamicFrame`.
- **Crawler tạo ra một đống bảng rác:** Nếu cấu hình Crawler sai trên S3 có cấu trúc thư mục lộn xộn, Crawler sẽ tạo ra 100 bảng rác trong Catalog thay vì 1 bảng có các Partition gom nhóm.

## 🔗 Related Notes

- [[aws-emr]] — Nếu team bạn có kỹ sư xịn và muốn vắt kiệt tối đa sức mạnh phần cứng (Tuning), EMR luôn luôn rẻ hơn và mạnh hơn Glue. Glue chỉ rẻ hơn ở khía cạnh "Chi phí vận hành của con người".
- [[flink-overview]] — Trái ngược với Spark (Batch), Flink là Streaming. AWS Kinesis Analytics là phiên bản "Glue" của Flink.
- [[schema-evolution]] — Crawler của Glue đóng vai trò cực lớn trong việc tự động detect Schema Evolution.

## 🧠 Quiz

**Q1: Sự khác biệt lớn nhất giữa `DynamicFrame` của AWS Glue và `DataFrame` truyền thống của Apache Spark là gì?**

<details>
<summary>👁️ Xem đáp án</summary>

- **Spark DataFrame** yêu cầu dữ liệu phải tuân thủ nghiêm ngặt một Schema (Lược đồ) cứng ngắc. Trong một cột `ID`, nếu có 99 dòng là kiểu số nguyên (Integer) và 1 dòng bị lỗi chứa chữ ("ABC"), Spark DataFrame sẽ nổ Exception và sập chương trình.
- **Glue DynamicFrame** được sinh ra để đối phó với dữ liệu rác (Messy Data). Nó không ép Schema lúc đọc. Nó đọc từng dòng một cách độc lập (Mỗi dòng tự mang schema của mình). Cột `ID` có thể chứa cả số và chữ lẫn lộn mà không báo lỗi, và bạn có thể dùng hàm `ResolveChoice` để xử lý xung đột này sau.

</details>

---

**Q2: Tại sao Amazon Athena hay Trino lại bắt buộc phải cần AWS Glue Data Catalog mới có thể truy vấn được dữ liệu trên Amazon S3?**

<details>
<summary>👁️ Xem đáp án</summary>

Vì Amazon S3 chỉ là Object Storage (Nơi lưu các cục file vật lý). Cỗ máy tính toán như Athena khi nhận được câu SQL `SELECT * FROM orders` nó sẽ ngơ ngác: Bảng `orders` nằm ở file nào trên S3? Định dạng file là CSV hay Parquet?
Glue Data Catalog đóng vai trò là "Sổ hộ khẩu" (Metastore). Athena sẽ chạy vào hỏi Glue Data Catalog: Bảng `orders` ở đâu? Data Catalog trả lời: "Nó nằm ở thư mục `s3://bucket/orders`, file định dạng Parquet". Có thông tin đó, Athena mới bò đến S3 để đọc file và tính toán được.

</details>

---
**Tags:** #data-engineering #cloud #aws #glue #serverless #spark #tool #intermediate
