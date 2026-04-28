# Elasticsearch Query DSL

## ❓ Vấn đề Tool này giải quyết

Dữ liệu được lưu trong Inverted Index của Elasticsearch, nhưng làm sao để giao tiếp với hệ thống này? Khác với PostgreSQL dùng ngôn ngữ SQL phẳng (`SELECT * FROM...`), Elasticsearch nhận yêu cầu thông qua định dạng JSON. Ngôn ngữ cấu trúc bằng JSON này gọi là **Query DSL (Domain Specific Language)**. Nó cho phép diễn đạt những logic cực kỳ phức tạp: Vừa tìm kiếm theo từ khóa (có tính điểm độ liên quan), vừa lọc theo khoảng giá, và vừa gộp nhóm thống kê số liệu — tất cả nằm trong 1 cục JSON gửi qua API.

## ⚙️ Cách hoạt động (cơ chế cốt lõi)

Query DSL chia làm hai ngữ cảnh hoạt động hoàn toàn khác biệt ở tầng bên dưới engine:
1. **Query Context (Ngữ cảnh tính điểm):** Trả lời câu hỏi *"Document này liên quan đến câu truy vấn bao nhiêu?"*. Nó kích hoạt thuật toán TF-IDF / BM25 để tính toán ra một **Relevance Score (Điểm độ liên quan)**. Câu truy vấn này RẤT NẶNG và tốn CPU.
2. **Filter Context (Ngữ cảnh chỉ để lọc):** Trả lời câu hỏi *"Có hay Không?"*. Nó KHÔNG tính điểm, do đó chạy cực nhanh và quan trọng nhất là **được cache (lưu bộ nhớ tạm) trên RAM** của cụm ES.

Trái tim của Query DSL là **Boolean Query (`bool`)**, nó cho phép gộp vô số Query con lại với nhau theo logic `AND`, `OR`, `NOT`.

## 💻 Cú pháp / Code Examples

### Cấu trúc Bool Query kinh điển

```json
GET /products/_search
{
  "query": {
    "bool": {
      // MUST = AND. Các điều kiện này sẽ ĐƯỢC TÍNH ĐIỂM (Query Context)
      "must": [
        { "match": { "description": "laptop gaming" } }  // Tìm kiếm Full-text
      ],
      // MUST_NOT = NOT. 
      "must_not": [
        { "term": { "status": "discontinued" } }
      ],
      // SHOULD = OR. Giúp boost điểm nếu thỏa mãn.
      "should": [
        { "term": { "tags": "sale" } }
      ],
      // FILTER = AND. Rất giống MUST nhưng KHÔNG TÍNH ĐIỂM. (Được Cache lại)
      "filter": [
        { "range": { "price": { "gte": 10000000, "lte": 30000000 } } },
        { "term": { "brand": "asus" } }                  // Exact Match (Chỉ dùng cho trường keyword)
      ]
    }
  }
}
```

*Lời khuyên Thực chiến:* Mọi điều kiện có thể đong đếm được bằng toán học (Lớn hơn, nhỏ hơn, bằng chính xác, ngày tháng) hãy NHÉT VÀO `filter`. Chỉ dùng `must` cho các thanh tìm kiếm (Search bar) cần đánh giá ngữ nghĩa văn bản.

### Aggregation (Tương đương GROUP BY)

DSL chia nhỏ Aggregation thành 2 loại: Bucket (Chia nhóm) và Metric (Tính toán Toán học). Bạn có thể lồng chúng vào nhau.

```json
GET /products/_search
{
  "size": 0,  // Không lấy Documents thô, chỉ cần lấy kết quả gom nhóm
  "aggs": {
    // Bucket Aggregation: Chia nhóm theo từng Thương hiệu (brand)
    "brands_bucket": {
      "terms": { "field": "brand" },
      // Metric Aggregation: BÊN TRONG mỗi thương hiệu, tính Giá Trung Bình
      "aggs": {
        "average_price": {
           "avg": { "field": "price" }
        }
      }
    }
  }
}
```

## ⚠️ Gotchas & Common Mistakes

- **Deep Pagination (Phân trang quá sâu):** Cấu trúc chuẩn để làm phân trang của ES là dùng `from` và `size`. Nhưng nếu bạn chạy `from: 10000` (ở trang 1000), hệ thống sẽ gục ngã vì nó phải quét 10000 bản ghi trên toàn bộ Node mang về để sếp hạng, rồi sau đó xóa đi để lấy ra 10 bản ghi cuối cùng. 
  -> **Giải pháp:** Nếu cần lướt qua quá nhiều dữ liệu, phải xài kỹ thuật `search_after` (Tìm kiếm dựa theo dấu trang - con trỏ trước đó).
- **Match vs Term:** Dùng lộn xộn sẽ không ra data. `match` dùng để tìm trên trường `text` (nó tự băm nhỏ từ khóa bạn gõ ra rồi mới tìm). `term` dùng để tìm chính xác rập khuôn trên trường `keyword`.
- **Leading Wildcard Query:** Dùng `wildcard` dạng `*gaming*` (có dấu * ở đằng trước) trên ES sẽ ép nó phải quét lại toàn bộ Inverted Index, gây ra các thảm họa sập node tương tự SQL Full Table Scan.

## 🔗 Related Notes

- [[elasticsearch-mapping-analyzers]] — Để query chạy đúng, cần phải khai báo Mapping chính xác (`text` hay `keyword`).
- [[kibana-overview]] — Giao diện Kibana bản chất là nó tự sinh ra các khối JSON của `Aggregations` và ném về cho ES để hiển thị lên Dashboard.

## 🧠 Quiz

**Q1: Sự khác biệt cực kỳ lớn giữa `must` và `filter` trong Boolean Query là gì? Dù chúng có vẻ đều hoạt động theo logic `AND`.**

<details>
<summary>👁️ Xem đáp án</summary>

Khối lượng tính toán. `must` nằm trong Query Context: nó kích hoạt các thuật toán toán học (BM25) để tính điểm độ tương đồng cho TỪNG document, và vì điểm này luôn thay đổi nên kết quả KHÔNG ĐƯỢC CACHE. 
`filter` nằm trong Filter Context: nó chỉ hỏi "Có" hoặc "Không", thuật toán ES bỏ qua bước tính điểm, và tự động Caching các Bitmap này trên RAM. Do đó `filter` chạy nhanh hơn `must` rất nhiều lần.

</details>

---

**Q2: Tại sao khi gọi Aggregation (chỉ cần lấy số liệu tổng hợp), người ta thường set `"size": 0` ở cấp ngoài cùng của Query DSL?**

<details>
<summary>👁️ Xem đáp án</summary>

Vì theo thiết lập mặc định của ES, kèm theo kết quả tính toán Aggregation, nó sẽ trả luôn 10 dòng raw Documents thô tương ứng với Query đó (trong khối `"hits"`). Khi set `"size": 0`, ES sẽ không phí tài nguyên mạng (Bandwidth) và CPU để bóc xuất data từ disk lên trả về nữa, nó chỉ trả đúng cục JSON Thống kê tổng quan. Giúp tốc độ load tăng lên đáng kể.

</details>

---
**Tags:** #data-engineering #querying #elasticsearch #query-dsl #search #tool #advanced
