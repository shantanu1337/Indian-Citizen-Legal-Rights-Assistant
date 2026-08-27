from app.database.repository import LegalRepository

def test_repository_deduplication(test_db):
    repo = LegalRepository(test_db)
    acts = repo.get_all_acts()
    assert len(acts) >= 1
    
    act_id = acts[0].id
    # Re-insert section 3 with same text
    sec = repo.create_or_update_section({
        "act_id": act_id,
        "section_number": "3",
        "section_title": "Necessity for driving licence",
        "section_text": "No person shall drive a motor vehicle in any public place unless he holds an effective driving licence."
    })
    
    # Ensure section count has not duplicated
    secs = repo.get_sections_by_act(act_id)
    sec_3_count = sum(1 for s in secs if s.section_number == "3")
    assert sec_3_count == 1
