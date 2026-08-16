from fastapi import FastAPI

from app.routers import auth_routes, tasks_routes

app = FastAPI(title="TaskFlow API — Prototype Project (N6 Bài toán 4)")

app.include_router(auth_routes.router)
app.include_router(tasks_routes.router)


@app.get("/health")
def health():
    return {"status": "ok"}
