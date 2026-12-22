
import json
from pathlib import Path
from collections import Counter

BASE = Path(__file__).resolve().parents[1]
DEV = BASE / "data" / "dev"
HELDOUT = BASE / "data" / "heldout"

def load_records(folder):
    return [
        json.loads(path.read_text(encoding="utf-8"))
        for path in sorted(folder.glob("*_truth.json"))
    ]

def main():
    dev = load_records(DEV)
    heldout = load_records(HELDOUT)
    records = dev + heldout

    assert len(dev) == 20, f"Expected 20 dev records, got {len(dev)}"
    assert len(heldout) == 10, f"Expected 10 held-out records, got {len(heldout)}"
    assert len(records) == 30

    checks = Counter(
        flag["check"]
        for record in records
        for flag in record["expected_flags"]
    )

    assert all(checks[c] >= 2 for c in
               ("C1", "C2", "C3", "C4", "C5", "C6", "C7", "C8"))

    obscured = [
        record for record in records
        if record.get("obscured_fields")
    ]
    assert len(obscured) >= 4, "Need at least 4 obscured-field bills"

    layouts = Counter(
        ("L1", "L2", "L3")[
            (int(record["bill"]["bill_no"][1:]) - 1) // 10
        ]
        for record in records
    )
    assert layouts == {"L1": 10, "L2": 10, "L3": 10}

    # The first ten scenarios are clean, including legitimate repeats.
    # Scenarios 11–30 are the twenty injected-error scenarios.
    numbers = [
        int(record["bill"]["bill_no"][1:])
        for record in records
    ]
    clean = sum(number <= 10 for number in numbers)
    injected = sum(number >= 11 for number in numbers)

    assert clean == 10
    assert injected == 20

    heldout_numbers = {
        int(record["bill"]["bill_no"][1:])
        for record in heldout
    }

    assert any(n >= 21 for n in heldout_numbers)
    assert any(n in (25, 26, 27, 28, 29, 30) for n in heldout_numbers)
    assert any(n in (8, 9, 10) for n in heldout_numbers)
    assert any(n in (19, 20, 22) for n in heldout_numbers)

    print("DATASET STRUCTURE VALIDATION PASSED")
    print("Total:", len(records))
    print("Clean scenarios:", clean)
    print("Injected-error scenarios:", injected)
    print("Layouts:", dict(layouts))
    print("Obscured-field bills:", len(obscured))
    print("Check coverage:", dict(checks))
    print("Held-out:", len(heldout))

if __name__ == "__main__":
    main()