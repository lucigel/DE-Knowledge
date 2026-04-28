# SQLAlchemy — Python ORM

## ❓ Vấn đề Tool này giải quyết

Khi viết Python application cần tương tác với database, cách truyền thống là viết raw SQL strings:

```python
cursor.execute("SELECT * FROM users WHERE id = " + str(user_id))  # SQL injection risk!
```

Vấn đề:
- **SQL injection:** nối string trực tiếp → lỗ hổng bảo mật nghiêm trọng
- **Không type-safe:** SQL là string, IDE không thể check lỗi cú pháp
- **Coupling chặt:** đổi database (MySQL → PostgreSQL) phải sửa lại SQL
- **Object-Relational mismatch:** Python dùng objects, database dùng tables — phải liên tục convert qua lại thủ công

## ⚙️ Cách hoạt động (cơ chế cốt lõi)

SQLAlchemy gồm 2 tầng:

**1. SQLAlchemy Core** (low-level):
- **Engine:** quản lý connection pool, giao tiếp với DBAPI driver
- **SQL Expression Language:** viết SQL bằng cú pháp Python thay vì raw strings
- **Schema definition:** mô tả bảng, cột, constraints bằng Python objects

**2. SQLAlchemy ORM** (high-level):
- **Data Mapper pattern:** map Python classes ↔ database tables
- Object model và database schema phát triển **độc lập** với nhau
- Khác với Active Record (Rails, Django) — ORM không gắn chặt vào schema

**ORM là gì?**
ORM (Object Relational Mapping) là kỹ thuật chuyển đổi giữa object trong code và row trong relational table. Mục tiêu là giảm manual mapping (object → SQL values → object) để tập trung vào business logic.

**Kiến trúc kết nối:**

```
Python Code → SQLAlchemy ORM → SQLAlchemy Core → DBAPI Driver → Database
                                    ↓
                              SQL Expression Language
                              Engine (Connection Pool)
                              Dialect (PostgreSQL/MySQL/SQLite)
```

SQLAlchemy sử dụng **Dialect system** để hỗ trợ nhiều databases: mỗi dialect biết cách sinh SQL đúng cho từng loại DB (PostgreSQL, MySQL, SQLite, Oracle...).

Dialect phổ biến trong thực tế DE:
- PostgreSQL
- MySQL
- SQLite
- Microsoft SQL Server
- Oracle

**DBAPI** là lớp driver chuẩn Python (PEP 249) kết nối trực tiếp tới database (`psycopg2`, `pymysql`, `sqlite3`, ...). `Engine` đứng phía trên DBAPI để quản lý pool + transaction scope.

## 💻 Cú pháp / Code Examples

### Tạo Engine (kết nối database)

```python
from sqlalchemy import create_engine

# Format: dialect+driver://username:password@host:port/database
engine = create_engine(
    "postgresql+psycopg2://user:password@localhost:5432/mydb",
    echo=True  # Log all generated SQL — useful for debugging
)
```

Các method quan trọng của Engine:
- `connect()` → trả về Connection object
- `begin()` → context manager với auto commit/rollback
- `dispose()` → giải phóng connection pool
- `dialect` → thông tin dialect đang dùng (không phải method execute query)

### Core: SQL Expression Language

```python
from sqlalchemy import MetaData, Table, Column, Integer, String, select

metadata = MetaData()

# Define table structure in Python
users = Table('users', metadata,
    Column('id', Integer, primary_key=True),
    Column('name', String(50)),
    Column('email', String(100))
)

# Build query using Python — NOT raw SQL strings
query = select(users).where(users.c.name == 'Alice')

# Execute
with engine.connect() as conn:
    result = conn.execute(query)
    for row in result:
        print(row)
```

### ORM: Data Mapper Pattern

```python
from sqlalchemy.orm import DeclarativeBase, Session, Mapped, mapped_column

class Base(DeclarativeBase):
    pass

# Python class maps to database table
class User(Base):
    __tablename__ = 'users'
    
    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(50))
    email: Mapped[str] = mapped_column(String(100))

# CRUD operations using Python objects
with Session(engine) as session:
    # Create
    new_user = User(name="Alice", email="alice@example.com")
    session.add(new_user)
    
    # Read
    user = session.query(User).filter_by(name="Alice").first()
    
    # Update
    user.email = "newalice@example.com"
    
    session.commit()  # All changes persisted atomically
```

### Transaction Management

```python
# Using context manager — auto commit on success, rollback on error
with engine.begin() as conn:
    conn.execute(users.insert().values(name="Bob", email="bob@test.com"))
    conn.execute(users.insert().values(name="Carol", email="carol@test.com"))
    # If any exception → automatic rollback
    # If success → automatic commit
```

## ⚠️ Gotchas & Common Mistakes

- **N+1 Query Problem:** ORM lazy loads relationships — querying 100 users with orders creates 101 queries. Fix: dùng `joinedload()` hoặc `selectinload()`.
- **Session scope:** Session không nên tồn tại quá lâu — giữ session ngắn, commit sớm, tránh stale data.
- **echo=True trong production:** Chỉ dùng khi debug. Trong production tắt đi vì log hết SQL → performance hit + security risk.
- **String concatenation:** Tuyệt đối KHÔNG nối string để tạo query — luôn dùng parameterized queries hoặc Expression Language.
- **create_engine() gọi nhiều lần:** Engine có built-in connection pool. Chỉ tạo 1 engine per application, reuse nó.
- **`session.query(...)` legacy style:** Trong SQLAlchemy 2.x, ưu tiên `select()` + `session.execute()` để thống nhất với Core API.

## 🔗 Related Notes

- [[sql-fundamentals]] — hiểu SQL trước khi dùng ORM wrap lại
- [[python-c3-linearization]] — ORM models dùng inheritance → cần hiểu MRO
- [[indexes-and-indexing-strategy]] — ORM generate SQL, nhưng index strategy vẫn phải tự quyết

## 🧠 Quiz

**Q1: SQLAlchemy Core và SQLAlchemy ORM khác nhau thế nào? Khi nào dùng cái nào?**

<details>
<summary>👁️ Xem đáp án</summary>

Core: viết query bằng SQL Expression Language, gần SQL hơn, performance tốt hơn, control chi tiết hơn. Dùng khi cần optimize performance, batch operations, hoặc complex queries.

ORM: map Python objects ↔ tables, code gọn hơn, business logic rõ ràng hơn. Dùng khi cần CRUD operations, domain modeling, rapid development.

Trong DE: thường dùng Core cho ETL pipelines (bulk insert/read), ORM cho application layer.

</details>

---

**Q2: N+1 Query Problem là gì và cách fix trong SQLAlchemy?**

<details>
<summary>👁️ Xem đáp án</summary>

Khi query 100 users, ORM lazy load mỗi user's orders → 1 query lấy users + 100 queries lấy orders = 101 queries.

Fix: dùng eager loading:
- `joinedload()`: JOIN trong 1 query duy nhất
- `selectinload()`: 2 queries (1 cho users, 1 cho orders với IN clause)

Chọn: `joinedload` cho one-to-one, `selectinload` cho one-to-many (tránh cartesian product).

</details>

---
**Q3: DBAPI và SQLAlchemy Engine khác nhau thế nào?**

<details>
<summary>👁️ Xem đáp án</summary>

DBAPI là driver low-level để nói chuyện với một loại database cụ thể (ví dụ `psycopg2` cho PostgreSQL). SQLAlchemy `Engine` là abstraction phía trên: quản lý connection pool, transaction boundary, SQL compilation theo dialect, và lifecycle của connection.

Nói ngắn: DBAPI = "nối dây", Engine = "điều phối kết nối + thực thi an toàn".

</details>

---
**Tags:** #data-engineering #python #sqlalchemy #orm #foundation #tool #intermediate
