---
tags:
  - streaming
  - ingestion
  - tool
updated: 2026-04-19
related:
  - "[[data-change-management]]"
  - "[[debezium-cdc-platform]]"
  - "[[file-formats]]"
  - "[[partitioning-strategy]]"
---
## 1. Overview

Kafka là một nn tảng xử lý luồng dữ liệu (stream) phân tán, mạnh mẽ, được thiết kế để xử lý hàng triệu message mỗi giây với độ trễ thấp và khả năng mở rộng cao. 

**ặc điểm chính:**
- **Distributed**: Chạy trên nhiu broker (server) tạo thành cluster
- **Fault-tolerant**: Dữ liệu được replicate trên nhiu broker
- **High-throughput**: Xử lý hàng triệu messages/giây nh sequential I/O và zero-copy
- **Durable**: Messages được lưu trên disk, có thể replay bất cứ lúc nào
- **Real-time**: Hỗ trợ xử lý stream gần real-time qua long polling

**Use cases phổ biến:**
- Event streaming (tracking user behavior, IoT sensors)
- Log aggregation (thu thập log từ nhiu service)
- Data pipeline (ETL/ELT real-time)
- Change Data Capture — CDC (xem thêm: [[data-change-management]])
- Message queue giữa microservices

## 2. Kafka Core Components
### 2.1 Topics and Messages
Kafka tổ chức dữ liệu thành các nhóm gi là topic, có thể hiểu như các luồng dữ liệu theo từng chủ đ. Mỗi topic hoạt động giống như một file log chỉ ghi thêm (khi có dữ liệu mới, nó không sửa hay xóa dữ liệu cũ mà chỉ append vào cuối). Vì vậy, các message trong kafka là **immutable**, tức là một khi đã ghi thì không thể thay đổi. Dữ liệu được ghi theo thứ tự thi gian, nối tiếp nhau thành một chuỗi liên tục. Cách thiết kế này phù hợp với cách hoạt động của ổ đĩa, vì việc ghi tuần tự luôn nhanh và hiệu quả hơn so với việc cập nhật ngẫu nhiên.

> **Liên hệ**: Thiết kế append-only log của Kafka tương tự concept transaction log trong [[data-change-management]] — cả hai đu dựa trên ý tưởng ghi tuần tự, không sửa dữ liệu cũ.

![[TopicsMessages.png]]

### 2.2 Kafka Broker (Server)
Trong hệ sinh thái Kafka, broker là server trung tâm chịu trách nhiệm nhận dữ liệu từ producer, lưu trữ và cho phép consumer đc dữ liệu đó. Có thể hình dung broker giống như một "Trạm trung chuyển" dữ liệu: producer gửi message vào, broker giữ lại, rồi consumer sẽ đến lấy ra khi cần. Các client (producer và consumer) giao tiếp với broker thông qua giao thức TCP, thưng sử dụng cổng 9092.

![[KafkaBroker.png]]

### 2.3 Producers and Consumer

Trong Kafka, **producer** là thành phần chịu trách nhiệm gửi dữ liệu. Nó sẽ kết nối tới broker và gửi message vào một topic cụ thể mà nó chỉ định.

![[KafkaProducer.png]]

Ngược lại, **consumer** cũng kết nối tới broker nhưng với mục đích đc dữ liệu: nó sẽ chủ động "poll" (liên tục hi) để lấy message từ topic v và xử lý. Nói cách khác, producer là bên đẩy dữ liệu vào hệ thống, còn consumer là bên kéo dữ liệu ra để sử dụng.

![[KafkaConsumer.png]]

### 2.4 Kafka Partition

Khi làm việc với dữ liệu lớn, nguyên tắc quan trng là tránh phải xử lý toàn bộ hàng tỷ bản ghi cùng lúc, và Kafka cũng áp dụng tư duy này. Thay vì để một topic chứa toàn bộ dữ liệu như một khối duy nhất, Kafka chia topic thành nhiu **partition** để phân tán dữ liệu nhằm tăng khả năng mở rộng và tăng throughput. Mỗi partition hoạt động như một file log độc lập, nơi dữ liệu được ghi và đc theo thứ tự tuần tự. Bên trong mỗi partition, các message được đánh dấu bằng **offset**, tức là vị trí của chúng trong log, giúp consumer biết mình đã đc đến đâu.

> **Liên hệ**: Concept partitioning trong Kafka tương tự [[partitioning-strategy]] trong DBMS — đu nhằm mục đích chia dữ liệu nh để xử lý song song, tăng throughput.

![[KafkaPartitions.png]]

Partitioning trong Kafka giúp xử lý song song bằng cách chia một topic thành nhiu phần nh. Nh đó, nhiu consumer có thể đc dữ liệu cùng lúc, mỗi consumer xử lý một partition riêng, từ đó tăng throughput và khả năng scale. Tuy nhiên, việc này cũng làm hệ thống phức tạp hơn vì cả producer lẫn consumer đu cần hiểu cách dữ liệu được phân vào các partition (partitioning logic). Thông thưng, dữ liệu sẽ được chia dựa trên một **partition key**, ví dụ như các bản ghi bắt đầu bằng A–M vào partition 0, còn N–Z vào partition 1.

**Queue vs Publish/Subscribe:**

Kafka hỗ trợ cả hai mô hình messaging:

| Mô hình | Cách hoạt động | Cấu hình trong Kafka |
|---|---|---|
| **Queue** | Mỗi message chỉ được 1 consumer xử lý | Tất cả consumer cùng 1 consumer group |
| **Pub/Sub** | Message được nhiu consumer đc độc lập | Mỗi consumer thuộc group khác nhau |

### 2.5 Consumer Groups and Rebalancing

Trong Kafka, mỗi partition của một topic sẽ được gán cho duy nhất một consumer trong cùng một consumer group. Khi có nhiu consumer tham gia vào group, Kafka sẽ tự động thực hiện việc **rebalance**, tức là phân phối lại các partition giữa các consumer để đảm bảo tải được chia đu. Nh cơ chế này, mỗi partition chỉ được xử lý bởi một consumer trong group, giúp tránh việc xử lý trùng lặp.

Thiết kế này cho phép hệ thống **scale theo chiu ngang**: chỉ cần thêm consumer là có thể xử lý nhiu dữ liệu hơn. ồng thi, vì mỗi partition chỉ có một consumer đc tuần tự, Kafka vẫn đảm bảo được thứ tự của message trong từng partition.

> **Lưu ý quan trng**: Số consumer trong một group **không nên vượt quá** số partition. Nếu có nhiu consumer hơn partition, các consumer thừa sẽ idle (không nhận được partition nào).

![[KafkaConsumerGroup.png]]

### 2.6 Distributed Kafka Clusters and Zookeeper

Kafka hoạt động như một hệ thống phân tán với nhiu broker phối hợp với nhau. Dữ liệu trong mỗi topic được chia thành các partition và mỗi partition sẽ có nhiu bản sao (**replica**) nằm trên các broker khác nhau. Trong đó, một broker sẽ đóng vai trò **leader** cho partition, chịu trách nhiệm xử lý toàn bộ request đc và ghi, còn các broker khác là **follower** sẽ sao chép lại dữ liệu để đảm bảo tính sẵn sàng và chịu lỗi.

**Zookeeper → KRaft:**

| Thế hệ | Cơ chế | ặc điểm |
|---|---|---|
| Kafka cũ (< 3.x) | **Zookeeper** | Quản lý metadata, leader election, broker discovery. Phức tạp vận hành |
| Kafka mới (≥ 3.x) | **KRaft** (Kafka Raft) | Broker tự quản lý metadata, không cần Zookeeper. ơn giản hơn |
| Kafka 4.0+ | **KRaft only** | Hoàn toàn loại b Zookeeper |

### 2.7 Long Polling

Một câu hi quan trng là: làm thế nào để consumer nhận được dữ liệu gần như ngay khi message được gửi vào topic?

| Phương pháp       | Cách hoạt động                                           | Ưu điểm                         | Nhược điểm                      |
| ----------------- | -------------------------------------------------------- | ------------------------------- | ------------------------------- |
| **Push**          | Broker chủ động đẩy message đến consumer                 | Real-time                       | Consumer dễ bị quá tải          |
| **Polling**       | Consumer hi broker định kỳ                              | Consumer kiểm soát nhịp đc     | Tốn băng thông, không real-time |
| **Long Polling**  | Consumer gửi request, broker giữ lại cho đến khi có data | Gần real-time + ít request thừa | Phức tạp hơn polling            |

Kafka chn **long polling**: Consumer gửi request poll lên broker, nhưng nếu chưa có dữ liệu, broker sẽ "giữ" request đó lại trong một khoảng thi gian (có thể cấu hình). Trong thi gian ch, nếu có message mới đến, broker trả v ngay. Còn nếu hết thi gian ch mà không có data, broker mới trả response rỗng.

## 3. Serialization và Message Format

Kafka message bao gồm **key** và **value**, cả hai đu là mảng bytes. Kafka không quan tâm nội dung bên trong — việc serialize/deserialize là trách nhiệm của producer và consumer.

**Các format phổ biến:**

| Format | Ưu điểm | Nhược điểm | Use case |
|---|---|---|---|
| **JSON** | Dễ đc, flexible | Lớn, không có schema enforcement | Prototype, debug |
| **Avro** | Compact, schema evolution, Schema Registry | Cần Schema Registry | **Production (recommended)** |
| **Protobuf** | Rất compact, strongly typed | Khó đc raw data | gRPC + Kafka |

> **Liên hệ**: [[file-formats]] — Avro format được thiết kế cho streaming write, phù hợp với Kafka. Schema được lưu kèm trong message header (hoặc qua Schema Registry).

## 4. Kafka Guarantees — Delivery Semantics

| Semantic |  nghĩa | Cách đạt được |
|---|---|---|
| **At-most-once** | Message có thể mất, không bao gi trùng | Consumer commit offset trước khi xử lý |
| **At-least-once** | Message không mất, có thể trùng | Consumer commit offset sau khi xử lý |
| **Exactly-once** | Không mất, không trùng | Kafka Transactions (idempotent producer + transactional consumer) |

> **Liên hệ**: [[data-change-management]] — CDC pipeline cần đảm bảo exactly-once hoặc at-least-once + idempotent sink để tránh mất/trùng dữ liệu.

## 5. Kafka trong kiến trúc Data Engineering

```
┌─────────────     ┌─────────────     ┌─────────────────────
│  Source DB   │────▶│  Debezium   │────▶│   Kafka Topics      │
│  (MySQL,     │     │  (CDC)      │     │  (Avro messages)    │
│   Postgres)  │     │             │     │                     │
└─────────────┘     └─────────────┘     └──────────┬──────────┘
                                                   │
                                    ┌──────────────┼──────────────
                                    ▼              ▼              ▼
                              ┌──────────  ┌──────────  ┌──────────
                              │  Spark   │  │  Flink   │  │  Consumer│
                              │ Streaming│  │          │  │  App     │
                              └────┬─────┘  └────┬─────┘  └──────────┘
                                   │              │
                                   ▼              ▼
                              ┌──────────────────────
                              │   Data Lakehouse     │
                              │   (Delta Lake /      │
                              │    Iceberg)          │
                              └──────────────────────┘
```

> - [[debezium-cdc-platform]] — Debezium dựa trên Kafka Connect để capture thay đổi từ database
> - [[data-change-management]] — CDC events đi qua Kafka trước khi apply vào Data Warehouse/Lakehouse

---

## 6. Câu hi ôn tập

1. Kafka message là **immutable** — điu này mang lại lợi ích gì? Tại sao append-only log lại nhanh hơn random write?
2. **Partition key** ảnh hưởng thế nào đến việc phân phối dữ liệu? Nếu chn partition key không tốt thì hậu quả là gì? (Gợi ý: liên hệ với [[partitioning-strategy]])
3. Giải thích sự khác biệt giữa mô hình **Queue** và **Pub/Sub** trong Kafka. Consumer Group đóng vai trò gì?
4. Tại sao số consumer trong một group **không nên vượt quá** số partition?
5. So sánh **Zookeeper** và **KRaft**. Tại sao Kafka 4.0 loại b hoàn toàn Zookeeper?
6. **Long Polling** khác gì Push và Short Polling? Tại sao Kafka chn Long Polling?
7. So sánh **at-most-once**, **at-least-once**, **exactly-once**. Khi nào cần exactly-once?
8. Tại sao Kafka thưng dùng **Avro** thay vì JSON trong production? (Xem thêm: [[file-formats]])
9. Vẽ kiến trúc pipeline: Database → Debezium → Kafka → Spark Streaming → Delta Lake. Mỗi thành phần đóng vai trò gì?

---

## 7. Related Topics

Kafka là thành phần trung tâm trong kiến trúc Data Engineering, liên quan đến nhiu chủ đ:

- [[data-change-management]] — CDC events thưng đi qua Kafka topic trước khi apply vào Data Warehouse. Kafka đóng vai trò message bus trong kiến trúc CDC
- [[debezium-cdc-platform]] — Debezium là CDC connector phổ biến nhất, dựa trên **Kafka Connect** framework
- [[file-formats]] — Messages trong Kafka thưng serialize bằng **Avro** (row-based, schema evolution), dữ liệu đích lưu bằng **Parquet**
- [[partitioning-strategy]] — Concept partitioning trong Kafka tương tự partition trong DBMS: chia dữ liệu nh để xử lý song song
- [[table-formats]] — Dữ liệu từ Kafka thưng được landing vào Delta Lake / Iceberg (Bronze layer)
- [[indexes-and-indexing-strategy]] — Kafka sử dụng offset index để consumer tìm nhanh vị trí message trong partition
