---
tags:
  - cdc
  - data-movement
  - architecture
updated: 2026-04-19
related:
  - "[[Debezium - CDC Platform]]"
  - "[[File Format]]"
  - "[[Table Format]]"
---


# Change Data Capture (CDC) và Chiến lược lưu trữ thay đổi dữ liệu

## 1. Tóm tắt điều hành (Executive Summary)

Change Data Capture (CDC) là kỹ thuật theo dõi và ghi nhận các thay đổi dữ liệu (INSERT, UPDATE, DELETE) trong cơ sở dữ liệu khi chúng diễn ra, thay vì quét toàn bộ bảng dữ liệu. Nhờ đó, CDC cho phép đồng bộ hóa dữ liệu gần như theo thời gian thực (near-real-time) giữa các hệ thống, cung cấp thông tin kịp thời cho phân tích, báo cáo, hay ứng dụng downstream mà không gây tải lớn cho hệ thống nguồn. So với ETL theo lô truyền thống (batch ETL), CDC giảm độ trễ cập nhật và chỉ xử lý những thay đổi mới, giúp tiết kiệm tài nguyên và giảm độ phức tạp của pipeline. CDC phù hợp với các kiến trúc event-driven và microservices, hỗ trợ mạnh mẽ cho các kịch bản như cập nhật kho dữ liệu thời gian thực, phân tích vận hành, và di chuyển dữ liệu mà không gián đoạn hệ thống.  


Mặc dù CDC yêu cầu kiến trúc phức tạp hơn, nhưng với công nghệ hiện nay (Debezium, Kafka Connect, Data Lakehouse, dịch vụ CDC trên đám mây, vv.), nó mang lại khả năng mở rộng, chịu lỗi và đáp ứng nhanh chóng. Báo cáo này sẽ phân tích chi tiết về CDC: từ cơ sở khái niệm đến triển khai kỹ thuật, so sánh với các chiến lược lưu trữ truyền thống (SCD Type 1/2), cùng các công cụ phổ biến (Debezium, AWS DMS, Oracle GoldenGate, Snowflake Streams, Fivetran, Hevo…), ví dụ cấu hình, và các lưu ý quan trọng (schema evolution, idempotency, exactly-once, độ trễ, chi phí,…). Nội dung được trình bày song ngữ Việt-Anh thân thiện với ghi chú Obsidian, bao gồm cả bảng so sánh, ví dụ code, checklist và sơ đồ Mermaid.  

## 2. Động lực sử dụng CDC

CDC ra đời để giải quyết nhu cầu **đồng bộ dữ liệu thời gian thực** trong các hệ thống hiện đại. Trong kiến trúc dữ liệu truyền thống (batch), các luồng ETL chỉ chạy định kỳ (hàng giờ, ngày) và dễ dẫn đến dữ liệu cũ (stale data), độ trễ lớn, cũng như xử lý thừa nhiều dữ liệu không thay đổi. CDC cho phép **đồng bộ liên tục và tăng dần** (incremental) chỉ các bản ghi thay đổi (thêm/cập nhật/xóa) thay vì toàn bộ dataset【11†L61-L64】【27†L107-L112】.  


- **Độ trễ thấp (Low latency):** CDC cung cấp dữ liệu gần thời gian thực cho kho dữ liệu, dashboard, hay hệ thống phân tích, đáp ứng tốt nhu cầu vận hành và ra quyết định nhanh. Ví dụ, CDC giúp cung cấp thông tin bán hàng, trạng thái đơn hàng ngay lập tức thay vì chờ đến lần chạy batch kế tiếp【27†L107-L112】【11†L61-L64】.  

- **Giảm tải hệ thống nguồn:** Vì chỉ xử lý các thay đổi, CDC không làm chậm hệ thống sản xuất khi so sánh với truy vấn toàn bộ bảng. CDC tận dụng transaction log của DB để lấy dữ liệu thay đổi, nên ít tốn I/O hơn quét (scan) toàn bộ bảng.  

- **Đồng nhất dữ liệu:** CDC đảm bảo các hệ thống đích luôn gần nhất dữ liệu gốc, đồng thời hỗ trợ chế độ **eventual consistency** cho các ứng dụng phân tán. Trong nhiều kịch bản (ví dụ microservices, phân tích thời gian thực, IoT), dữ liệu cần được cập nhật liên tục và nhất quán ở mức chấp nhận được. Các bản ghi thay đổi được ghi lại có thể giúp tái hiện trạng thái quá khứ phục vụ audit/gov cũng như phân tích.  

- **Hỗ trợ khối lượng lớn:** CDC thuận lợi cho kiến trúc **phân tán / streaming**. Tổ hợp CDC với các nền tảng streaming (Kafka, Flink, Spark Streaming, v.v.) tạo thành pipeline có khả năng mở rộng cao, chịu lỗi và xử lý song song tốt.  

- **Trường hợp sử dụng:** CDC phổ biến trong đồng bộ hóa **Data Warehouse/Lakehouse** theo thời gian thực, tích hợp hệ thống (ERP/CRM), xây dựng kho sự kiện (event store), cơ sở dữ liệu phản chiếu (replica), và di chuyển dữ liệu (data migration) với downtime tối thiểu【39†L203-L212】【39†L269-L276】.  


Ngược lại, CDC có nhược điểm là độ phức tạp triển khai cao hơn so với ETL đơn giản. Cần lưu trữ các bản ghi sự kiện (có thể lớn), đảm bảo sắp xếp (ordering) và tính đúng một lần (exactly-once) cho các bản ghi, cũng như xử lý đồng bộ ràng buộc khóa ngoại/hóa đơn... Tuy vậy, lợi ích về hiệu suất và tính kịp thời dữ liệu thường lớn hơn chi phí này【11†L61-L64】【39†L269-L276】.

## 3. Định nghĩa và khái niệm

### 3.1 Change Data Capture (CDC) và Change Detection

**CDC** là khái niệm dùng để chỉ phương thức **xác định và thu thập các thay đổi dữ liệu** từ nguồn (thường là cơ sở dữ liệu) và chuyển các thay đổi này tới hệ thống đích gần như ngay lập tức【7†L153-L161】. Thay vì sao chép lại toàn bộ dữ liệu (full copy), CDC chỉ ghi nhận các thao tác **INSERT/UPDATE/DELETE** kể từ thời điểm đồng bộ trước đó【7†L153-L161】【9†L33-L36】. Ví dụ, theo AWS, “CDC is the process of capturing changes to data from a database and publishing them to an event stream”【1†L51-L58】. Điều này cho phép **hệ thống đích** (data warehouse, kho lưu trữ dữ liệu, ứng dụng sự kiện, v.v.) tiêu thụ các bản tin (messages) thay đổi và cập nhật kịp thời. 
  
CDC thường dựa vào các kỹ thuật như **đọc transaction log** của DB (log-based CDC), hoặc **trigger / timestamp** để phát hiện thay đổi, hoặc **polling** (định kỳ so sánh snapshot). Các sự kiện thay đổi được gọi là “change events”, chứa thông tin trước/sau của bản ghi, cùng metadata như timestamp, tên bảng, v.v. Ví dụ, Debezium (một công cụ CDC nổi tiếng) phát ra các event dạng JSON với các trường `before` và `after` ghi trạng thái dữ liệu trước và sau khi thay đổi【20†L1510-L1518】【20†L1523-L1531】, và trường `op` chỉ loại phép (c=insert, u=update, d=delete, r=snapshot)【】.  


**Change Detection** (phát hiện thay đổi) là quá trình xác định xem dữ liệu đã thay đổi hay chưa, thường là bước đầu của CDC. Có thể dùng so sánh checksum/Hash (như CDC theo hash trong ADF), hoặc dùng thời gian sửa đổi (`last_modified`). Tuy nhiên, phương pháp chính hiệu quả nhất hiện nay là đọc log giao dịch (transaction log) hoặc trigger. Khi thay đổi xảy ra, hệ thống CDC ghi nhận và đẩy một message hoặc ghi vào một bảng trung gian để downstream xử lý.  

  

### 3.2 Slowly Changing Dimensions (SCD) và Xử lý tăng dần (Incremental Processing)

**SCD (Slowly Changing Dimensions)** là phương pháp truyền thống trong Data Warehousing để lưu trữ lịch sử thay đổi của các bảng dimension. Trong SCD:  

- **SCD Type 1:** Khi có thay đổi trong dimension (ví dụ cập nhật tên khách hàng), hệ thống **ghi đè trực tiếp** giá trị mới lên bản ghi hiện tại và **không giữ lịch sử cũ**【35†L72-L76】【4†L232-L239】. Mọi truy vấn chỉ thấy dữ liệu mới nhất; đây là cách đơn giản nhất nhưng không hỗ trợ audit hay truy vấn theo thời gian.  

- **SCD Type 2:** Mỗi khi dữ liệu thay đổi, hệ thống **chèn thêm một bản ghi mới** cho giá trị mới và đánh dấu bản ghi cũ là không còn hiệu lực (thường bằng cột timestamp hoặc cột `IsActive`)【35†L72-L76】【4†L261-L269】. Như vậy toàn bộ lịch sử (full history) của dimension được lưu lại, cho phép truy vấn theo thời gian (time travel) và đáp ứng yêu cầu audit. Tuy nhiên, bảng dimension sẽ tăng kích thước, phức tạp khi truy vấn.  

- **SCD Type 3:** Lưu một số phiên bản cũ hạn chế (chẳng hạn giữ giá trị cũ nhất và mới nhất trong cùng một dòng). Cách này hiếm dùng vì khó mở rộng.  

  

**Xử lý tăng dần (Incremental Processing)** đề cập đến cách thức chỉ xử lý **dữ liệu mới hoặc đã thay đổi** kể từ lần thực thi trước đó. Trong một pipeline ETL/ELT có sử dụng CDC, chỉ các bản ghi thay đổi được đẩy xuống dưới, thay vì load toàn bộ dữ liệu. Điều này **giảm độ trễ** và **tối ưu hóa tài nguyên** hệ thống vì tránh xử lý lại dữ liệu không đổi【11†L61-L64】. Ví dụ, Dev.to giải thích: “CDC enables continuous synchronization and incremental processing: only changed rows are propagated, lowering latency and load”【11†L61-L64】. Các nền tảng Data Lakehouse (như Delta Lake) thường có cơ chế incremental cũng như CDC để cập nhật các bảng theo kiểu merge/upsert.  

  

## 4. Các mẫu kiến trúc CDC

  

### 4.1 CDC dựa trên Log (Log-based CDC)

Log-based CDC là phương pháp tối ưu về hiệu suất và độ chính xác. Nó **đọc trực tiếp log giao dịch** (transaction log) của cơ sở dữ liệu (như MySQL binlog, PostgreSQL WAL, Oracle redo logs, SQL Server CDC/transaction log), từ đó phát hiện thay đổi một cách chính xác và theo thứ tự thực hiện【9†L68-L72】【11†L73-L81】. Do không can thiệp vào các bảng dữ liệu chính, phương pháp này không làm tăng tải cho DB. Debezium, Maxwell’s Daemon, và nhiều công cụ CDC hiện đại đều dùng log-based CDC nếu DB hỗ trợ. Ví dụ, Debezium MySQL Connector sử dụng log-based để đảm bảo ordering và hiệu năng【11†L73-L81】.  

### 4.2 CDC dựa trên Trigger

Trigger-based CDC dùng **trigger trên bảng nguồn** để ghi lại sự kiện thay đổi vào một bảng log trung gian. Mỗi lần INSERT/UPDATE/DELETE trên bảng nguồn sẽ kích hoạt trigger ghi thông tin thay đổi vào. Ưu điểm: dễ triển khai với các DB không có hỗ trợ log-based. Nhược điểm: Tăng tải cho hệ thống (mỗi ghi trigger đều thêm ghi vào log), và phải xử lý trigger cho tất cả bảng mong muốn【9†L74-L78】. Thường chỉ dùng khi không thể dùng log-based (ví dụ trên những DB không cung cấp log truy cập như một số NoSQL).  


### 4.3 CDC dựa trên Timestamp / Polling (High-watermark CDC)

Phương pháp này định kỳ (polling) quét dữ liệu trên bảng và **dựa vào cột timestamp** hoặc watermark để phát hiện dòng mới/cập nhật (ví dụ so sánh `last_modified > previous_sync_time`). Nó **không cần quyền đặc biệt** trên DB (chỉ cần cột timestamp hợp lệ), nhưng độ trễ thường lớn hơn vì phải chạy theo lịch. Nếu có transaction thay đổi mà không cập nhật cột timestamp đúng cách thì sẽ bị bỏ sót【9†L79-L87】. Bên cạnh đó, CDC theo kiểu batch/polling (truy vấn định kỳ) tương tự ETL truyền thống, thường hiệu quả kém với khối lượng thay đổi lớn.  

  

### 4.4 Event Sourcing và CDC

Event Sourcing là một pattern tương tự: mọi thay đổi của hệ thống được ghi dưới dạng **domain events** và lưu trong một event log như nguồn sự thật. Điểm khác biệt chính là Event Sourcing lưu các sự kiện nghiệp vụ (business events), trong khi CDC tạo các sự kiện thay đổi (change events) từ **log giao dịch** của cơ sở dữ liệu【41†L147-L154】. Cả hai đều sinh ra chuỗi sự kiện có thể tái dựng trạng thái hệ thống. Trong khi Event Sourcing phụ thuộc hoàn toàn vào event log để xây dựng trạng thái, CDC phụ thuộc vào DB log như nguồn chuẩn【41†L147-L154】. Ở cấp độ kiến trúc, cả hai đều có thể kết hợp với CQRS để tách viết/đọc.  

  

### 4.5 CDC tích hợp với Data Lakehouse / Stream Processing

Nhiều hệ thống hiện đại kết hợp CDC với kiến trúc data lakehouse hoặc stream processing. Ví dụ:  

- **CDC + Apache Kafka:** CDC ghi các sự kiện vào Kafka topic, các ứng dụng downstream (Spark, Flink, Kafka Streams, microservices) tiêu thụ để cập nhật kho dữ liệu hoặc bảng OLAP. Phương pháp này phổ biến vì Kafka hỗ trợ buffering, partitioning, fault-tolerance.  

- **CDC + Spark/Flink:** Các nền tảng này xử lý luồng sự kiện (stream) để thực hiện các phép tính liên tục (stateful processing, windowing, watermark) và có thể sinh ra dữ liệu cuối cùng trong kho dữ liệu hay bảng ngày (time series).  

- **CDC + Lakehouse (Delta Lake / Iceberg):** Nhiều nhà cung cấp (như Databricks) cho phép sử dụng CDC để cập nhật incremental các bảng trong data lake (Bronze/Silver/Gold layers). Ví dụ, Delta Lake cho phép dùng lệnh `MERGE` hoặc chức năng Change Data Feed để apply sự kiện CDC vào bảng Delta【43†L228-L236】【43†L269-L275】. Databricks Delta Live Tables mới hỗ trợ trực tiếp câu lệnh `APPLY CHANGES INTO` để đồng bộ các event thay đổi vào bảng chỉ định một cách tự động, xử lý cả dữ liệu tới trễ【43†L243-L252】【43†L269-L275】.  

- **CDC trong các kiến trúc event-driven:** Kết hợp với Outbox Pattern và Event Bus, CDC có thể đưa sự kiện từ DB vào hệ thống Message/Event-Driven (ví dụ lưu transaction log vào message queue).  

  

```mermaid

flowchart TB

    DB[(Source Database)]

    log[Transaction Log / Binlog]

    CDC[Debezium / CDC Connector]

    Kafka[(Apache Kafka Topic)]

    Processor[[Stream Processor (Flink/Spark)]]

    DW[(Data Warehouse / Lakehouse)]

  

    DB -- Transaction Changes --> log

    log --> CDC

    CDC --> Kafka

    Kafka --> Processor

    Processor --> DW

    style DB fill:#f9f,stroke:#333,stroke-width:1px

    style DW fill:#bbf,stroke:#333,stroke-width:1px

```

  

## 5. Triển khai kỹ thuật CDC

  

### 5.1 Debezium & Kafka Connect

Debezium là một nền tảng mã nguồn mở phổ biến để triển khai CDC, đặc biệt theo mô hình **log-based**. Debezium tích hợp với **Kafka Connect**: mỗi Connector (MySQL, PostgreSQL, SQL Server, Oracle, MongoDB, v.v.) kết nối trực tiếp đến database, đọc log giao dịch (binlog, WAL, giao dịch SQL Server) và phát ra sự kiện vào Kafka topic. Debezium hỗ trợ mạnh việc giữ lịch sử thay đổi qua schema registry (gắn schema Avro/JSON cho mỗi message) để downstream hiểu được dữ liệu thay đổi theo thời gian.

  

Ví dụ cấu hình connector Debezium MySQL (mẫu):  

  

```json

{

  "name": "mysql-connector-example",

  "config": {

    "connector.class": "io.debezium.connector.mysql.MySqlConnector",

    "database.hostname": "mysql-host",

    "database.port": "3306",

    "database.user": "debezium",

    "database.password": "dbz_pass",

    "database.server.id": "184055",

    "topic.prefix": "dbserver1",

    "database.include.list": "inventory",

    "schema.history.internal.kafka.bootstrap.servers": "kafka:9092",

    "schema.history.internal.kafka.topic": "schemahistory.inventory"

  }

}

```  

  

Các thuộc tính chính bao gồm: `connector.class` (lớp Debezium Connector), `database.hostname/port/user/password`, `database.server.id` (ID duy nhất trong cluster), `topic.prefix` (tiền tố tên topic Kafka), `database.include.list` (danh sách DB theo dõi)【45†L4243-L4252】. Sau khi gửi cấu hình này đến Kafka Connect (qua REST API), Connector sẽ khởi tạo snapshot ban đầu của DB (nếu thiết lập) và sau đó ghi lại các thay đổi liên tục. Debezium phát ra bản ghi sự kiện có dạng JSON như sau (ví dụ insert):  

  

```json

{

  "schema": {...},

  "payload": {

    "before": null,

    "after": {

      "id": 1004,

      "first_name": "Anne",

      "last_name": "Kretchmar",

      "email": "annek@example.org"

    },

    "source": {...},

    "op": "c",

    "ts_ms": 1620000000000

  }

}

```  

  

Trong đó `op` cho biết thao tác (`c`=create/insert, `u`=update, `d`=delete, `r`=snapshot)【20†L1510-L1518】; `before` chứa dữ liệu trước khi thay đổi (null nếu insert), `after` chứa dữ liệu sau thay đổi【20†L1510-L1518】. Trường `source` và `ts_ms` mang metadata (nguồn, vị trí binlog, timestamp). Debezium đảm bảo schema của các event được cập nhật nếu có DDL xảy ra, giúp người dùng nắm đúng cấu trúc bảng tại mỗi thời điểm【20†L1552-L1559】. Ví dụ, khi có lệnh `ALTER TABLE`, Debezium tự động ghi nhận và cập nhật schema của event, đảm bảo các message sau có cấu trúc mới nhất.

  

### AWS Database Migration Service (DMS)

AWS DMS là dịch vụ được cung cấp bởi Amazon để di chuyển và đồng bộ hóa dữ liệu giữa các nguồn/dịch vụ. DMS hỗ trợ CDC bằng cách đọc transaction log từ các nguồn tương thích (Amazon RDS, Aurora, DynamoDB, SQL Server, Oracle, MySQL, PostgreSQL, v.v.)【47†L35-L44】. Ví dụ: với Oracle, DMS sử dụng LogMiner; với SQL Server, dùng MS-CDC và hàm `fn_dblog()` để đọc LSN; với MySQL, đọc binlog; với PostgreSQL, dùng logical replication slots【47†L39-L47】.  

  

DMS cho phép hai loại tác vụ chính: **Full load + CDC** (chạy tải đầy đủ ban đầu rồi tiếp tục CDC) hoặc **CDC-only** (chỉ bắt đầu từ sau khi dữ liệu đã có sẵn)【47†L72-L79】. Dữ liệu CDC được truyền đến đích (có thể là RDS khác, Redshift, S3, v.v.) với việc AWS DMS xử lý việc đọc log, chuyển đổi định dạng và ghi chép. DMS cũng hỗ trợ nhiều tùy chọn về mapping kiểu dữ liệu, kiểm tra nhất quán, và có thể tùy chỉnh điểm bắt đầu CDC (như thời điểm cụ thể hoặc log sequence).

  

### Oracle GoldenGate

Oracle GoldenGate là giải pháp CDC thương mại của Oracle, hỗ trợ cả Oracle Database lẫn nhiều nguồn khác (MySQL, SQL Server, v.v.) trên quy mô doanh nghiệp. GoldenGate cho phép thu thập thay đổi từ redo log, stream đi qua mạng và apply vào target như replication hoặc trail. GoldenGate mạnh ở khả năng chịu tải cao, tính mở rộng, và tích hợp sâu với Oracle. Tuy nhiên nó là sản phẩm trả phí và đòi hỏi licensing, thường phù hợp với các tổ chức lớn. (Tham khảo: Oracle GoldenGate documentation).

  

### SQL Server CDC

SQL Server có tính năng CDC tích hợp (phải bật thủ công). CDC SQL Server theo dõi sự thay đổi bằng cách ghi vào các bảng hệ thống (`cdc.<capture_instance>_CT`), từ đó ứng dụng bên ngoài (như DMS hoặc ETL) có thể truy vấn hàm hệ thống `fn_cdc_get_all_changes()` để lấy các bản ghi đã thay đổi kể từ điểm LSN trước. Mặc dù không yêu cầu Kafka, nhưng SDK hay plugin như Debezium cũng có thể đọc dữ liệu từ SQL Server CDC bằng transaction log. Lưu ý, SQL Server CDC thường yêu cầu phiên bản Enterprise hoặc tính năng tương đương (tùy license).

  

### Snowflake Streams

Snowflake cung cấp cơ chế **Streams** để theo dõi CDC ngay trong Snowflake. Một **Snowflake Stream** gắn với một table và ghi lại tất cả thao tác DML (INSERT, UPDATE, DELETE) kể từ điểm tạo stream【31†L118-L127】. Stream tạo ra một "change table" có thể truy vấn, chứa các record `before`/`after` của mỗi thay đổi, cộng thêm metadata. Ví dụ, khi tạo stream trên bảng A, bất kỳ cập nhật nào cũng sẽ làm sinh ra bản ghi trong stream. Người dùng có thể truy vấn stream như một table để lấy các thay đổi mới. Việc này giống CDC nhưng được tích hợp sẵn; stream chỉ lưu offset và metadata, dựa trên versioning của Snowflake. Lưu ý: Snowflake Streams không chứa dữ liệu chính, mà đánh dấu điểm (offset) và trả về bản ghi thay đổi dựa trên lịch sử versioning của table【31†L148-L157】.

  

### Các công cụ CDC khác (Fivetran, Hevo...)

Ngoài các công cụ trên, có nhiều dịch vụ thương mại cung cấp CDC như **Fivetran**, **Hevo Data**, **Striim**, **Qlik Replicate**, **AWS Glue** (CDC connectors), v.v. Chúng thường làm nhiệm vụ như một “CDC Agent” pull dữ liệu thay đổi từ nhiều nguồn và đẩy vào đích (warehouse, lake, Kafka). Ví dụ, Fivetran sử dụng cơ chế log-based để tự động hóa toàn bộ quá trình CDC trên hàng trăm nguồn dữ liệu, giúp giảm công sức vận hành【49†L55-L63】. Hevo cũng cung cấp hướng dẫn tích hợp CDC cho nhiều DB. Các công cụ này thường thân thiện, cài đặt nhanh nhưng có chi phí bản quyền/thuê.

  

## Chi tiết triển khai

  

### Ví dụ cấu hình và đoạn code mẫu

- **Debezium (Kafka Connect):** Đã trình bày ở trên ví dụ JSON connector MySQL. Tương tự, Debezium có Connector riêng cho PostgreSQL (`io.debezium.connector.postgresql.PostgresConnector`), SQL Server, Oracle, MongoDB,... Mỗi connector sẽ có các cấu hình tương tự (hostname, user/password, server.id, schema.include, v.v.)【45†L4243-L4252】.  

- **SQL snippet:** Dưới đây là ví dụ câu SQL sử dụng CDC SQL Server để lấy các thay đổi trong bảng `customers` kể từ LSN trước:

  ```sql

  SELECT *

  FROM cdc.fn_cdc_get_all_changes_dbo_customers(

        @from_lsn, @to_lsn, 'all');

  ```  

- **Debezium connector (JSON):** Ví dụ một payload Debezium khi ghi Xóa bản ghi:

  ```json

  {

    "schema": {...},

    "payload": {

      "before": {"id": 1004, "first_name": "Anne", ...},

      "after": null,

      "source": {...},

      "op": "d",

      "ts_ms": 1620001234567

    }

  }

  ```  

- **Mermaid architecture (ví dụ):**  

  ```mermaid

  graph LR

    subgraph Source

      MySQL[(MySQL DB)]

    end

    subgraph CDC Connector

      Debezium[(Debezium Connector)]

    end

    subgraph Stream

      Kafka[(Kafka Topics)]

    end

    subgraph Consumers

      Spark[[Spark Streaming]]

      Snowflake[[Snowflake]]

    end

    MySQL --> Debezium --> Kafka --> Spark

    Kafka --> Snowflake

  ```

  (Lưu ý: Đây chỉ là sơ đồ mẫu minh họa luồng CDC từ MySQL qua Debezium/Kafka đến Spark và Snowflake.)  

  

### Xử lý DDL và Schema Evolution

CDC cần xem xét **thay đổi schema (DDL)** ở source. Các công cụ CDC hiện đại (Debezium, DMS, GoldenGate) thường ghi lại các lệnh DDL và đồng bộ schema với event downstream. Ví dụ, Debezium cập nhật schema của các event nếu bảng bị `ALTER`【20†L1552-L1559】. Điều này có nghĩa một topic Kafka có thể chứa sự kiện với nhiều phiên bản schema khác nhau theo thời gian. Nếu sử dụng định dạng như Avro/Protobuf kèm Schema Registry, việc này sẽ nhỏ gọn và hỗ trợ schema evolution. Người dùng cũng phải thiết kế target (Data Warehouse/table) sao cho tương thích (ví dụ dùng kiểu dynamic JSON hoặc kỹ thuật merge schema).  

  

### Xử lý DELETE/UPDATE và Idempotency

Khi có UPDATE/DELETE, CDC event thường chứa cả thông tin trước (`before`) và sau (`after`). Ở phía đích, để đảm bảo nhất quán, các event này nên được áp dụng như **upsert** (INSERT hoặc UPDATE theo khóa chính). Đối với UPDATE, có thể dùng `MERGE` hoặc câu lệnh UPSERT. Đối với DELETE, cần xóa bản ghi tương ứng ở đích nếu phù hợp.

  

Để tránh trùng lặp khi có retry/failover, hệ thống đích nên **idempotent**: ví dụ sử dụng khóa chính (primary key) và hoạt động UPSERT. Debezium khuyến khích thiết kế sink idempotent và tận dụng cơ chế **at-least-once** của Kafka, rồi đảm bảo tính đúng một lần bằng cách sử dụng phép ghi hỗ trợ transaction hoặc ghi nhận offset một cách an toàn【13†L222-L229】. Kafka Connect (với các sink connector) có thể cấu hình transactional hoặc sử dụng các API upsert (ví dụ Snowflake Connector) để đảm bảo mỗi sự kiện chỉ ảnh hưởng đúng một lần. Nếu có sự cố, event trùng có thể được quét qua key chính mà không sinh bản sao mới.  

  

### Ordering và Watermarking

CDC từ log thường **đúng thứ tự** theo transaction. Debezium bảo đảm thứ tự các bản ghi thay đổi trong cùng một transaction. Để đảm bảo thứ tự toàn cục cho một đối tượng (ví dụ cùng một khách hàng), Kafka topic có thể được **partition** theo khóa chính (như ID) sao cho toàn bộ sự kiện cho một ID nằm trong một partition, từ đó consumer sẽ tiêu thụ đúng thứ tự【11†L162-L169】. Đối với hệ thống stream (Kafka Streams, Flink), ta có thể thiết lập watermark (dấu mốc thời gian) dựa trên `ts_ms` hoặc timestamp ứng dụng để xử lý out-of-order hoặc window.  

  

### Backpressure và Exactly-once

Trong pipeline CDC (đặc biệt dùng Kafka Connect), có thể xảy ra **backpressure** khi downstream (sink) chậm hơn source. Ví dụ, Kafka Connect có thể cố retry nếu không ghi được sink, dẫn đến tích tụ. Phần backpressure thường được xử lý ở tầng Kafka (bộ nhớ đệm) và hệ thống deploy (giảm tốc độ producer). Để đảm bảo **exactly-once** thì cần thiết kế hợp đồng giữa at-least-once và idempotent sink: Kafka cung cấp luôn at-least-once, nên chúng ta dùng máy chủ hỗ trợ transaction hoặc ghi idempotent (như Postgres UPSERT, hoặc sink transactional như JDBC sink enable debezium 'transactional.id')【13†L222-L229】. Theo lời khuyên chung: *“Thiết kế hệ thống đích idempotent (sử dụng upsert theo khóa chính) và tận dụng tính năng transactional hoặc ghi transactional để hướng tới exactly-once”*【13†L222-L229】. Ngoài ra, có thể sử dụng **dead-letter queue (DLQ)** cho các sự kiện không xử lý được (ví dụ dữ liệu lỗi).  

  

### Độ trễ và Throughput

- **Độ trễ:** CDC có thể đạt gần real-time, phụ thuộc vào tần suất đọc log và xử lý downstream. Ví dụ, với Debezium + Kafka, độ trễ thường trong vài giây (hoặc nhỏ hơn nếu cấu hình caching thích hợp). Các công cụ như Kafka Connect có thể xử lý hàng nghìn hoặc hàng triệu sự kiện mỗi giây tùy hardware.  

- **Thông lượng (Throughput):** Cần điều chỉnh số lượng tasks (concurrency) trong Kafka Connect. Debezium khuyến nghị 1 task/connector cho một transaction log MySQL, nhưng với Kafka và nhiều partitions, có thể scale out nhiều instance. Thước đo quan trọng là *binlog throughput* và độ lớn event. Cần theo dõi consumer lag (chia sẻ giữa producer và consumer) để tránh tụt hậu.  

  

## Chiến lược lưu trữ và SCD

  

Trong CDC, dữ liệu thay đổi thường được lưu trữ dưới dạng event log. Tuy nhiên, cách thức lưu dữ liệu thay đổi vào kho hoặc bảng báo cáo phụ thuộc vào use case:  

  

- **Lưu theo SCD Type 1:** Nếu không cần giữ lịch sử, hệ thống đích chỉ lưu *current state*. Khi có event, dữ liệu cũ được ghi đè. Lưu ý: không thể truy vấn lịch sử.  

- **Lưu theo SCD Type 2:** Tạo bản ghi mới cho mỗi thay đổi và đánh dấu bản ghi cũ (qua các cột như `valid_from/valid_to` hoặc `IsCurrent`). CDC phổ biến nhất kết hợp kiểu này, nhất là với kho dữ liệu. Ví dụ, khi ingest CDC vào bảng dimension, ta merge event: cập nhật bản ghi cũ thành hết hiệu lực và chèn bản ghi mới.  

- **Lưu event stream:** Có thể lưu nguyên event CDC (ví dụ vào Kafka topic, Delta Lake bronze table hoặc event store) để downstream tuỳ chọn apply. Hoặc nén sự kiện vào định dạng Parquet/Avro trên S3.  

- **So sánh ảnh hưởng lưu trữ:** SCD1 tiết kiệm nhất, chỉ lưu 1 bản ghi. SCD2 gấp đôi (hoặc hơn) dữ liệu theo số phiên bản. CDC incremental (chỉ lưu event) tiêu thụ lưu trữ theo số event (có thể rất lớn nếu transaction nhiều).  

  

**Bảng so sánh chung:** (ví dụ)

  

| Loại      | Use case                          | Ưu điểm                                   | Nhược điểm                                  | Ảnh hưởng lưu trữ      | Mẫu truy vấn                     | Bảo lưu lịch sử    |

|-----------|-----------------------------------|-------------------------------------------|---------------------------------------------|------------------------|-----------------------------------|-------------------|

| SCD Type 1 | Khi lịch sử không cần thiết, cập nhật giá trị nhanh  | Đơn giản, lưu trữ nhỏ, tốc độ cập nhật cao | Mất thông tin lịch sử, không thể truy vấn quá khứ | Chỉ lưu trạng thái hiện tại  | Truy vấn thông thường            | Không giữ       |

| SCD Type 2 | Khi cần lịch sử đầy đủ (audit, phân tích theo thời gian) | Giữ đầy đủ lịch sử, truy vấn time-travel | Dữ liệu tăng nhanh, truy vấn phức tạp (cần filter thời gian) | Lưu cả phiên bản cũ và mới | Truy vấn phức hợp (xác định current/phiên bản) | Giữ toàn bộ   |

| CDC incremental | Đồng bộ dữ liệu real-time, pipelines streaming | Latency thấp, tải nguồn thấp, linh hoạt | Phức tạp triển khai, cần xử lý ordering, idempotency | Lưu event (có thể tốn nhiều nếu transaction cao) | Truy vấn streaming / incremental (ví dụ MERGE) | Tùy ý (thường đầy đủ dưới dạng event) |

  

Tóm lại, chiến lược lưu trữ kết hợp CDC với SCD rất phổ biến: CDC tạo sự kiện incremental, sau đó ETL/ELT “apply” vào bảng SCD2. Hệ thống cũng có thể lưu trực tiếp lên data lake table (như Delta/Iceberg) rồi sử dụng câu lệnh merge trên dữ liệu đó.  

  

## Di chuyển dữ liệu và đối chiếu (Migration & Reconciliation)

  

Khi triển khai CDC trong quá trình di chuyển hoặc nâng cấp hệ thống, thường dùng **initial load + ongoing replication**: đầu tiên thực hiện sao chép toàn bộ dữ liệu (full load), sau đó bật CDC để theo dõi thay đổi (CDC-only). Điều này giúp giảm downtime cho migration. Ví dụ, AWS DMS hỗ trợ mô hình này【47†L72-L80】.  

  

Khi chạy song song, cần chú ý khóa thời điểm snapshot và CDC: Ví dụ, Debezium có khái niệm *snapshot* khi khởi động connector lần đầu, đảm bảo downstream có bức tranh nhất quán từ thời điểm đó. Để đối chiếu (data reconciliation), ta có thể so sánh checksum hoặc đếm bản ghi ở source và target định kỳ. Sau cùng, nên thực hiện validation (ví dụ: so sánh tổng hash mỗi bảng, báo cáo sai lệch) để đảm bảo không mất mát dữ liệu.  

  

CDC cũng hỗ trợ **thử nghiệm canary**: deploy song song pipeline batch cũ và pipeline CDC mới để so sánh kết quả. Hoặc dùng **time-travel** (nếu DB hỗ trợ) để kiểm tra dữ liệu ở các thời điểm xác định.  

  

## Giám sát, Kiểm thử và Quan sát (Monitoring & Observability)

  

Để đảm bảo độ tin cậy của CDC pipeline, cần theo dõi các chỉ số:  

- **Lag/Backlog:** Thời gian trễ hoặc số event còn chưa xử lý giữa nguồn và đích. Ví dụ, Kafka consumer lag, độ trễ kết nối CDC.  

- **Throughput:** Số sự kiện ghi nhận/giây; hoặc số hàng copy/giây.  

- **Error Rate:** Số sự kiện lỗi (ví dụ schema mismatch, dữ liệu gây lỗi) ghi vào DLQ.  

- **Độ trễ (Latency):** Thời gian trung bình từ khi thay đổi ở nguồn đến khi cập nhật tại đích.  

- **Tiêu thụ tài nguyên:** CPU, bộ nhớ của Kafka Connect, Debezium, DB logs.  

  

Công cụ:

- **Kafka Connect Metrics:** Prometheus, Grafana hoặc Control Center (Confluent) có thể thu thập metrics consumer/producer, connector task.  

- **Logging và Audit:** Luôn bật debug log của CDC connector để bắt lỗi. Ghi lại offset cuối cùng đã apply. Debezium hỗ trợ ghi lại offset và schema history (Kafka).  

- **Testing:** Tạo môi trường test với dữ liệu mẫu, dùng các trường hợp đổi schema, xóa dữ liệu, crash mid-stream để đảm bảo pipeline tự hồi phục. Việc thử failover Kafka (lưu Redistributable) cũng cần thiết.  

  

## Bảo mật, Tuân thủ, Hiệu suất và Chi phí

  

- **Bảo mật:** Thông tin trong CDC (có thể chứa dữ liệu nhạy cảm) cần mã hoá khi truyền và lưu trữ. Sử dụng TLS cho kết nối đến Kafka, Debezium, DB; mã hóa tại rest (tại đích là encryption at rest). Sử dụng xác thực và phân quyền (RBAC) cho Kafka, Kafka Connect, các chủ đề liên quan. Công cụ như Schema Registry nên có kiểm soát truy cập. Đối với dữ liệu cá nhân (PII), cần chú ý tuân thủ GDPR/CCPA: đánh dấu và lọc dữ liệu nhạy cảm trước khi đưa vào hệ thống CDC.  

- **Tuân thủ và Audit:** CDC tự thân đã tạo ra lịch sử change log, hỗ trợ audit trail. Tuy nhiên phải đảm bảo logging đầy đủ ở mỗi bước (kể cả snapshot ban đầu). Debezium khi capture DDL và data có thể tích hợp với Confluent Schema Registry để có audit trails schema.  

- **Hiệu suất:** CDC thêm áp lực đọc log lên hệ thống. Cần tăng kích thước log retention (binlog/pga) đủ lâu để CDC connector không mất log. Kiểm soát tần suất snapshot ban đầu (thường chạy một lần). Đảm bảo Kafka topic hoặc đích (cơ sở dữ liệu báo cáo) có thể xử lý throughput yêu cầu.  

- **Chi phí:**

  - *Hạ tầng:* Thêm hạ tầng message bus (Kafka), connector worker, lưu trữ log và event.  

  - *Vận hành:* Chi phí license (với công cụ trả phí) hoặc chi phí nhân sự vận hành CDC.  

Tuy nhiên, như một báo cáo gần đây cho thấy, nếu tính toán đầy đủ (bao gồm cả chi phí xử lý dư thừa của batch), CDC/streaming đôi khi còn **rẻ hơn batch** nhờ giảm tải tính toán【29†L59-L64】. Điều này vì CDC chỉ xử lý delta, tránh xử lý lặp lại trên toàn bộ dữ liệu.

  

## Bảng so sánh SCD Type 1 vs Type 2 vs CDC incremental

  

| Loại                 | Use case (Ví dụ)                     | Ưu điểm                                 | Nhược điểm                                        | Lưu trữ                              | Mẫu truy vấn                     | Retention  |

|----------------------|--------------------------------------|-----------------------------------------|---------------------------------------------------|--------------------------------------|-----------------------------------|------------|

| SCD Type 1 (ghi đè)  | Khi không cần lịch sử (ví dụ sửa lỗi SLA) | Đơn giản, lưu trữ tối thiểu, tốc độ nhanh | Mất toàn bộ lịch sử, không audit                  | Chỉ 1 bản ghi mỗi entity            | Truy vấn dữ liệu hiện tại đơn giản| Chỉ hiện tại |

| SCD Type 2 (lưu lịch sử) | Cần giữ lịch sử (audit, báo cáo qua thời gian) | Giữ đầy đủ lịch sử, audit tốt           | Tăng lưu trữ, truy vấn phức tạp (theo thời gian)   | Nhiều bản ghi cho mỗi entity (track từ_đến) | Cần filter theo thời điểm (ví dụ valid_from<=time<valid_to) | Đầy đủ lịch sử |

| CDC (incremental)    | Đồng bộ real-time, streaming phân tích | Latency thấp, giảm tải hệ thống nguồn   | Kiến trúc phức tạp, cần xử lý ordering/dup         | Lưu event log (có thể lớn), có thể ghi merge bản ghi | Chủ yếu dùng merge/upsert hoặc streaming queries | Có thể tùy chỉnh |

  

## Checklist & Kế hoạch di trú (Migration Plan)

**Checklist triển khai CDC**:  

- [ ] Đánh giá hệ thống nguồn: kiểm tra DB có hỗ trợ log-based CDC không (ví dụ MySQL row-based binlog, PostgreSQL logical decoding, SQL Server CDC enabled).  

- [ ] Chuẩn bị quyền và cấu hình DB: bật supplemental logging (Oracle), cấu hình binlog (MySQL row format, retention), tạo tài khoản DB dành cho CDC.  

- [ ] Chọn công cụ: Ví dụ Debezium + Kafka (open source) hay dịch vụ managed (AWS DMS, Fivetran).  

- [ ] Xây dựng môi trường streaming (Kafka cluster, Connect cluster, topic, schema registry).  

- [ ] Lên kế hoạch snapshot ban đầu: quyết định cách lấy dữ liệu hiện tại (Consistent snapshot).  

- [ ] Kế hoạch áp dụng CDC: thử nghiệm trên dev, cân chỉnh throughput, cấu hình retry/độ trễ.  

- [ ] Cấu hình giám sát và cảnh báo (lag, errors).  

  

**Kế hoạch di trú (step-by-step)**:  

1. **Chuẩn bị nguồn và hạ tầng**: Triển khai Kafka (hoặc dịch vụ CDC), tạo Connector với cấu hình hợp lý (hostname, user, etc.).  

2. **Snapshot ban đầu**: Thực hiện đồng bộ 1 lần (full load) trong khi Connector pause ở giai đoạn lưu offset.  

3. **Bắt đầu CDC**: Kích hoạt connector để đọc CDC (log) từ điểm cuối snapshot. Kiểm tra thống kê (đếm bản ghi) khớp giữa nguồn và Kafka (có thể dùng công cụ kiểm tra row count hoặc checksum).  

4. **Xử lý sự kiện ở đích**: Viết ứng dụng hoặc dùng sink connector để apply sự kiện (upsert/update/delete) lên đích (bảng analytics, DW).  

5. **Đối chiếu dữ liệu**: So sánh ngẫu nhiên dữ liệu source vs target (ví dụ check tổng hash theo partition) để đảm bảo không mất sự kiện.  

6. **Chuyển đổi lưu lượng**: Khi tin tưởng pipeline, điều hướng ứng dụng hoặc ETL sang dùng dữ liệu đích thay vì source trực tiếp (hoặc ngắt pipeline batch cũ).  

  

## Diagrams (Mermaid)

**Kiến trúc CDC cơ bản:**  

```mermaid

flowchart LR

    subgraph Source

        DB[(Database)]

    end

    subgraph CDC

        Debezium[(Debezium Connector)]

        Kafka[(Kafka Topic)]

    end

    subgraph Target

        Consumer[(Stream Consumer / Data Warehouse)]

    end

    DB --> Debezium

    Debezium --> Kafka

    Kafka --> Consumer

    style DB fill:#ffe6e6,stroke:#333

    style Kafka fill:#e6f2ff,stroke:#333

    style Consumer fill:#e6ffe6,stroke:#333

```

  

**CDC đến Lakehouse (Medallion):**  

```mermaid

flowchart TB

    subgraph Bronze Layer

        Source[(Source Events)]

        Bronze[Bronze Table (Raw CDC)]

    end

    subgraph Silver Layer

        Silver[Silver Table (Clean)]

    end

    subgraph Gold Layer

        Gold[Gold Table (Aggregates)]

    end

    Source --> Bronze

    Bronze --> Silver

    Silver --> Gold

    note right of Silver: "APPLY CHANGES INTO (Delta Live Tables) handles updates"

```

  

## 6. Mẫu Ghi chú và Truy vấn Obsidian

- **YAML Frontmatter mẫu:**  

  ```yaml

  ---

  title: "Change Data Capture and Storage Strategies"

  tags: [CDC, SCD, DataEngineering]

  ---

  ```  

- **Mẫu Dataview Query:**  

  ```dataview

  TABLE title, date

  FROM #CDC AND #SCD

  SORT date DESC

  ```  

  (Ví dụ: liệt kê các ghi chú đánh dấu tag `CDC` và `SCD`.)  

  

---

  

**Nguồn tham khảo:** Các tài liệu chính thống và blog chuyên môn (AWS, Debezium, Confluent, Databricks, Fivetran, BuiQuangHieu, Weld, v.v.) được trích dẫn xuyên suốt để đảm bảo thông tin chính xác. Vui lòng tham khảo các nguồn có liên kết trong nội dung để biết chi tiết.

---

## 7. Related Topics

Công cụ và công nghệ liên quan:

- [[Debezium - CDC Platform]] — Nền tảng mã nguồn mở phổ biến nhất để triển khai log-based CDC, dựa trên Kafka Connect
- [[File Format]] — CDC events thường được serialize dưới dạng **Avro** qua Kafka, dữ liệu đích thường lưu dưới **Parquet**
- [[Table Format]] — Delta Lake hỗ trợ CDC qua **Change Data Feed**, Databricks hỗ trợ `APPLY CHANGES INTO`
- [[Indexes and Indexing Strategy]] — CDC cần index trên cột khóa chính để thực hiện MERGE/UPSERT hiệu quả
- [[Partitioning Strategy]] — Bảng đích của CDC thường được partition theo thời gian để tối ưu hiệu năng