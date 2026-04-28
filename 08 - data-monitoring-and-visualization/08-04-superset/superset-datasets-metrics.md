# Superset Datasets & Metrics

## ❓ Vấn đề Tool này giải quyết

Nếu cung cấp quyền truy cập bảng dữ liệu thô (Physical Tables) cho đội Business Analyst (BA) để họ tự vẽ biểu đồ, thảm họa sẽ xảy ra.
- BA 1 viết SQL đếm số khách hàng bằng cách `COUNT(user_id)`. BA 2 lại đếm bằng cách `COUNT(DISTINCT email)`. Cuối tháng sếp xem 2 báo cáo ra 2 con số khác nhau và nổi điên.
- BA 3 vô tình viết một câu SQL `JOIN` thiếu điều kiện, làm Cartesian Product (nhân bản dữ liệu lên hàng tỷ dòng), khiến Data Warehouse bị sập nguồn (OOM).

Superset giải quyết bài toán này bằng **Tầng ngữ nghĩa (Semantic Layer)** — bao gồm **Datasets** và **Metrics**, giúp định nghĩa lại một "Nguồn chân lý duy nhất" (Single Source of Truth) cho toàn công ty.

## ⚙️ Cách hoạt động (cơ chế cốt lõi)

### 1. Physical Dataset vs Virtual Dataset

Lớp Dataset là bức tường bảo vệ giữa Superset và Database. Có 2 cách tạo Dataset:
- **Physical Dataset:** Trỏ thẳng trực tiếp 1-1 vào một Table/View đã có sẵn trong Data Warehouse (Do dbt sinh ra). Đây là cách an toàn và chuẩn mực nhất.
- **Virtual Dataset:** Data Engineer sẽ viết và lưu một câu truy vấn SQL phức tạp (VD: JOIN bảng `Orders` với bảng `Customers`) NGAY BÊN TRONG Superset. Khi BA kéo thả biểu đồ, Superset sẽ dùng câu SQL đó làm Sub-query (`SELECT * FROM (câu_sql_của_bạn)`) để tính toán. Dùng khi bạn lười không muốn nhờ team DE tạo bảng mới trên Database.

### 2. Metrics & Calculated Columns

Thay vì để BA tự gõ lệnh tính toán, Data Engineer/Lead Data Analyst sẽ định nghĩa CÔNG THỨC TOÁN HỌC một lần duy nhất tại Dataset.
- **Metrics (Chỉ số đo lường):** Các hàm tổng hợp (`SUM`, `AVG`, `COUNT`). VD: Bạn tạo Metric tên là `total_revenue` với công thức `SUM(order_amount)`. Từ nay về sau BA chỉ việc gắp chữ `total_revenue` thả vào biểu đồ, đảm bảo 100% ra đúng một con số giống nhau trên toàn công ty.
- **Calculated Columns (Cột suy diễn):** VD: Bảng chỉ có cột `amount`. Bạn tạo cột mới tên `size` = `CASE WHEN amount < 500 THEN 'Small' ELSE 'Big' END`. BA có thể nhóm (GROUP BY) theo cột `size` này.

### 3. Row Level Security (RLS) - Bảo mật cấp dòng

Làm sao để một Dashboard gửi cho 2 Giám đốc miền Bắc và Nam xem, nhưng ông miền Bắc chỉ nhìn thấy biểu đồ dữ liệu miền Bắc, ông miền Nam chỉ nhìn thấy dữ liệu miền Nam?
Superset có tính năng **RLS**. Nó tự động âm thầm nhét đuôi `WHERE region = 'current_user_region'` vào tất cả các câu SQL do Superset sinh ra, dựa trên tài khoản của người đang xem biểu đồ. Đảm bảo an toàn dữ liệu tuyệt đối mà không cần tạo 2 Dashboard riêng biệt.

## 💻 Cú pháp / Code Examples

### SQL Lab (IDE viết SQL trong Superset)

Superset có một công cụ đi kèm tên là SQL Lab. Thay vì phải dùng DBeaver hay DataGrip, bạn có thể gõ SQL trực tiếp vào Superset để khám phá dữ liệu.

```sql
-- Dùng SQL Lab để test dữ liệu trước khi tạo Virtual Dataset
SELECT 
  DATE_TRUNC('month', created_at) AS month,
  category,
  SUM(price * quantity) AS revenue
FROM analytics.fct_sales
WHERE status = 'SUCCESS'
GROUP BY 1, 2;
```

Sau khi chạy xong đoạn code trên trong SQL Lab, bạn bấm nút **Explore**, Superset sẽ lập tức ghim đoạn code này thành một **Virtual Dataset** và đẩy bạn sang màn hình vẽ biểu đồ. Cực kỳ tiện lợi.

## ⚠️ Gotchas & Common Mistakes

- **Lạm dụng Virtual Dataset:** Nếu bạn nhét một câu SQL dài 500 dòng (JOIN 10 bảng) làm Virtual Dataset trong Superset. Mỗi lần người dùng click lọc biểu đồ, Superset sẽ bắt Database biên dịch và tính toán lại toàn bộ 500 dòng SQL đó từ số 0. Rất chậm và tốn tài nguyên. Best practice là: Đẩy logic 500 dòng đó sang `dbt`, để `dbt` chạy định kỳ mỗi đêm và tạo ra một Bảng vật lý (Physical Table), sau đó nối Physical Dataset của Superset vào. Biểu đồ sẽ tải lên trong nháy mắt.
- **Xung đột Metrics với dbt Semantic Layer:** Hiện nay `dbt` cũng có tính năng tạo Metrics (Semantic Layer). Nhiều công ty đang dần chuyển việc định nghĩa công thức `total_revenue` từ Superset trả về lại cho thư mục code của `dbt` quản lý (Version Control), sau đó tự động đồng bộ sang Superset.

## 🔗 Related Notes

- [[superset-overview]] — Hiểu kiến trúc tổng thể của Superset để biết Dataset nằm ở đâu trong chu trình.
- [[dbt-overview]] — Thay vì dùng Virtual Dataset, hãy dùng `dbt` tạo ra bảng vật lý xịn xò.
- [[advanced-sql-technique]] — Khi viết Virtual Dataset hay SQL Lab, kiến thức SQL xịn (như Window Functions) là vũ khí hạng nặng.

## 🧠 Quiz

**Q1: Kỹ sư Data Engineer nói: "Tôi không cần dùng tính năng Row Level Security (RLS) của Superset. Giám đốc Bắc tôi sẽ gửi cái Dashboard có filter = North, Giám đốc Nam tôi gửi cái có filter = South là xong". Cách làm này có lỗi bảo mật gì chết người?**

<details>
<summary>👁️ Xem đáp án</summary>

Giao diện (Dashboard) trong Superset cung cấp các bộ lọc (Filters). Giám đốc Nam khi mở Dashboard "Filter = South" hoàn toàn có thể dùng chuột click vào bộ lọc đó, gõ lại chữ "North" và enter để xem trộm toàn bộ dữ liệu của chi nhánh Bắc.
Với **Row Level Security (RLS)**, điều kiện lọc được Superset ép buộc gài thẳng vào mã SQL ở tầng đáy trước khi gửi xuống Database (`WHERE region = 'South'`). Dù Giám đốc Nam có chỉnh bộ lọc trên giao diện thế nào đi nữa, dữ liệu rớt ra khỏi Database cũng không bao giờ có số liệu miền Bắc. RLS là rào chắn vật lý không thể bị phá vỡ từ giao diện.

</details>

---

**Q2: Chức năng Metrics của Superset được thiết kế để giải quyết vấn đề quản trị nhân sự nào trong team Data?**

<details>
<summary>👁️ Xem đáp án</summary>

Giải quyết vấn đề **Đồng nhất định nghĩa dữ liệu (Single Source of Truth)**. Khi team có nhiều Data Analyst, mỗi người có thể hiểu định nghĩa "Doanh thu" khác nhau (Có trừ đi tiền hoàn trả không? Có tính thuế VAT không?). Việc để từng DA tự viết mã SQL tính doanh thu sẽ dẫn đến các số liệu đá nhau. Bằng cách dùng Metrics, Data Lead sẽ "khóa chặt" công thức chuẩn của công ty thành 1 nút bấm (Metric). Các thành viên sau này chỉ việc click chọn nút đó, không ai có thể làm sai lệch định nghĩa công ty.

</details>

---
**Tags:** #data-engineering #monitoring #superset #bi #sql #tool #intermediate
