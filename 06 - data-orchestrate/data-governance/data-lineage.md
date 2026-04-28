## ❓ Vấn đề

Một ngày đẹp trời, cột `doanh_thu_thang` trên Dashboard Tableau bị sai lệch 20%. Giám đốc hỏi Team Data: *"Cột này được tính từ nguồn nào? Nó trải qua bao nhiêu bước biến đổi (transform)? Do cái Job chạy đêm qua bị lỗi hay do ông Backend đổi tên cột ở hệ thống gốc?"*.

Nếu Data Warehouse của bạn có 5,000 bảng và 1,000 cái Jobs chạy trên Airflow, việc tìm ra nguyên nhân bằng cách đọc ngược từng dòng code SQL là mò kim đáy bể (có thể mất hàng tuần). 

## 💡 Giải pháp & Tư duy

Chúng ta cần xây dựng một **Bản đồ dòng chảy dữ liệu (Data Lineage)**. Giống như Google Maps, hệ thống Lineage sẽ vẽ ra trực quan toàn bộ "vòng đời" của một cột dữ liệu:
Nó sinh ra từ bảng `users` trong MySQL -> Được Fivetran hút vào S3 -> Được Spark đổi tên thành `user_account` -> Được dbt join với bảng `orders` tạo thành bảng `fact_sales` -> Cuối cùng hiển thị lên Dashboard.

Nhờ bản đồ này, ta giải quyết được 2 bài toán lớn:
1. **Root Cause Analysis (Tìm nguyên nhân gốc):** Lỗi ở Dashboard -> nhìn bản đồ truy ngược về nguồn xem step nào chết.
2. **Impact Analysis (Phân tích ảnh hưởng):** Team Backend muốn xóa cột `phone`. Nhìn vào bản đồ (truy xuôi) xem nếu xóa cột này thì có bao nhiêu Dashboard bị sập để báo trước cho họ.

## 🔧 Công cụ / Khái niệm ra đời

- **Data Catalog & Lineage UI:** DataHub, Amundsen, Collibra. Các công cụ này quét toàn bộ hệ thống để vẽ ra UI bản đồ.
- **Tiêu chuẩn thu thập:** **OpenLineage**. Giống như HTTP là chuẩn của web, OpenLineage là chuẩn để các tool (Spark, Airflow, Snowflake) "khai báo" cho hệ thống biết chúng vừa làm gì với dữ liệu.
- **dbt Docs:** Công cụ dbt có sẵn tính năng Lineage cực kỳ xịn sò (tạo ra DAG) từ các file SQL model của bạn.

## 📌 Key Concepts

- **Table-level Lineage:** Vẽ bản đồ ở cấp độ bảng (Bảng A tạo ra Bảng B). Dễ làm nhưng thiếu chi tiết.
- **Column-level Lineage:** Vẽ bản đồ ở cấp độ cột (Cột `total` của Bảng B được cộng từ cột `price` và `tax` của Bảng A). Rất khó làm nhưng là "chén thánh" của Data Governance.
- **Data Governance (Quản trị dữ liệu):** Lineage là một phần của Governance, giúp đảm bảo dữ liệu minh bạch, có nguồn gốc rõ ràng và tin cậy được.

## 💻 Code Example

Thay vì viết code để vẽ Lineage, ta thường cấu hình để các Engine tự "phát sóng" metadata của chúng.
Ví dụ: Cấu hình Spark để tự động bắn sự kiện Lineage tới server OpenLineage mỗi khi có một Job Spark chạy xong.

```python
from pyspark.sql import SparkSession

# Khi khởi tạo Spark, ta nhúng cấu hình OpenLineage listener vào.
# Từ giờ, bất kỳ hành động df.write() nào cũng được ghi nhận (Bảng nào được tạo từ file nào)
spark = SparkSession.builder \
    .appName("MyApp") \
    .config("spark.extraListeners", "io.openlineage.spark.agent.OpenLineageSparkListener") \
    .config("spark.openlineage.host", "http://my-openlineage-server:5000") \
    .config("spark.openlineage.namespace", "production_jobs") \
    .getOrCreate()
```

## 🖼️ Diagram Suggestion

Tìm diagram về chủ đề này với keywords:
- `"data lineage column level architecture"`
- `"openlineage airflow spark architecture"`
- `"impact analysis data warehouse dbt"`

## 🔗 Related Notes

- [[apache-airflow]] — Airflow là trung tâm điều phối, nơi thường xuyên bắn các sự kiện Lineage đi nhất.
- [[dbt]] — dbt tự động sinh ra lineage cực đẹp dựa trên câu lệnh `ref()`.

## 🧠 Quiz

**Q1: Sự khác biệt lớn nhất giữa Root Cause Analysis và Impact Analysis khi sử dụng Data Lineage là gì?**

<details>
<summary>👁️ Xem đáp án</summary>

- **Root Cause Analysis (Truy ngược):** Bắt đầu từ điểm Cuối (ví dụ: một Dashboard bị lỗi data) và đi ngược về hệ thống Nguồn để tìm ra nguyên nhân (Job nào tèo, bảng nào thiếu data).
- **Impact Analysis (Truy xuôi):** Bắt đầu từ điểm Đầu (ví dụ: DB nguồn dự định đổi kiểu dữ liệu một cột) và đi xuôi xuống cuối để xem có bao nhiêu Job ETL hoặc Dashboard sẽ bị sập vì sự thay đổi này.

</details>

**Q2: Column-level Lineage tại sao lại khó xây dựng hơn Table-level Lineage rất nhiều?**

<details>
<summary>👁️ Xem đáp án</summary>

Vì Table-level chỉ cần biết Bảng A sinh ra Bảng B. Còn Column-level yêu cầu hệ thống phải "phân tích cú pháp" (parse) và hiểu được logic bên trong câu lệnh SQL cực kỳ phức tạp (chứa các hàm CASE WHEN, Regex, JOIN nhiều điều kiện) để map chính xác cột nguồn vào cột đích.

</details>
