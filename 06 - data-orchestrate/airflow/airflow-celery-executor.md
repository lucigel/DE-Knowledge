# Airflow Celery Executor

## ❓ Vấn đề Tool này giải quyết

Một Airflow instance nhỏ có thể chạy với local executor trên một máy. Nhưng khi số lượng DAGs và tasks tăng lên mạnh, một máy duy nhất sẽ nhanh chóng thành bottleneck:

- CPU/RAM không đủ
- task phải chờ nhau quá lâu
- khó scale song song
- scheduler và execution tranh chấp tài nguyên trên cùng host

Cần một cách để phân tán việc chạy task ra nhiều workers nhưng vẫn giữ được mô hình orchestration tập trung.

## ⚙️ Cách hoạt động (cơ chế cốt lõi)

Celery Executor là một cách scale Airflow theo mô hình distributed workers.

### 1. Scheduler không trực tiếp chạy task

Scheduler chỉ quyết định task nào đến lúc chạy. Thay vì tự thực thi, nó gửi task sang hàng đợi.

### 2. Message broker ở giữa

Message broker như **Redis** hoặc **RabbitMQ** đóng vai trò queue trung gian:

- scheduler đẩy task vào queue
- workers kéo task từ queue về để chạy

### 3. Celery workers

Các workers là các process hoặc machines riêng, luôn lắng nghe queue. Worker nào rảnh sẽ nhận task tiếp theo và thực thi nó.

### 4. Metadata database vẫn là nguồn trạng thái trung tâm

Airflow vẫn dùng metadata DB để lưu task state, DAG runs, retries, logs metadata, v.v. Celery chỉ giải quyết phần phân phối execution.

## 💻 Cú pháp / Code Examples

```ini
[core]
executor = CeleryExecutor

[celery]
broker_url = redis://redis:6379/0
result_backend = db+postgresql://airflow:airflow@postgres:5432/airflow
```

```bash
# Start a Celery worker
airflow celery worker
```

```bash
# Typical idea: scheduler pushes tasks, workers pull and execute them
airflow scheduler
airflow webserver
airflow celery worker
```

## ⚠️ Gotchas & Common Mistakes

- **Code DAG không đồng bộ giữa scheduler và workers**: worker có thể fail nếu không có cùng version code/dependencies.
- **Broker là critical component**: nếu Redis/RabbitMQ có vấn đề, task dispatch bị ảnh hưởng mạnh.
- **Concurrency tuning khó**: `parallelism`, `worker_concurrency`, queue design và DB connection pool phải cân bằng.
- **Metadata DB vẫn có thể thành bottleneck**: scale workers mà quên DB/backend thì hệ thống vẫn nghẽn.
- **Không quan sát queue depth**: nếu queue backlog tăng mãi, hệ thống đang under-provisioned hoặc task design có vấn đề.

## 🖼️ Diagram Suggestion

Tìm diagram với keywords:
- `"airflow celery executor architecture redis workers"`
- `"airflow scheduler broker worker flow"`
- `"airflow celery executor scaling"`
- Nguồn gợi ý: Apache Airflow docs, Astronomer docs

## 🔗 Related Notes

- [[airflow-overview]] — nền tảng về scheduler, executor và metadata DB trước khi học Celery.
- [[airflow-dag-architecture]] — scale execution chỉ có ý nghĩa nếu DAG design hợp lý.
- [[redis-overview]] — Redis thường được dùng làm message broker cho Celery Executor.
- [[airflow-kubernetes-executor]] — nếu sau này bạn muốn so sánh cách scale khác với Celery.

## 🧠 Quiz

**Q1: Celery Executor giải quyết bottleneck gì của Airflow local deployment?**
<details>
<summary>👁️ Xem đáp án</summary>
Nó giúp phân tán execution ra nhiều workers thay vì để một máy duy nhất phải vừa orchestration vừa chạy toàn bộ tasks.
</details>

**Q2: Vai trò của message broker trong Celery Executor là gì?**
<details>
<summary>👁️ Xem đáp án</summary>
Broker là hàng đợi trung gian giữa scheduler và workers. Scheduler đẩy task vào queue, workers kéo task từ queue để thực thi.
</details>

**Q3: Vì sao scale workers thôi vẫn chưa đủ?**
<details>
<summary>👁️ Xem đáp án</summary>
Vì metadata database, broker, concurrency settings và đồng bộ code/dependencies đều có thể trở thành bottleneck nếu không được thiết kế cùng nhau.
</details>

---
**Tags:** #data-engineering #airflow #celery #executor #orchestration #tool #intermediate
