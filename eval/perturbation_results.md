# Misread simulation (no confirm step)

One number is changed per case, on synthetic truth bills.

## dev: 20 bills, 1793 simulated misreads

| Field misread | Cases | Raised a wrong flag | Hid a real flag | No visible change |
|---|---:|---:|---:|---:|
| qty | 277 | 264 (95%) | 15 (5%) | 1 (0%) |
| unit_rate | 507 | 482 (95%) | 19 (4%) | 11 (2%) |
| amount | 510 | 489 (96%) | 35 (7%) | 0 (0%) |
| subtotal | 119 | 107 (90%) | 1 (1%) | 4 (3%) |
| discount | 20 | 18 (90%) | 0 (0%) | 0 (0%) |
| tax | 20 | 18 (90%) | 0 (0%) | 0 (0%) |
| grand_total | 119 | 119 (100%) | 0 (0%) | 0 (0%) |
| advance | 120 | 120 (100%) | 0 (0%) | 0 (0%) |
| balance | 101 | 101 (100%) | 0 (0%) | 0 (0%) |
| **All** | 1793 | 1718 (96%) | 70 (4%) | 16 (1%) |

## heldout: 10 bills, 963 simulated misreads

| Field misread | Cases | Raised a wrong flag | Hid a real flag | No visible change |
|---|---:|---:|---:|---:|
| qty | 155 | 149 (96%) | 19 (12%) | 3 (2%) |
| unit_rate | 277 | 272 (98%) | 30 (11%) | 3 (1%) |
| amount | 282 | 277 (98%) | 38 (13%) | 0 (0%) |
| subtotal | 57 | 52 (91%) | 0 (0%) | 0 (0%) |
| discount | 10 | 9 (90%) | 0 (0%) | 0 (0%) |
| tax | 10 | 9 (90%) | 0 (0%) | 0 (0%) |
| grand_total | 58 | 58 (100%) | 0 (0%) | 0 (0%) |
| advance | 60 | 60 (100%) | 0 (0%) | 0 (0%) |
| balance | 54 | 54 (100%) | 0 (0%) | 0 (0%) |
| **All** | 963 | 940 (98%) | 87 (9%) | 6 (1%) |

Limits: this is a simulation. It does not measure how often the AI misreads,
or how many misreads a patient notices on the review screen.
