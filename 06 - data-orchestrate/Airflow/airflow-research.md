---
tags:
  - tool
  - orchestration
---

![[AirflowLogo.png]]

> Tài liệu này nhắm mục đích, hướng đến những người chưa từng tiếp xúc, hoặc tiếp xúc ít với Airflow

Apache Airflow là một nền tảng mã nguồn mở cho việc phát triển, lập lịch và điều phối (orchestrator) và giám sát luồng công việc. Sau đó, tự động sắp xếp, chạy và theo dõi theo thứ tự và điều kiện đã định. Hệ thống chia thành 2 phần:

1. Thành phần cốt lõi (Core components): là những thành phần bắt buộc phải có
2. Thành phần tùy chọn (Optional Components): là những thành phần `có thể` được sử dụng khi triển khai các sản phầm production

Kiến trúc tổng quan của Apache airflow
![[AirflowArchitecture.png]]Thành phần cốt lõi của Airflow gồm 5 thành phần chính :

- `Scheduler` (bộ lập lịch): bộ lập lịch này có nhiệm vụ quét thư mục `dag` , kích hoạt dag đến đúng thời điểm (dựa vào định nghĩa trong dag qua tham số scheduler)
- `Executor` (bộ thực thi): Nhận lệnh từ Scheduler để chạy task. Có nhiều lại executor như là:
    - Sequential (Chỉ chạy một task duy nhất tại một thời điểm) Ex: T1→ run task1, T2→ run task2
    - Local( Chạy được **nhiều task song song** trên cùng 1 máy, tùy theo cấu hình `parallelism` (tổng số task có thể chạy cùng lúc trong toàn hệ thống) và `concurrency`( số task tối đa của một DAG có thể chạy cùng lúc), `max_active_runs_per_dag`: số DAG run được phép chạy cùng lúc). Ex: nếu bạn để `parallelism = 4`, Airflow sẽ chỉ chạy **4 task cùng lúc toàn cục**, dù bạn có 10 DAG.
    - Celery : Scheduler → Queue (Redis/RabbitMQ - 1 message broken) → Celery Workers. Scheduler sẽ đưa task vào hàng đợi, các worker là process riêng biệt, chạy ở nhiều máy nếu cần, liên tục lắng nghe queue. Khi có task, Worker lấy ra và thực thi.
    - Kubernets :
- `Webserver` (Giao diện người dùng): Trang Web UI để giám sát, khởi chạy hoặc kiểm tra kết quả task
- `Metadata Database` (bộ nhớ trung tâm): Lưu metadata: trạng thái task, DAG run, thời gian thực thi... Thường dùng PostgreSQL hoặc MySQL
- `DAG files` (Code định nghĩa workflow): Là các file `.py` chứa DAG – được đặt trong một thư mục để Airflow đọc

## Các khái niệm cốt lõi trong airflow

- DAG (Directed Acyclic Graph) Directed có nghĩa là có hướng, Acyclic là không chu trình. DAG là một tập hợp các task (thành phần nhỏ hơn cấu thành nên 1 DAG hoàn chỉnh) nó định nghĩa lên một workflow hoàn chỉnh . DAGs là đơn vị tổ chức chính trong Airflow, đại diện cho một pipeline dữ liệu hoặc một workflow có điểm bắt đầu và kết thúc. Tính "có hướng" (Directed) đảm bảo có một luồng rõ ràng giữa các task, trong khi tính "không chu trình" (Acyclic) ngăn chặn các phụ thuộc vòng lặp, đảm bảo workflow luôn có thể hoàn thành
- **Task:** Một task là một đơn vị công việc cơ bản trong một DAG. Mỗi task trong một DAG là một instance của một operator và được viết bằng Python. Các task có thể là bất cứ điều gì, từ chạy một hàm Python, thực thi lệnh bash, đến di chuyển dữ liệu giữa các hệ thống hoặc gọi API.
- **Operator:** Operators là các khối xây dựng của Airflow DAGs, chứa logic xử lý dữ liệu. Airflow cung cấp nhiều operator tích hợp sẵn cho các tác vụ phổ biến, ví dụ: `BashOperator` (thực thi lệnh bash), `PythonOperator` (gọi một hàm Python tùy ý), `EmailOperator` (gửi email), `PostgresOperator` (thực thi truy vấn SQL trên PostgreSQL). Khi bạn gọi một operator trong file DAG, bạn đang tạo ra một Task.
- **Sensor:** Sensors là một loại operator đặc biệt được thiết kế để chờ đợi một điều kiện cụ thể xảy ra trước khi cho phép các task downstream (phụ thuộc) tiếp tục thực thi. Ví dụ, `S3KeySensor` chờ một file xuất hiện trong S3 bucket, `HttpSensor` chờ phản hồi API, hoặc `SqlSensor` chờ một điều kiện trong cơ sở dữ liệu được đáp ứng. Sensors rất hữu ích cho các workflow dựa trên sự kiện, giúp tránh lãng phí tài nguyên bằng cách không chiếm giữ worker slot khi chờ đợi
- **Hook:** Hooks là các lớp trừu tượng (abstractions) cho các API cấp thấp, giúp kết nối dễ dàng với các hệ thống bên ngoài như HDFS, S3, PostgreSQL, v.v., mà không cần viết nhiều mã boilerplate. Hooks quản lý các kết nối và xác thực, cho phép Operators và Sensors tương tác hiệu quả với các dịch vụ bên ngoài
- **XComs (Cross-Communications):** XComs là một cơ chế cho phép các task trao đổi một lượng nhỏ metadata với nhau. Mặc định, các task trong Airflow hoàn toàn cô lập và có thể chạy trên các máy khác nhau. XComs giải quyết vấn đề này bằng cách cho phép task "push" (đẩy) dữ liệu vào một không gian chia sẻ trong metadata database và các task downstream có thể "pull" (kéo) dữ liệu đó. XComs được xác định bằng một khóa, task_id và dag_id mà nó đến từ. Chúng không được thiết kế để truyền tải lượng lớn dữ liệu như dataframe
- **Variables (Biến):** Variables là các cấu hình toàn cục hoặc các giá trị có thể chia sẻ giữa các DAG và task. Chúng được lưu trữ trong metadata database và có thể được truy cập thông qua UI, CLI hoặc trong mã DAG. Khác với XComs (là dữ liệu trên mỗi task instance và dành cho giao tiếp trong một DAG run), Variables là toàn cục và dùng cho cấu hình chung.
- **Params (Tham số):** Params cho phép truyền tham số vào DAG runs, giúp tạo các DAG động và linh hoạt hơn. Chúng có thể được định nghĩa ở cấp độ DAG hoặc task, và có thể được sử dụng để cung cấp một biểu mẫu UI để kích hoạt DAG.
- **Retries (Thử lại):** Airflow cung cấp cơ chế thử lại tự động cho các task khi chúng gặp lỗi tạm thời (ví dụ: lỗi mạng, hết thời gian). Tham số `retries` xác định số lần task sẽ thử lại, và `retry_delay` đặt khoảng thời gian chờ giữa các lần thử lại. Có thể cấu hình `retry_exponential_backoff` để tăng dần thời gian chờ giữa các lần thử lại.
- **Logging (Ghi nhật ký):** Airflow cung cấp hệ thống ghi nhật ký toàn diện để nắm bắt, lưu trữ và quản lý nhật ký thực thi cho DAGs, task và các thành phần hệ thống (Scheduler, Webserver). Nhật ký có thể được lưu trữ cục bộ hoặc trên các hệ thống từ xa như S3, GCS, giúp gỡ lỗi và giám sát hiệu quả.

## Cài đặt và thực hành

1. Hãy đảm bảo rằng bạn đã cái docker trên máy tính nếu chưa hãy xem và cài đặt [tại đây](https://docs.docker.com/desktop/setup/install/windows-install/), Khi đã cài đặt thành công, khởi chạy docker desktop

```bash
# Check to see if the installation was successful 
# when you using terminal or something like that
docker --version 
```

1. Tạo file docker-compose.yaml

```yaml
services:
  postgres:
    image: postgres:13
    environment:
      POSTGRES_USER: airflow
      POSTGRES_PASSWORD: airflow
      POSTGRES_DB: airflow
    volumes:
      - postgres_db:/var/lib/postgresql/data

  airflow:
    image: apache/airflow:2.8.1
    depends_on:
      - postgres
    environment:
      AIRFLOW__CORE__EXECUTOR: LocalExecutor
      AIRFLOW__CORE__SQL_ALCHEMY_CONN: postgresql+psycopg2://airflow:airflow@postgres/airflow
      AIRFLOW__CORE__LOAD_EXAMPLES: "false"
    volumes:
      - ./dags:/opt/airflow/dags
    ports:
      - "8080:8080"
    command: >
      bash -c "
        airflow db migrate &&
        airflow users create --username admin --firstname Admin --lastname User --role Admin --password admin --email admin@example.com &&
        airflow webserver &
        airflow scheduler
      "

volumes:
  postgres_db:

```

1. Cấu trúc thư mục

```yaml
.
├── docker-compose.yaml
└── dags/
    └── hello_dag.py  <-- DAG ví dụ đơn giản
```

1. file hello_dag.py

```python
from airflow import DAG
from airflow.operators.bash import BashOperator
from datetime import datetime

with DAG(dag_id="hello_dag", start_date=datetime(2024, 1, 1), schedule_interval="@daily", catchup=False) as dag:
    task = BashOperator(
        task_id="say_hello",
        bash_command="echo 'Hello, Airflow!'"
    )

```

1. chạy file bằng docker

```docker
docker-compose up -d
```

## Airflow toturial - Các lệnh, cú pháp cơ bản khi định nghĩa airflow

Cú pháp định nghĩa cơ bản định nghĩa DAG

Ta có thể định nghĩa DAG theo 3 cách như sau

1. Định nghĩa DAG bằng context manager (_**WITH**_)

```python
# import cac thu vien can thiet
from airflow import DAG 
from airflow.operators.dummy import DummyOperator # Operator don gian
from datetime import datetime 

# create a DAG with keyword DAG and some define in DAG param
with DAG(
	dag_id='my_dag_1', 
	start_date=datetime(2024,1,1), 
	scheduler_interval'@daily', 
	catchup=False
) as dag: 
	start = DummyOperator(task_id='start')
	end = DummyOperator(task_id='end')
	start >> end
```

1. Định nghĩa DAG bằng việc truyền trực tiếp vào DAG() và gán vào biến

```python
dag = DAG(
	dag_id='my_dag_2', 
	start_date=datetime(2024,1,1), 
	schedule_interval='@daily', 
	catchup=False
)

start = DummyOperator(task_id='start', dag=dag)
end = DummyOperator(task_id='end', dag=dag)
start >> end
```

1. Định nghĩa DAG thông qua decorator @dag (yêu cầu airlfow ≥ 2.0)

```python
from airflow.decorators import dag, task 

@dag(
	start_date=datetime(2025,1,1), 
	schedule_interval='@daily', 
	catchup=False
)
def my_dag_3():
	@task 
	def start():
		print("Start")
		
	@task 
	def end():
		print("end")
		
		start() >> end()
dag_instance= my_dag_3()		
```

### Hiểu các tham số sử dụng trong dag

`dag_id` : đây như là 1 định danh duy nhất trọng toàn bộ hệ thống airflow, không bao giờ được trùng với tên của dag khác

`start_date` : ngày bắt đầu thực hiện dag

`schedule_interval` : thời gain chạy dag định kỳ

`catchup` : thường đặt mặc định là False, nếu đặt là true nó sẽ tự động chạy lại nhwunxg ngày còn thiếu từ thời gian bắt đầu đến thời gian hiện tại

`retries` : số lần thử lại nếu dag lỗi

`retries_delay` : khoảng thời gian chờ giữa các lần thử lại

`default_args` : tham số thông tin của mỗi dag, có thể được sử dụng như sau

```python
default_args = {
    'owner': 'airflow',
    'retries': 1,
    'retry_delay': timedelta(minutes=5)
}

dag = DAG(
    dag_id='example_dag',
    default_args=default_args,
    start_date=datetime(2024, 1, 1),
    schedule_interval='@daily',
    catchup=False
)

```

### Thiết lập mỗi quan hệ giữa các task

dùng `>>` hoặc `set_downstream()` ví dụ

dùng `[]` các tassk chạy đồng thời

```python
task1 >> task2 # task1 chay xong roi moi den task2
task1 >> [task2, task3] >> task4 # task1 chay xong roi chay dong thoi task2, task3 sau do chay task4
```

### Nâng cao

Để cho gọn DAG hơn, bạn có thể chọn `TaskGroup` tức là sẽ góm tất các các task này thành 1 task duy nhất

```python
from airflow import DAG
from airflow.operators.dummy import DummyOperator
from airflow.utils.task_group import TaskGroup
from datetime import datetime

with DAG(
    dag_id="example_taskgroup",
    start_date=datetime(2024, 1, 1),
    schedule_interval="@daily",
    catchup=False,
) as dag:
    
    start = DummyOperator(task_id="start")

    with TaskGroup("processing_tasks", tooltip="Tasks for data processing") as processing_group:
        task_1 = DummyOperator(task_id="load_data")
        task_2 = DummyOperator(task_id="clean_data")
        task_3 = DummyOperator(task_id="transform_data")

        task_1 >> task_2 >> task_3

    end = DummyOperator(task_id="end")

    start >> processing_group >> end

```

`sensor` là một task “chờ đợi”- chỉ tiếp tục khi điều kiện xảy ra, ví dụ file tồn tại, DAG khác hoàn thành rồi mới chạy DAG này. Sẽ còn nhiều loại sensor khác

```python
# Ví dụ: FileSensor – chờ cho đến khi file tồn tại
from airflow.sensors.filesystem import FileSensor

wait_for_file = FileSensor(
    task_id="wait_for_file",
    filepath="/tmp/my_data.csv",
    poke_interval=30,   # mỗi 30s kiểm tra một lần
    timeout=600,        # nếu sau 10 phút vẫn chưa có thì fail
    mode="poke",        # hoặc "reschedule"
    dag=dag
)
```

`Variable` - cấu hình động thay vì hardcode

```python
## Lưu biến qua Web UI hoặc CLI:
airflow variables set my_key my_value
```

```python
# su dun trong dag 
from airflow.models import Variable
from airflow.operators.bash import BashOperator

my_val = Variable.get('my_key')

# ket hop voi template
print_val = BashOperator(
    task_id="print_val",
    bash_command="echo {{ var.value.my_key }}",
    dag=dag
)
```

`Connection` Lưu thông tin kết nối bảo mật. Airflo lưu các thông tin như DB URL, API key, trong giao diện Admin > Connections (sẽ phải đăng nhập bằng tài khoản admin)