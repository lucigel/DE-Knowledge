# dbt Materialization

## ❓ Vấn đề Tool này giải quyết

Một dbt model thường chỉ là câu `SELECT`, nhưng khi deploy vào warehouse thì câu hỏi thực tế là: kết quả đó sẽ được lưu dưới dạng gì?

- `view` để luôn đọc logic mới nhất?
- `table` để query nhanh hơn?
- `incremental` để tránh rebuild toàn bộ dữ liệu lớn?
- `ephemeral` để không tạo object vật lý?

Nếu chọn materialization sai, bạn có thể làm query chậm, chi phí tăng, hoặc pipeline khó maintain.

## ⚙️ Cách hoạt động (cơ chế cốt lõi)

Materialization là chiến lược dbt dùng để compile model SQL thành object thực tế trong hệ thống đích.

### 1. `view`

Model được materialize thành view. Mỗi lần query view, engine sẽ evaluate logic phía sau.

Phù hợp khi:
- logic nhẹ
- cần luôn thấy dữ liệu mới nhất
- muốn tiết kiệm storage

### 2. `table`

Model được build thành bảng vật lý. Query downstream nhanh hơn vì không phải tính lại toàn bộ logic mỗi lần đọc.

Phù hợp khi:
- logic nặng
- model được dùng nhiều lần
- chấp nhận trả chi phí build trước để đọc nhanh hơn sau

### 3. `incremental`

Chỉ load phần dữ liệu mới hoặc thay đổi, thay vì rebuild toàn bộ bảng mỗi lần chạy.

Phù hợp khi:
- bảng lớn
- dữ liệu tăng dần theo thời gian
- có `unique_key` hoặc incremental predicate hợp lý

### 4. `ephemeral`

Không tạo object vật lý trong database. dbt sẽ inline SQL của model này vào model downstream dưới dạng CTE.

Phù hợp khi:
- logic chỉ là bước trung gian nhỏ
- không muốn sinh quá nhiều view/table rác

## 💻 Cú pháp / Code Examples

```sql
{{ config(materialized='view') }}

SELECT *
FROM {{ ref('stg_orders') }}
```

```sql
{{ config(materialized='table') }}

SELECT *
FROM {{ ref('stg_orders') }}
WHERE status = 'delivered'
```

```sql
{{ config(
    materialized='incremental',
    unique_key='order_id'
) }}

SELECT order_id, status, updated_at
FROM {{ ref('stg_orders') }}

{% if is_incremental() %}
WHERE updated_at > (SELECT MAX(updated_at) FROM {{ this }})
{% endif %}
```

```sql
{{ config(materialized='ephemeral') }}

SELECT *
FROM {{ ref('stg_orders') }}
WHERE amount > 0
```

## ⚠️ Gotchas & Common Mistakes

- **Lạm dụng `table`**: model nào cũng thành table sẽ làm build nặng và tốn storage.
- **Incremental sai predicate**: dễ bỏ sót dữ liệu hoặc duplicate nếu logic incremental không đúng.
- **Quên `full-refresh` khi schema thay đổi mạnh**: incremental model có thể fail hoặc tạo kết quả lệch.
- **Dùng `ephemeral` cho logic quá lớn**: SQL downstream sẽ phình rất to và khó debug.
- **Chọn materialization theo thói quen thay vì workload**: đây là lỗi phổ biến nhất.

## 🖼️ Diagram Suggestion

Tìm diagram về chủ đề này với keywords:
- `"dbt materialization view table incremental ephemeral"`
- `"dbt incremental model strategy"`
- `"dbt view vs table tradeoff"`
- Nguồn gợi ý: dbt docs, dbt Labs blog

## 🔗 Related Notes

- [[dbt-overview]] — nền tảng để hiểu model, DAG, source và test trong dbt.
- [[etl-pipelines]] — incremental models rất quan trọng trong ELT ở quy mô lớn.
- [[merge-into-upsert]] — nhiều incremental strategies dựa trên `MERGE` ở warehouse/lakehouse.
- [[data-validation]] — materialization ảnh hưởng tới cách test và publish data.

## 🧠 Quiz

**Q1: Khi nào `view` hợp hơn `table`?**
<details>
<summary>👁️ Xem đáp án</summary>
Khi logic còn nhẹ, cần dữ liệu luôn mới, và không muốn tốn storage cho bảng vật lý.
</details>

**Q2: Vì sao `incremental` quan trọng trong data engineering thực tế?**
<details>
<summary>👁️ Xem đáp án</summary>
Vì nhiều fact tables rất lớn. Rebuild toàn bộ mỗi lần chạy vừa chậm vừa tốn tiền. Incremental giúp chỉ xử lý phần dữ liệu mới hoặc changed data.
</details>

**Q3: `ephemeral` khác `view` ở điểm nào?**
<details>
<summary>👁️ Xem đáp án</summary>
`view` tạo object thật trong database, còn `ephemeral` không tạo object vật lý mà chỉ được inline vào SQL downstream như một CTE.
</details>

---
**Tags:** #data-engineering #dbt #materialization #elt #tool #intermediate
