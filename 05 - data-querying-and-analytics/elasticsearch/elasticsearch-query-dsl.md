---
tags:
  - elasticsearch
  - query-dsl
  - search
  - aggregation
updated: 2026-04-19
prerequisite:
  - "[[Overview Elasticsearch]]"
  - "[[Elasticsearch Mapping & Analyzers]]"
related:
  - "[[Overview Kibana]]"
---

## Prerequisite
- [[Overview Elasticsearch]] — Inverted index, kiến trúc cơ bản
- [[Elasticsearch Mapping & Analyzers]] — Hiểu field types trước khi query

---

## 1. Query Context vs Filter Context

**Query context** (scoring): Elasticsearch tính **relevance score** cho mỗi document. Dùng cho full-text search.

**Filter context** (no scoring): Chỉ hỏi "document này có match không?" — không tính score, **kết quả được cache**. Nhanh hơn nhiều.

```json
{
  "query": {
    "bool": {
      "must":   [...],    // query context → tính score, ảnh hưởng relevance
      "should": [...],    // query context → boost score nếu match
      "filter": [...]     // filter context → no score, cached, nhanh hơn
    }
  }
}
```

**Rule:** Dùng `filter` cho mọi điều kiện không cần relevance (range, exact match, dates). Chỉ dùng `must`/`should` cho full-text search.

---

## 2. Bool Query — Trái tim của Query DSL

```json
{
  "query": {
    "bool": {
      // Tất cả must phải match (AND, tính score)
      "must": [
        {"match": {"description": "laptop gaming"}},
        {"match": {"brand": "ASUS"}}
      ],

      // Không được match (NOT)
      "must_not": [
        {"term": {"status": "discontinued"}}
      ],

      // Ít nhất 1 phải match, hoặc chỉ boost score (OR)
      "should": [
        {"term": {"tags": "sale"}},      // boost nếu có tag sale
        {"range": {"rating": {"gte": 4}}}
      ],
      "minimum_should_match": 1,         // ít nhất 1 should phải match

      // No scoring, cached (AND)
      "filter": [
        {"term": {"is_active": true}},
        {"range": {"price": {"gte": 5000000, "lte": 20000000}}},
        {"terms": {"category": ["laptop", "gaming"]}},
        {"range": {"created_at": {"gte": "2026-01-01", "lt": "now"}}}
      ]
    }
  }
}
```

---

## 3. Leaf Queries — Các kiểu query cơ bản

### 3.1 Full-text Queries (dùng analyzer)

```json
// match — tokenize rồi tìm (OR giữa các tokens mặc định)
{"match": {"title": "laptop gaming asus"}}
// → tìm docs có "laptop" OR "gaming" OR "asus"

// match với AND
{"match": {"title": {"query": "laptop gaming", "operator": "and"}}}
// → phải có cả "laptop" AND "gaming"

// match_phrase — đúng thứ tự và vị trí
{"match_phrase": {"title": "laptop gaming"}}
// → "laptop gaming asus" → match
// → "gaming laptop" → không match

// match_phrase_prefix — autocomplete
{"match_phrase_prefix": {"title": {"query": "lapt", "max_expansions": 10}}}
// → "laptop", "laptops"...

// multi_match — search nhiều fields
{"multi_match": {
  "query": "laptop gaming",
  "fields": ["title^3", "description", "tags"],  // ^3 = boost title × 3
  "type": "best_fields"
}}
```

### 3.2 Term-level Queries (exact match, không analyze)

```json
// term — exact match một giá trị (dùng với keyword field)
{"term": {"status": {"value": "active"}}}

// terms — match một trong nhiều giá trị (IN)
{"terms": {"category": ["laptop", "tablet", "phone"]}}

// range
{"range": {
  "price": {"gte": 10000000, "lte": 30000000},
  "boost": 1.5
}}

// exists — field có giá trị không (không null)
{"exists": {"field": "discount_price"}}

// wildcard — pattern match (chậm, tránh leading *)
{"wildcard": {"sku": {"value": "ASUS-ROG-*"}}}

// regexp
{"regexp": {"sku": {"value": "ASUS-[A-Z]{3}-[0-9]+"}}}

// fuzzy — match với typo (Levenshtein distance)
{"fuzzy": {"brand": {"value": "asus", "fuzziness": "AUTO"}}}
// → match "asus", "assu", "ases"...
```

---

## 4. Aggregations — Analytics trên Elasticsearch

### 4.1 Bucket Aggregations (GROUP BY equivalent)

```json
{
  "aggs": {
    // Terms — top N giá trị (như GROUP BY + ORDER BY count DESC LIMIT N)
    "top_categories": {
      "terms": {
        "field": "category",
        "size": 10,              // top 10 categories
        "order": {"_count": "desc"}
      },
      "aggs": {
        // Nested agg: avg price per category
        "avg_price": {"avg": {"field": "price"}}
      }
    },

    // Date histogram — group by time interval
    "orders_per_day": {
      "date_histogram": {
        "field": "created_at",
        "calendar_interval": "day",   // day, week, month, year
        "format": "yyyy-MM-dd"
      }
    },

    // Range — custom buckets
    "price_ranges": {
      "range": {
        "field": "price",
        "ranges": [
          {"key": "budget",   "to": 5000000},
          {"key": "mid",      "from": 5000000, "to": 15000000},
          {"key": "premium",  "from": 15000000}
        ]
      }
    },

    // Nested agg — query trong nested documents
    "review_ratings": {
      "nested": {"path": "reviews"},
      "aggs": {
        "avg_rating": {"avg": {"field": "reviews.rating"}}
      }
    }
  }
}
```

### 4.2 Metric Aggregations

```json
{
  "aggs": {
    "total_revenue":  {"sum":   {"field": "price"}},
    "avg_price":      {"avg":   {"field": "price"}},
    "max_price":      {"max":   {"field": "price"}},
    "min_price":      {"min":   {"field": "price"}},
    "product_count":  {"value_count": {"field": "id"}},
    "unique_brands":  {"cardinality": {"field": "brand"}},  // approximate

    // Extended stats: count, min, max, avg, sum, variance, std_deviation
    "price_stats":    {"extended_stats": {"field": "price"}},

    // Percentiles
    "price_percentiles": {
      "percentiles": {
        "field": "price",
        "percents": [25, 50, 75, 90, 95, 99]
      }
    }
  }
}
```

---

## 5. Pagination — Deep Pagination Problem

```json
// Standard: from + size (chỉ tốt cho offset nhỏ)
{"from": 0, "size": 20}    // page 1
{"from": 20, "size": 20}   // page 2
// Vấn đề: from = 10000 → Elasticsearch fetch 10000+20 docs từ tất cả shards
// → cực kỳ tốn memory với index lớn
// max_result_window = 10000 (default)

// Search After (scroll qua nhiều pages):
// Lần đầu:
{
  "size": 20,
  "sort": [{"created_at": "desc"}, {"_id": "asc"}]  // tiebreaker
}

// Response:
{"hits": [{"sort": ["2026-04-19T10:00:00", "abc123"], ...}]}

// Lần sau: dùng sort value của item cuối cùng
{
  "size": 20,
  "sort": [...],
  "search_after": ["2026-04-19T10:00:00", "abc123"]
}
// → không giới hạn depth, không tốn memory
```

---

## 6. Highlighting — Hiển thị match

```json
{
  "query": {"match": {"description": "laptop gaming"}},
  "highlight": {
    "fields": {
      "description": {
        "fragment_size": 150,        // số chars per fragment
        "number_of_fragments": 3,    // số fragments
        "pre_tags": ["<mark>"],      // wrap match bằng HTML tag
        "post_tags": ["</mark>"]
      }
    }
  }
}

// Response:
"highlight": {
  "description": [
    "Chiếc <mark>laptop gaming</mark> này được trang bị GPU RTX 4080..."
  ]
}
```

---

## 7. Script Fields — Computed Fields

```json
{
  "script_fields": {
    "discounted_price": {
      "script": {
        "source": "doc['price'].value * (1 - params.discount)",
        "params": {"discount": 0.1}
      }
    },
    "price_category": {
      "script": {
        "source": """
          if (doc['price'].value < 5000000) return 'budget';
          else if (doc['price'].value < 15000000) return 'mid';
          else return 'premium';
        """
      }
    }
  }
}
```

---

## Câu hỏi ôn tập

1. Sự khác nhau giữa `must` và `filter` trong bool query? Tại sao `filter` nhanh hơn?
2. `match` và `term` query khác nhau thế nào? Khi nào dùng cái nào?
3. Tại sao deep pagination (from = 10000) tốn memory? `search_after` giải quyết vấn đề này như thế nào?
4. Trong `multi_match` query, `^3` sau tên field có nghĩa gì?
5. Nested aggregation cho phép làm gì mà flat aggregation không làm được?

---

## Related Topics

Prerequisite:
- [[Overview Elasticsearch]] — Inverted index, kiến trúc
- [[Elasticsearch Mapping & Analyzers]] — Field types ảnh hưởng trực tiếp cách query hoạt động

Liên quan:
- [[Overview Kibana]] — Kibana dùng Query DSL bên dưới khi tạo visualizations
