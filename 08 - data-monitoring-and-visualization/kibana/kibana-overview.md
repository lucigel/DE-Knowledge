# Kibana Overview

## ❓ Vấn đề Tool này giải quyết

Nếu ứng dụng (hoặc Data Pipeline) của bạn ném ra hàng triệu dòng Log lỗi mỗi ngày dưới dạng text (Ví dụ: `ERROR: Database Connection Timeout`), và chúng được gửi hết vào Elasticsearch để lưu trữ.
Làm sao để một kỹ sư có thể bới móc hàng triệu dòng Log đó để tìm xem "Từ 2h sáng đến 3h sáng nay, có bao nhiêu lỗi Timeout xảy ra ở Cụm máy chủ số 1"? Elasticsearch chỉ là cỗ máy tìm kiếm ẩn bên dưới, nó trả về dữ liệu thô (JSON), không có giao diện cho con người click chuột.

## 💡 Giải pháp & Tư duy

**Kibana** chính là giao diện người dùng (Visualization Layer) sinh ra ĐỘC QUYỀN dành cho Elasticsearch. Nó là chữ "K" trong hệ sinh thái **ELK Stack** (Elasticsearch - Logstash - Kibana) huyền thoại.
Tư duy của Kibana là: "Giúp con người thực hiện các cú pháp tìm kiếm (Search) phức tạp trên hàng tỷ dòng văn bản, và vẽ ra các biểu đồ đếm số lượng lỗi theo thời gian thực (Real-time)".

## ⚙️ Cách hoạt động (cơ chế cốt lõi)

- **Discover (Khám phá Log):** Đây là giao diện quan trọng nhất. Nó hiển thị một thanh tìm kiếm (Search Bar) giống Google, nhưng mạnh hơn. Bạn gõ câu lệnh tìm kiếm, Kibana sẽ lập tức đẩy câu lệnh đó xuống Elasticsearch, kéo hàng triệu dòng Text lên, và hiển thị dưới dạng một biểu đồ cột (Đếm số dòng theo từng phút) kèm danh sách Log ở dưới để bạn đọc.
- **KQL (Kibana Query Language):** Ngôn ngữ tìm kiếm riêng của Kibana. Giúp bạn lọc Text dễ dàng mà không cần học cú pháp JSON phức tạp của Elasticsearch. *(VD: Gõ `log.level: "ERROR"` để lọc mọi dòng log báo lỗi)*.
- **Dashboards:** Tương tự Grafana, Kibana cũng có thể gom các biểu đồ lại thành 1 màn hình lớn.
- **APM (Application Performance Monitoring):** Tính năng theo dõi Dấu vết (Trace). Giúp kỹ sư xem đường đi của 1 request khách hàng chạy từ lúc click trên điện thoại -> qua Server 1 -> qua Server 2 -> đụng Database mất bao nhiêu giây.

## 💻 Cú pháp / Code Examples

### KQL (Kibana Query Language)

Trên giao diện thanh tìm kiếm của Kibana, bạn có thể gõ các cú pháp cực mạnh để bới móc Log:

```text
# Tìm tất cả Log lỗi của Cụm máy Kafka
log.level: "ERROR" AND service.name: "kafka-consumer"

# Tìm các Log có chứa từ "connection" (Khớp từ khóa tự do)
message: *connection*

# Lọc các Request API bị chậm quá 1 giây (1000ms)
response_time_ms > 1000

# Lọc tất cả các lỗi có chứa chữ "ERROR" hoặc "WARN"
log.level: ("ERROR" OR "WARN")
```

## ⚠️ Gotchas & Common Mistakes

- **Grafana vs Kibana:** Dù 2 công cụ nhìn khá giống nhau (đều vẽ biểu đồ Monitoring), nhưng chức năng cốt lõi khác hoàn toàn.
  - Dùng **Grafana** khi bạn muốn theo dõi **Các con số (Metrics - CPU, RAM, Số đơn hàng)**.
  - Dùng **Kibana** khi bạn muốn bới móc **Chữ nghĩa (Text Logs, Trace, Lỗi vặt)**. 
  - Trong Data Engineering, mọi công ty đều dùng CẢ HAI.
- **Tham lam Time Range:** Khi mở giao diện Discover, mặc định Kibana sẽ tìm kiếm trong "Last 15 minutes". Nếu bạn tò mò đổi thành "Last 5 years", Kibana sẽ bắt Elasticsearch quét toàn bộ ổ cứng 5 năm qua. Server Elasticsearch sẽ bốc cháy và treo luôn hệ thống của công ty.

## 🔗 Related Notes

- [[elasticsearch-overview]] — Trái tim lưu trữ và xử lý của Kibana. Nếu ES sập, Kibana cũng mù.
- [[elasticsearch-query-dsl]] — Bản chất khi bạn gõ KQL trên giao diện, Kibana sẽ dịch nó thành đống JSON Query DSL rối rắm này để gửi xuống Elasticsearch.
- [[grafana-overview]] — Kẻ đối trọng với Kibana bên mảng số liệu (Metrics).

## 🧠 Quiz

**Q1: Kỹ sư Data Engineer A nói rằng: "Cần gì cài Grafana cho mệt, Kibana cũng vẽ được biểu đồ CPU Usage mà". Lời khuyên này sai ở đâu xét về mặt hiệu suất và chi phí?**

<details>
<summary>👁️ Xem đáp án</summary>

Lời khuyên này là SAI vì dùng sai công cụ. Để Kibana vẽ được biểu đồ CPU Usage, bạn phải ép Elasticsearch lưu trữ một chuỗi các con số (Metrics). Elasticsearch được sinh ra để tạo **Inverted Index** phục vụ việc tìm kiếm chữ nghĩa (Full-text Search). Việc lưu trữ "số đếm" (CPU, RAM) vào ES là cực kỳ lãng phí tài nguyên ổ cứng, tốc độ vẽ biểu đồ lại siêu chậm so với các Time-Series DB chuyên nghiệp như Prometheus. Ngược lại, Prometheus + Grafana vẽ CPU mượt hơn và tốn chưa bằng 1/10 chi phí ổ cứng.

</details>

---

**Q2: Khi một lập trình viên mở tính năng "Discover" trên Kibana, điều gì xảy ra ở phía sau? Elasticsearch xử lý yêu cầu đó thế nào?**

<details>
<summary>👁️ Xem đáp án</summary>

Khi người dùng mở tab Discover và gõ câu lệnh KQL (VD: `log.level: ERROR`), Kibana sẽ dịch nó thành một câu lệnh JSON Query DSL và gửi qua cổng HTTP 9200 xuống Elasticsearch. Elasticsearch sẽ không phải quét toàn bộ ổ đĩa, nó sẽ dùng cấu trúc Inverted Index để nhảy trực tiếp đến danh sách các số thứ tự Document chứa từ khóa "ERROR", ráp lại, đếm số lượng, và gửi kết quả JSON trả ngược lại cho Kibana vẽ ra giao diện chưa tới 50 mili-giây.

</details>

---
**Tags:** #data-engineering #monitoring #kibana #elasticsearch #elk #concept #beginner
