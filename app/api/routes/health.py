from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.database.connection import get_db
from app.database.repository import LegalRepository

router = APIRouter(tags=["Health & Stats"])

@router.get("/health")
def health_check():
    return {
        "status": "healthy",
        "service": "Indian Citizen Legal Rights Assistant",
        "version": "2.0.0"
    }

@router.get("/stats")
def get_system_stats(db: Session = Depends(get_db)):
    repo = LegalRepository(db)
    return {
        "sources_count": repo.count_sources(),
        "acts_count": repo.count_acts(),
        "sections_count": repo.count_sections(),
        "database_status": "connected"
    }
