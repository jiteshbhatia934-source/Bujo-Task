from starlette.applications import Starlette
from starlette.staticfiles import StaticFiles

# Serves files from the frontend directory. Start with:
# uvicorn static_app:app --app-dir frontend --port 8080

app = Starlette()
app.mount('/', StaticFiles(directory='.', html=True), name='static')
