from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from database.database import init_db
from routes import upload, datasets, explanations, audit
from config import settings

# Initialize FastAPI app
app = FastAPI(
    title=settings.APP_NAME,
    description="Production-grade data quality scoring system for Visa payments data",
    version="1.0.0"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize database
@app.on_event("startup")
def startup_event():
    """Initialize database on startup"""
    init_db()
    print("Database initialized")

# Include routers
app.include_router(upload.router, prefix="/api", tags=["Upload"])
app.include_router(datasets.router, prefix="/api", tags=["Datasets"])
app.include_router(explanations.router, prefix="/api", tags=["GenAI"])
app.include_router(audit.router, prefix="/api", tags=["Audit & Governance"])

@app.get("/")
def root():
    """Root endpoint"""
    return {
        "app": settings.APP_NAME,
        "status": "running",
        "version": "1.0.0",
        "features": [
            "12-step data quality pipeline",
            "7 Visa-style quality dimensions",
            "Deterministic rule-based scoring",
            "GenAI explanations & recommendations",
            "PII/PCI masking & tokenization",
            "Immutable audit logging",
            "No raw data persistence"
        ]
    }

@app.get("/health")
def health_check():
    """Health check endpoint"""
    return {"status": "healthy"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
