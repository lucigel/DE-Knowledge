# dbt — Overview

## ❓ Vấn đề Tool này giải quyết

Trước đây, quá trình Transformation trong ELT thường được viết bằng stored procedures phức tạp, các file SQL rời rạc, hoặc Python scripts thủ công. Việc này gây ra vô số vấn đề:
- Không quản lý được dependencies (bảng A cần chạy trước bảng B).
- Khó version control và tái sử dụng code.
- Không có môi trường dev/staging tách biệt với production.
- Không có cơ chế kiểm thử (testing) dữ liệu tự động.
- Không có document chuẩn hóa.

## 💡 Giải pháp & Tư duy

**dbt (data build tool)** định nghĩa lại việc Transformation bằng cách áp dụng **Software Engineering best practices** vào phân tích dữ liệu:
- Mọi thứ đều là file `.sql` đơn giản (chứa câu `SELECT`). dbt sẽ tự compile thành CREATE TABLE/VIEW.
- Sử dụng hàm `ref()` để dbt tự động sinh ra DAG (Directed Acyclic Graph) và chạy theo đúng thứ tự dependencies.
- Tích hợp Git để version control.
- Cung cấp tính năng Testing tự động cho dữ liệu.
- Hỗ trợ Jinja template cho phép viết macro và logic động trong SQL.

## 🔧 Công cụ / Khái niệm ra đời

**Model:** Đơn vị cơ bản của dbt. Một model là một file `.sql` chứa 1 câu lệnh `SELECT`. dbt sử dụng câu lệnh này để tạo ra View hoặc Table tương ứng trong Data Warehouse.

**Dependency Graph (DAG):** Bằng việc sử dụng biến `{{ ref('model_name') }}`, dbt hiểu model nào phụ thuộc model nào, tạo thành một DAG để chạy đúng trình tự (hoặc chạy song song nếu không phụ thuộc).

**Sources:** Nguồn dữ liệu thô. Thay vì hardcode tên bảng, dbt dùng biến `{{ source('schema', 'table') }}` để linh hoạt đổi môi trường (dev, prod) và kiểm tra độ trễ (freshness) của dữ liệu thô.

**Tests:** Test trên data. dbt hỗ trợ test có sẵn (unique, not_null, accepted_values, relationships) hoặc custom test viết bằng SQL. Nếu query test trả về bất kỳ kết quả nào → Test fail.

**Snapshots:** Cơ chế tự động capture Slowly Changing Dimensions (SCD Type 2). Tự động theo dõi các dòng bị thay đổi và ghi nhận qua các cột `dbt_valid_from`, `dbt_valid_to`.

## 💻 Code Example

### 1. Model & Reference (`ref()`)

File staging (chỉ làm sạch data): `models/staging/stg_orders.sql`
```sql
SELECT
    id          AS order_id,
    customer_id,
    status,
    amount      AS order_amount
FROM {{ source('raw_schema', 'orders') }}
WHERE status != 'cancelled'
```

File Data Mart (nối các bảng đã làm sạch): `models/marts/fct_orders.sql`
```sql
SELECT
    o.order_id,
    o.order_amount,
    c.customer_name
FROM {{ ref('stg_orders') }} o
JOIN {{ ref('stg_customers') }} c
    ON o.customer_id = c.customer_id
```

### 2. Testing dữ liệu

`models/schema.yml`
```yaml
version: 2
models:
  - name: stg_orders
    columns:
      - name: order_id
        tests:
          - unique
          - not_null
      - name: status
        tests:
          - accepted_values:
              values: ['pending', 'shipped', 'delivered']
```
Chạy `dbt test` sẽ tự động generate SQL query kiểm tra các điều kiện trên.

## 🖼️ Diagram Suggestion

Tìm diagram về chủ đề này với keywords:
- `"dbt dag directed acyclic graph architecture"`
- `"dbt model structure staging intermediate marts"`
- Nguồn gợi ý: dbt Labs documentation.

## 🔗 Related Notes

- [[dbt-materialization]] — Cách dbt cấu hình Model SQL thành Table/View/Incremental.
- [[sql-fundamentals]] — Dbt viết 100% bằng SQL. Nắm vững SQL là bắt buộc.
- [[advanced-sql-technique]] — CTE là kỹ thuật không thể thiếu khi viết dbt model.

## 🧠 Quiz

**Q1: Sự khác nhau cơ bản giữa `source()` và `ref()` trong dbt?**

<details>
<summary>👁️ Xem đáp án</summary>

`source()` dùng để tham chiếu đến dữ liệu thô bên ngoài (chưa qua dbt xử lý). `ref()` dùng để tham chiếu đến các models khác do dbt tạo ra. `ref()` giúp dbt tự động theo dõi và xếp lịch chạy theo trình tự (DAG).

</details>

---

**Q2: Điều gì xảy ra nếu bạn có logic SELECT phức tạp nhưng không dùng chức năng `ref`?**

<details>
<summary>👁️ Xem đáp án</summary>

Nếu bạn hardcode thẳng tên bảng (VD: `FROM stg_orders`) thay vì dùng `{{ ref('stg_orders') }}`, dbt sẽ không nhận diện được dependency. Kết quả là dbt có thể chạy sai thứ tự (chạy bảng nối trước khi bảng staging chạy xong), làm hư pipeline.

</details>

---
**Tags:** #data-engineering #processing #dbt #transformation #concept #intermediate
