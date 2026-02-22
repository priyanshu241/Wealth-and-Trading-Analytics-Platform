# backend/app/main.py
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.config import settings
from app.core.database import Base, engine
from app.api import client

# Import routers
from app.api import auth, portfolio, analytics, goals, alerts, rm

# Create database tables
Base.metadata.create_all(bind=engine)

# Initialize FastAPI app
app = FastAPI(
    title=settings.APP_NAME,
    version=settings.VERSION,
    description="Intelligent Wealth & Trading Analytics Platform",
    docs_url="/docs",
    redoc_url="/redoc"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(auth.router)
app.include_router(portfolio.router)
app.include_router(analytics.router)
app.include_router(goals.router)
app.include_router(alerts.router)
app.include_router(rm.router)
app.include_router(client.router)

# Health check endpoint
@app.get("/")
async def root():
    return {
        "message": "Wealth Analytics Platform API",
        "version": settings.VERSION,
        "status": "active",
        "demo_mode": settings.DEMO_MODE
    }

@app.get("/health")
async def health_check():
    return {"status": "healthy"}


# To run the application:
# uvicorn app.main:app --reload --host 0.0.0.0 --port 8000