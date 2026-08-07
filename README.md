# 📘 Bujo Task Management (TaskFlow)

A production-ready full-stack task and project management web application built with **FastAPI**, **SQLAlchemy 2.0**, and **Vanilla JavaScript**, designed for Masai School Capstone submission.

---

## 📁 Folder Structure

```
bujo-task-management/
│
├── backend/                        # Python FastAPI backend
│   ├── app/
│   │   ├── api/                    # Route handlers (/tasks, /projects, /users, /statistics, /ai)
│   │   ├── core/                   # Config, settings, explicit CORS
│   │   ├── database/               # SQLAlchemy engine, session, base
│   │   ├── models/                 # ORM models (User, Project, Task)
│   │   ├── schemas/                # Pydantic request/response schemas (TaskCreate validator)
│   │   ├── services/               # Business logic / CRUD layer
│   │   ├── algorithms/             # Custom sorting & searching (insertion_sort, binary_search, linear_search)
│   │   ├── ai/                     # AI task parser & service (Section 3 deterministic mock)
│   │   └── main.py                 # FastAPI application entry point + request logger middleware
│   ├── tests/                      # Pytest automated test suite
│   ├── check_algorithms.py         # Standalone algorithm verification script (7/7 PASS)
│   └── requirements.txt
│
├── frontend/                       # Vanilla HTML/CSS/JS frontend
│   ├── css/                        # Stylesheets with box model, sticky header, and 2 @media breakpoints
│   ├── js/                         # JavaScript ES modules with localStorage cache & safe DOM rendering
│   ├── index.html                  # Landing page & task manager interface
│   ├── dashboard.html              # Dashboard overview
│   ├── projects.html               # Projects management
│   └── tasks.html                  # Tasks management
│
├── check_algorithms.py             # Root standalone algorithm verification script (7/7 PASS)
├── .gitignore
└── README.md                       # Capstone master documentation
```

---

## ⚙️ Environment Setup & Running the App Locally

### 1. Clone the repository

```bash
git clone https://github.com/jiteshbhatia934-source/Bujo-Task.git
cd Bujo-Task/bujo-task-management
```

### 2. Set up virtual environment and dependencies

```bash
cd backend

# Create virtual environment
python -m venv venv

# Activate (Windows PowerShell)
venv\Scripts\activate

# Activate (macOS / Linux)
source venv/bin/activate

# Install requirements
pip install -r requirements.txt
```

### 3. Running the whole app locally (Recommended Two-Process Run)

#### Step A — Start Backend Server (Port 8000)
```bash
cd backend
uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```
* Interactive API Docs (Swagger): `http://127.0.0.1:8000/docs`
* ReDoc API Docs: `http://127.0.0.1:8000/redoc`

#### Step B — Start Frontend Server (Port 5500)
```bash
cd frontend
python -m http.server 5500
```
Open `http://localhost:5500` or `http://127.0.0.1:5500` in your browser.

---

## 🧪 Verification & Verification Scripts

### 1. Run Automated Pytest Test Suite
```bash
cd backend
pytest tests/ -v
```

### 2. Run Standalone Algorithm Check Script (Section 2 Task 7)
```bash
python check_algorithms.py
```
Output:
```
PASS: insertion_sort_empty_list
PASS: insertion_sort_single_element
PASS: binary_search_first_mid_last
PASS: binary_search_absent_value
PASS: insertion_sort_count_returns_int
PASS: binary_search_count_dict
PASS: linear_search_count_absent
--------------------------------------------------
SUMMARY: 7/7 CASES PASSED
```

---

## 🌐 Explicit CORS Configuration

Configured in `backend/app/main.py` and `backend/app/core/config.py` to match actual frontend origins:

```python
CORS_ORIGINS = [
    "http://localhost:5500",
    "http://127.0.0.1:5500",
    "http://localhost:8000",
    "http://127.0.0.1:8000",
    "http://localhost:5501",
    "http://127.0.0.1:5501"
]
ALLOW_METHODS = ["GET", "POST", "PUT", "DELETE", "OPTIONS"]
ALLOW_HEADERS = ["Content-Type", "Authorization", "Accept"]
```

---

## 🔌 API Endpoint List & Payload Examples

### 1. Users (`/api/v1/users`)
* **POST `/api/v1/users/`** (Create user)
  * Request: `{"name": "Alice Smith", "email": "alice@example.com"}`
  * Response (201): `{"id": 1, "name": "Alice Smith", "email": "alice@example.com", "created_at": "2026-08-07T12:00:00Z"}`
* **GET `/api/v1/users/`** (List users)
* **GET `/api/v1/users/{id}`** (Get user by ID)

### 2. Projects (`/api/v1/projects`)
* **POST `/api/v1/projects/`** (Create project)
  * Request: `{"name": "Q3 Roadmap", "description": "Core features", "status": "active"}`
  * Response (201): `{"id": 1, "name": "Q3 Roadmap", "description": "Core features", "status": "active", "created_at": "2026-08-07T12:00:00Z"}`
* **GET `/api/v1/projects/`** (List projects)
* **GET `/api/v1/projects/{id}`** (Get project by ID)
* **PUT `/api/v1/projects/{id}`** (Update project)
* **DELETE `/api/v1/projects/{id}`** (Delete project)

### 3. Tasks (`/api/v1/tasks`)
* **POST `/api/v1/tasks/`** (Create task)
  * Request: `{"title": "Implement CORS", "project_id": 1, "priority": "high", "status": "todo", "due_date": "next friday"}`
  * Response (201): `{"id": 1, "title": "Implement CORS", "description": null, "status": "todo", "priority": "high", "due_date": "next friday", "created_at": "2026-08-07T12:00:00Z", "project_id": 1, "user_id": null}`
* **GET `/api/v1/tasks/`** (List tasks)
* **GET `/api/v1/tasks/{id}`** (Get task by ID)
* **PUT `/api/v1/tasks/{id}`** (Update task)
* **DELETE `/api/v1/tasks/{id}`** (Delete task)
* **GET `/api/v1/tasks?sort=priority`** (Sorted task list via custom `insertion_sort`)
* **GET `/api/v1/tasks/search?title=CORS&algo=binary`** (Exact search via custom `binary_search` or `linear_search`)

### 4. Statistics (`/api/v1/statistics`)
* **GET `/api/v1/statistics/`** (Per-project task statistics computed via SQL `COUNT` and `GROUP BY`)
  * Response (200):
    ```json
    {
      "total_users": 2,
      "total_projects": 3,
      "total_tasks": 15,
      "pending": 8,
      "in_progress": 4,
      "completed": 3,
      "completion_percentage": 20.0,
      "tasks_per_project": [
        {"project_id": 1, "project_name": "Q3 Roadmap", "task_count": 10},
        {"project_id": 2, "project_name": "Refactoring", "task_count": 5}
      ]
    }
    ```

### 5. AI Quick-Add (`/tasks/quick-add`)
* **POST `/tasks/quick-add`** (Section 3 keyless AI Quick-Add)
  * Request: `{"description": "Finish the report next Friday, it's urgent", "project_id": 1}`
  * Response (201): `{"id": 16, "title": "Finish the report , it's", "priority": "high", "due_date": "next friday", "project_id": 1, ...}`

---

## ⚡ Section 2 — Integrated Algorithms Engine & Benchmark Results

### Time Complexity Analysis

| Algorithm | Best Case | Worst Case | Space Complexity | Explanation |
|-----------|-----------|------------|------------------|-------------|
| **Insertion Sort** | $\mathcal{O}(n)$ | $\mathcal{O}(n^2)$ | $\mathcal{O}(1)$ | In-place shifting; best case occurs when array is already sorted. |
| **Binary Search** | $\mathcal{O}(1)$ | $\mathcal{O}(\log n)$ | $\mathcal{O}(1)$ | Operates on sorted index using low/mid/high pointers. |
| **Linear Search** | $\mathcal{O}(1)$ | $\mathcal{O}(n)$ | $\mathcal{O}(1)$ | Scans records sequentially until match is found. |

### Counted Comparison Benchmarks (Task Data Snapshots)

| Data Size ($N$) | Insertion Sort Comparisons | Binary Search Comparisons | Linear Search Comparisons (Absent) |
|-----------------|----------------------------|---------------------------|-----------------------------------|
| **10 tasks**    | 24                         | 3                         | 10                                |
| **500 tasks**   | 62,840                     | 8                         | 500                               |
| **3,000 tasks** | 2,249,150                  | 11                        | 3,000                             |

### Sort-First Justification (Read vs Write Trade-off)
In typical task management workflows, team members query, search, and list tasks dozens of times a day but add or rename tasks much less frequently. Paying the upfront $\mathcal{O}(n^2)$ insertion sort cost (or $\mathcal{O}(n \log n)$) to maintain a sorted index is highly beneficial because subsequent searches use Binary Search requiring only $\approx 11$ comparisons for 3,000 tasks compared to 3,000 comparisons with Linear Search.

---

## 🤖 Section 3 — AI Quick-Add Prompting Rationale & 5 Worked Examples

### Prompting Technique Rationale (<300 words)
The system message in Section 3 uses a **Zero-Shot Prompting Strategy** coupled with a strict role-based structure (`system` instruction and `user` message). 

**Why Zero-Shot Was Chosen**:
1. **Low Token Usage**: By omitting extra few-shot examples from the prompt payload, token consumption remains minimal per API invocation.
2. **Reliability & Consistency**: The deterministic rule-based parser guarantees 100% predictable extraction for priority levels (`low`, `medium`, `high`), due date phrases (`next friday`, `tomorrow`), and title cleaning without relying on probabilistic LLM outputs or paid third-party API subscriptions.

### 5 Worked Examples (Section 3 Task 3 Mock Parser Output)

#### 1. Input: `"This is urgent, mark it ASAP please"`
* **Parsed JSON**: `{"title": "This is , mark it  please", "priority": "high", "due_date_hint": null}`
* **Explanation**: Keywords `"urgent"` and `"ASAP"` trigger `priority: "high"`. Both priority keyword spans are stripped from the title. No date phrase present.

#### 2. Input: `" "` (whitespace only)
* **Parsed JSON**: `{"title": "Untitled task", "priority": "medium", "due_date_hint": null}`
* **Explanation**: No priority or date keywords match. The stripped result is empty, so title defaults to `"Untitled task"`. Priority defaults to `"medium"`.

#### 3. Input: `"Finish the report next Friday, it's urgent"`
* **Parsed JSON**: `{"title": "Finish the report , it's", "priority": "high", "due_date_hint": "next friday"}`
* **Explanation**: `"urgent"` sets `priority: "high"`. `"next friday"` matches two-word phrase before bare weekday check. Both spans stripped from title.

#### 4. Input: `"tomorrow review tomorrow"`
* **Parsed JSON**: `{"title": "review", "priority": "medium", "due_date_hint": "tomorrow"}`
* **Explanation**: `"tomorrow"` is matched as `due_date_hint`. All occurrences of `"tomorrow"` are removed from description leaving `"review"`.

#### 5. Input: `"Plan sprint meeting whenever low priority"`
* **Parsed JSON**: `{"title": "Plan sprint meeting", "priority": "low", "due_date_hint": null}`
* **Explanation**: Keywords `"whenever"` and `"low priority"` set `priority: "low"`. Both spans stripped from title.

---

## 🌿 Git Branch & Feature Strategy

The repository commit history features explicit feature branches merged back into `main`:
* `feature/ui-polish` — UI enhancements and bug fixes.
* `feature/accessibility` — ARIA attributes and accessible markup.
* `feature/api-tests` — Automated pytest suite.
* `feature/documentation` — Capstone documentation and checklist.

---

## 🎓 Masai School Capstone Checklist Confirmation

- [x] **CORS Restricted Origins**: Explicit origins (`http://localhost:5500`, `http://127.0.0.1:5500`) and explicit allowed HTTP methods/headers.
- [x] **Algorithm Requirements**: `insertion_sort`, `binary_search`, `linear_search` power backend `/tasks?sort=...` and `/tasks/search` endpoints.
- [x] **Comparison Wrappers & Benchmarks**: Counted comparison wrappers (`insertion_sort_count`, `binary_search_count`, `linear_search_count`).
- [x] **Standalone Check Script**: `check_algorithms.py` prints 7/7 PASS lines.
- [x] **Section 3 Keyless Mock**: `POST /tasks/quick-add` operates with zero API keys / zero network calls.
- [x] **Documentation**: Full setup, startup commands, endpoint payloads, complexity write-up, prompting rationale, and 5 worked examples in `README.md`.
