# Bujo Task Management — Backend

FastAPI backend for the Bujo Task Management application.

## Requirements

- Python 3.12+
- pip

## Setup

```bash
# 1. Create and activate virtual environment
python -m venv venv
venv\Scripts\activate        # Windows
source venv/bin/activate     # macOS / Linux

# 2. Install dependencies
pip install -r requirements.txt

# 3. Configure environment variables
copy .env.example .env       # Windows
cp .env.example .env         # macOS / Linux
# Edit .env with your values

# 4. Start the development server
uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

## Endpoints

| Method | Path      | Description              |
|--------|-----------|--------------------------|
| GET    | /         | Welcome message          |
| GET    | /health   | Health check             |
| GET    | /docs     | Swagger UI               |
| GET    | /redoc    | ReDoc documentation      |

## Project Structure

```
backend/
├── app/
│   ├── api/            # Route handlers (added in Phase 3)
│   ├── core/           # Config and settings
│   ├── database/       # Engine, session, base model
│   ├── models/         # SQLAlchemy ORM models (Phase 2)
│   ├── schemas/        # Pydantic schemas (Phase 2)
│   ├── services/       # Business logic / CRUD (Phase 3)
│   ├── algorithms/     # Custom sort & search (Phase 5)
│   ├── ai/             # AI quick-add parser (Phase 6)
│   ├── utils/          # Shared helpers
│   └── main.py         # Application entry point
└── tests/              # pytest test suite (Phase 7)
```

## Running Tests

```bash
pytest tests/ -v
```
