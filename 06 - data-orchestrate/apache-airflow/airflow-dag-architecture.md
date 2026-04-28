# Airflow DAG Architecture & Coding

## ❓ Vấn đề Tool này giải quyết

Bạn đã hiểu Airflow là gì, nhưng làm sao để "phiên dịch" logic công việc (VD: "Chạy A, sau đó chạy B và C song song, cuối cùng chạy D") thành mã nguồn mà Airflow có thể hiểu được? Cần một tiêu chuẩn viết code rõ ràng, mạnh mẽ, có khả năng quản lý dependency giữa các công việc (Task).

## ⚙️ Cách hoạt động

Mọi luồng công việc trong Airflow được định nghĩa dưới dạng **DAG (Directed Acyclic Graph)**.
- **Directed (Có hướng):** Task A trỏ tới Task B, nghĩa là A phải chạy xong mới tới B.
- **Acyclic (Không tuần hoàn):** Không bao giờ được tạo vòng lặp vô tận (VD: A -> B -> C -> A). Dữ liệu chỉ chảy theo một chiều đến khi kết thúc.

Data Engineer viết mã Python để khởi tạo cấu trúc DAG này, khai báo tham số chạy (khi nào chạy, chạy bao nhiêu lần nếu lỗi), định nghĩa các Tasks (qua Operators), và kết nối chúng bằng toán tử dịch bit `>>`.

## 💻 Cú pháp / Code Examples

### 1. Khai báo DAG bằng Context Manager (`with`)

Đây là cách khai báo phổ biến và gọn gàng nhất.

```python
from airflow import DAG
from airflow.operators.bash import BashOperator
from airflow.operators.empty import EmptyOperator
from datetime import datetime, timedelta

# Định nghĩa các tham số mặc định áp dụng cho TẤT CẢ các task trong DAG này
default_args = {
    'owner': 'data_engineer_team',
    'retries': 3,                           # Nếu lỗi, thử lại tối đa 3 lần
    'retry_delay': timedelta(minutes=5)     # Mỗi lần thử lại cách nhau 5 phút
}

with DAG(
    dag_id="ecommerce_daily_etl",
    default_args=default_args,
    start_date=datetime(2024, 1, 1),
    schedule_interval="@daily",             # Chạy mỗi ngày 1 lần
    catchup=False                           # Cực kỳ quan trọng: False để không chạy lại các ngày quá khứ bị lỡ
) as dag:
    
    start = EmptyOperator(task_id="start")
    
    extract_data = BashOperator(
        task_id="extract_api",
        bash_command="python extract.py"
    )
    
    transform_data = BashOperator(
        task_id="transform_dbt",
        bash_command="dbt run"
    )
    
    end = EmptyOperator(task_id="end")
    
    # THIẾT LẬP DEPENDENCY (Luồng chạy)
    start >> extract_data >> transform_data >> end
```

### 2. Thiết lập luồng chạy song song

Bạn có thể gom các Task vào một mảng `[]` để biểu thị chúng có thể chạy song song (Nếu Executor cho phép).

```python
# Task 2 và Task 3 sẽ chạy đồng thời ngay sau khi Task 1 hoàn thành. 
# Khi cả 2 và 3 xong, Task 4 mới được kích hoạt.
task_1 >> [task_2, task_3] >> task_4
```

### 3. TaskGroup (Nhóm các task lại cho gọn UI)

Khi một DAG có quá nhiều Task, giao diện sẽ trở nên hỗn loạn. `TaskGroup` giúp gom nhóm chúng lại thành một hộp có thể thu gọn trên Web UI, không ảnh hưởng đến logic chạy.

```python
from airflow.utils.task_group import TaskGroup

with TaskGroup("processing_layer", tooltip="Nhóm transform dữ liệu") as processing_group:
    clean_data = BashOperator(task_id="clean")
    enrich_data = BashOperator(task_id="enrich")
    
    clean_data >> enrich_data

# Set luồng chạy với cả cụm TaskGroup
start >> processing_group >> end
```

## ⚠️ Gotchas & Common Mistakes

- **Tham số `catchup=True`:** Mặc định của Airflow là `True`. Nếu bạn tạo một DAG mới tinh nhưng set `start_date` là từ 2 năm trước. Khi bật DAG lên, Airflow sẽ lập tức cố gắng kích hoạt TẤT CẢ các lịch chạy của 2 năm qua (hàng trăm bản chạy cùng lúc), làm treo cứng toàn bộ hệ thống Database và Server. **Luôn set `catchup=False`** trừ khi bạn thực sự muốn backfill data.
- **Top-level Code (Code ở ngoài phạm vi Task):** Bộ Scheduler của Airflow quét thư mục DAG liên tục (mặc định mỗi 30s-1 phút). Nếu bạn viết code tính toán nặng, kết nối DB ở *ngoài* khai báo Operator (top-level), CPU của máy chủ Scheduler sẽ bị vắt kiệt. **Chỉ đặt code thực thi bên trong Operator/Task.**

## 🔗 Related Notes

- [[airflow-overview]] — Hiểu về DAG là hiểu về tư duy cốt lõi Configuration as Code của Airflow.
- [[airflow-celery-executor]] — Để cú pháp mảng `[task_2, task_3]` thực sự chạy song song, bạn cần một Executor mạnh mẽ như Celery.

## 🧠 Quiz

**Q1: Tham số `schedule_interval="@daily"` kết hợp với `start_date=datetime(2024, 1, 1)` có ý nghĩa gì? Lần chạy thực tế đầu tiên (Execution Date) sẽ được kích hoạt vào thời điểm vật lý nào?**

<details>
<summary>👁️ Xem đáp án</summary>

Điều này gây bối rối cho rất nhiều người mới. Lần chạy đầu tiên mang nhãn Execution Date là `2024-01-01` sẽ KHÔNG CHẠY vào lúc 0h ngày 1/1/2024. Nó sẽ được Airflow kích hoạt thực sự vào lúc **00:00:00 ngày 2024-01-02** (Tức là khi khoảng thời gian của ngày 1/1 đã KẾT THÚC hoàn toàn). Khái niệm này gọi là "End of Data Interval". Bạn chỉ có thể tổng hợp dữ liệu của một ngày khi ngày đó đã đi qua.

</details>

---

**Q2: Làm sao để tái sử dụng một cấu hình kết nối DB (Database Credentials) cho hàng chục DAG mà không phải hardcode mật khẩu vào trong file Python?**

<details>
<summary>👁️ Xem đáp án</summary>

Airflow cung cấp tính năng **Connections** và **Variables**. Bạn cấu hình chuỗi kết nối DB cùng mật khẩu trong giao diện Admin Web UI của Airflow (nó sẽ mã hóa và lưu vào Metadata DB). Sau đó trong DAG Python, các Operators/Hooks sẽ chỉ cần gọi tên Connection ID (Ví dụ: `conn_id='my_postgres'`), Airflow sẽ tự động bóc tách thông tin bảo mật và cấp cho Task lúc chạy.

</details>

---
**Tags:** #data-engineering #orchestration #airflow #python #tool #intermediate
