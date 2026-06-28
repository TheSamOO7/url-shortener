# URL Shortener with Analytics API

A production-ready URL shortening REST API built with **Python, FastAPI, PostgreSQL, Redis, and Docker**.

## Features

- **URL Shortening** — Generate short codes or set custom aliases
- **JWT Authentication** — Secure user registration and login
- **Click Analytics** — Track total clicks, referrer, IP, and timestamps
- **Rate Limiting** — Token-bucket algorithm backed by Redis (5 req/min per user)
- **Expiry Logic** — Set expiry dates on short URLs
- **Auto Docs** — Swagger/OpenAPI available at `/docs`

## Tech Stack

| Layer | Technology |
|---|---|
| API Framework | FastAPI |
| Database | PostgreSQL + SQLAlchemy (async) |
| Migrations | Alembic |
| Cache / Rate Limiting | Redis |
| Auth | JWT (python-jose) + bcrypt |
| Containerisation | Docker Compose |
| Testing | pytest + pytest-asyncio |

## Project Structure

```
url-shortener/
├── app/
│   ├── main.py          # FastAPI app entry point
│   ├── config.py        # Settings from .env
│   ├── database.py      # Async SQLAlchemy engine
│   ├── models/          # SQLAlchemy ORM models (User, URL, Click)
│   ├── schemas/         # Pydantic request/response schemas
│   ├── routers/         # API route handlers (auth, url)
│   ├── services/        # Business logic (coming soon)
│   └── utils/           # Auth, rate limiter, Redis client
├── migrations/          # Alembic migrations
├── tests/               # pytest integration tests (coming soon)
├── .env.example         # Environment variable template
└── requirements.txt     # Python dependencies
```
## Getting Started

### Prerequisites
- Python 3.10+
- PostgreSQL
- Redis (or Docker)

### Setup

1. Clone the repository
```bash
git clone https://github.com/TheSamOO7/url-shortener.git
cd url-shortener
```

2. Create virtual environment
```bash
python -m venv .venv
.venv\Scripts\activate  # Windows
```

3. Install dependencies
```bash
pip install -r requirements.txt
```

4. Copy environment variables
```bash
cp .env.example .env
# Edit .env with your credentials
```

5. Run migrations
```bash
alembic upgrade head
```

6. Start the server
```bash
uvicorn app.main:app --reload
```

7. Visit http://localhost:8000/docs

## API Endpoints

| Method | Endpoint | Auth | Description |
|---|---|---|---|
| POST | `/auth/register` | No | Register new user |
| POST | `/auth/login` | No | Login, get JWT token |
| POST | `/shorten` | Yes | Shorten a URL |
| GET | `/urls` | Yes | List my URLs |
| GET | `/{short_code}` | No | Redirect to original URL |
| GET | `/{short_code}/stats` | Yes | Get click analytics |

## Rate Limiting

The `/shorten` endpoint uses a **token-bucket algorithm** backed by Redis:
- 5 requests per user per minute
- Returns `429 Too Many Requests` when limit exceeded
- `Retry-After` header included in response

## Environment Variables

```env
DATABASE_URL=postgresql+asyncpg://user:password@localhost:5432/urlshortener
SYNC_DATABASE_URL=postgresql://user:password@localhost:5432/urlshortener
REDIS_URL=redis://localhost:6379
SECRET_KEY=your-secret-key
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30
BASE_URL=http://localhost:8000
```