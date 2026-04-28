# Grafana Overview

## ❓ Vấn đề Tool này giải quyết

Prometheus thu thập dữ liệu rất xuất sắc, nhưng giao diện hiển thị của nó cực kỳ thô sơ, chỉ có thể vẽ ra những đường thẳng xấu xí, không có khả năng tạo ra một bảng điều khiển (Dashboard) phức tạp gồm nhiều biểu đồ xếp cạnh nhau, cũng không có hệ thống phân quyền (User Roles) cho các đội nhóm khác nhau trong công ty. Nếu gửi giao diện Prometheus cho Sếp hoặc đội Business xem, họ sẽ không hiểu gì cả.

## 💡 Giải pháp & Tư duy

**Grafana** là một công cụ Visualization (Trực quan hóa dữ liệu) nguồn mở phổ biến nhất thế giới dành riêng cho hệ thống Monitoring. 
Tư duy cốt lõi của Grafana là: Nó **KHÔNG LƯU TRỮ DỮ LIỆU**. Nó chỉ là một lớp giao diện (Frontend) siêu đẹp, có khả năng cắm (kết nối) vào hàng tá các nguồn dữ liệu (Data Sources) khác nhau ở phía sau như Prometheus, Elasticsearch, PostgreSQL, hay InfluxDB để kéo dữ liệu lên và vẽ biểu đồ.

## ⚙️ Cách hoạt động (cơ chế cốt lõi)

- **Data Sources:** Mạch máu của Grafana. Bạn có thể thêm nhiều nguồn dữ liệu vào cùng 1 Grafana. Grafana sẽ dùng đúng ngôn ngữ truy vấn của nguồn đó (Ví dụ PromQL cho Prometheus, SQL cho Postgres) để đẩy lệnh xuống.
- **Panels & Dashboards:** Một **Dashboard** (Bảng điều khiển) bao gồm nhiều **Panels** (Khung biểu đồ). Mỗi Panel có thể lấy dữ liệu từ một Data Source khác nhau. Nhờ đó, bạn có thể tạo 1 Dashboard vừa hiện CPU (từ Prometheus), vừa hiện Số lượng đơn hàng (từ PostgreSQL).
- **Variables (Biến số tương tác):** Cho phép bạn tạo các nút bấm thả xuống (Dropdown) trên cùng cùng của Dashboard để người dùng lọc dữ liệu. Ví dụ dropdown chọn `Environment: [Prod, Staging, Dev]`. Khi chọn Prod, toàn bộ các Panel sẽ lập tức đổi Query để hiển thị dữ liệu Prod.

## 💻 Cú pháp / Code Examples

### Unified Alerting trong Grafana

Mặc dù có thể dùng Prometheus AlertManager để cảnh báo, rất nhiều Data Engineer thích tạo cảnh báo trực tiếp ngay trên giao diện Grafana (vì dễ nhìn thấy biểu đồ bị vượt ngưỡng trực quan).

```yaml
# Ví dụ cấu hình một Alert Rule ngay trên Grafana UI
Condition: 
  # Khi trung bình của Kafka Lag trong 5 phút vừa qua VƯỢT QUÁ 10000
  WHEN avg() OF query(A, 5m, now) IS ABOVE 10000

Notifications:
  # Gửi tin nhắn vào kênh Slack
  Contact point: slack-data-team
  Message: "Cảnh báo nghẽn Kafka Topic: {{ $labels.topic }} = {{ $values.A.Value }}"
```

Lưu ý: Nếu data source là Prometheus thì dùng AlertManager chuyên nghiệp hơn, nhưng nếu data source là PostgreSQL/ClickHouse (không có AlertManager) thì Grafana Alerting là cứu cánh tuyệt vời.

## ⚠️ Gotchas & Common Mistakes

- **Grafana vs Superset:** Rất nhiều người nhầm lẫn. Cả 2 đều vẽ biểu đồ, nhưng **Grafana** sinh ra để vẽ **Time-Series Data** (Dữ liệu theo thời gian, Monitoring hệ thống) với tốc độ làm mới (Refresh) từng giây. Còn **Superset/Tableau** sinh ra để vẽ **Business Data** (Dữ liệu kinh doanh, Phân tích thị trường) với các thao tác GROUP BY/JOIN rất phức tạp. Đừng dùng Grafana để vẽ báo cáo Doanh thu cuối năm.
- **Overloading Data Source:** Nếu bạn mở 1 Dashboard có 50 Panels, và cài đặt Refresh mỗi 1 giây. Mỗi giây Grafana sẽ bắn 50 câu lệnh SQL/PromQL đập thẳng vào Database nguồn. Nếu nhiều người cùng mở, Database nguồn sẽ bốc khói. Hãy đặt mốc Refresh hợp lý (VD: 30s hoặc 1m) cho các Dashboard nặng.

## 🔗 Related Notes

- [[prometheus-overview]] — Trái tim dữ liệu của Grafana trong mảng System Monitoring.
- [[grafana-dashboard-patterns]] — Các mẫu thiết kế Dashboard chuẩn mực để theo dõi Data Pipeline.
- [[superset-overview]] — Công cụ đối trọng với Grafana, chuyên dùng cho mảng Business Intelligence (BI).

## 🧠 Quiz

**Q1: Có thể tạo một Dashboard trên Grafana mà biểu đồ bên trái hiển thị dữ liệu lấy từ Prometheus, còn biểu đồ bên phải hiển thị dữ liệu lấy từ MySQL được không?**

<details>
<summary>👁️ Xem đáp án</summary>

HOÀN TOÀN ĐƯỢC. Đây là sức mạnh cốt lõi của Grafana. Mỗi Panel (Khung biểu đồ) trong một Dashboard hoạt động độc lập và có quyền chọn một Data Source riêng biệt. Grafana sẽ tự động gửi câu PromQL xuống Prometheus cho biểu đồ bên trái, và gửi câu SQL xuống MySQL cho biểu đồ bên phải, rồi tổng hợp lên cùng một màn hình cho bạn xem.

</details>

---

**Q2: Tại sao Variables (Biến động) lại là tính năng làm nên tên tuổi của Grafana Dashboard? Nếu không có tính năng này, bạn sẽ gặp khó khăn gì?**

<details>
<summary>👁️ Xem đáp án</summary>

Nếu không có Variables, mọi truy vấn đều bị Hardcode (Gắn chết). Ví dụ bạn có 5 môi trường (Dev, Test, Staging, Prod-US, Prod-VN). Nếu muốn theo dõi CPU của cả 5, bạn phải tạo ra 5 cái Dashboard riêng biệt, mỗi cái sửa lại code truy vấn bằng tay. 
Nhờ Variables, bạn chỉ cần tạo 1 Dashboard duy nhất, tạo một biến thả xuống `$environment`, và nhúng biến này vào mã truy vấn (VD: `cpu_usage{env="$environment"}`). Người dùng chỉ việc bấm chọn dropdown để chuyển qua lại giữa các môi trường cực kì tiện lợi.

</details>

---
**Tags:** #data-engineering #monitoring #grafana #visualization #concept #beginner
