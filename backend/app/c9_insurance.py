"""BillSaathi C9: potential insurance-coverage review.

This module deliberately does NOT decide whether an insurer must reject/pay an item.
It returns evidence-backed review candidates for the patient to verify against their
actual policy and insurer.
"""
from __future__ import annotations

import re
from typing import Any

# Reference-only examples adapted from historical standardisation categories.
# These are NOT a current universal non-payable list. Policy wording takes priority.
REFERENCE_TERMS = {
    "LIST_I_OPTIONAL_CONSUMABLES": (
        "gloves", "surgical gloves", "disposable gloves", "face mask",
        "surgical mask", "ecg electrode", "ecg electrodes",
        "nebulisation kit", "nebulizer kit",
    ),
    "LIST_II_ROOM_SUBSUMED": (
        "admission kit", "patient admission kit", "housekeeping charges",
        "documentation charges",
    ),
    "LIST_III_PROCEDURE_SUBSUMED": (
        "procedure kit", "dressing kit",
    ),
    "LIST_IV_TREATMENT_SUBSUMED": (
        "registration charges", "registration fee", "admission charges",
        "admission fee",
    ),
}

DISCLAIMER = (
    "Potential insurance-coverage item only. This is not a claim rejection or "
    "a finding that the charge is non-payable. Check the policy wording and "
    "confirm with the insurer/TPA."
)


def normalize(value: Any) -> str:
    value = str(value or "").lower()
    value = re.sub(r"[^a-z0-9]+", " ", value)
    return " ".join(value.split())


def _matches(description: str, term: str) -> bool:
    desc, needle = normalize(description), normalize(term)
    return bool(needle) and (desc == needle or f" {needle} " in f" {desc} ")


def find_c9_candidates(items: list[dict], policy_exclusions: list[str] | None = None) -> list[dict]:
    """Return C9 candidates. policy_exclusions, when supplied, take precedence.

    policy_exclusions must be terms explicitly copied/confirmed from the patient's
    policy. The function does not parse policy PDFs or infer policy coverage.
    """
    policy_terms = [str(x).strip() for x in (policy_exclusions or []) if str(x).strip()]
    results = []

    for item in items or []:
        description = str(item.get("description") or "").strip()
        if not description:
            continue

        policy_hits = [term for term in policy_terms if _matches(description, term)]
        reference_hits = [
            category for category, terms in REFERENCE_TERMS.items()
            if any(_matches(description, term) for term in terms)
        ]

        if policy_hits:
            source = "PATIENT_POLICY_TERMS"
            evidence = policy_hits
            note = "Matched a term supplied from the patient's policy. Confirm the exact clause with the insurer."
        elif reference_hits:
            source = "HISTORICAL_IRDAI_2020_REFERENCE"
            evidence = reference_hits
            note = "Matched a historical reference category only. The current policy wording and insurer confirmation control."
        else:
            continue

        amount = item.get("amount")
        results.append({
            "check": "C9",
            "kind": "insurance_review",
            "severity": "review",
            "item_id": item.get("id"),
            "description": description,
            "amount": str(amount) if amount is not None else None,
            "source": source,
            "evidence": evidence,
            "message": note,
            "disclaimer": DISCLAIMER,
            "counted_amount": "0.00",
            "included_in_discrepancy_total": False,
        })

    return results
