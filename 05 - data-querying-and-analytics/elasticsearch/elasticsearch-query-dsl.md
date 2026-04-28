# Elasticsearch Query DSL

## ❓ Vấn đề Tool này giải quyết

SQL rất quen thuộc cho filtering, grouping và joins. Nhưng trong Elasticsearch, bài toán không chỉ là filter records, mà còn là kết hợp:

- full-text relevance
- exact filters
- boolean logic
- aggregations
- pagination/search UX

Cần một ngôn ngữ truy vấn đủ linh hoạt để diễn đạt các tình huống search phức tạp hơn SQL truyền thống.

## ⚙️ Cách hoạt động (cơ chế cốt lõi)

Elasticsearch Query DSL là JSON-based query language dùng để mô tả search behavior.

### 1. Query context vs Filter context

- **Query context**: vừa lọc vừa tính relevance score.
- **Filter context**: chỉ lọc đúng/sai, không tính score, thường rẻ hơn.

### 2. Bool query

`bool` là khối rất quan trọng để kết hợp nhiều điều kiện:

- `must`
- `should`
- `filter`
- `must_not`

### 3. Full-text queries

Các query như `match`, `multi_match`, `match_phrase` được dùng cho text search.

### 4. Aggregations

ES còn có aggregation framework mạnh cho analytics như `terms`, `date_histogram`, `avg`, `sum`, `percentiles`.

## 💻 Cú pháp / Code Examples

```json
GET /products/_search
{
  "query": {
    "match": {
      "title": "laptop gaming"
    }
  }
}
```

```json
GET /products/_search
{
  "query": {
    "bool": {
      "must": [
        { "match": { "title": "asus" } }
      ],
      "filter": [
        { "term": { "category.raw": "laptop" } },
        { "range": { "price": { "lte": 1500 } } }
      ],
      "must_not": [
        { "term": { "status": "out_of_stock" } }
      ]
    }
  }
}
```

```json
GET /logs/_search
{
  "size": 0,
  "aggs": {
    "by_level": {
      "terms": {
        "field": "level.keyword"
      }
    }
  }
}
```

## ⚠️ Gotchas & Common Mistakes

- **Dùng `match` cho exact filter**: nhiều trường hợp phải dùng `term` hoặc `keyword` field thay vì `match`.
- **Pagination sâu kiểu `from + size` lớn**: rất đắt, nên cần cân nhắc `search_after`.
- **Không hiểu query/filter context**: dễ làm query vừa chậm vừa scoring vô nghĩa.
- **Aggs trên field sai type**: `text` field thường không phù hợp cho aggregation trực tiếp.
- **Bool query quá phức tạp**: dễ mất kiểm soát relevance nếu không tách rõ must/filter/should.

## 🖼️ Diagram Suggestion

Tìm diagram với keywords:
- `"elasticsearch bool query must should filter must_not"`
- `"query context vs filter context elasticsearch"`
- `"elasticsearch aggregation flow"`
- Nguồn gợi ý: Elastic docs

## 🔗 Related Notes

- [[elasticsearch-overview]] — Query DSL chỉ phát huy đúng khi đã hiểu inverted index và search model.
- [[elasticsearch-mapping-analyzers]] — mapping và analyzer quyết định query nào nên dùng lên field nào.
- [[kibana-overview]] — Kibana thường tạo hoặc visualize kết quả từ các Elasticsearch queries.
- [[sql-fundamentals]] — hữu ích để so sánh tư duy declarative query, dù semantics của search khác SQL.

## 🧠 Quiz

**Q1: Khác nhau giữa query context và filter context là gì?**
<details>
<summary>👁️ Xem đáp án</summary>
Query context vừa lọc vừa tính relevance score. Filter context chỉ lọc đúng/sai và thường rẻ hơn vì không cần scoring.
</details>

**Q2: Vì sao `bool` query quan trọng trong Elasticsearch?**
<details>
<summary>👁️ Xem đáp án</summary>
Vì hầu hết search thực tế cần kết hợp nhiều điều kiện: text matching, exact filters, exclusions và optional relevance boosts. `bool` là khung chính để làm điều đó.
</details>

**Q3: Tại sao deep pagination bằng `from + size` lớn thường không tốt?**
<details>
<summary>👁️ Xem đáp án</summary>
Vì engine phải bỏ qua và giữ rất nhiều hits trước khi trả về trang sau, làm chi phí tăng mạnh khi page càng sâu.
</details>

---
**Tags:** #data-engineering #elasticsearch #query-dsl #search #tool #intermediate
