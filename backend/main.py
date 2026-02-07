"""
Solo Leveling Fitness App - Main FastAPI Application
"""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from backend.database import init_db
from backend.routers import user_router, workout_router, diet_router, progress_router
from backend.config import APP_NAME, APP_VERSION

# Initialize FastAPI app
app = FastAPI(
    title=APP_NAME,
    description="A Solo Leveling-inspired fitness app where you level up like an RPG character",
    version=APP_VERSION,
    docs_url="/docs",
    redoc_url="/redoc"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(user_router)
app.include_router(workout_router)
app.include_router(diet_router)
app.include_router(progress_router)


@app.on_event("startup")
def startup_event():
    """Initialize database on startup"""
    init_db()
    print("⚔️ Solo Leveling Fitness App Started!")
    print("🎮 Ready to help hunters level up!")


@app.get("/")
def root():
    """Root endpoint"""
    return {
        "message": "Welcome to Solo Leveling Fitness!",
        "tagline": "Arise and become the strongest hunter!",
        "version": APP_VERSION,
        "endpoints": {
            "docs": "/docs",
            "users": "/users",
            "workouts": "/workouts",
            "diet": "/diet",
            "progress": "/progress"
        }
    }


@app.get("/health")
def health_check():
    """Health check endpoint"""
    return {"status": "healthy", "app": APP_NAME}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("backend.main:app", host="0.0.0.0", port=8000, reload=True)
