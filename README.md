# 📚 Library Management System

A production-ready FastAPI backend for managing a library with book borrowing, JWT authentication, role-based access control, Redis caching, structured logging, and Prometheus monitoring.

---

## 👥 Team Members

| Name | Role | Responsibility |
|------|------|----------------|
| Member 1 | Team Lead | Auth, JWT, User management |
| Member 2 | Backend Dev | Books CRUD, Redis caching |
| Member 3 | Backend Dev | Borrow system, business logic |
| Member 4 | DevOps | Docker, monitoring, logging |

---

## 🏗️ Project Structure

```
library_management/
├── app/
│   ├── core/
│   │   ├── config.py        # Settings from .env
│   │   ├── database.py      # SQLAlchemy engine & session
│   │   ├── security.py      # JWT creation, validation, role guards
│   │   ├── cache.py         # Redis Cache-Aside helpers
│   │   └── logger.py        # Loguru structured logging
│   ├── middleware/
│   │   └── logging.py       # Request/response logging middleware
│   ├── models/
│   │   ├── user.py          # User SQLAlchemy model
│   │   ├── book.py          # Book SQLAlchemy model
│   │   └── borrow_record.py # BorrowRecord SQLAlchemy model
│   ├── schemas/
│   │   ├── user.py          # Pydantic schemas for User
│   │   ├── book.py          # Pydantic schemas for Book
│   │   └── borrow_record.py # Pydantic schemas for BorrowRecord
│   ├── services/
│   │   ├── auth_service.py  # Registration, login, password hashing
│   │   ├── book_service.py  # Book CRUD + cache logic
│   │   └── borrow_service.py# Borrow/return + business rules
│   ├── routes/
│   │   ├── auth.py          # POST /api/auth/register|login
│   │   ├── books.py         # CRUD /api/books/
│   │   ├── borrows.py       # Borrow/return /api/borrows/
│   │   └── users.py         # User management /api/users/
│   └── main.py              # FastAPI app, middleware, routers
├── tests/
│   ├── conftest.py          # Fixtures, test DB, TestClient
│   ├── test_auth.py         # Auth tests
│   ├── test_books.py        # Book CRUD tests
│   └── test_borrows.py      # Borrow logic tests
├── monitoring/
│   └── prometheus.yml       # Prometheus scrape config
├── logs/                    # Auto-created log files
├── create_tables.py         # One-time DB table creation
├── docker-compose.yml
├── Dockerfile
├── requirements.txt
└── .env.example
```

---

## ⚙️ Setup (Local Development)

### Prerequisites
- Python 3.12+
- PostgreSQL
- Redis

### Steps

```bash
# 1. Clone the repository
git clone https://github.com/your-team/library-management.git
cd library-management

# 2. Create virtual environment
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. Configure environment
cp .env.example .env
# Edit .env with your DATABASE_URL, SECRET_KEY, REDIS_URL

# 5. Create database tables
python create_tables.py

# 6. Run the server
uvicorn app.main:app --reload
```

API docs available at: http://localhost:8000/docs

---

## 🐳 Docker Setup

```bash
# Build and run all services (FastAPI + PostgreSQL + Redis + Prometheus + Grafana)
docker-compose up --build

# Services:
# API:        http://localhost:8000
# Docs:       http://localhost:8000/docs
# Metrics:    http://localhost:8000/metrics
# Prometheus: http://localhost:9090
# Grafana:    http://localhost:3000  (admin / admin)
```

---

## 🔐 Authentication

All protected endpoints require a Bearer token in the `Authorization` header.

```
Authorization: Bearer <your_token>
```

### Roles
| Role | Permissions |
|------|------------|
| `admin` | Full CRUD on books, view all borrow records, manage users |
| `member` | Browse books, borrow/return, view own history |

---

## 📡 API Endpoints

### Auth
| Method | Endpoint | Description | Auth |
|--------|----------|-------------|------|
| POST | `/api/auth/register` | Register user | Public |
| POST | `/api/auth/login` | Login & get token | Public |

### Books
| Method | Endpoint | Description | Auth |
|--------|----------|-------------|------|
| GET | `/api/books/` | List all books | Any |
| GET | `/api/books/{id}` | Get book by ID | Any |
| POST | `/api/books/` | Create book | Admin |
| PUT | `/api/books/{id}` | Update book | Admin |
| DELETE | `/api/books/{id}` | Delete book | Admin |

### Borrows
| Method | Endpoint | Description | Auth |
|--------|----------|-------------|------|
| POST | `/api/borrows/borrow` | Borrow a book | Any |
| POST | `/api/borrows/return/{id}` | Return a book | Any |
| GET | `/api/borrows/my-history` | My borrow history | Any |
| GET | `/api/borrows/all` | All records | Admin |

### Users
| Method | Endpoint | Description | Auth |
|--------|----------|-------------|------|
| GET | `/api/users/me` | My profile | Any |
| GET | `/api/users/` | List all users | Admin |
| GET | `/api/users/{id}` | Get user by ID | Admin |
| DELETE | `/api/users/{id}` | Deactivate user | Admin |

---

## 🧪 Running Tests

```bash
pytest tests/ -v
```

---

## 📊 Monitoring

- **Prometheus** scrapes metrics from `/metrics` every 15s
- **Grafana** dashboard at `localhost:3000` — import dashboard ID `11074` for FastAPI metrics
- **Logs** written to `logs/app.log` and `logs/errors.log`

---

## 🌿 Git Branching Strategy

```
main          ← stable production code
develop       ← integration branch
feature/auth  ← JWT, registration, login
feature/books ← Book CRUD + caching
feature/borrows ← Borrow system
feature/monitoring ← Logging + Docker
```

Each member opens PRs from their feature branch → develop → main.

---

## 💼 Business Rules

- Members can borrow a **maximum of 5 books** at a time
- Members cannot borrow a book they already have checked out
- Members cannot borrow books with **0 available copies**
- Default loan period is **14 days**
- Book deletion is a **soft delete** (is_active = False)
