## ❓ Vấn đề

Ngày xưa, mô hình tiêu chuẩn để xây dựng Data Warehouse là **ETL** (Extract - Transform - Load). Kỹ sư Data sẽ: (1) Rút data từ nguồn, (2) Đưa vào một server tính toán khổng lồ (ETL Server như Informatica, Talend) để chạy vòng lặp làm sạch, join data, (3) Tải (Load) data đã sạch sẽ vào Data Warehouse để query.

Vấn đề của ETL:
- Máy chủ ETL trở thành "nút thắt cổ chai" (bottleneck). Khi data lên tới hàng TB, cái máy chủ ETL này không gánh nổi.
- Các Data Warehouse hiện đại trên Cloud (Snowflake, BigQuery) có khả năng tính toán sức mạnh ngang ngửa siêu máy tính, nhưng trong mô hình ETL, ta lại để chúng "ngồi chơi xơi nước" (chỉ làm nơi lưu trữ kết quả cuối cùng).

## 💡 Giải pháp & Tư duy

Sự ra đời của Cloud Data Warehouse (tách biệt Compute và Storage) dẫn đến việc thay đổi thứ tự: **ELT** (Extract - Load - Transform).
- **Extract & Load:** Bơm thẳng dữ liệu thô (Raw) vào trong Data Warehouse bằng các tool đơn giản, ngốc nghếch (không cần tính toán thông minh).
- **Transform:** Dữ liệu lúc này đã nằm sẵn trong Data Warehouse. Ta dùng chính SQL (sức mạnh compute của Warehouse) để nhào nặn, join, biến đổi dữ liệu thô thành dữ liệu phục vụ phân tích. 

Kỹ thuật này gọi là **Push-down Execution** (Đẩy việc tính toán xuống cho Database tự làm).

## 🔧 Công cụ / Khái niệm ra đời

- **Mô hình ETL:** Thường dùng Apache Spark (xử lý ở giữa) hoặc các tool legacy kéo thả (Informatica, SSIS).
- **Mô hình ELT:** 
  - Phần EL: Fivetran, Airbyte, Stitch (Chỉ biết kéo và đẩy, không transform logic).
  - Phần T: **dbt (data build tool)**. dbt nhận code SQL của bạn, biên dịch và "đẩy" cục SQL đó vào chạy trên Snowflake/BigQuery.

## 📌 Key Concepts

- **Push-down Execution:** Thay vì lấy data từ DB về server của mình bằng Python để xử lý (memory crash), ta gửi một câu lệnh SQL vào DB để nó tự xử lý và chỉ trả về kết quả (tận dụng distributed compute của DB).
- **Decoupling (Tách rời rủi ro):** Trong ELT, quá trình Load dữ liệu thô không phụ thuộc vào business logic (Transform). Nếu logic tính doanh thu thay đổi, ta chỉ sửa phần T và chạy lại trên dữ liệu thô, không cần phải Extract lại từ đầu.
- **Analytics Engineer:** Một vai trò mới sinh ra từ mô hình ELT. Người này dùng dbt và SQL để biến đổi dữ liệu ngay trong Warehouse mà không cần biết viết Java/Scala ETL complex.

## 💻 Code Example

So sánh tư duy Code ETL (Python) và ELT (dbt SQL).

```python
# MÔ HÌNH ETL (Xử lý bằng server trung gian, ví dụ Python Pandas)
# Bất lợi: Server chạy Python phải kéo toàn bộ data từ database lên RAM của nó.
raw_orders = pd.read_sql("SELECT * FROM raw.orders", engine)
raw_customers = pd.read_sql("SELECT * FROM raw.customers", engine)

# Server này hì hục Join data bằng CPU/RAM của nó
joined_df = raw_orders.merge(raw_customers, on='customer_id')
cleaned_df = joined_df[joined_df['amount'] > 0]

# Ghi lại kết quả vào Warehouse
cleaned_df.to_sql("analytics.fact_orders", engine)
```

```sql
-- MÔ HÌNH ELT (Viết bằng dbt)
-- Lợi thế: Câu SQL này được gửi nguyên xi vào BigQuery/Snowflake.
-- Hệ thống Cloud với hàng nghìn nodes sẽ tự chia nhau xử lý lệnh JOIN này trong vài giây.

{{ config(materialized='table') }}

WITH raw_orders AS (
    SELECT * FROM {{ source('raw_data', 'orders') }}
),
raw_customers AS (
    SELECT * FROM {{ source('raw_data', 'customers') }}
)

SELECT 
    o.order_id,
    c.customer_name,
    o.amount
FROM raw_orders o
JOIN raw_customers c ON o.customer_id = c.customer_id
WHERE o.amount > 0
```

## 🖼️ Diagram Suggestion

Tìm diagram về chủ đề này với keywords:
- `"etl vs elt architecture comparison"`
- `"dbt elt data build tool workflow"`
- `"pushdown execution data warehouse"`

## 🔗 Related Notes

- [[dbt]] — Công cụ đại diện cho chữ T trong ELT.
- [[multi-source-integration]] — Tư duy đẩy raw data vào Staging chính là phần EL.

## 🧠 Quiz

**Q1: Tại sao mô hình ELT lại ngày càng phổ biến hơn so với ETL truyền thống?**

<details>
<summary>👁️ Xem đáp án</summary>

Vì sự ra đời của Cloud Data Warehouse (như BigQuery, Snowflake) có khả năng tính toán khổng lồ và rẻ. Việc đẩy thẳng data thô vào Warehouse (EL) và dùng chính nó để Transform (T) giúp pipeline đơn giản hơn, tận dụng được tính năng Push-down execution, và kỹ sư Data chỉ cần dùng SQL thay vì phải viết code Java/Python phức tạp trên server ETL riêng.

</details>

**Q2: Thuật ngữ "Push-down Execution" nghĩa là gì?**

<details>
<summary>👁️ Xem đáp án</summary>

Là kỹ thuật thay vì kéo dữ liệu từ Database ra ngoài xử lý ở một máy chủ ứng dụng (Application Layer), chúng ta "đẩy" (push down) luôn câu lệnh xử lý (SQL) xuống cho chính Engine của Database thực thi. Nó giúp tiết kiệm băng thông network mạng và tránh sập RAM server ứng dụng.

</details>
