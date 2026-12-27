from app.ingest import clean_text, split_page

def test_clean_text():
    assert clean_text("Fee ■500  \n\n\nCharge") == "Fee ₹500\nCharge"

def test_citation_metadata():
    chunks = split_page("Section 2: Fees\n" + ("A grounded policy statement with useful details. " * 20), "policy.pdf", 4)
    assert chunks and chunks[0]["page"] == 4
    assert "policy.pdf" in chunks[0]["citation"]
