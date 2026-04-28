# SQLAlchemy — Python ORM & SQL Toolkit

## ❓ Vấn đề Tool này giải quyết

Nếu tự nối raw SQL strings trong Python app/pipeline, bạn dễ gặp:

- SQL injection
- query khó maintain
- coupling chặt với từng database
- mapping object <-> table thủ công, dễ lỗi

## ⚙️ Cách hoạt động (cơ chế cốt lõi)

SQLAlchemy có hai tầng chính:

- **SQLAlchemy Core**: SQL Expression Language + Engine/Connection layer
- **SQLAlchemy ORM**: map Python classes vào relational tables

Nó dùng **dialect system** để generate SQL tương thích từng DB (PostgreSQL/MySQL/SQLite/...).

## 💻 Cú pháp / Code Examples

```python
from sqlalchemy import create_engine

engine = create_engine(
    "postgresql+psycopg2://user:password@localhost:5432/mydb",
    echo=True,
)
```

```python
from sqlalchemy import MetaData, Table, Column, Integer, String, select

metadata = MetaData()
users = Table(
    "users", metadata,
    Column("id", Integer, primary_key=True),
    Column("name", String(50)),
    Column("email", String(100)),
)

query = select(users).where(users.c.name == "Alice")
with engine.connect() as conn:
    for row in conn.execute(query):
        print(row)
```

```python
from sqlalchemy.orm import DeclarativeBase, Session, Mapped, mapped_column

class Base(DeclarativeBase):
    pass

class User(Base):
    __tablename__ = "users"
    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str]
    email: Mapped[str]

with Session(engine) as session:
    session.add(User(name="Alice", email="alice@example.com"))
    session.commit()
```

## ⚠️ Gotchas & Common Mistakes

- **N+1 query problem** với lazy loading (`joinedload()`/`selectinload()` để fix)
- giữ session scope quá lâu gây stale data và side effects
- để `echo=True` ở production gây noise/perf/security risk
- nối string để build SQL thay vì parameterized/core expressions
- tạo `create_engine()` nhiều lần thay vì reuse engine pool

## 🔗 Related Notes

- [[sql-fundamentals]] — hiểu SQL trước khi dùng ORM wrapper.
- [[python-c3-linearization]] — hữu ích khi model inheritance phức tạp.
- [[indexes-and-indexing-strategy]] — ORM sinh SQL nhưng index strategy vẫn phải tự thiết kế.

## 🧠 Quiz

**Q1: SQLAlchemy Core và ORM khác nhau thế nào?**
<details>
<summary>👁️ Xem đáp án</summary>
Core gần SQL hơn, kiểm soát chi tiết hơn; ORM tiện cho domain modeling/CRUD. Nhiều DE workloads dùng Core cho bulk operations và ORM cho app-facing layers.
</details>

**Q2: N+1 query là gì?**
<details>
<summary>👁️ Xem đáp án</summary>
Là tình huống query parent rows rồi lazy-load child rows từng cái, dẫn tới 1 + N queries. Cần eager loading phù hợp để giảm round-trips.
</details>

---
**Tags:** #data-engineering #python #sqlalchemy #orm #tool #intermediate
