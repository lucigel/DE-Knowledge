# Prometheus Alert Rules

## ❓ Vấn đề Tool này giải quyết

Monitoring không có alerting thì vẫn rất bị động. Team có thể có metrics đầy đủ, dashboard đẹp, nhưng nếu không có cơ chế tự động báo khi hệ thống vượt ngưỡng nguy hiểm, sự cố vẫn chỉ được phát hiện quá muộn.

## ⚙️ Cách hoạt động (cơ chế cốt lõi)

Prometheus alerting hoạt động bằng cách evaluate các biểu thức PromQL theo chu kỳ.

### 1. Alert rule

Một alert rule gồm:

- tên alert
- expression PromQL
- khoảng `for:` để tránh báo động quá sớm
- labels / annotations để route và mô tả alert

### 2. Pending -> Firing

Alert thường có lifecycle:

- điều kiện vừa đúng -> pending
- đúng liên tục đủ thời gian `for:` -> firing

### 3. Alertmanager

Prometheus thường gửi alerts sang Alertmanager để:

- deduplicate
- route theo team/channel
- silence / inhibit
- format notifications

## 💻 Code Example

```yaml
groups:
  - name: airflow-alerts
    rules:
      - alert: AirflowSchedulerDown
        expr: up{job="airflow-scheduler"} == 0
        for: 5m
        labels:
          severity: critical
        annotations:
          summary: "Airflow scheduler is down"
```

```yaml
      - alert: KafkaConsumerLagHigh
        expr: sum(kafka_consumer_lag) by (topic) > 10000
        for: 10m
        labels:
          severity: warning
        annotations:
          summary: "Kafka lag is high for topic {{ $labels.topic }}"
```

## ⚠️ Gotchas & Common Mistakes

- **Ngưỡng quá nhạy**: team sẽ bị alert fatigue rất nhanh.
- **Không dùng `for:`**: dễ báo động vì spike ngắn không đáng kể.
- **Alert không actionable**: nhận được nhưng không biết phải làm gì.
- **Không phân severity rõ**: warning và critical bị trộn lẫn.
- **Alert không gắn owner/team**: đến lúc cháy thì không ai biết ai chịu trách nhiệm.

## 🖼️ Diagram Suggestion

Tìm diagram với keywords:
- `"prometheus alert rule lifecycle pending firing"`
- `"alertmanager routing inhibition silencing"`
- `"prometheus to alertmanager flow"`
- Nguồn gợi ý: Prometheus docs, Alertmanager docs

## 🔗 Related Notes

- [[prometheus-overview]] — alert rules dựa trên metrics được scrape và lưu bởi Prometheus.
- [[promql-deep-dive]] — viết alert tốt cần dùng đúng PromQL function.
- [[grafana-overview]] — Grafana cũng có alerting, nhưng Prometheus/Alertmanager là nền kinh điển.
- [[grafana-dashboard-patterns]] — dashboard và alerting nên hỗ trợ lẫn nhau để on-call debug nhanh hơn.

## 🧠 Quiz

**Q1: Vì sao `for:` quan trọng trong alert rules?**
<details>
<summary>👁️ Xem đáp án</summary>
Vì nó giúp tránh firing ngay khi có một spike ngắn hoặc transient glitch. Alert chỉ firing khi điều kiện xấu kéo dài đủ lâu để đáng hành động.
</details>

**Q2: Alertmanager làm gì mà Prometheus không tự làm hết?**
<details>
<summary>👁️ Xem đáp án</summary>
Alertmanager xử lý routing, grouping, deduplication, silencing và notification delivery. Nó là lớp điều phối alerts sau khi Prometheus phát hiện điều kiện vi phạm.
</details>

**Q3: Vì sao alert cần actionable?**
<details>
<summary>👁️ Xem đáp án</summary>
Vì alert chỉ hữu ích khi người nhận biết phải làm gì tiếp theo. Nếu alert mơ hồ, on-call chỉ thêm áp lực mà không giúp xử lý sự cố nhanh hơn.
</details>

---
**Tags:** #data-engineering #prometheus #alerting #monitoring #tool #intermediate
