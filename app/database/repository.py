import hashlib
import datetime
from typing import List, Optional, Dict, Any
from sqlalchemy.orm import Session
from sqlalchemy import select, and_, or_, func
from app.database.models import LegalSource, LegalAct, LegalSection, LegalRule, LegalNotification

class LegalRepository:
    def __init__(self, db: Session):
        self.db = db
        
    @staticmethod
    def calculate_hash(content: str) -> str:
        return hashlib.sha256(content.strip().encode('utf-8')).hexdigest()
        
    def get_or_create_source(
        self,
        name: str,
        authority: str = "Government of India",
        jurisdiction: str = "India",
        document_type: str = "Central Act",
        base_url: Optional[str] = None
    ) -> LegalSource:
        source = self.db.query(LegalSource).filter(LegalSource.name == name).first()
        if not source:
            source = LegalSource(
                name=name,
                authority=authority,
                jurisdiction=jurisdiction,
                document_type=document_type,
                base_url=base_url,
                last_checked=datetime.datetime.utcnow()
            )
            self.db.add(source)
            self.db.commit()
            self.db.refresh(source)
        else:
            source.last_checked = datetime.datetime.utcnow()
            if base_url:
                source.base_url = base_url
            self.db.commit()
        return source

    def create_or_update_act(self, act_data: Dict[str, Any]) -> LegalAct:
        title = act_data.get("title")
        content_hash = act_data.get("content_hash")
        
        act = None
        if title:
            act = self.db.query(LegalAct).filter(LegalAct.title == title).first()
            
        if not act:
            act = LegalAct(
                source_id=act_data["source_id"],
                title=title,
                act_number=act_data.get("act_number"),
                act_year=act_data.get("act_year"),
                enactment_date=act_data.get("enactment_date"),
                effective_date=act_data.get("effective_date"),
                ministry=act_data.get("ministry"),
                status=act_data.get("status", "active"),
                short_description=act_data.get("short_description"),
                source_url=act_data.get("source_url"),
                content_hash=content_hash,
                last_verified=datetime.datetime.utcnow()
            )
            self.db.add(act)
            self.db.commit()
            self.db.refresh(act)
        else:
            # Update attributes
            for key, val in act_data.items():
                if hasattr(act, key) and val is not None and key != "id":
                    setattr(act, key, val)
            act.last_verified = datetime.datetime.utcnow()
            self.db.commit()
            self.db.refresh(act)
        return act

    def create_or_update_section(self, section_data: Dict[str, Any]) -> LegalSection:
        act_id = section_data["act_id"]
        sec_num = str(section_data["section_number"]).strip()
        sec_text = section_data.get("section_text", "")
        content_hash = section_data.get("content_hash") or self.calculate_hash(sec_text)
        
        section = self.db.query(LegalSection).filter(
            and_(
                LegalSection.act_id == act_id,
                LegalSection.section_number == sec_num
            )
        ).first()
        
        if not section:
            section = LegalSection(
                act_id=act_id,
                section_number=sec_num,
                section_title=section_data.get("section_title", f"Section {sec_num}"),
                section_text=sec_text,
                chapter=section_data.get("chapter"),
                chapter_title=section_data.get("chapter_title"),
                status=section_data.get("status", "active"),
                source_url=section_data.get("source_url"),
                effective_date=section_data.get("effective_date"),
                last_checked=datetime.datetime.utcnow(),
                content_hash=content_hash,
                penalties_summary=section_data.get("penalties_summary")
            )
            self.db.add(section)
            self.db.commit()
            self.db.refresh(section)
        else:
            # Prevent duplicate updates if content has not changed
            if section.content_hash != content_hash or section.section_title != section_data.get("section_title"):
                section.section_title = section_data.get("section_title", section.section_title)
                section.section_text = sec_text
                section.chapter = section_data.get("chapter", section.chapter)
                section.chapter_title = section_data.get("chapter_title", section.chapter_title)
                section.status = section_data.get("status", section.status)
                section.source_url = section_data.get("source_url", section.source_url)
                section.effective_date = section_data.get("effective_date", section.effective_date)
                section.content_hash = content_hash
                section.penalties_summary = section_data.get("penalties_summary", section.penalties_summary)
                section.last_checked = datetime.datetime.utcnow()
                self.db.commit()
                self.db.refresh(section)
        return section

    def get_act_by_id(self, act_id: int) -> Optional[LegalAct]:
        return self.db.query(LegalAct).filter(LegalAct.id == act_id).first()

    def get_act_by_title(self, title: str) -> Optional[LegalAct]:
        return self.db.query(LegalAct).filter(LegalAct.title.ilike(f"%{title}%")).first()

    def get_all_acts(self) -> List[LegalAct]:
        return self.db.query(LegalAct).all()

    def get_sections_by_act(self, act_id: int) -> List[LegalSection]:
        return self.db.query(LegalSection).filter(LegalSection.act_id == act_id).all()

    def get_section_by_act_and_number(self, act_id: int, section_number: str) -> Optional[LegalSection]:
        return self.db.query(LegalSection).filter(
            and_(
                LegalSection.act_id == act_id,
                LegalSection.section_number == str(section_number).strip()
            )
        ).first()

    def get_all_sections(self) -> List[LegalSection]:
        return self.db.query(LegalSection).all()

    def find_sections_by_filter(
        self,
        act_id: Optional[int] = None,
        chapter: Optional[str] = None,
        section_number: Optional[str] = None,
        status: Optional[str] = None,
        limit: int = 100
    ) -> List[LegalSection]:
        query = self.db.query(LegalSection)
        if act_id is not None:
            query = query.filter(LegalSection.act_id == act_id)
        if chapter is not None:
            query = query.filter(LegalSection.chapter == chapter)
        if section_number is not None:
            query = query.filter(LegalSection.section_number == str(section_number).strip())
        if status is not None:
            query = query.filter(LegalSection.status == status)
        return query.limit(limit).all()

    def count_acts(self) -> int:
        return self.db.query(func.count(LegalAct.id)).scalar() or 0

    def count_sections(self) -> int:
        return self.db.query(func.count(LegalSection.id)).scalar() or 0

    def count_sources(self) -> int:
        return self.db.query(func.count(LegalSource.id)).scalar() or 0
