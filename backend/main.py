from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
import uvicorn

from database import init_db
from routes import router

# Initialize FastAPI app
app = FastAPI(
    title="NextGen QR Analysis API",
    description="AI-powered barcode and QR code analysis with anomaly detection and risk assessment",
    version="1.0.0"
)

# CORS configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, specify exact origins
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routes
app.include_router(router)

# Initialize database on startup
@app.on_event("startup")
async def startup_event():
    init_db()
    print("[OK] Database initialized")
    print("[OK] NextGen QR Analysis API is ready")

@app.get("/")
async def root():
    """API health check"""
    return {
        "status": "online",
        "service": "NextGen QR Analysis API",
        "version": "1.0.0",
        "endpoints": {
            "analyze": "/api/analyze",
            "scan": "/api/scan",
            "history": "/api/history",
            "stats": "/api/stats"
        }
    }

@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return JSONResponse(
        status_code=200,
        content={"status": "healthy", "service": "qr-analysis-api"}
    )

if __name__ == "__main__":
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
