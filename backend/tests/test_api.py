from fastapi.testclient import TestClient

from app.rules import run_audit
from backend.app.main import app
from extraction.pipeline import ExtractionPipeline

client = TestClient(app)


def item(item_id, amount, description="Nursing charge"):
    return {"id": item_id, "category": "Other", "description": description,
            "date": "2026-01-14", "qty": 1, "unit_rate": amount,
            "amount": amount, "confidence": 1.0}


BILL = {"items": [item("i6", "600.00"), item("i7", "600.00"), item("i8", "700.00")]}


def test_overlapping_repeats_count_each_entry_once():
    result = run_audit(BILL)
    assert [f["check"] for f in result["flags"]] == ["C4", "C6"]
    assert result["summary"]["clarify_total"] == "1300.00"


def test_near_duplicate_counts_only_the_later_entry():
    bill = {"items": [item("a", "500.00", "blood test cbc"),
                      item("b", "500.00", "cbc blood test")]}
    assert run_audit(bill)["summary"]["clarify_total"] == "500.00"


def test_audit_and_letter_in_every_language():
    for lang in ("en", "hi", "te"):
        audit = client.post("/api/audit", json={"bill": BILL, "lang": lang}).json()
        assert all("{" not in f["message"] for f in audit["flags"])
        response = client.post("/api/letter", json={
            "bill": BILL, "lang": lang, "bill_hash": audit["bill_hash"],
            "flag_ids": ["f1"], "patient": {"name": "Test"}})
        assert response.status_code == 200
        assert "Rs. Rs." not in response.text


def test_every_check_has_templates_in_every_language():
    bill = {
        "admission_date": "2026-01-10", "discharge_date": "2026-01-11",
        "subtotal": "1.00", "discount": "0.00", "tax": "0.00",
        "grand_total": "900.00", "advance": "0.00", "balance": "5.00",
        "items": [
            {**item("a", "500.00", "Room rent"), "category": "Room", "qty": 9},
            item("b", "600.00"), item("c", "600.00"), item("d", "700.00"),
            item("e", "50.00", "blood test cbc"), item("f", "50.00", "cbc blood test"),
        ],
    }
    for lang in ("en", "hi", "te"):
        response = client.post("/api/audit", json={"bill": bill, "lang": lang})
        assert response.status_code == 200
        assert {f["check"] for f in response.json()["flags"]} == {f"C{n}" for n in range(1, 9)}


def test_bad_files_get_named_errors():
    response = client.post("/api/extract", files={"file": ("a.pdf", b"%PDF-broken")})
    assert response.json()["error"]["code"] == "PDF_CORRUPTED"
    response = client.post("/api/extract", files={"file": ("a.txt", b"hello")})
    assert response.status_code == 415


def test_pipeline_cleans_model_output():
    class Fake:
        def extract(self, *_):
            return {"items": [{"description": "Bed", "category": "Ward", "qty": "2",
                               "unit_rate": "1,500", "amount": "Rs. 3,000"}],
                    "subtotal": "3,000", "admission_date": "20/12/2026"}

    bill = ExtractionPipeline(Fake()).extract(b"\x89PNG\r\n\x1a\n")["bill"]
    assert bill["items"][0]["amount"] == "3000.00"
    assert bill["items"][0]["category"] is None
    assert bill["admission_date"] == "2026-12-20"