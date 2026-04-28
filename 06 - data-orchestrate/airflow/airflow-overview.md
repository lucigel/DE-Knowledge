# Apache Airflow Overview

## ❓ Vấn đề Tool này giải quyết

Trong data engineering, hiếm khi chỉ có một job chạy độc lập. Thực tế thường là một chuỗi phụ thuộc:

- 1h sáng ingest data từ API
- 2h sáng chạy Spark/dbt transform
- 3h sáng validate dữ liệu
- chỉ khi mọi bước thành công mới publish dashboard hoặc gửi báo cáo

Nếu chỉ dùng `cron`, bạn rất nhanh sẽ gặp vấn đề:

- job sau vẫn chạy dù job trước fail
- không có UI tốt để theo dõi trạng thái pipeline
- retry, dependency, backfill và alerting đều rất thủ công

## ⚙️ Cách hoạt động (cơ chế cốt lõi)

Airflow là nền tảng **scheduling + orchestration + monitoring** cho workflows.

### 1. DAG as code

Tư duy trung tâm của Airflow là định nghĩa workflow dưới dạng **DAG (Directed Acyclic Graph)** bằng Python. Điều này giúp version control, review và maintain workflow như code thật sự.

### 2. Các thành phần chính

- **Scheduler**: quyết định task nào đến lúc cần chạy.
- **Executor**: quyết định task sẽ được chạy ở đâu và bằng cách nào.
- **Webserver**: UI để quan sát DAGs, runs, logs, retries.
- **Metadata Database**: lưu trạng thái DAG runs, task instances, configs, variables.
- **DAG files**: source code Python mô tả workflows.

### 3. Task, Operator, Sensor, Hook, XCom

- **Operator**: template của một loại công việc.
- **Task**: một instance cụ thể của operator trong DAG.
- **Sensor**: task chuyên để chờ điều kiện xảy ra.
- **Hook**: abstraction để kết nối tới hệ thống ngoài.
- **XCom**: cơ chế trao đổi metadata nhỏ giữa các tasks.

### 4. Airflow không xử lý dữ liệu nặng thay bạn

Airflow chủ yếu điều phối. Nó không phải engine chính để chạy distributed data processing. Trong thực tế, Airflow thường dùng để gọi:

- Spark job
- dbt run
- SQL scripts
- API calls
- file movement

## 💻 Cú pháp / Code Examples

```python
from airflow import DAG
from airflow.operators.bash import BashOperator
from airflow.operators.empty import EmptyOperator
from datetime import datetime, timedelta

default_args = {
    'owner': 'data_team',
    'retries': 3,
    'retry_delay': timedelta(minutes=5)
}

with DAG(
    dag_id="ecommerce_daily_etl",
    default_args=default_args,
    start_date=datetime(2024, 1, 1),
    schedule="@daily",
    catchup=False
) as dag:
    start = EmptyOperator(task_id="start")
    extract = BashOperator(task_id="extract_api", bash_command="python extract.py")
    transform = BashOperator(task_id="transform_dbt", bash_command="dbt run")
    end = EmptyOperator(task_id="end")

    start >> extract >> transform >> end
```

## ⚠️ Gotchas & Common Mistakes

- **Dùng XCom để truyền data lớn**: XCom chỉ nên chứa metadata nhỏ, không phải DataFrame nặng.
- **Nhầm orchestration với processing**: Airflow điều phối job, không thay thế Spark/Flink/warehouse compute.
- **DAG code quá phức tạp**: workflow orchestration nên rõ ràng và dễ debug.
- **Catchup/backfill không hiểu rõ**: dễ làm bùng nổ số runs ngoài ý muốn.
- **Task không idempotent**: retry có thể làm dữ liệu bị duplicate hoặc corrupt nếu logic không an toàn.

## 🖼️ Diagram Suggestion

Tìm diagram với keywords:
- `"apache airflow architecture scheduler executor webserver"`
- `"airflow dag directed acyclic graph"`
- `"airflow metadata database architecture"`
- Nguồn gợi ý: Apache Airflow docs, Astronomer docs

## 🔗 Related Notes

- [[airflow-dag-architecture]] — cách mô hình hóa workflow dependency trong code.
- [[airflow-celery-executor]] — cách scale Airflow ra nhiều workers.
- [[data-lineage]] — orchestration và lineage rất thường đi cùng nhau trong production systems.
- [[dbt-overview]] — Airflow thường dùng để orchestration dbt workflows.

## 🧠 Quiz

**Q1: Vì sao `cron` không đủ cho nhiều data workflows thực tế?**
<details>
<summary>👁️ Xem đáp án</summary>
Vì data workflows thường có dependency, retry logic, backfill, monitoring và alerting phức tạp hơn rất nhiều so với việc chỉ chạy lệnh theo giờ cố định.
</details>

**Q2: Airflow có phải là engine xử lý dữ liệu chính không?**
<details>
<summary>👁️ Xem đáp án</summary>
Không. Airflow chủ yếu điều phối và giám sát workflow. Việc xử lý dữ liệu nặng thường do Spark, dbt, warehouse engine hoặc tool khác đảm nhiệm.
</details>

**Q3: Vì sao XCom không nên dùng để truyền dữ liệu lớn?**
<details>
<summary>👁️ Xem đáp án</summary>
Vì XCom được lưu trong metadata database của Airflow. Nếu nhồi dữ liệu lớn vào đó, hệ thống orchestration có thể chậm, phình storage và vận hành rất kém ổn định.
</details>

---
**Tags:** #data-engineering #airflow #orchestration #tool #beginner
