from app.ingestion.validator import LegalDataValidator

def test_validator_authoritative_check():
    validator = LegalDataValidator()
    
    # Valid government source
    valid_doc = {
        "source_name": "India Code",
        "source_url": "https://www.indiacode.nic.in",
        "act_title": "Motor Vehicles Act, 1988",
        "sections": [{"section_number": "3", "section_text": "No person shall drive without licence."}]
    }
    is_valid, errors = validator.validate_document(valid_doc)
    assert is_valid is True
    assert len(errors) == 0
    
    # Invalid third party blog
    invalid_doc = {
        "source_name": "Random Quora Post / Blog",
        "source_url": "https://some-random-blog.com/post",
        "act_title": "Motor Vehicles Act, 1988",
        "sections": [{"section_number": "3", "section_text": "No person shall drive without licence."}]
    }
    is_valid, errors = validator.validate_document(invalid_doc)
    assert is_valid is False
    assert any("authoritative" in e.lower() for e in errors)
