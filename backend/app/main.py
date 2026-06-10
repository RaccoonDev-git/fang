"""
FastAPI Main Entry - Simplified Stable Version
"""
import sys
import os

# 设置默认 OCR 环境变量（如果未设置）
if not os.environ.get('TESSDATA_PREFIX'):
    os.environ['TESSDATA_PREFIX'] = 'D:/ocr/tessdata/'

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.gzip import GZipMiddleware
from fastapi.responses import JSONResponse
import uvicorn
from loguru import logger
import time

from app.core.config import settings

# Create FastAPI app
app = FastAPI(
    title=settings.PROJECT_NAME,
    version="1.0.0",
    description="Anti-Fraud System",
    docs_url="/docs",
    redoc_url="/redoc",
)

# Middleware
app.add_middleware(GZipMiddleware, minimum_size=1000)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Process time middleware
@app.middleware("http")
async def add_process_time(request: Request, call_next):
    start = time.time()
    response = await call_next(request)
    response.headers["X-Process-Time"] = str(time.time() - start)
    return response


# Global exception handler
@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    logger.error(f"Error: {exc}")
    return JSONResponse(
        status_code=500,
        content={"code": 500, "message": "Internal error", "detail": str(exc)}
    )


# Load routers immediately
from app.api import detection, chat, auth
app.include_router(detection.router, prefix="/api/v1", tags=["detection"])
app.include_router(chat.router, prefix="/api/v1", tags=["chat"])
app.include_router(auth.router, prefix="/api/v1", tags=["auth"])
logger.info("Routes registered: /api/v1/detection, /api/v1/chat, /api/v1/auth")


@app.on_event("startup")
async def startup():
    logger.info("=" * 50)
    logger.info("Anti-Fraud System Starting...")
    
    os.makedirs("logs", exist_ok=True)
    os.makedirs("uploads", exist_ok=True)
    os.makedirs("data/chroma", exist_ok=True)
    
    # Init services
    try:
        from app.services.vector_store import VectorStoreService
        VectorStoreService().initialize()
        logger.info("Vector store initialized")
    except Exception as e:
        logger.warning(f"Vector store init failed: {e}")

    try:
        from app.services.langchain_llm import langchain_llm
        langchain_llm.initialize()
        logger.info("LLM service initialized")
    except Exception as e:
        logger.warning(f"LLM init failed: {e}")

    try:
        from app.services.ocr_service import ocr_service
        ocr_service.initialize()
        logger.info("OCR service initialized")
    except Exception as e:
        logger.warning(f"OCR init failed: {e}")
    
    logger.info("API: http://localhost:8000")
    logger.info("Docs: http://localhost:8000/docs")
    logger.info("=" * 50)


@app.get("/")
async def root():
    return {"code": 200, "message": "Anti-Fraud System API", "docs": "/docs"}


@app.get("/health")
async def health():
    return {"code": 200, "status": "healthy", "time": time.time()}


if __name__ == "__main__":
    uvicorn.run("app.main:app", host="0.0.0.0", port=8000, reload=True)
