# Apache Superset Overview

## ❓ Vấn đề Tool này giải quyết

Dữ liệu (Data) sau khi được Data Engineer dọn dẹp sạch sẽ và lưu vào Data Warehouse (Kho dữ liệu) thì nó vẫn chỉ là những cái Bảng (Tables). Sếp (Business User / Analyst) không biết code SQL, làm sao họ có thể tự tay tạo ra báo cáo "Doanh thu chia theo vùng miền tháng trước"?
Nếu không có một phần mềm làm báo cáo trực quan, Data Engineer sẽ biến thành "Thợ gõ SQL", suốt ngày bị các phòng ban nhờ viết Query xuất file Excel báo cáo, không còn thời gian làm việc kỹ thuật.

## 💡 Giải pháp & Tư duy

**Apache Superset** là phần mềm mã nguồn mở số 1 thế giới về mảng BI (Business Intelligence - Trí tuệ doanh nghiệp). Nó đóng vai trò "Chiếc cầu nối" giữa Database khô khan và Người dùng kinh doanh (Business Users).

Tư duy cốt lõi của Superset:
- **Tự phục vụ (Self-service):** Data Engineer chỉ cần khai báo "Bảng dữ liệu A nằm ở Database B", còn lại Người dùng kinh doanh sẽ dùng chuột kéo thả (Drag & Drop) để tự tạo biểu đồ (Pie, Bar, Line) mà KHÔNG CẦN VIẾT MỘT DÒNG SQL NÀO.
- **Không lưu dữ liệu:** Giống Grafana, Superset KHÔNG LƯU TRỮ dữ liệu. Khi user click chuột xem biểu đồ, Superset sẽ dịch cú click chuột đó thành một câu lệnh SQL phức tạp, ném xuống Data Warehouse (PostgreSQL, Trino, BigQuery) xử lý, sau đó lấy kết quả vẽ ra hình ảnh.

## ⚙️ Cách hoạt động (cơ chế cốt lõi)

Hành trình từ Database đến Dashboard trong Superset đi qua 4 bước:
1. **Database Connections:** Kỹ sư cấu hình chuỗi kết nối (JDBC/ODBC) để Superset bắt tay được với Data Warehouse.
2. **Datasets (Tập dữ liệu):** Superset không cho user nhìn thẳng vào Table vật lý để tránh việc user query hỏng hệ thống. Kỹ sư phải khai báo một lớp ảo gọi là Dataset (Có thể trỏ trực tiếp vào 1 Table, hoặc là 1 câu SQL `JOIN` sẵn nhiều Table).
3. **Charts (Biểu đồ):** Analysts dùng chuột kéo thả các Cột (Dimensions) và Chỉ số (Metrics) từ Dataset vào khung vẽ. Superset hỗ trợ hơn 40 loại biểu đồ.
4. **Dashboards:** Ghép 10 cái Charts lại chung 1 màn hình. Kèm thêm tính năng Bộ lọc dùng chung (Cross-filter), click vào "Việt Nam" trên 1 biểu đồ, 9 biểu đồ còn lại tự động lọc dữ liệu của Việt Nam.

## 🖼️ Diagram Suggestion

Tìm diagram về chủ đề này với keywords:
- `"apache superset architecture data warehouse bi"`
- `"superset datasets charts dashboard workflow"`
- Nguồn gợi ý: Blog của Preset.io (Công ty chống lưng cho Superset).

## 🔗 Related Notes

- [[superset-datasets-metrics]] — Cách cấu hình Dataset và nhúng các phép toán tính toán (Metrics) vào Superset.
- [[grafana-overview]] — Kẻ đối trọng của Superset. Grafana dành cho kỹ sư (vẽ CPU, RAM), Superset dành cho kinh doanh (vẽ Doanh thu, Khách hàng).
- [[dbt-overview]] — Bộ đôi hoàn hảo. `dbt` làm nhiệm vụ nhào nặn ra các Bảng Marts sạch sẽ, Superset làm nhiệm vụ hiển thị chúng.
- [[trino-overview]] — Cỗ máy Query siêu tốc. Thường đứng sau lưng Superset để tính toán các câu SQL nặng nề.

## 🧠 Quiz

**Q1: Sự khác biệt lớn nhất giữa việc dùng Grafana và Apache Superset là gì? Tại sao người ta không dùng 1 tool cho cả 2 mục đích?**

<details>
<summary>👁️ Xem đáp án</summary>

- **Grafana:** Được thiết kế tối ưu hóa cho **Time-Series Data (Dữ liệu chuỗi thời gian)**. Tốc độ vẽ biểu đồ liên tục từng giây. Không hỗ trợ tốt các thao tác SQL truyền thống như JOIN, GROUP BY nhiều tầng lớp. Phục vụ Kỹ sư hệ thống (Monitoring).
- **Superset:** Được thiết kế tối ưu hóa cho **Business Analytics (Phân tích kinh doanh)**. Nó dịch các thao tác kéo thả chuột thành các câu lệnh SQL cực kỳ phức tạp (GROUP BY, JOIN, WINDOW FUNCTIONS). Không có khả năng refresh từng giây như Grafana. Phục vụ Đội ngũ kinh doanh.

</details>

---

**Q2: Superset là phần mềm Visualization "Không lưu trữ dữ liệu". Vậy nếu một biểu đồ đòi hỏi phải đếm tổng doanh thu của 1 tỷ dòng dữ liệu, gánh nặng phần cứng sẽ đổ dồn lên đâu?**

<details>
<summary>👁️ Xem đáp án</summary>

Gánh nặng tính toán sẽ ĐỔ DỒN 100% LÊN DATA WAREHOUSE (Database đứng sau lưng Superset). 
Khi biểu đồ được mở, Superset gửi câu SQL `SELECT SUM(doanhthu) FROM table` xuống Data Warehouse. Nếu Data Warehouse yếu, nó sẽ cày CPU 10 phút mới xong, và người dùng Superset sẽ thấy màn hình xoay vòng vòng 10 phút. Đó là lý do trong các hệ thống Big Data, người ta phải dùng các "Quái vật Query" như Trino, Presto hoặc BigQuery đứng sau lưng Superset để gánh tải.

</details>

---
**Tags:** #data-engineering #monitoring #superset #bi #visualization #concept #beginner
