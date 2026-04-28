# Airflow DAG Architecture

## ❓ Vấn đề Tool này giải quyết

Hiểu Airflow overview vẫn chưa đủ để xây workflow tốt. Bài toán thực tế là: làm sao chuyển logic công việc thành một DAG rõ ràng, dễ maintain, dễ debug và không biến thành mớ Python spaghetti?

Ví dụ:

- task A chạy trước
- sau đó task B và C chạy song song
- chỉ khi cả B và C xong thì mới chạy D

Cần một cách mô hình hóa dependency rõ ràng và bền vững khi DAG ngày càng lớn.

## ⚙️ Cách hoạt động (cơ chế cốt lõi)

### 1. DAG là đồ thị có hướng không chu trình

- **Directed**: task có thứ tự phụ thuộc rõ ràng.
- **Acyclic**: không có vòng lặp dependency.

Điều này đảm bảo workflow có điểm bắt đầu, điểm kết thúc và có thể schedule/exeucte được.

### 2. DAG code bằng Python

Airflow dùng Python để định nghĩa:

- metadata của DAG
- lịch chạy
- retries
- tasks
- dependencies

### 3. Dependency modeling

Task dependencies thường được mô tả bằng:

- `>>` cho downstream
- `<<` cho upstream
- list syntax để mô tả branching song song

### 4. TaskGroup

Khi DAG lớn, `TaskGroup` giúp gom nhóm task để UI đỡ rối mà không thay đổi execution semantics.

## 💻 Cú pháp / Code Examples

```python
from airflow import DAG
from airflow.operators.bash import BashOperator
from airflow.operators.empty import EmptyOperator
from airflow.utils.task_group import TaskGroup
from datetime import datetime, timedelta

with DAG(
    dag_id="ecommerce_daily_pipeline",
    start_date=datetime(2024, 1, 1),
    schedule="@daily",
    catchup=False,
    default_args={
        "retries": 2,
        "retry_delay": timedelta(minutes=5)
    }
) as dag:
    start = EmptyOperator(task_id="start")
    extract = BashOperator(task_id="extract", bash_command="python extract.py")

    with TaskGroup("processing") as processing_group:
        clean = BashOperator(task_id="clean", bash_command="python clean.py")
        enrich = BashOperator(task_id="enrich", bash_command="python enrich.py")
        clean >> enrich

    publish = BashOperator(task_id="publish", bash_command="python publish.py")
    end = EmptyOperator(task_id="end")

    start >> extract >> processing_group >> publish >> end
```

```python
# Parallel branches
extract >> [validate, transform] >> publish
```

## ⚠️ Gotchas & Common Mistakes

- **DAG quá to trong một file**: khó đọc, khó debug, khó maintain.
- **Nhét business logic nặng vào DAG definition**: DAG file nên thiên về orchestration logic, không phải nơi xử lý dữ liệu lớn.
- **Dependency khó hiểu**: DAG nên đọc vào là thấy flow ngay, không nên quá clever.
- **Task IDs lộn xộn**: đặt tên kém làm UI và debugging rất đau.
- **Không nghĩ đến idempotency**: retries sẽ rất nguy hiểm nếu task side effects không an toàn.

## 🖼️ Diagram Suggestion

Tìm diagram với keywords:
- `"airflow dag dependency graph"`
- `"airflow taskgroup example"`
- `"airflow branching dependencies"`
- Nguồn gợi ý: Apache Airflow docs, Astronomer guides

## 🔗 Related Notes

- [[airflow-overview]] — bức tranh tổng quan về các thành phần của Airflow.
- [[airflow-celery-executor]] — DAG architecture tốt vẫn cần executor phù hợp để scale execution.
- [[dbt-overview]] — dbt runs thường được gói vào các tasks trong Airflow DAG.
- [[data-validation]] — validate/publish patterns thường được mô hình hóa rất rõ ở tầng DAG.

## 🧠 Quiz

**Q1: Vì sao DAG phải là acyclic?**
<details>
<summary>👁️ Xem đáp án</summary>
Vì nếu có vòng lặp phụ thuộc, hệ thống sẽ không thể xác định thứ tự thực thi hoàn chỉnh và workflow không thể kết thúc một cách hợp lệ.
</details>

**Q2: TaskGroup giải quyết vấn đề gì?**
<details>
<summary>👁️ Xem đáp án</summary>
Nó giúp tổ chức các task lớn thành nhóm logic để UI dễ đọc và code dễ maintain hơn, mà không thay đổi execution semantics cốt lõi.
</details>

**Q3: Vì sao không nên nhét business logic nặng vào DAG file?**
<details>
<summary>👁️ Xem đáp án</summary>
Vì DAG file nên tập trung vào orchestration. Business logic nặng nên nằm trong script/job riêng để dễ test, reuse và tránh làm scheduler parse DAG quá phức tạp.
</details>

---
**Tags:** #data-engineering #airflow #dag #orchestration #tool #intermediate
