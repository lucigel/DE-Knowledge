---
tags:
  - prometheus
  - alerting
  - alertmanager
updated: 2026-04-19
prerequisite:
  - "[[Overview Prometheus]]"
  - "[[PromQL Deep Dive]]"
related:
  - "[[Overview Grafana]]"
---

## Prerequisite
- [[Overview Prometheus]] — Hiểu metrics collection trước
- [[PromQL Deep Dive]] — Alert rules dùng PromQL expressions

---

## 1. Alert Rule Structure

```yaml
# prometheus/rules/alerts.yml
groups:
  - name: data_pipeline_alerts
    rules:

      - alert: KafkaConsumerLagCritical
        # Expression: khi nào alert fire
        expr: sum(kafka_consumer_lag) by (topic, consumer_group) > 50000
        # Phải liên tục true trong 5 phút mới fire (tránh false positive)
        for: 5m
        # Labels gắn vào alert (dùng để routing)
        labels:
          severity: critical
          team: data-engineering
        # Thông tin hiển thị
        annotations:
          summary: "Kafka consumer lag critical: {{ $labels.topic }}"
          description: |
            Topic {{ $labels.topic }}, group {{ $labels.consumer_group }}
            current lag: {{ $value | humanize }} messages
            Runbook: https://wiki/kafka-lag-runbook

      - alert: AirflowDagFailing
        expr: increase(airflow_dag_run_failed_total[30m]) > 3
        for: 0m       # fire ngay, không cần đợi
        labels:
          severity: warning
          team: data-engineering
        annotations:
          summary: "DAG {{ $labels.dag_id }} failing repeatedly"

      - alert: NodeDiskSpaceLow
        expr: |
          (node_filesystem_size_bytes{mountpoint="/"} 
           - node_filesystem_free_bytes{mountpoint="/"}) 
          / node_filesystem_size_bytes{mountpoint="/"} > 0.85
        for: 10m
        labels:
          severity: warning
        annotations:
          description: "Disk {{ $labels.instance }} at {{ $value | humanizePercentage }}"
```

**Alert lifecycle:**
```
INACTIVE → PENDING (expr true, chưa đủ `for`) → FIRING → RESOLVED
```

---

## 2. AlertManager — Route và Deduplicate

AlertManager nhận alerts từ Prometheus và quyết định: gửi cho ai, bằng cách nào, bao lâu một lần.

```yaml
# alertmanager/config.yml
global:
  resolve_timeout: 5m
  slack_api_url: 'https://hooks.slack.com/services/...'

route:
  # Route mặc định
  receiver: 'slack-general'
  group_by: ['alertname', 'team']
  group_wait: 30s         # đợi 30s để group các alerts liên quan
  group_interval: 5m      # gửi lại grouped alerts mỗi 5m nếu còn active
  repeat_interval: 4h     # gửi lại alert cũ mỗi 4h

  routes:
    # Critical → PagerDuty (on-call)
    - match:
        severity: critical
      receiver: 'pagerduty-oncall'
      repeat_interval: 1h

    # Data team → Slack channel riêng
    - match:
        team: data-engineering
      receiver: 'slack-data-team'
      continue: true     # tiếp tục xét route khác nếu match

    # Bỏ qua alerts từ test environment
    - match:
        environment: test
      receiver: 'null'

receivers:
  - name: 'slack-general'
    slack_configs:
      - channel: '#alerts'
        title: '{{ template "slack.title" . }}'
        text: '{{ template "slack.text" . }}'

  - name: 'slack-data-team'
    slack_configs:
      - channel: '#data-engineering-alerts'
        username: 'Prometheus'
        icon_emoji: ':prometheus:'
        text: |
          *{{ .GroupLabels.alertname }}*
          {{ range .Alerts }}
          • {{ .Annotations.summary }}
          {{ end }}

  - name: 'pagerduty-oncall'
    pagerduty_configs:
      - routing_key: '<integration-key>'
        severity: '{{ .CommonLabels.severity }}'

  - name: 'null'  # blackhole
```

---

## 3. Inhibition — Tắt alerts thứ cấp

Khi server down, Prometheus có thể fire hàng chục alerts (disk, CPU, memory, services...). **Inhibition** tắt các alerts phụ khi có alert gốc:

```yaml
inhibit_rules:
  # Khi node down → tắt tất cả alerts từ node đó
  - source_match:
      alertname: 'NodeDown'
    target_match_re:
      alertname: 'DiskSpaceLow|HighCPU|MemoryLow'
    equal: ['instance']    # chỉ inhibit nếu cùng instance

  # Khi critical → tắt warning cùng loại
  - source_match:
      severity: 'critical'
    target_match:
      severity: 'warning'
    equal: ['alertname', 'topic']
```

---

## 4. Silencing — Tắt alerts tạm thời

Trong maintenance window (deploy, restart services) → silence alerts để tránh noise:

```bash
# Tạo silence qua amtool CLI
amtool silence add \
  --alertmanager.url="http://alertmanager:9093" \
  --duration=2h \
  --comment="Planned maintenance - Kafka cluster upgrade" \
  alertname=~"Kafka.*" environment=production

# List silences
amtool silence query

# Expire silence
amtool silence expire <silence-id>
```

Hoặc qua Alertmanager UI tại `:9093`.

---

## 5. Alert Templates

```yaml
# alertmanager/templates/slack.tmpl
{{ define "slack.title" }}
{{ if eq .Status "firing" }}🔥{{ else }}✅{{ end }}
[{{ .Status | toUpper }}] {{ .GroupLabels.alertname }}
{{ end }}

{{ define "slack.text" }}
*Environment:* {{ .CommonLabels.environment | default "unknown" }}
*Severity:* {{ .CommonLabels.severity }}

{{ range .Alerts }}
*Alert:* {{ .Annotations.summary }}
*Details:* {{ .Annotations.description }}
*Since:* {{ .StartsAt | since }}
{{ if .Annotations.runbook }}*Runbook:* {{ .Annotations.runbook }}{{ end }}
---
{{ end }}
{{ end }}
```

---

## 6. Practical Alert Rules cho Data Pipeline

```yaml
groups:
  - name: kafka
    rules:
      - alert: KafkaConsumerLagHigh
        expr: sum(kafka_consumer_lag) by (topic, consumer_group) > 10000
        for: 5m
        labels: {severity: warning}

      - alert: KafkaConsumerLagCritical
        expr: sum(kafka_consumer_lag) by (topic, consumer_group) > 50000
        for: 2m
        labels: {severity: critical}

      - alert: KafkaConsumerGroupInactive
        # consumer group không consume trong 10 phút
        expr: kafka_consumer_lag > 0 and rate(kafka_consumer_offset[10m]) == 0
        for: 10m
        labels: {severity: critical}

  - name: airflow
    rules:
      - alert: AirflowTaskFailing
        expr: increase(airflow_ti_failures_total[1h]) > 5
        for: 0m
        labels: {severity: warning}

      - alert: AirflowSLAMiss
        expr: airflow_sla_missed_total > 0
        for: 0m
        labels: {severity: critical}

  - name: data_quality
    rules:
      - alert: TableNotRefreshed
        # Bảng không được update trong 25 giờ (SLA = 24h)
        expr: time() - table_last_updated_timestamp > 90000
        for: 0m
        labels: {severity: critical}
        annotations:
          summary: "Table {{ $labels.table_name }} SLA breach"
```

---

## Câu hỏi ôn tập

1. `for: 5m` trong alert rule có nghĩa gì? Tại sao cần `for` thay vì fire ngay?
2. AlertManager `group_wait` và `group_interval` khác nhau thế nào?
3. Inhibition giải quyết vấn đề gì? Cho ví dụ về alert storm.
4. Tại sao cần `continue: true` trong alert routing?
5. Trong maintenance window, dùng Silence hay xóa alert rule? Tại sao?

---

## Related Topics

Prerequisite:
- [[Overview Prometheus]] — Hiểu metrics và scraping
- [[PromQL Deep Dive]] — Alert expr dùng PromQL

Liên quan:
- [[Overview Grafana]] — Grafana có thể hiển thị alert states từ Prometheus/AlertManager
