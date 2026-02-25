
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from .routes import intake, dashboard, admin, health, chat, stream, export, integrations, auth
from .services.db import init_db

app = FastAPI(title="ClinicFlow AI API", version="0.6.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(health.router, prefix="/api")
app.include_router(auth.router,  prefix="/api/auth")
app.include_router(intake.router, prefix="/api/intake")
app.include_router(chat.router,   prefix="/api/chat")
app.include_router(dashboard.router, prefix="/api/dashboard")
app.include_router(export.router, prefix="/api/export")
app.include_router(integrations.router, prefix="/api/integrations")
app.include_router(admin.router,  prefix="/api/admin")
app.include_router(stream.router)  # websocket: /ws/updates

@app.on_event("startup")
def on_startup():
    init_db()
