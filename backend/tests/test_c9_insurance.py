from backend.app.c9_insurance import find_c9_candidates


def test_reference_match_is_review_only_and_not_counted():
    items = [{"id": "i1", "description": "Disposable gloves", "amount": "250.00"}]
    found = find_c9_candidates(items)
    assert len(found) == 1
    assert found[0]["check"] == "C9"
    assert found[0]["source"] == "HISTORICAL_IRDAI_2020_REFERENCE"
    assert found[0]["counted_amount"] == "0.00"
    assert found[0]["included_in_discrepancy_total"] is False


def test_policy_terms_take_priority():
    items = [{"id": "i2", "description": "Patient admission kit", "amount": "500"}]
    found = find_c9_candidates(items, ["patient admission kit"])
    assert len(found) == 1
    assert found[0]["source"] == "PATIENT_POLICY_TERMS"


def test_unmatched_item_is_not_flagged():
    items = [{"id": "i3", "description": "Consultant visit", "amount": "800"}]
    assert find_c9_candidates(items) == []


def test_missing_description_is_ignored():
    assert find_c9_candidates([{"id": "i4", "amount": "100"}]) == []
