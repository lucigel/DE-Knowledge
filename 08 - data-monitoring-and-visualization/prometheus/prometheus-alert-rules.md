# Prometheus Alert Rules

## ❓ Vấn đề Tool này giải quyết

Dù bạn có hệ thống Dashboard (Grafana) đẹp đến mấy, Data Engineer cũng không thể ngồi chằm chằm nhìn vào màn hình 24/7 để canh lỗi. Hệ thống cần khả năng TỰ ĐỘNG phát hiện các bất thường dựa trên toán học (Ví dụ: Ổ cứng sắp đầy, Airflow Job rớt liên tục 3 lần, Kafka Lag vượt 10,000) và chủ động gửi tin nhắn báo động (Alerts) đến Slack/Email của các kỹ sư đang trực ca (On-call) để khắc phục kịp thời.

## ⚙️ Cách hoạt động (cơ chế cốt lõi)

Cơ chế cảnh báo của Prometheus chia làm 2 giai đoạn tách biệt:
1. **Prometheus Server (Nơi sinh ra báo động):** Bạn định nghĩa các `Alert Rules` (Các biểu thức PromQL). Prometheus sẽ đánh giá các biểu thức này mỗi phút. Nếu biểu thức báo `True` (VD: Ram > 90%), một sự kiện báo động sẽ được ném sang hệ thống AlertManager.
2. **AlertManager (Người điều phối báo động):** Nhận báo động thô từ Prometheus. Nó không gửi tin nhắn ngay, mà thực hiện các cơ chế thông minh:
   - **Grouping (Gom nhóm):** Gom 100 cái lỗi kết nối Database thành 1 tin nhắn duy nhất để tránh Spam tin nhắn gây hoảng loạn.
   - **Inhibition (Dập tắt lỗi thứ cấp):** Nếu máy chủ vật lý sập, hiển nhiên Database trên đó cũng sập. Nó sẽ chỉ gửi báo động "Máy chủ sập" và DẬP TẮT báo động "DB Sập" để giảm nhiễu thông tin.
   - **Routing (Chuyển tiếp):** Quyết định xem lỗi Critical thì gọi điện réo tên kĩ sư lúc 2h sáng (PagerDuty), lỗi Warning thì chỉ gửi vào kênh Slack chung.

## 💻 Cú pháp / Code Examples

### 1. Khai báo Alert Rule trong Prometheus

Cấu hình bằng file YAML.

```yaml
groups:
  - name: data_pipeline_alerts
    rules:
      - alert: KafkaConsumerLagCritical
        # 1. Biểu thức PromQL: Điều kiện kích hoạt báo động
        expr: sum(kafka_consumer_lag) by (topic) > 50000
        
        # 2. Khoảng thời gian độ trễ: Phải vi phạm liên tục 5 phút mới được báo động
        for: 5m
        
        # 3. Phân loại mức độ nghiêm trọng
        labels:
          severity: critical
          team: data-engineering
          
        # 4. Nội dung tin nhắn gửi đi
        annotations:
          summary: "Cảnh báo Kafka Lag: {{ $labels.topic }}"
          description: "Topic {{ $labels.topic }} đang bị nghẽn hơn 50.000 messages. Cần kiểm tra Spark ngay."
```

### 2. Cấu hình AlertManager (Routing & Inhibition)

```yaml
route:
  # Cấu hình gom nhóm và gửi lặp lại
  group_by: ['alertname', 'team']
  group_wait: 30s         # Đợi 30s xem có lỗi nào giống vậy nổ ra không để gom lại
  group_interval: 5m      # Gửi tóm tắt lại mỗi 5 phút
  repeat_interval: 4h     # Nếu lỗi chưa sửa, 4 tiếng sau réo tên lại

  routes:
    # Lỗi Critical: Gọi PagerDuty (Đánh thức kỹ sư)
    - match:
        severity: critical
      receiver: 'pagerduty-oncall'

    # Nhóm Data: Gửi vào kênh Slack
    - match:
        team: data-engineering
      receiver: 'slack-data-team'

# Cấu hình Dập tắt lỗi thứ cấp (Inhibition)
inhibit_rules:
  - source_match:
      severity: 'critical'
    target_match:
      severity: 'warning'
    equal: ['alertname', 'topic']  # Nếu có cả Critical và Warning trên cùng 1 Topic, bỏ cái Warning đi
```

## ⚠️ Gotchas & Common Mistakes

- **Quên thiết lập `for: 5m`:** Rất nhiều thông số thỉnh thoảng bị vọt lên (Spike) trong vài giây rồi rớt xuống (Ví dụ CPU nhảy lên 100% trong 2 giây do garbage collection). Nếu không có tham số `for: 5m` (Chờ vi phạm liên tục 5 phút mới báo), kỹ sư sẽ bị khủng bố tin nhắn rác (Alert Fatigue) đến mức họ sẽ "Mute" kênh báo động vĩnh viễn.
- **Alert Storm (Bão tin nhắn):** Một mạng bị đứt có thể kích hoạt 10,000 báo động từ mọi service. Nếu AlertManager không được cấu hình `group_wait` đúng cách, nó sẽ bắn 10,000 tin nhắn vào Slack khiến API của Slack khóa luôn tài khoản của công ty bạn.
- **Silencing (Câm lặng) sai cách:** Khi bảo trì hệ thống (Upgrade Server), kỹ sư CẦN tạo các `Silence` rule trên AlertManager UI để tạm tắt báo động trong 2 tiếng bảo trì. Đừng đi sửa file YAML để xóa Alert đi, vì bạn sẽ quên bật lại sau khi bảo trì xong.

## 🔗 Related Notes

- [[promql-deep-dive]] — Biểu thức (Expr) để kích hoạt báo động hoàn toàn dựa vào PromQL.
- [[prometheus-overview]] — Hiểu rõ hành trình dữ liệu từ lúc đi Scrape cho đến khi đi vào AlertManager.

## 🧠 Quiz

**Q1: Tham số `for: 5m` trong cấu hình của một Alert có chức năng gì trong chu trình sống (Lifecycle) của cảnh báo đó?**

<details>
<summary>👁️ Xem đáp án</summary>

Khi biểu thức PromQL chạm ngưỡng, cảnh báo KHÔNG được nổ ngay lập tức. Nó chuyển sang trạng thái `PENDING`. Prometheus sẽ theo dõi tiếp tục, nếu trong vòng 5 phút tiếp theo mà tình trạng này biến mất, cảnh báo sẽ bị hủy. Chỉ khi nào tình trạng vi phạm diễn ra LIÊN TỤC vượt qua con số 5 phút, nó mới chuyển trạng thái sang `FIRING` và đẩy sang AlertManager. Điều này giúp ngăn chặn các tin nhắn rác (False Positive) từ các chấn động nhỏ của hệ thống.

</details>

---

**Q2: Tại sao thiết kế kiến trúc lại tách rời Prometheus (Nơi sinh ra cảnh báo) và AlertManager (Nơi gửi cảnh báo) thành hai hệ thống độc lập thay vì gộp chung vào 1 cục?**

<details>
<summary>👁️ Xem đáp án</summary>

Để phục vụ cho hệ thống HA (High Availability). Trong Production, bạn không chạy 1 máy Prometheus mà thường chạy 2 máy Prometheus giống hệt nhau (HA Pairs) cùng theo dõi 1 hệ thống. 
Nếu gộp chung, 2 máy sẽ gửi 2 tin nhắn báo động giống hệt nhau (Duplicate). Bằng cách tách riêng, 2 máy Prometheus sẽ ném 2 cảnh báo về cho AlertManager. AlertManager sẽ nhìn thấy và **khử trùng lặp (Deduplicate)**, sau đó chỉ gửi đi đúng 1 tin nhắn duy nhất cho con người.

</details>

---
**Tags:** #data-engineering #monitoring #prometheus #alertmanager #tool #advanced
