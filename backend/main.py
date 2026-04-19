"""
TruthLens AI - Main FastAPI Application
Unified Deepfake & Synthetic Content Detection Platform
"""

import time
from contextlib import asynccontextmanager
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
import os
from dotenv import load_dotenv

from routers import image_router, video_router, audio_router, text_router, history_router, analysis_router
from utils.database import init_db

load_dotenv()

# ─────────────────────────────────────────────────────────────────────────────
# Lifespan: startup / shutdown
# ─────────────────────────────────────────────────────────────────────────────
@asynccontextmanager
async def lifespan(app: FastAPI):
    print("STARTUP: TruthLens AI starting up...")
    await init_db()
    print("SUCCESS: Database connected")
    yield
    print("SHUTDOWN: TruthLens AI shutting down...")


# ─────────────────────────────────────────────────────────────────────────────
# App instance
# ─────────────────────────────────────────────────────────────────────────────
app = FastAPI(
    title="TruthLens AI API",
    description="Unified Deepfake & Synthetic Content Detection Platform",
    version="1.0.0",
    lifespan=lifespan,
)

# ─────────────────────────────────────────────────────────────────────────────
# CORS
# ─────────────────────────────────────────────────────────────────────────────
origins = os.getenv("CORS_ORIGINS", "http://localhost:3000,http://localhost:5173").split(",")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],          # relaxed for hackathon demo
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ─────────────────────────────────────────────────────────────────────────────
# Request timing middleware
# ─────────────────────────────────────────────────────────────────────────────
@app.middleware("http")
async def add_process_time(request: Request, call_next):
    start = time.time()
    response = await call_next(request)
    response.headers["X-Process-Time"] = f"{(time.time() - start) * 1000:.2f}ms"
    return response


# ─────────────────────────────────────────────────────────────────────────────
# Routers
# ─────────────────────────────────────────────────────────────────────────────
app.include_router(image_router.router, prefix="/detect", tags=["Detection"])
app.include_router(video_router.router, prefix="/detect", tags=["Detection"])
app.include_router(audio_router.router, prefix="/detect", tags=["Detection"])
app.include_router(text_router.router,  prefix="/detect", tags=["Detection"])
app.include_router(analysis_router.router, prefix="/analyze", tags=["Analysis"])
app.include_router(history_router.router, tags=["History"])


# ─────────────────────────────────────────────────────────────────────────────
# Health / Root
# ─────────────────────────────────────────────────────────────────────────────
@app.get("/", tags=["Health"])
async def root():
    return {
        "name": "TruthLens AI",
        "version": "1.0.0",
        "status": "operational",
        "endpoints": ["/detect/image", "/detect/video", "/detect/audio", "/detect/text", "/history"],
    }


@app.get("/health", tags=["Health"])
async def health():
    return {"status": "healthy", "timestamp": time.time()}


# ─────────────────────────────────────────────────────────────────────────────
# Global exception handler
# ─────────────────────────────────────────────────────────────────────────────
@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    return JSONResponse(
        status_code=500,
        content={"error": str(exc), "detail": "Internal server error"},
    )


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
