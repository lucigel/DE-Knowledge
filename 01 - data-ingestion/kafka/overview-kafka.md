---
tags:
  - streaming
  - ingestion
  - tool
updated: 2026-04-19
related:
  - "[[Data Change Management]]"
  - "[[Debezium - CDC Platform]]"
  - "[[File Format]]"
  - "[[Partitioning Strategy]]"
---
## 1. Overview

Kafka là một nền tảng xử lý luồng dữ liệu (stream) phân tán, mạnh mẽ, được thiết kế để xử lý hàng triệu message mỗi giây với độ trễ thấp và khả năng mở rộng cao. 

**Đặc điểm chính:**
- **Distributed**: Chạy trên nhiều broker (server) tạo thành cluster
- **Fault-tolerant**: Dữ liệu được replicate trên nhiều broker
- **High-throughput**: Xử lý hàng triệu messages/giây nhờ sequential I/O và zero-copy
- **Durable**: Messages được lưu trên disk, có thể replay bất cứ lúc nào
- **Real-time**: Hỗ trợ xử lý stream gần real-time qua long polling

**Use cases phổ biến:**
- Event streaming (tracking user behavior, IoT sensors)
- Log aggregation (thu thập log từ nhiều service)
- Data pipeline (ETL/ELT real-time)
- Change Data Capture — CDC (xem thêm: [[Data Change Management]])
- Message queue giữa microservices

## 2. Kafka Core Components
### 2.1 Topics and Messages
Kafka tổ chức dữ liệu thành các nhóm gọi là topic, có thể hiểu như các luồng dữ liệu theo từng chủ đề. Mỗi topic hoạt động giống như một file log chỉ ghi thêm (khi có dữ liệu mới, nó không sửa hay xóa dữ liệu cũ mà chỉ append vào cuối). Vì vậy, các message trong kafka là **immutable**, tức là một khi đã ghi thì không thể thay đổi. Dữ liệu được ghi theo thứ tự thời gian, nối tiếp nhau thành một chuỗi liên tục. Cách thiết kế này phù hợp với cách hoạt động của ổ đĩa, vì việc ghi tuần tự luôn nhanh và hiệu quả hơn so với việc cập nhật ngẫu nhiên.

> **Liên hệ**: Thiết kế append-only log của Kafka tương tự concept transaction log trong [[Data Change Management]] — cả hai đều dựa trên ý tưởng ghi tuần tự, không sửa dữ liệu cũ.

![[TopicsMessages.png]]

### 2.2 Kafka Broker (Server)
Trong hệ sinh thái Kafka, broker là server trung tâm chịu trách nhiệm nhận dữ liệu từ producer, lưu trữ và cho phép consumer đọc dữ liệu đó. Có thể hình dung broker giống như một "Trạm trung chuyển" dữ liệu: producer gửi message vào, broker giữ lại, rồi consumer sẽ đến lấy ra khi cần. Các client (producer và consumer) giao tiếp với broker thông qua giao thức TCP, thường sử dụng cổng 9092.

![[KafkaBroker.png]]

### 2.3 Producers and Consumer

Trong Kafka, **producer** là thành phần chịu trách nhiệm gửi dữ liệu. Nó sẽ kết nối tới broker và gửi message vào một topic cụ thể mà nó chỉ định.

![[KafkaProducer.png]]

Ngược lại, **consumer** cũng kết nối tới broker nhưng với mục đích đọc dữ liệu: nó sẽ chủ động "poll" (liên tục hỏi) để lấy message từ topic về và xử lý. Nói cách khác, producer là bên đẩy dữ liệu vào hệ thống, còn consumer là bên kéo dữ liệu ra để sử dụng.

![[KafkaConsumer.png]]

### 2.4 Kafka Partition

Khi làm việc với dữ liệu lớn, nguyên tắc quan trọng là tránh phải xử lý toàn bộ hàng tỷ bản ghi cùng lúc, và Kafka cũng áp dụng tư duy này. Thay vì để một topic chứa toàn bộ dữ liệu như một khối duy nhất, Kafka chia topic thành nhiều **partition** để phân tán dữ liệu nhằm tăng khả năng mở rộng và tăng throughput. Mỗi partition hoạt động như một file log độc lập, nơi dữ liệu được ghi và đọc theo thứ tự tuần tự. Bên trong mỗi partition, các message được đánh dấu bằng **offset**, tức là vị trí của chúng trong log, giúp consumer biết mình đã đọc đến đâu.

> **Liên hệ**: Concept partitioning trong Kafka tương tự [[Partitioning Strategy]] trong DBMS — đều nhằm mục đích chia dữ liệu nhỏ để xử lý song song, tăng throughput.

![[KafkaPartitions.png]]

Partitioning trong Kafka giúp xử lý song song bằng cách chia một topic thành nhiều phần nhỏ. Nhờ đó, nhiều consumer có thể đọc dữ liệu cùng lúc, mỗi consumer xử lý một partition riêng, từ đó tăng throughput và khả năng scale. Tuy nhiên, việc này cũng làm hệ thống phức tạp hơn vì cả producer lẫn consumer đều cần hiểu cách dữ liệu được phân vào các partition (partitioning logic). Thông thường, dữ liệu sẽ được chia dựa trên một **partition key**, ví dụ như các bản ghi bắt đầu bằng A–M vào partition 0, còn N–Z vào partition 1.

**Queue vs Publish/Subscribe:**

Kafka hỗ trợ cả hai mô hình messaging:

| Mô hình | Cách hoạt động | Cấu hình trong Kafka |
|---|---|---|
| **Queue** | Mỗi message chỉ được 1 consumer xử lý | Tất cả consumer cùng 1 consumer group |
| **Pub/Sub** | Message được nhiều consumer đọc độc lập | Mỗi consumer thuộc group khác nhau |

### 2.5 Consumer Groups and Rebalancing

Trong Kafka, mỗi partition của một topic sẽ được gán cho duy nhất một consumer trong cùng một consumer group. Khi có nhiều consumer tham gia vào group, Kafka sẽ tự động thực hiện việc **rebalance**, tức là phân phối lại các partition giữa các consumer để đảm bảo tải được chia đều. Nhờ cơ chế này, mỗi partition chỉ được xử lý bởi một consumer trong group, giúp tránh việc xử lý trùng lặp.

Thiết kế này cho phép hệ thống **scale theo chiều ngang**: chỉ cần thêm consumer là có thể xử lý nhiều dữ liệu hơn. Đồng thời, vì mỗi partition chỉ có một consumer đọc tuần tự, Kafka vẫn đảm bảo được thứ tự của message trong từng partition.

> **Lưu ý quan trọng**: Số consumer trong một group **không nên vượt quá** số partition. Nếu có nhiều consumer hơn partition, các consumer thừa sẽ idle (không nhận được partition nào).

![[KafkaConsumerGroup.png]]

### 2.6 Distributed Kafka Clusters and Zookeeper

Kafka hoạt động như một hệ thống phân tán với nhiều broker phối hợp với nhau. Dữ liệu trong mỗi topic được chia thành các partition và mỗi partition sẽ có nhiều bản sao (**replica**) nằm trên các broker khác nhau. Trong đó, một broker sẽ đóng vai trò **leader** cho partition, chịu trách nhiệm xử lý toàn bộ request đọc và ghi, còn các broker khác là **follower** sẽ sao chép lại dữ liệu để đảm bảo tính sẵn sàng và chịu lỗi.

**Zookeeper → KRaft:**

| Thế hệ | Cơ chế | Đặc điểm |
|---|---|---|
| Kafka cũ (< 3.x) | **Zookeeper** | Quản lý metadata, leader election, broker discovery. Phức tạp vận hành |
| Kafka mới (≥ 3.x) | **KRaft** (Kafka Raft) | Broker tự quản lý metadata, không cần Zookeeper. Đơn giản hơn |
| Kafka 4.0+ | **KRaft only** | Hoàn toàn loại bỏ Zookeeper |

### 2.7 Long Polling

Một câu hỏi quan trọng là: làm thế nào để consumer nhận được dữ liệu gần như ngay khi message được gửi vào topic?

| Phương pháp       | Cách hoạt động                                           | Ưu điểm                         | Nhược điểm                      |
| ----------------- | -------------------------------------------------------- | ------------------------------- | ------------------------------- |
| **Push**          | Broker chủ động đẩy message đến consumer                 | Real-time                       | Consumer dễ bị quá tải          |
| **Polling**       | Consumer hỏi broker định kỳ                              | Consumer kiểm soát nhịp đọc     | Tốn băng thông, không real-time |
| **Long Polling**  | Consumer gửi request, broker giữ lại cho đến khi có data | Gần real-time + ít request thừa | Phức tạp hơn polling            |

Kafka chọn **long polling**: Consumer gửi request poll lên broker, nhưng nếu chưa có dữ liệu, broker sẽ "giữ" request đó lại trong một khoảng thời gian (có thể cấu hình). Trong thời gian chờ, nếu có message mới đến, broker trả về ngay. Còn nếu hết thời gian chờ mà không có data, broker mới trả response rỗng.

## 3. Serialization và Message Format

Kafka message bao gồm **key** và **value**, cả hai đều là mảng bytes. Kafka không quan tâm nội dung bên trong — việc serialize/deserialize là trách nhiệm của producer và consumer.

**Các format phổ biến:**

| Format | Ưu điểm | Nhược điểm | Use case |
|---|---|---|---|
| **JSON** | Dễ đọc, flexible | Lớn, không có schema enforcement | Prototype, debug |
| **Avro** | Compact, schema evolution, Schema Registry | Cần Schema Registry | **Production (recommended)** |
| **Protobuf** | Rất compact, strongly typed | Khó đọc raw data | gRPC + Kafka |

> **Liên hệ**: [[File Format]] — Avro format được thiết kế cho streaming write, phù hợp với Kafka. Schema được lưu kèm trong message header (hoặc qua Schema Registry).

## 4. Kafka Guarantees — Delivery Semantics

| Semantic | Ý nghĩa | Cách đạt được |
|---|---|---|
| **At-most-once** | Message có thể mất, không bao giờ trùng | Consumer commit offset trước khi xử lý |
| **At-least-once** | Message không mất, có thể trùng | Consumer commit offset sau khi xử lý |
| **Exactly-once** | Không mất, không trùng | Kafka Transactions (idempotent producer + transactional consumer) |

> **Liên hệ**: [[Data Change Management]] — CDC pipeline cần đảm bảo exactly-once hoặc at-least-once + idempotent sink để tránh mất/trùng dữ liệu.

## 5. Kafka trong kiến trúc Data Engineering

```
┌─────────────┐     ┌─────────────┐     ┌─────────────────────┐
│  Source DB   │────▶│  Debezium   │────▶│   Kafka Topics      │
│  (MySQL,     │     │  (CDC)      │     │  (Avro messages)    │
│   Postgres)  │     │             │     │                     │
└─────────────┘     └─────────────┘     └──────────┬──────────┘
                                                   │
                                    ┌──────────────┼──────────────┐
                                    ▼              ▼              ▼
                              ┌──────────┐  ┌──────────┐  ┌──────────┐
                              │  Spark   │  │  Flink   │  │  Consumer│
                              │ Streaming│  │          │  │  App     │
                              └────┬─────┘  └────┬─────┘  └──────────┘
                                   │              │
                                   ▼              ▼
                              ┌──────────────────────┐
                              │   Data Lakehouse     │
                              │   (Delta Lake /      │
                              │    Iceberg)          │
                              └──────────────────────┘
```

> - [[Debezium - CDC Platform]] — Debezium dựa trên Kafka Connect để capture thay đổi từ database
> - [[Data Change Management]] — CDC events đi qua Kafka trước khi apply vào Data Warehouse/Lakehouse

---

## 6. Câu hỏi ôn tập

1. Kafka message là **immutable** — điều này mang lại lợi ích gì? Tại sao append-only log lại nhanh hơn random write?
2. **Partition key** ảnh hưởng thế nào đến việc phân phối dữ liệu? Nếu chọn partition key không tốt thì hậu quả là gì? (Gợi ý: liên hệ với [[Partitioning Strategy]])
3. Giải thích sự khác biệt giữa mô hình **Queue** và **Pub/Sub** trong Kafka. Consumer Group đóng vai trò gì?
4. Tại sao số consumer trong một group **không nên vượt quá** số partition?
5. So sánh **Zookeeper** và **KRaft**. Tại sao Kafka 4.0 loại bỏ hoàn toàn Zookeeper?
6. **Long Polling** khác gì Push và Short Polling? Tại sao Kafka chọn Long Polling?
7. So sánh **at-most-once**, **at-least-once**, **exactly-once**. Khi nào cần exactly-once?
8. Tại sao Kafka thường dùng **Avro** thay vì JSON trong production? (Xem thêm: [[File Format]])
9. Vẽ kiến trúc pipeline: Database → Debezium → Kafka → Spark Streaming → Delta Lake. Mỗi thành phần đóng vai trò gì?

---

## 7. Related Topics

Kafka là thành phần trung tâm trong kiến trúc Data Engineering, liên quan đến nhiều chủ đề:

- [[Data Change Management]] — CDC events thường đi qua Kafka topic trước khi apply vào Data Warehouse. Kafka đóng vai trò message bus trong kiến trúc CDC
- [[Debezium - CDC Platform]] — Debezium là CDC connector phổ biến nhất, dựa trên **Kafka Connect** framework
- [[File Format]] — Messages trong Kafka thường serialize bằng **Avro** (row-based, schema evolution), dữ liệu đích lưu bằng **Parquet**
- [[Partitioning Strategy]] — Concept partitioning trong Kafka tương tự partition trong DBMS: chia dữ liệu nhỏ để xử lý song song
- [[Table Format]] — Dữ liệu từ Kafka thường được landing vào Delta Lake / Iceberg (Bronze layer)
- [[Indexes and Indexing Strategy]] — Kafka sử dụng offset index để consumer tìm nhanh vị trí message trong partition