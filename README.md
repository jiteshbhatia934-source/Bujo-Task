# 📘 Bujo Task Management

A production-ready full-stack task and project management web application built with **FastAPI**, **SQLAlchemy 2.0**, and **Vanilla JavaScript**, designed for Masai School Capstone submission.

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
│   │   ├── algorithms/             # Custom sorting & searching (Insertion, Merge, Quick, Linear, Binary)
│   │   ├── ai/                     # AI task parser & service
│   │   ├── utils/                  # Shared helper functions
│   │   └── main.py                 # FastAPI application entry point
│   ├── tests/                      # pytest automated test suite
│   ├── check_algorithms.py         # Standalone algorithm verification script (PASS/FAIL)
│   ├── requirements.txt
│   ├── .env.example
│   └── README.md
│
├── frontend/                       # Vanilla HTML/CSS/JS frontend
│   ├── css/                        # Stylesheets (shared design tokens + page styles)
│   ├── js/                         # JavaScript ES modules (API abstraction, UI helpers)
│   ├── index.html                  # Landing page
│   ├── dashboard.html              # Dashboard overview
│   ├── projects.html               # Projects management
│   ├── tasks.html                  # Tasks management
│   └── static_app.py               # Static server runner
│
├── check_algorithms.py             # Root algorithm check runner
├── .gitignore
└── README.md                       # Capstone master documentation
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

## ⚙️ Setup & Installation Instructions

### 1. Clone the repository

```bash
git clone https://github.com/jiteshbhatia934-source/Bujo-Task.git
cd Bujo-Task
```

### 2. Set up the Python virtual environment

```bash
cd backend

# Create virtual environment
python -m venv venv

# Activate — Windows (PowerShell)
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

---

## ▶️ Execution & Test Commands

### 1. Start the FastAPI backend server

```bash
cd backend
uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

* Swagger UI Documentation: `http://127.0.0.1:8000/docs`
* ReDoc API Documentation: `http://127.0.0.1:8000/redoc`

### 2. Start the Vanilla JS frontend

```bash
cd frontend
python -m http.server 5500
```
Open `http://localhost:5500` in your browser.

### 3. Run automated pytest test suite

```bash
cd backend
pytest tests/ -v
```

### 4. Run standalone algorithm check script (PASS/FAIL Verification)

```bash
python check_algorithms.py
```

---

## 🌐 Explicit CORS Configuration

Per Masai specifications, CORS restricts origins to explicit frontend URLs and methods:

```python
CORS_ORIGINS = [
    "http://localhost:5500",
    "http://127.0.0.1:5500",
    "http://localhost:8000",
    "http://127.0.0.1:8000",
    "http://localhost:8080",
    "http://127.0.0.1:8080",
    "http://localhost:5501",
    "http://127.0.0.1:5501"
]

ALLOW_METHODS = ["GET", "POST", "PUT", "DELETE", "OPTIONS"]
ALLOW_HEADERS = ["Content-Type", "Authorization", "Accept"]
```

---

## 🔌 API Endpoints & Request/Response Contracts

### Health & Statistics
* **GET `/`** — API Welcome Message
* **GET `/health`** — Health check status
* **GET `/api/v1/statistics/`** — Total user, project, and task statistics snapshot

### Projects (`/api/v1/projects`)
* **POST `/api/v1/projects/`** — Create project
  ```json
  // Request
  {
    "name": "Q3 Launch",
    "description": "Marketing and engineering sync",
    "status": "In Progress"
  }
  
  // Response (201 Created)
  {
    "id": 1,
    "name": "Q3 Launch",
    "description": "Marketing and engineering sync",
    "status": "In Progress",
    "created_at": "2026-08-07T17:40:00Z"
  }
  ```
* **GET `/api/v1/projects/`** — List all projects
* **GET `/api/v1/projects/{id}`** — Get project by ID
* **PUT `/api/v1/projects/{id}`** — Update project
* **DELETE `/api/v1/projects/{id}`** — Delete project (cascade delete tasks)

### Tasks (`/api/v1/tasks`)
* **POST `/api/v1/tasks/`** — Create task
  ```json
  // Request
  {
    "title": "Build Authentication Flow",
    "description": "Implement OAuth2 JWT handler",
    "priority": "High",
    "status": "Pending",
    "project_id": 1
  }

  // Response (201 Created)
  {
    "id": 1,
    "title": "Build Authentication Flow",
    "description": "Implement OAuth2 JWT handler",
    "priority": "High",
    "status": "Pending",
    "due_date": null,
    "created_at": "2026-08-07T17:42:00Z",
    "project_id": 1,
    "user_id": null
  }
  ```

---

## ⚡ Custom Algorithms, Benchmarks & Complexity Analysis

All algorithms are implemented **from scratch without using built-in `sorted()` or `list.sort()`**.

| Algorithm | Category | Time Complexity | Space Complexity | Description / Best Case | Comparison Counter |
|---|---|---|---|---|---|
| **Insertion Sort** | Sorting | $\mathcal{O}(n^2)$ | $\mathcal{O}(n)$ | Incremental element insertion; $\mathcal{O}(n)$ best case | Tracked per shift comparison |
| **Merge Sort** | Sorting | $\mathcal{O}(n \log n)$ | $\mathcal{O}(n)$ | Divide-and-conquer sub-list merge; guaranteed performance | Tracked per merge compare |
| **Quick Sort** | Sorting | $\mathcal{O}(n \log n)$ | $\mathcal{O}(\log n)$ | Partition around middle pivot element | Tracked per partition compare |
| **Linear Search** | Searching | $\mathcal{O}(n)$ | $\mathcal{O}(k)$ | Sequential scan; supports substring matching | Tracked per element check |
| **Binary Search** | Searching | $\mathcal{O}(\log n + k)$ | $\mathcal{O}(k)$ | Divide-and-conquer on sorted key input | Tracked per midpoint compare |

### Benchmark API Output Example (`GET /api/v1/algorithms/benchmark`)

```json
{
  "sort_by": "title",
  "search_query": "login",
  "search_field": "title",
  "results": [
    {
      "algorithm": "insertion_sort",
      "field": "title",
      "dataset_size": 100,
      "elapsed_ms": 0.4215,
      "comparison_count": 2475,
      "result_count": 100
    },
    {
      "algorithm": "merge_sort",
      "field": "title",
      "dataset_size": 100,
      "elapsed_ms": 0.1832,
      "comparison_count": 542,
      "result_count": 100
    },
    {
      "algorithm": "quick_sort",
      "field": "title",
      "dataset_size": 100,
      "elapsed_ms": 0.1654,
      "comparison_count": 480,
      "result_count": 100
    },
    {
      "algorithm": "linear_search",
      "field": "title",
      "dataset_size": 100,
      "elapsed_ms": 0.0451,
      "comparison_count": 100,
      "result_count": 4
    },
    {
      "algorithm": "binary_search",
      "field": "title",
      "dataset_size": 100,
      "elapsed_ms": 0.0128,
      "comparison_count": 7,
      "result_count": 1
    }
  ]
}
```

---

## 🤖 AI Quick Add Architecture & Worked Examples

### Prompting & Parsing Rationale
The AI Quick Add module uses a deterministic natural language parsing engine. It extracts task attributes (`title`, `assignee`, `priority`, `due_date`) from informal prompt inputs.

### 5 Worked Examples

#### Example 1
* **Input Text**: `"Finish login API tomorrow assign Rahul high priority"`
* **Parsed Dict**:
  ```json
  {
    "title": "Finish login API",
    "assignee": "Rahul",
    "priority": "high",
    "due_date": "tomorrow"
  }
  ```
* **Database Action**: Tasks table record created linked to active project with priority `"High"` and calculated due date.

#### Example 2
* **Input Text**: `"Write README documentation by Friday assign Alice"`
* **Parsed Dict**:
  ```json
  {
    "title": "Write README documentation",
    "assignee": "Alice",
    "priority": "medium",
    "due_date": "by Friday"
  }
  ```
* **Database Action**: Created task titled `"Write README documentation"` assigned to Alice.

#### Example 3
* **Input Text**: `"Refactor sorting algorithm urgent"`
* **Parsed Dict**:
  ```json
  {
    "title": "Refactor sorting algorithm",
    "assignee": null,
    "priority": "high",
    "due_date": null
  }
  ```
* **Database Action**: Created urgent priority task without specified assignee.

#### Example 4
* **Input Text**: `"Fix bug in dashboard to John"`
* **Parsed Dict**:
  ```json
  {
    "title": "Fix bug in dashboard",
    "assignee": "John",
    "priority": "medium",
    "due_date": null
  }
  ```
* **Database Action**: Created task assigned to John.

#### Example 5
* **Input Text**: `"Plan sprint meeting next Monday low priority"`
* **Parsed Dict**:
  ```json
  {
    "title": "Plan sprint meeting",
    "assignee": null,
    "priority": "low",
    "due_date": "next Monday"
  }
  ```
* **Database Action**: Created low priority task scheduled for next Monday.

---

## 🌿 Git Branch & Feature Strategy

```
main (baseline initial commit)
│
├── 🎨 feature/ui-polish
├── ♿ feature/accessibility
├── 🧪 feature/api-tests
└── 📘 feature/documentation
```

---

## 🎓 Masai School Capstone Checklist Confirmation

- [x] **CORS Restricted Origins**: Configured explicit origins (`http://localhost:5500`, `http://127.0.0.1:5500`) and allowed HTTP methods.
- [x] **Algorithm Requirements**: Implemented `insertion_sort`, `merge_sort`, `quick_sort`, `linear_search`, and `binary_search`.
- [x] **Comparison Wrappers & Benchmarks**: Tracked exact comparison counts and execution time in milliseconds.
- [x] **Standalone Check Script**: Included `check_algorithms.py` outputting `PASS`/`FAIL` status for test cases.
- [x] **Comprehensive Documentation**: Detailed setup, API endpoints, complexity analysis, and 5 worked AI examples.

---

## 📄 License

MIT — free to use and modify.
