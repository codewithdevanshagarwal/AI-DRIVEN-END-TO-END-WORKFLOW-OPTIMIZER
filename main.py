from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from config import settings
from db.database import connect_db, close_db, get_db

# ─────────────────────────────────────────────────────────────────────────────
# Lifespan — startup / shutdown events (replaces deprecated @app.on_event)
# ─────────────────────────────────────────────────────────────────────────────
@asynccontextmanager
async def lifespan(app: FastAPI):
    # ── Startup ──────────────────────────────────────────────────
    print(f"🚀  {settings.APP_NAME} v{settings.APP_VERSION} starting...")
    await connect_db()        # ← connect to MongoDB
    yield
    # ── Shutdown ───────────────────────────────────────────────
    await close_db()          # ← clean disconnect
    print("🛑  Shut down complete.")


# ─────────────────────────────────────────────────────────────────────────────
# App factory
# ─────────────────────────────────────────────────────────────────────────────
app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    description="FlowPilot — Task Management SaaS API",
    docs_url="/docs",          # Swagger UI  → http://localhost:8000/docs
    redoc_url="/redoc",        # ReDoc UI    → http://localhost:8000/redoc
    lifespan=lifespan,
)


# ─────────────────────────────────────────────────────────────────────────────
# CORS — allow the React frontend to call the API
# In production: replace with your actual deployed frontend domain
# ─────────────────────────────────────────────────────────────────────────────
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.ALLOWED_ORIGINS,  # from config.py
    allow_credentials=True,                  # needed for HttpOnly cookies / auth headers
    allow_methods=["*"],                     # GET, POST, PATCH, DELETE, OPTIONS
    allow_headers=["*"],                     # Authorization, Content-Type, etc.
)


# ─────────────────────────────────────────────────────────────────────────────
# Routes — register routers here as you build them
# ─────────────────────────────────────────────────────────────────────────────
from routes.auth_routes  import router as auth_router
from routes.task_routes  import router as tasks_router
from routes.users_routes import router as users_router
from routes.chat_socket  import router as chat_router

app.include_router(auth_router,   prefix="/auth",  tags=["Auth"])
app.include_router(tasks_router,  prefix="/tasks", tags=["Tasks"])
app.include_router(users_router,  prefix="/users", tags=["Users"])
app.include_router(chat_router)   # WS at /ws/chat/{user_id}; REST at /chat/*



# ─────────────────────────────────────────────────────────────────────────────
# Health-check / root route
# ─────────────────────────────────────────────────────────────────────────────
@app.get("/", tags=["Health"])
async def root():
    """
    Health-check endpoint.
    Used by load balancers and uptime monitors to verify the API is alive.
    """
    return JSONResponse({
        "status":  "ok",
        "app":     settings.APP_NAME,
        "version": settings.APP_VERSION,
        "message": "FlowPilot API is running 🚀",
    })


@app.get("/health", tags=["Health"])
async def health_check():
    """
    Detailed health check — pings MongoDB to verify connectivity.
    """
    try:
        db = await get_db()
        await db.command("ping")
        db_status = "connected"
    except Exception as exc:
        db_status = f"error: {exc}"
    return JSONResponse({"status": "healthy", "database": db_status})
