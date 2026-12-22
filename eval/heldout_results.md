# BillSaathi Held-out Extraction Evaluation

**Dataset:** Held-out only
**Matching method:** Original source filename
**Bills evaluated:** 10

## Overall results

- Correct fields: 424
- Total fields: 424
- Extraction accuracy: 100.0%
- Missing items: 0
- Unexpected items: 0

## Field-level results

| Field | Correct | Total | Accuracy |
|---|---:|---:|---:|
| admission_date | 10 | 10 | 100.0% |
| advance | 10 | 10 | 100.0% |
| balance | 10 | 10 | 100.0% |
| bill_no | 10 | 10 | 100.0% |
| discharge_date | 10 | 10 | 100.0% |
| discount | 10 | 10 | 100.0% |
| grand_total | 10 | 10 | 100.0% |
| hospital | 10 | 10 | 100.0% |
| item.amount | 54 | 54 | 100.0% |
| item.category | 54 | 54 | 100.0% |
| item.date | 54 | 54 | 100.0% |
| item.description | 54 | 54 | 100.0% |
| item.qty | 54 | 54 | 100.0% |
| item.unit_rate | 54 | 54 | 100.0% |
| subtotal | 10 | 10 | 100.0% |
| tax | 10 | 10 | 100.0% |

## Interpretation

This report measures extraction accuracy against synthetic held-out ground-truth records.

Records are paired using their original source filenames.
Extracted bill numbers are evaluated as ordinary fields.

This report does not measure C1-C8 rule accuracy.

Missing or unexpected item IDs are counted as extraction errors.
