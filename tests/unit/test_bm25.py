from app.retrieval.bm25 import BM25Retriever

def test_bm25_exact_and_keyword_search():
    retriever = BM25Retriever()
    docs = [
        {"id": 1, "section_number": "3", "section_title": "Necessity for driving licence", "section_text": "No person shall drive a motor vehicle without licence."},
        {"id": 2, "section_number": "185", "section_title": "Driving by a drunken person", "section_text": "Drunken driving BAC breath analyser penalty."},
        {"id": 3, "section_number": "129", "section_title": "Wearing of protective headgear", "section_text": "Every person driving a two wheeler shall wear a helmet."}
    ]
    retriever.fit(docs)
    
    # Exact Section match
    res_exact = retriever.search("Section 185", top_k=1)
    assert len(res_exact) == 1
    assert res_exact[0]["document"]["section_number"] == "185"
    
    # Keyword search
    res_kw = retriever.search("helmet two wheeler headgear", top_k=1)
    assert len(res_kw) == 1
    assert res_kw[0]["document"]["section_number"] == "129"
