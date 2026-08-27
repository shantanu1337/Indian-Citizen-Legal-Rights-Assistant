from app.ingestion.parser import LegalDocumentParser

def test_html_parser():
    parser = LegalDocumentParser()
    html = "<html><body><h1>The Act, 2024</h1><p>1. Section one text</p><script>var x=1;</script></body></html>"
    text = parser.parse_html(html)
    assert "The Act, 2024" in text
    assert "Section one text" in text
    assert "var x=1" not in text

def test_txt_parser(tmp_path):
    parser = LegalDocumentParser()
    p = tmp_path / "test.txt"
    p.write_text("THE STATUTE ACT, 2024\n1. Scope.", encoding="utf-8")
    text = parser.parse_txt(p)
    assert "THE STATUTE ACT, 2024" in text
