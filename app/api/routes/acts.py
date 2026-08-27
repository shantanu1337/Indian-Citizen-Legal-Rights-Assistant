from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List, Optional
from pydantic import BaseModel
from app.database.connection import get_db
from app.database.repository import LegalRepository

router = APIRouter(prefix="/acts", tags=["Acts & Legislation"])

class ActResponse(BaseModel):
    id: int
    title: str
    act_number: Optional[str] = None
    act_year: Optional[int] = None
    ministry: Optional[str] = None
    source_url: Optional[str] = None
    sections_count: int

class SectionResponse(BaseModel):
    id: int
    act_id: int
    section_number: str
    section_title: str
    section_text: str
    chapter: Optional[str] = None
    chapter_title: Optional[str] = None
    source_url: Optional[str] = None
    penalties_summary: Optional[str] = None

@router.get("", response_model=List[ActResponse])
def list_acts(db: Session = Depends(get_db)):
    repo = LegalRepository(db)
    acts = repo.get_all_acts()
    result = []
    for act in acts:
        secs = repo.get_sections_by_act(act.id)
        result.append(ActResponse(
            id=act.id,
            title=act.title,
            act_number=act.act_number,
            act_year=act.act_year,
            ministry=act.ministry,
            source_url=act.source_url,
            sections_count=len(secs)
        ))
    return result

@router.get("/{act_id}/sections", response_model=List[SectionResponse])
def get_act_sections(act_id: int, db: Session = Depends(get_db)):
    repo = LegalRepository(db)
    act = repo.get_act_by_id(act_id)
    if not act:
        raise HTTPException(status_code=404, detail="Legal Act not found")
    sections = repo.get_sections_by_act(act_id)
    return [
        SectionResponse(
            id=s.id,
            act_id=s.act_id,
            section_number=s.section_number,
            section_title=s.section_title,
            section_text=s.section_text,
            chapter=s.chapter,
            chapter_title=s.chapter_title,
            source_url=s.source_url,
            penalties_summary=s.penalties_summary
        )
        for s in sections
    ]
