# Bujo Task Management Frontend

Vanilla HTML, CSS, and JavaScript frontend for the Bujo Task Management FastAPI backend.

## Structure

```text
frontend/
  assets/
  css/
    style.css
    dashboard.css
    projects.css
    tasks.css
  js/
    main.js
    api.js
    theme.js
    dashboard.js
    projects.js
    tasks.js
  index.html
  dashboard.html
  projects.html
  tasks.html
  static_app.py
```

## Run Locally

Start the backend first, then serve the frontend as static files.

```bash
cd frontend
python -m http.server 5500
```

Open `http://localhost:5500` in the browser.

## Notes

- Backend API base URL: `http://127.0.0.1:8000/api/v1`
- Theme is shared globally through `theme.js`, CSS variables, and `localStorage`.
- API calls are centralized in `js/api.js`.
- Page scripts use ES modules and avoid inline JavaScript.
- UI includes loading, empty, validation, error, and confirmation states.
