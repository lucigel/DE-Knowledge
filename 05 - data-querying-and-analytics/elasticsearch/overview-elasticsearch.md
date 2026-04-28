---
tags:
  - elasticsearch
  - search
  - analytics
  - inverted-index
updated: 2026-04-19
prerequisite:
  - "[[B-Tree & Hash Table Data Structure]]"
related:
  - "[[Overview Kibana]]"
  - "[[Indexes and Indexing Strategy]]"
  - "[[File Format]]"
  - "[[Data Change Management]]"
---

## Prerequisite
- [[B-Tree & Hash Table Data Structure]] — Elasticsearch dùng Inverted Index, khác B-Tree hoàn toàn. Nên biết B-Tree trước để thấy sự khác biệt.

---

## 1. Tại sao cần Elasticsearch? B-Tree không đủ sao?

**B-Tree index** (dùng trong PostgreSQL, MySQL) tốt cho:
- Equality: `WHERE id = 1001`
- Range: `WHERE price BETWEEN 100 AND 500`
- Prefix: `WHERE name LIKE 'Nguyen%'`

**B-Tree kém hiệu quả cho:**
- Full-text search: `WHERE description CONTAINS 'laptop gaming màn hình 144hz'`
- Fuzzy match: `WHERE name ≈ 'Nguyễn'` (có typo)
- Relevance ranking: kết quả nào phù hợp nhất?

Đây là lý do Elasticsearch (và trước đó là Apache Lucene) ra đời — chuyên biệt cho **full-text search và text analytics**.

---

## 2. Inverted Index — Cơ chế tìm kiếm

B-Tree lưu: `row → values` (biết row, tìm giá trị).
Inverted Index lưu: `term → [documents]` (biết từ khóa, tìm documents chứa nó).

**Ví dụ:** Có 3 documents:
```
Doc 1: "laptop gaming màn hình 144hz"
Doc 2: "laptop văn phòng pin trâu"
Doc 3: "màn hình 4K cho văn phòng"
```

**Inverted Index được tạo:**
```
"laptop"   → [Doc 1, Doc 2]
"gaming"   → [Doc 1]
"màn hình" → [Doc 1, Doc 3]
"144hz"    → [Doc 1]
"văn phòng"→ [Doc 2, Doc 3]
"pin"      → [Doc 2]
"4k"       → [Doc 3]
```

**Khi query `"laptop màn hình"`:**
1. Tokenize query → `["laptop", "màn hình"]`
2. Lookup inverted index: `laptop` → [1,2], `màn hình` → [1,3]
3. Intersection/Union → [Doc 1] match cả hai → score cao nhất
4. Rank theo TF-IDF hoặc BM25 score

**Tốc độ:** Tìm `O(1)` trong hash map của inverted index — cực nhanh, không phụ thuộc số documents.

---

## 3. Elasticsearch Architecture

```
Cluster (logical grouping)
├── Node 1 (master-eligible)
├── Node 2 (data node)
├── Node 3 (data node)
└── Node 4 (coordinating node)

Index (tương đương table)
├── Shard 0 (primary) → Node 2
│   └── Shard 0 (replica) → Node 3
├── Shard 1 (primary) → Node 3
│   └── Shard 1 (replica) → Node 2
└── Shard 2 (primary) → Node 2
    └── Shard 2 (replica) → Node 3
```

**Index:** Tương đương database table. Mỗi Index có một **mapping** (schema).

**Shard:** Index được chia thành nhiều shard. Mỗi shard là một Lucene instance độc lập chứa một phần data và inverted index riêng.

**Khi query:** Coordinating node broadcast query tới tất cả shards, collect kết quả, merge và rank.

---

## 4. Mapping — Khai báo schema

```json
PUT /products
{
  "mappings": {
    "properties": {
      "name": {
        "type": "text",           // analyzed → tokenized → inverted index
        "analyzer": "standard"
      },
      "category": {
        "type": "keyword"         // NOT analyzed → exact match only, aggregations
      },
      "price": {
        "type": "float"           // numeric, range queries
      },
      "description": {
        "type": "text",
        "analyzer": "vietnamese"  // custom analyzer cho tiếng Việt
      },
      "created_at": {
        "type": "date"
      }
    }
  }
}
```

**`text` vs `keyword`:**
- `text` → tokenize → `"Laptop Gaming"` → `["laptop", "gaming"]` → inverted index → full-text search
- `keyword` → không tokenize → `"Laptop Gaming"` → exact match → aggregations, sorting

---

## 5. Query DSL — Tìm kiếm và Aggregation

**Full-text search:**
```json
GET /products/_search
{
  "query": {
    "match": {
      "name": "laptop gaming"    // tìm documents có "laptop" hoặc "gaming"
    }
  }
}

// Chính xác hơn:
{
  "query": {
    "match_phrase": {
      "name": "laptop gaming"   // tìm cụm từ đúng thứ tự
    }
  }
}
```

**Kết hợp filter + search (Boolean query):**
```json
{
  "query": {
    "bool": {
      "must": [
        {"match": {"description": "gaming"}}  // full-text search (scored)
      ],
      "filter": [
        {"term": {"category": "laptop"}},     // exact match (no scoring)
        {"range": {"price": {"gte": 10000000, "lte": 30000000}}}
      ]
    }
  }
}
```

**Aggregation (như GROUP BY):**
```json
{
  "aggs": {
    "by_category": {
      "terms": {"field": "category"},     // group by category
      "aggs": {
        "avg_price": {
          "avg": {"field": "price"}       // average price per category
        }
      }
    }
  }
}
```

---

## 6. Elasticsearch trong Data Engineering Pipeline

**Use case phổ biến:**

**1. Log analytics (ELK Stack):**
```
Applications → Logstash/Fluentd → Elasticsearch → Kibana dashboard
```
Lưu và tìm kiếm logs application, infrastructure metrics.

**2. Full-text search cho products/content:**
```
PostgreSQL (source of truth) → Debezium CDC → Kafka → Elasticsearch (search index)
```
User search "laptop gaming giá rẻ" → Elasticsearch. Backend query chi tiết → PostgreSQL.

**3. Real-time analytics dashboard:**
```
Kafka events → Logstash → Elasticsearch → Kibana
```

**Không nên dùng Elasticsearch cho:**
- Primary database (không có ACID, không JOIN)
- Structured analytics (dùng Presto/Trino + Parquet tốt hơn)
- Transactional workloads

---

## Câu hỏi ôn tập

1. Inverted Index hoạt động như thế nào? Tại sao nó phù hợp cho full-text search hơn B-Tree?
2. Sự khác nhau giữa `text` và `keyword` field type trong Elasticsearch? Khi nào dùng cái nào?
3. Trong Boolean query, `must` và `filter` khác nhau thế nào? Tại sao `filter` nhanh hơn?
4. Shard trong Elasticsearch là gì? Tại sao không nên tạo quá nhiều shards nhỏ?
5. Trong pipeline `PostgreSQL → Debezium → Kafka → Elasticsearch`, Elasticsearch đóng vai trò gì? Tại sao không dùng PostgreSQL full-text search thay thế?

---

## Related Topics

Prerequisite:
- [[B-Tree & Hash Table Data Structure]] — Hiểu B-Tree để thấy Inverted Index khác gì

Liên quan:
- [[Overview Kibana]] — Visualization layer cho Elasticsearch trong ELK stack
- [[Indexes and Indexing Strategy]] — So sánh B-Tree index vs Inverted Index
- [[Data Change Management]] — Debezium → Kafka → Elasticsearch là pipeline CDC phổ biến
- [[File Format]] — Elasticsearch lưu data riêng (Lucene segments), không dùng Parquet/ORC
