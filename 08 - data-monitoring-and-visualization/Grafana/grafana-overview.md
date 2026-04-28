# Grafana Overview

## ❓ Vấn đề Tool này giải quyết

Metrics và logs tự thân rất khó đọc nếu chỉ nhìn raw query results. Team cần một lớp trực quan hóa để thấy xu hướng, so sánh nhiều signals cùng lúc, và điều tra hệ thống nhanh hơn khi có sự cố.

## ⚙️ Cách hoạt động (cơ chế cốt lõi)

Grafana là visualization layer. Nó **không phải storage engine**. Nó kết nối tới nhiều data sources khác nhau rồi render thành panels và dashboards.

### 1. Multi-data-source model

Grafana có thể kết nối tới:

- Prometheus
- Elasticsearch
- PostgreSQL
- ClickHouse
- Loki
- và nhiều nguồn khác

### 2. Dashboards và panels

Một dashboard gồm nhiều panels, mỗi panel có thể chạy query riêng lên một data source cụ thể.

### 3. Variables

Variables giúp dashboard có tính tương tác, ví dụ chọn environment, cluster, topic hoặc service.

### 4. Alerting

Grafana cũng có alerting riêng, đặc biệt hữu ích khi data source không nằm hoàn toàn trong hệ sinh thái Prometheus/Alertmanager.

## 💻 Code Example

```yaml
# Example idea of a Grafana alert
Condition:
  WHEN avg() OF query(A, 5m, now) IS ABOVE 10000

Notifications:
  Contact point: slack-data-team
```

```promql
sum(kafka_consumer_lag) by (topic)
```

## ⚠️ Gotchas & Common Mistakes

- **Nhầm Grafana với BI tool**: Grafana mạnh cho monitoring/time-series hơn Superset/Tableau.
- **Dashboard quá nặng**: quá nhiều panels và refresh quá dày có thể tự tạo load lớn lên data source.
- **Variables lạm dụng**: dashboard linh hoạt quá mức đôi khi khó maintain.
- **Không nghĩ tới audience**: dashboard cho on-call khác dashboard cho manager.

## 🖼️ Diagram Suggestion

Tìm diagram với keywords:
- `"grafana architecture data sources dashboards"`
- `"grafana variables panels dashboard"`
- `"grafana alerting architecture"`
- Nguồn gợi ý: Grafana docs

## 🔗 Related Notes

- [[prometheus-overview]] — Prometheus là data source kinh điển của Grafana.
- [[grafana-dashboard-patterns]] — cách làm dashboard hữu ích cho incident response và monitoring.
- [[superset-overview]] — so sánh giữa monitoring dashboards và business BI dashboards.
- [[kibana-overview]] — Kibana mạnh hơn trong log-centric workflows với Elasticsearch.

## 🧠 Quiz

**Q1: Vì sao nói Grafana là visualization layer chứ không phải data storage layer?**
<details>
<summary>👁️ Xem đáp án</summary>
Vì Grafana không sinh ra để lưu dữ liệu monitoring chính. Nó chủ yếu query dữ liệu từ các data sources khác rồi hiển thị thành dashboard/panels/alerts.
</details>

**Q2: Variables giúp gì cho dashboard?**
<details>
<summary>👁️ Xem đáp án</summary>
Chúng giúp dashboard có thể đổi context linh hoạt như environment, service, topic hay cluster mà không cần tạo ra nhiều dashboard tách biệt cho từng trường hợp.
</details>

**Q3: Vì sao dashboard quá nặng lại là vấn đề thật?**
<details>
<summary>👁️ Xem đáp án</summary>
Vì mỗi panel là một query hoặc nhiều query. Nhiều dashboard mở đồng thời với refresh dày có thể gây tải đáng kể lên Prometheus, database hoặc các data sources phía sau.
</details>

---
**Tags:** #data-engineering #grafana #monitoring #visualization #tool #beginner
