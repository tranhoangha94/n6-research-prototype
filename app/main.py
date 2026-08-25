from app.database import init_db
from app.routers import admin_routes, auth_routes, eval_routes, ontic_routes, tasks_routes

app = FastAPI(title="TaskFlow API — Prototype Project (N6 Bài toán 4)")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Adjust this in production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth_routes.router)
app.include_router(tasks_routes.router)
app.include_router(eval_routes.router)
app.include_router(admin_routes.router)
app.include_router(ontic_routes.router)


@app.on_event("startup")
def on_startup():
    init_db()


@app.get("/health")
def health():
    return {"status": "ok"}

