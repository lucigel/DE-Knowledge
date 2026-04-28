# Elasticsearch Overview

## ❓ Vấn đề Tool này giải quyết

Relational databases và B-Tree indexes rất mạnh cho exact match, range query và transactional access patterns. Nhưng khi người dùng cần tìm kiếm tự do theo ngôn ngữ tự nhiên như:

- `laptop gaming giá rẻ`
- `error timeout payment service`
- `cách reset mật khẩu`

thì `LIKE '%keyword%'` trong RDBMS thường chậm, khó scale, và không có ranking relevance tốt.

## ⚙️ Cách hoạt động (cơ chế cốt lõi)

Elasticsearch giải bài toán này bằng **inverted index**.

### 1. Inverted index

Thay vì lưu theo kiểu:
- document → text

Elasticsearch lưu theo kiểu:
- token → danh sách documents chứa token đó

Nhờ vậy việc tìm văn bản chứa từ khóa trở nên cực nhanh.

### 2. Documents, indices, shards

- **Document**: đơn vị dữ liệu JSON cơ bản.
- **Index**: tập hợp documents cùng loại.
- **Shard**: mỗi index được chia nhỏ để scale và query song song.
- **Replica**: bản sao shard để tăng availability và read throughput.

### 3. Ranking và search semantics

Không chỉ tìm document có chứa từ, Elasticsearch còn xếp hạng mức độ liên quan bằng các scoring models như BM25.

### 4. Search + analytics

Elasticsearch không chỉ dùng cho full-text search. Nó còn rất mạnh cho:

- log analytics
- observability search
- faceted filtering
- aggregations trên dữ liệu event/document

## 💻 Cú pháp / Code Examples

```json
GET /products/_search
{
  "query": {
    "match": {
      "title": "laptop asus"
    }
  }
}
```

```json
PUT /products/_doc/1
{
  "title": "Laptop Gaming ASUS ROG",
  "price": 1499,
  "category": "laptop"
}
```

## ⚠️ Gotchas & Common Mistakes

- **Xem Elasticsearch như primary OLTP database**: đây thường là sai chiến lược.
- **Không hiểu analyzer**: search results có thể lệch hoàn toàn nếu text analysis sai.
- **Nhầm `text` với `keyword`**: field dùng cho search khác field dùng cho filter/aggregation.
- **Bulk indexing và shard design kém**: rất dễ làm cluster nóng hoặc tốn tài nguyên không cần thiết.
- **Search đúng cú pháp chưa chắc search đúng nghĩa**: semantics phụ thuộc mạnh vào mapping + analyzer.

## 🖼️ Diagram Suggestion

Tìm diagram với keywords:
- `"elasticsearch inverted index diagram"`
- `"elasticsearch cluster nodes shards replicas"`
- `"bm25 search relevance elasticsearch"`
- Nguồn gợi ý: Elastic docs, System Design resources

## 🔗 Related Notes

- [[indexes-and-indexing-strategy]] — so sánh inverted index với B-Tree index trong RDBMS.
- [[elasticsearch-mapping-analyzers]] — mapping và analyzers quyết định search behavior đúng/sai thế nào.
- [[elasticsearch-query-dsl]] — cách biểu diễn filter, match, bool query, aggregation trong ES.
- [[kibana-overview]] — Kibana là UI phổ biến để khai thác Elasticsearch cho log/search analytics.

## 🧠 Quiz

**Q1: Inverted index khác B-Tree ở tư duy cốt lõi nào?**
<details>
<summary>👁️ Xem đáp án</summary>
Inverted index tổ chức theo token → documents chứa token đó, tối ưu cho full-text retrieval. B-Tree tổ chức theo giá trị khóa được sắp thứ tự, tối ưu hơn cho exact match và range lookup.
</details>

**Q2: Vì sao Elasticsearch mạnh cho search hơn RDBMS dùng `LIKE`?**
<details>
<summary>👁️ Xem đáp án</summary>
Vì nó xây inverted index và scoring model chuyên cho search, thay vì quét chuỗi thô row-by-row như nhiều truy vấn `LIKE` tốn kém trong RDBMS.
</details>

**Q3: Elasticsearch có chỉ là search engine không?**
<details>
<summary>👁️ Xem đáp án</summary>
Không. Nó còn được dùng rất nhiều cho log analytics, observability, faceted filtering và document-centric aggregations.
</details>

---
**Tags:** #data-engineering #elasticsearch #search #inverted-index #tool #intermediate
