# BillSaathi Extraction Evaluation

**Dataset:** Development only
**Matching method:** Original source filename
**Bills evaluated:** 20

## Overall results

- Correct fields: 794
- Total fields: 794
- Extraction accuracy: 100.0%
- Missing items: 0
- Unexpected items: 0

## Field-level results

| Field | Correct | Total | Accuracy |
|---|---:|---:|---:|
| admission_date | 20 | 20 | 100.0% |
| advance | 20 | 20 | 100.0% |
| balance | 20 | 20 | 100.0% |
| bill_no | 20 | 20 | 100.0% |
| discharge_date | 20 | 20 | 100.0% |
| discount | 20 | 20 | 100.0% |
| grand_total | 20 | 20 | 100.0% |
| hospital | 20 | 20 | 100.0% |
| item.amount | 99 | 99 | 100.0% |
| item.category | 99 | 99 | 100.0% |
| item.date | 99 | 99 | 100.0% |
| item.description | 99 | 99 | 100.0% |
| item.qty | 99 | 99 | 100.0% |
| item.unit_rate | 99 | 99 | 100.0% |
| subtotal | 20 | 20 | 100.0% |
| tax | 20 | 20 | 100.0% |

## Interpretation

This report measures extraction accuracy against synthetic ground-truth records.

Records are paired using their original source filenames. Extracted bill numbers are evaluated as ordinary fields.

This report does not measure C1-C8 rule accuracy.

Missing or unexpected item IDs are counted as extraction errors.
