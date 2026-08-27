from app.ingestion.pipeline import IngestionPipeline

def test_end_to_end_ingestion(test_db):
    pipeline = IngestionPipeline(test_db)
    sample_text = """THE TEST ACT, 2024
1. Short title.—This is the short title.
2. Compliance duty.—Citizens must comply with rules."""
    res = pipeline.ingest_from_text(
        text=sample_text,
        act_title="THE TEST ACT, 2024",
        source_name="India Code",
        source_url="https://www.indiacode.nic.in"
    )
    assert res["status"] == "success"
    assert res["sections_count"] == 2
