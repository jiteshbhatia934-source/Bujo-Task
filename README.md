# 📘 Bujo Task Management

A full-stack task and project management web application built with **FastAPI** and **Vanilla JavaScript**.

---

## 📁 Folder Structure

```
bujo-task-management/
│
├── backend/                        # Python FastAPI backend
│   ├── app/
│   │   ├── api/                    # Route handlers (routers)
│   │   ├── core/                   # Config, settings
│   │   ├── database/               # SQLAlchemy engine, session, base
│   │   ├── models/                 # ORM models (User, Project, Task)
│   │   ├── schemas/                # Pydantic request/response schemas
│   │   ├── services/               # Business logic / CRUD layer
│   │   ├── algorithms/             # Custom sorting & searching
│   │   ├── ai/                     # AI task parser (mock + optional LLM)
│   │   ├── utils/                  # Shared helper functions
│   │   └── main.py                 # FastAPI application entry point
│   ├── tests/                      # pytest test suite
│   ├── requirements.txt
│   ├── .env.example
│   └── README.md
│
├── frontend/                       # Vanilla HTML/CSS/JS frontend
│   ├── css/                        # Stylesheets
│   ├── js/                         # JavaScript modules
│   ├── assets/                     # Images, icons, fonts
│   ├── index.html                  # Landing page
│   ├── dashboard.html              # Dashboard
│   ├── projects.html               # Projects management
│   ├── tasks.html                  # Tasks management
│   └── README.md
│
├── .gitignore
└── README.md
```

---

## 🛠️ Technologies

| Layer      | Technology                        |
|------------|-----------------------------------|
| Backend    | Python 3.12, FastAPI, Uvicorn     |
| ORM        | SQLAlchemy 2.0                    |
| Database   | SQLite (dev) / PostgreSQL (prod)  |
| Validation | Pydantic v2                       |
| Frontend   | Vanilla HTML5, CSS3, JavaScript   |
| Testing    | pytest, httpx, FastAPI TestClient |
| Env vars   | python-dotenv                     |

---

## ⚙️ Setup Instructions

### 1. Clone the repository

```bash
git clone https://github.com/<your-username>/bujo-task-management.git
cd bujo-task-management
```

### 2. Set up the Python virtual environment

```bash
cd backend

# Create virtual environment
python -m venv venv

# Activate — Windows
venv\Scripts\activate

# Activate — macOS / Linux
source venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure environment variables

```bash
# Windows
copy .env.example .env

# macOS / Linux
cp .env.example .env
```

Open `.env` and update values as needed (database path, CORS origins, AI keys).

---

## ▶️ Run Instructions

### Start the backend

```bash
cd backend
uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

| URL                              | Description          |
|----------------------------------|----------------------|
| http://127.0.0.1:8000            | API root / health    |
| http://127.0.0.1:8000/docs       | Swagger UI           |
| http://127.0.0.1:8000/redoc      | ReDoc documentation  |

### Start the frontend

Open `frontend/index.html` with **Live Server** (VS Code extension) or any static file server:

```bash
cd frontend
python -m http.server 5500
```

Then open `http://localhost:5500` in your browser.

### Run tests

```bash
cd backend
pytest tests/ -v
```

---

## 🗺️ Future Roadmap

| Phase | Feature                                              |
|-------|------------------------------------------------------|
| 1     | ✅ Project foundation — FastAPI skeleton, folder structure |
| 2     | SQLAlchemy models: User, Project, Task               |
| 3     | CRUD REST APIs for Users, Projects, Tasks            |
| 4     | Frontend dashboard wired to live backend             |
| 5     | Algorithms engine: insertion sort, binary/linear search |
| 6     | AI Quick Add: natural-language task parser           |
| 7     | Full pytest test suite                               |
| 8     | Deployment: Render (backend) + Vercel (frontend)     |

---

## 📄 License

MIT — free to use and modify.
