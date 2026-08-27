import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from app.database.models import Base
from app.database.repository import LegalRepository

@pytest.fixture
def test_db():
    engine = create_engine("sqlite:///:memory:", echo=False)
    Base.metadata.create_all(bind=engine)
    Session = sessionmaker(bind=engine)
    db = Session()
    try:
        repo = LegalRepository(db)
        src = repo.get_or_create_source("India Code", base_url="https://www.indiacode.nic.in")
        act = repo.create_or_update_act({
            "source_id": src.id,
            "title": "Motor Vehicles Act, 1988",
            "act_number": "59 of 1988",
            "act_year": 1988
        })
        repo.create_or_update_section({
            "act_id": act.id,
            "section_number": "3",
            "section_title": "Necessity for driving licence",
            "section_text": "No person shall drive a motor vehicle in any public place unless he holds an effective driving licence.",
            "chapter": "CHAPTER II",
            "chapter_title": "LICENSING OF DRIVERS",
            "source_url": "https://www.indiacode.nic.in"
        })
        repo.create_or_update_section({
            "act_id": act.id,
            "section_number": "185",
            "section_title": "Driving by a drunken person",
            "section_text": "Whoever, while driving a motor vehicle has in his blood alcohol exceeding 30 mg per 100 ml shall be punishable with imprisonment.",
            "chapter": "CHAPTER XIII",
            "chapter_title": "OFFENCES AND PENALTIES",
            "source_url": "https://www.indiacode.nic.in"
        })
        yield db
    finally:
        db.close()
