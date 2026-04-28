# dbt Materialization

## ❓ Vấn đề Tool này giải quyết

Dbt sử dụng các file chứa câu lệnh `SELECT` (gọi là Models) để transform data. Nhưng khi deploy xuống Data Warehouse, kết quả của câu lệnh `SELECT` đó phải được lưu trữ dưới hình thức nào? Lưu thành một bảng thật (Table) hay tạo một View ảo? Và với lượng data khổng lồ, làm sao để chỉ cập nhật data mới mà không cần xóa đi tạo lại bảng từ đầu?

## ⚙️ Cách hoạt động

**Materialization** là chiến lược quy định cách dbt biên dịch file `.sql` thành các object thực tế trong database. Dbt cung cấp 4 loại Materialization tích hợp sẵn:
1. `view`: Chạy query lại từ đầu mỗi khi có user truy vấn. (Default)
2. `table`: Xóa (Drop) bảng cũ và tạo (Create) bảng mới với toàn bộ dữ liệu.
3. `incremental`: Bảng thật, nhưng chỉ Insert/Update những dữ liệu mới thay đổi kể từ lần chạy trước.
4. `ephemeral`: Không tạo object thật trong database, mà được nhúng (inject) dưới dạng CTE vào các câu query khác gọi nó.

## 💻 Cú pháp / Code Examples

### 1. View & Table
Sử dụng macro `config` ở đầu file `.sql`:
```sql
{{ config(materialized='table') }}
-- Hoặc 'view' (mặc định nếu không ghi)

SELECT * FROM {{ ref('stg_orders') }} WHERE status = 'delivered'
```

### 2. Incremental
Đây là chiến lược bắt buộc phải nắm trong Data Engineering thực tế để xử lý data lớn.
```sql
{{ config(
    materialized='incremental',
    unique_key='order_id'
) }}

SELECT order_id, status, updated_at
FROM {{ ref('stg_orders') }}

-- is_incremental() là macro của dbt. 
-- Lần đầu chạy, nó = False (tạo bảng + full load). 
-- Các lần sau nó = True (chỉ lấy data mới).
{% if is_incremental() %}
    WHERE updated_at > (SELECT MAX(updated_at) FROM {{ this }})
{% endif %}
```

### 3. Incremental Strategies
Khi chạy Incremental, dbt cung cấp nhiều chiến lược merge khác nhau tùy Data Warehouse:
- **`append`**: Mặc định. Cứ data thỏa mãn điều kiện `is_incremental` thì Insert thẳng vào bảng. Dùng khi event dạng log/immutable.
- **`merge`**: (Yêu cầu có `unique_key`). Chạy lệnh `MERGE INTO`, thực hiện Upsert (có id rồi thì update, chưa có thì insert).
- **`delete+insert`**: (Thay thế `merge` ở một số DW như BigQuery). Xóa các dòng trùng `unique_key` và insert dòng mới vào.

### 4. Ephemeral
```sql
{{ config(materialized='ephemeral') }}
SELECT * FROM {{ ref('stg_orders') }} WHERE amount > 0
```
Dbt không tạo View/Table. Nó lấy nội dung `SELECT` bên trên, bỏ vào một thẻ `WITH` (CTE) ở bất kỳ model nào gọi `{{ ref('tên_model_ephemeral') }}`. Rất tiện để không xả rác database.

## ⚠️ Gotchas & Common Mistakes

- **Full-refresh thủ công:** Khi đổi logic (VD: thêm/bớt cột) trong Incremental Model, lần chạy tiếp theo sẽ bị lỗi Schema Mismatch. Bạn phải chạy thủ công: `dbt run --full-refresh` để ép dbt chạy lại theo kiểu Drop/Create Table từ đầu.
- **Lạm dụng Table:** Nếu model nào cũng để `table`, Data Warehouse sẽ bị treo cứng vì liên tục Drop/Create. Hãy ưu tiên `view` cho Staging, `table` cho các Data Mart được query thường xuyên, và `incremental` cho các Fact table khổng lồ.

## 🔗 Related Notes

- [[dbt-overview]] — Khái niệm Model và DAG của dbt.
- [[merge-into-upsert]] — Chiến lược `merge` trong Incremental chính là sử dụng lệnh SQL MERGE INTO dưới nền.

## 🧠 Quiz

**Q1: Sự khác biệt lớn nhất giữa `view` và `ephemeral` là gì? Cả hai đều không lưu data vật lý?**

<details>
<summary>👁️ Xem đáp án</summary>

Đúng là cả hai không lưu data. Nhưng `view` sẽ tạo ra một object View tồn tại thực sự trong Database, cho phép các BI Tool hoặc user khác query trực tiếp. Còn `ephemeral` thì KHÔNG tồn tại trong DB, nó chỉ tồn tại dưới dạng mã code CTE trong lúc dbt biên dịch SQL.

</details>

---

**Q2: Tại sao chúng ta cần hàm `is_incremental()` trong model?**

<details>
<summary>👁️ Xem đáp án</summary>

Hàm này giúp dbt phân biệt "lần chạy đầu tiên" và "các lần chạy tiếp theo". Lần đầu chạy, bảng chưa có dữ liệu, dbt phải SELECT toàn bộ. Từ lần chạy thứ 2, bảng đã có dữ liệu, hàm `is_incremental()` sẽ trả về True để áp dụng mệnh đề `WHERE updated_at > ...`, giúp dbt chỉ lấy các dòng dữ liệu mới.

</details>

---
**Tags:** #data-engineering #processing #dbt #materialization #concept #intermediate
