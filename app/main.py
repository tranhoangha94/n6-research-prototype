from fastapi import FastAPI

from app.routers import notes_routes, tasks_routes

app = FastAPI(title="AI Collaboration Research Prototype — N6 Bài toán 4 (chỉ dùng để thử nghiệm nghiên cứu)")

app.include_router(tasks_routes.router)
app.include_router(notes_routes.router)


@app.get("/health")
def health():
    return {"status": "ok"}
