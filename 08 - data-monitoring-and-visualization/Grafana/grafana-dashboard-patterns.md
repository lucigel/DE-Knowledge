# Grafana Dashboard Patterns

## ❓ Vấn đề Tool này giải quyết

Có dashboard chưa chắc đã có observability tốt. Rất nhiều dashboard trông đẹp nhưng khi sự cố xảy ra lại không giúp on-call tìm ra vấn đề nhanh hơn. Nếu panel bị sắp xếp ngẫu nhiên, query quá nặng, hoặc thiếu drill-down, dashboard sẽ chỉ là "tranh màu".

## ⚙️ Cách hoạt động (cơ chế cốt lõi)

Dashboard tốt thường đi theo cấu trúc từ tổng quan xuống chi tiết.

### 1. Layer 1: Status overview

Cho biết hệ thống đang khỏe hay không qua vài chỉ số quan trọng nhất.

### 2. Layer 2: Component detail

Đi vào từng subsystem như Kafka, Airflow, Spark, warehouse, API.

### 3. Layer 3: Root-cause / infrastructure context

Cho phép drill xuống resource usage, errors, saturation, dependencies.

### 4. Variables, links, annotations

- **Variables** để đổi context
- **Data links** để drill-down giữa dashboards
- **Annotations** để gắn deploys/incidents vào timeline

## 💻 Code Example

```promql
sum(kafka_consumer_lag{environment="$environment"}) by (topic)
```

```yaml
Title: "Kafka topic details"
URL: "/d/kafka-detail/kafka-detail?var-topic=${__series.labels.topic}"
```

```json
{
  "annotation_query": "changes(deployment_timestamp[1m]) > 0"
}
```

## ⚠️ Gotchas & Common Mistakes

- **Nhồi quá nhiều panels vào một dashboard**: gây overload cả người xem lẫn data source.
- **Không có tầng ưu tiên thông tin**: người on-call không biết nên nhìn đâu trước.
- **Refresh quá dày**: dễ tạo load không cần thiết.
- **Thiếu links hoặc context switch**: điều tra sự cố bị đứt mạch.
- **Y-axis misleading**: scale xấu có thể làm người xem hiểu sai mức độ nghiêm trọng.

## 🖼️ Diagram Suggestion

Tìm diagram với keywords:
- `"grafana dashboard design best practices"`
- `"grafana monitoring dashboard hierarchy"`
- `"grafana annotations drilldown dashboard"`
- Nguồn gợi ý: Grafana docs, SRE dashboard best practices

## 🔗 Related Notes

- [[grafana-overview]] — nền tảng về panels, data sources và variables.
- [[promql-deep-dive]] — dashboard tốt cần PromQL tốt.
- [[prometheus-alert-rules]] — dashboard và alerting nên hỗ trợ lẫn nhau.
- [[superset-overview]] — cách trình bày dashboard monitoring khác với dashboard BI.

## 🧠 Quiz

**Q1: Vì sao dashboard nên đi từ overview xuống detail?**
<details>
<summary>👁️ Xem đáp án</summary>
Vì người vận hành cần biết trước hệ thống có vấn đề hay không, sau đó mới drill xuống subsystem và root cause. Nếu mọi chi tiết bày ngang nhau ngay từ đầu, quá trình chẩn đoán sẽ chậm hơn nhiều.
</details>

**Q2: Data links giúp gì trong incident response?**
<details>
<summary>👁️ Xem đáp án</summary>
Chúng giúp người dùng nhảy từ panel tổng quan sang dashboard chi tiết đúng context đang điều tra, giảm rất nhiều thời gian chuyển đổi thủ công.
</details>

**Q3: Vì sao dashboard quá nhiều panels lại nguy hiểm?**
<details>
<summary>👁️ Xem đáp án</summary>
Nó làm người xem khó tập trung, đồng thời tạo nhiều queries hơn lên data source, làm dashboard chậm và có thể tự gây thêm tải lên hệ thống monitoring.
</details>

---
**Tags:** #data-engineering #grafana #dashboard #monitoring #tool #intermediate
