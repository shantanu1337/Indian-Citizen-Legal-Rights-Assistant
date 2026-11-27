from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from pathlib import Path

from app.config.settings import settings
from app.database.connection import create_tables
from app.api.routes import health, acts, search, query, evaluation, tts

# Initialize tables
create_tables()

app = FastAPI(
    title="Indian Citizen Legal Rights Assistant",
    description="A production-quality RAG-based legal information assistant grounded in authoritative Indian statutes.",
    version="2.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Register API routers
app.include_router(health.router, prefix="/api/v1")
app.include_router(acts.router, prefix="/api/v1")
app.include_router(search.router, prefix="/api/v1")
app.include_router(query.router, prefix="/api/v1")
app.include_router(evaluation.router, prefix="/api/v1")
app.include_router(tts.router, prefix="/api/v1")

# Mount Static frontend UI and PWA endpoints
static_dir = Path(__file__).resolve().parent / "static"

@app.get("/", include_in_schema=False)
async def serve_root():
    index_file = static_dir / "index.html"
    if index_file.exists():
        return FileResponse(str(index_file))
    return {"message": "Indian Citizen Legal Rights Assistant is running"}

@app.get("/sw.js", include_in_schema=False)
async def serve_service_worker():
    sw_file = static_dir / "sw.js"
    if sw_file.exists():
        return FileResponse(str(sw_file), media_type="application/javascript")
    return {"error": "sw.js not found"}

@app.get("/manifest.json", include_in_schema=False)
async def serve_manifest():
    manifest_file = static_dir / "manifest.json"
    if manifest_file.exists():
        return FileResponse(str(manifest_file), media_type="application/manifest+json")
    return {"error": "manifest.json not found"}

if static_dir.exists():
    app.mount("/", StaticFiles(directory=str(static_dir), html=True), name="static")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("app.main:app", host="127.0.0.1", port=8000, reload=True)
