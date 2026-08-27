import pytest
from app.ingestion.legal_extractor import LegalStructureExtractor

class TestLegalStructureExtractor:
    def setup_method(self):
        self.extractor = LegalStructureExtractor()

    def test_document_with_chapter_header(self):
        """Test document containing explicit CHAPTER headers."""
        text = """THE MOTOR VEHICLES ACT, 1988
CHAPTER I
PRELIMINARY
1. Short title.—(1) This Act may be called the Motor Vehicles Act, 1988.
2. Definitions.—In this Act, unless the context otherwise requires.
CHAPTER II
LICENSING
3. Necessity for driving licence.—(1) No person shall drive a motor vehicle without a licence."""
        res = self.extractor.extract_from_text(text)
        assert res["act_title"] == "THE MOTOR VEHICLES ACT, 1988"
        assert len(res["sections"]) == 3
        assert res["sections"][0]["section_number"] == "1"
        assert res["sections"][2]["section_number"] == "3"
        assert res["sections"][2]["chapter"] == "CHAPTER II"

    def test_document_WITHOUT_chapter_header_regression_fix(self):
        """
        REGRESSION FIX VERIFICATION:
        Documents without 'CHAPTER I' must parse cleanly without failing or dropping sections.
        """
        text = """THE SPECIAL NOTIFICATION ACT, 2024
1. Short title and extent.—This Act applies across all territories.
2. Mandatory compliance.—Every organization must register with the state authority.
3. Penalties.—Any violation shall incur a penalty of 5000 rupees."""
        res = self.extractor.extract_from_text(text)
        assert len(res["sections"]) == 3
        assert res["sections"][0]["section_number"] == "1"
        assert res["sections"][1]["section_number"] == "2"
        assert res["sections"][2]["section_number"] == "3"
        assert res["sections"][0]["chapter"] is None  # No chapter required

    def test_alphanumeric_sections_and_subsections(self):
        """Test section numbers like 2A, 194D and ensure (1), (a) are kept in body."""
        text = """THE MOTOR VEHICLES ACT, 1988
2A. Special definitions.—For the purposes of this clause.
194D. Penalty for not wearing protective headgear.—(1) Whoever drives without a helmet:
(a) shall be fined 1000 rupees;
(b) shall be disqualified for three months."""
        res = self.extractor.extract_from_text(text)
        assert len(res["sections"]) == 2
        assert res["sections"][0]["section_number"] == "2A"
        assert res["sections"][1]["section_number"] == "194D"
        # Ensure subsections (a) and (b) are preserved in the body
        assert "(a) shall be fined" in res["sections"][1]["section_text"]
        assert "(b) shall be disqualified" in res["sections"][1]["section_text"]

    def test_toc_page_detection_and_bypass(self):
        """Ensure Table of Contents / Arrangement of sections is recognized."""
        toc_text = "ARRANGEMENT OF SECTIONS\nCHAPTER I\n1. Short title ....... 1\n2. Definitions ....... 2\n3. Licences ......... 4"
        assert self.extractor.is_toc_page(toc_text) is True
        
        body_text = "THE MOTOR VEHICLES ACT, 1988\nBE it enacted by Parliament:\n1. Short title.—This Act is called MV Act."
        assert self.extractor.is_toc_page(body_text) is False

    def test_multiline_title_merging(self):
        """Test that multi-line section titles are cleanly joined."""
        text = """THE MOTOR VEHICLES ACT, 1988
185. Driving by a drunken person
or by a person under the influence of drugs.—
Whoever drives a motor vehicle under the influence shall be punished."""
        res = self.extractor.extract_from_text(text)
        assert len(res["sections"]) == 1
        assert "influence of drugs" in res["sections"][0]["section_title"]
        assert res["sections"][0]["section_number"] == "185"
