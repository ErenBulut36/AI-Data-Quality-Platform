from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from .routes.upload import router as upload_router
from .routes.chat import router as chat_router
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(
    title="AI Data Quality Platform",
    description="AI destekli veri kalite ve duplicate detection sistemi",
    version="1.0.0"
)

# Frontend'ten backend'e istek gönder. herşey serbest
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Route'ları sisteme dahil et, api ile başlayan kısımlar
app.include_router(upload_router, prefix="/api")
app.include_router(chat_router, prefix="/api")

@app.get("/")
#api check yap
def root():
    return {
        "message": "AI Data Quality Platform Running",
        "version": "1.0.0"
    }


@app.on_event("startup")
async def startup_event():

    logger.info("Application startup")
    logger.info(f"Total CPU cores available: {__import__('multiprocessing').cpu_count()}")


@app.on_event("shutdown")
async def shutdown_event():
    logger.info("Application shutdown")
