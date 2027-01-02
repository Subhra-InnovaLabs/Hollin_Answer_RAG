"""Module 2 checks: one fact per lesson, on the lab's raw exports."""
from hollin.ingest import ingest

RECORDS, REJECTED = ingest("hollin/ingest/raw")
BY_ID = {r.id: r for r in RECORDS}
REASONS = {r.item.split("/")[-1]: (r.stage, r.reason) for r in REJECTED}

def test_access_captured_and_denied_by_default():                  # Lesson 1
    assert all(r.acl for r in RECORDS)
    assert BY_ID["int-parts-cost"].acl == ["finance"]
    assert BY_ID["eml-calder-pump"].acl == ["partner:calder-fix", "staff"]
    assert REASONS["wsh-cost-notes.txt"][0] == "validate"

def test_formats_parsed_and_refused_with_reasons():                # Lessons 1 and 2
    assert "Accept all" not in BY_ID["web-repair-collection"].text
    assert BY_ID["eml-calder-pump"].text.startswith("From: Dan Mercer")
    assert "confidential" not in BY_ID["eml-calder-pump"].text
    assert "no text layer" in REASONS["p9-scanned.pdf"][1]
    assert REASONS["claim-photo.heic"] == ("load", "no loader for .heic")

def test_pdf_tier1_keeps_the_table_and_drops_furniture():          # Lessons 2 to 4
    p9 = BY_ID["pdf-p9-guide"]
    assert "| Night | 60 m3/h | 24 dB |" in p9.text and "Page 2 of 4" not in p9.text
    assert "fitting a new filter" in p9.text and p9.provenance.page == 2

def test_copies_versions_and_provenance():                        # Lesson 5
    assert BY_ID["faq-warranty-claim-copy"].canonical_id == "faq-warranty-claim"
    assert BY_ID["ptn-brook-rates"].canonical_id is None
    assert BY_ID["pol-warranty-2026"].revision == 2
    assert all(r.provenance.parser and len(r.provenance.content_hash) == 12 for r in RECORDS)