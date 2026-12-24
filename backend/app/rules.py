
import re
import os
from collections import defaultdict
from datetime import date
from decimal import Decimal
from rapidfuzz.fuzz import token_sort_ratio


ZERO = Decimal("0.00")
ONE = Decimal("1.00")
RULES_VERSION = "2.0"
ROOM_DAY_ALLOWANCE = int(os.getenv("ROOM_DAY_ALLOWANCE", "1"))


def inr(value):
    """Format an amount with Indian digit grouping: Rs. 1,23,456.00."""
    text = f"{money(value):.2f}"
    sign = "-" if text.startswith("-") else ""
    whole, paise = text.lstrip("-").split(".")
    if len(whole) > 3:
        head, tail = whole[:-3], whole[-3:]
        head = re.sub(r"(?<=\d)(?=(\d\d)+$)", ",", head)
        whole = f"{head},{tail}"
    return f"Rs. {sign}{whole}.{paise}"


def money(value):
    if value is None:
        return ZERO
    return Decimal(str(value))


def as_date(value):
    if value is None:
        return None
    if isinstance(value, date):
        return value
    return date.fromisoformat(str(value))


def normalized_description(value):
    value = (value or "").lower()
    value = re.sub(r"[^\w\s]", " ", value)
    return " ".join(value.split())


def make_flag(
    check,
    kind,
    severity,
    item_ids,
    review_amount,
    message,
    calculation=None,
    params=None,
):
    review_amount = money(review_amount)

    return {
        "id": "",
        "check": check,
        "kind": kind,
        "severity": severity,
        "item_ids": sorted(set(item_ids)),
        "review_amount": f"{review_amount:.2f}",
        "review_amount_display": inr(review_amount),
        "counted_amount": "0.00",
        "counted_amount_display": "Rs. 0.00",
        "related_flag_ids": [],
        "params": params or {},
        "message": message,
        "calculation": calculation or [],
    }


def room_line(item):
    category = item.get("category")
    description = normalized_description(item.get("description"))

    if category == "Room":
        return True

    if category not in (None, "Other"):
        return False

    terms = (
        "room",
        "room rent",
        "bed",
        "bed charges",
        "icu bed",
        "ward bed",
    )

    padded = f" {description} "

    return any(
        re.search(rf"\b{re.escape(term)}\b", padded)
        for term in terms
    )


def item_signature(item):
    return (
        normalized_description(item.get("description")),
        item.get("date"),
        item.get("qty"),
        item.get("unit_rate"),
        item.get("amount"),
    )


def run_audit(bill):
    """
    BillSaathi Common Reference v2 audit engine.

    Supports a validated Pydantic Bill model or a dictionary.
    Uses Decimal for all monetary calculations.
    """

    if hasattr(bill, "model_dump"):
        data = bill.model_dump(mode="python")
    else:
        data = dict(bill)

    items = data.get("items") or []
    items = [dict(item) for item in items]

    # Normalize dates and preserve the original item order.
    for item in items:
        item["date"] = as_date(item.get("date"))

    admission = as_date(data.get("admission_date"))
    discharge = as_date(data.get("discharge_date"))

    item_by_id = {item["id"]: item for item in items}

    if len(item_by_id) != len(items):
        raise ValueError("Bill item IDs must be unique")

    flags = []
    c1_ids = set()
    c1_differences = {}

    # ---------------------------------------------------------
    # C1: Quantity x unit rate differs from printed amount.
    # ---------------------------------------------------------

    for item in items:
        qty = item.get("qty")
        rate = item.get("unit_rate")
        printed_amount = item.get("amount")

        if qty is None or rate is None or printed_amount is None:
            continue

        expected = Decimal(str(qty)) * money(rate)
        actual = money(printed_amount)
        difference = abs(expected - actual)

        if difference > ONE:
            item_id = item["id"]
            c1_ids.add(item_id)
            c1_differences[item_id] = difference

            flags.append(make_flag(
                "C1",
                "calc",
                "high",
                [item_id],
                difference,
                "The quantity multiplied by the unit rate differs from the printed amount.",
                [
                    f"Quantity x unit rate = {inr(expected)}",
                    f"Printed amount = {inr(actual)}",
                    f"Difference = {inr(difference)}",
                ],
                {
                    "item": item.get("description"),
                    "qty": str(item.get("qty")),
                    "rate": inr(rate),
                    "expected": inr(expected),
                    "amount": inr(actual),
                },
            ))

    # ---------------------------------------------------------
    # C2: Printed line amounts differ from stated subtotal.
    # ---------------------------------------------------------

    subtotal = data.get("subtotal")
    c2_flag = None
    c2_residual = ZERO
    printed_line_sum = None

    if subtotal is not None and all(
        item.get("amount") is not None for item in items
    ):
        printed_line_sum = sum(
            (money(item["amount"]) for item in items),
            ZERO,
        )

        adjusted_sum = ZERO

        for item in items:
            if item["id"] in c1_ids:
                adjusted_sum += (
                    Decimal(str(item["qty"]))
                    * money(item["unit_rate"])
                )
            else:
                adjusted_sum += money(item["amount"])

        c2_residual = abs(money(subtotal) - adjusted_sum)
        raw_difference = abs(money(subtotal) - printed_line_sum)

        if raw_difference > ONE:
            c2_flag = make_flag(
                "C2",
                "calc",
                "high",
                [item["id"] for item in items],
                raw_difference,
                "The sum of the printed line amounts differs from the stated subtotal.",
                [
                    f"Printed line sum = {inr(printed_line_sum)}",
                    f"Stated subtotal = {inr(money(subtotal))}",
                    f"Adjusted residual after C1 = {inr(c2_residual)}",
                ],
                {
                    "computed": inr(printed_line_sum),
                    "stated": inr(subtotal),
                    "diff": inr(raw_difference),
                },
            )
            flags.append(c2_flag)

    # ---------------------------------------------------------
    # C3: Grand total and balance checks.
    # ---------------------------------------------------------

    c3_total_flag = None
    c3_balance_flag = None

    if (
        data.get("subtotal") is not None
        and data.get("grand_total") is not None
    ):
        discount = money(data.get("discount"))
        tax = money(data.get("tax"))

        calculated_total = (
            money(data["subtotal"]) - discount + tax
        )

        total_difference = abs(
            calculated_total - money(data["grand_total"])
        )

        if total_difference > ONE:
            consequence = False

            if c2_flag is not None and printed_line_sum is not None:
                printed_total = (
                    printed_line_sum - discount + tax
                )

                consequence = (
                    abs(
                        printed_total - money(data["grand_total"])
                    ) <= ONE
                )

            c3_total_flag = make_flag(
                "C3",
                "calc",
                "high",
                [item["id"] for item in items],
                total_difference,
                "The subtotal, discount and tax do not reconcile with the grand total.",
                [
                    f"Calculated total = {inr(calculated_total)}",
                    f"Printed grand total = {inr(money(data['grand_total']))}",
                ],
                {
                    "consequence_of_c2": consequence,
                    "expected": inr(calculated_total),
                    "stated": inr(data["grand_total"]),
                },
            )

            flags.append(c3_total_flag)

    if (
        data.get("grand_total") is not None
        and data.get("balance") is not None
    ):
        calculated_balance = (
            money(data["grand_total"]) - money(data.get("advance"))
        )

        balance_difference = abs(
            calculated_balance - money(data["balance"])
        )

        if balance_difference > ONE:
            c3_balance_flag = make_flag(
                "C3",
                "calc",
                "high",
                [],
                balance_difference,
                "The grand total minus the advance differs from the printed balance.",
                [
                    f"Calculated balance = {inr(calculated_balance)}",
                    f"Printed balance = {inr(money(data['balance']))}",
                ],
                {
                    "type": "balance",
                    "expected": inr(calculated_balance),
                    "stated": inr(data["balance"]),
                },
            )

            flags.append(c3_balance_flag)

    # ---------------------------------------------------------
    # C4: Exact duplicate entries.
    # One flag for each extra copy, compared with first entry.
    # ---------------------------------------------------------

    duplicate_groups = defaultdict(list)

    for item in items:
        duplicate_groups[item_signature(item)].append(item)

    for group in duplicate_groups.values():
        if len(group) < 2:
            continue

        first = group[0]

        for later in group[1:]:
            flags.append(make_flag(
                "C4",
                "clarify",
                "review",
                [first["id"], later["id"]],
                money(later.get("amount")),
                "These entries appear identical. Please verify whether both were intended.",
                [
                    "The later matching entry is included for review."
                ],
                {
                    "item": first.get("description"),
                    "date": str(first.get("date") or "-"),
                    "count": len(group),
                    "review_item_ids": [later["id"]],
                },
            ))

    # ---------------------------------------------------------
    # C5: Similar descriptions, same date and amount.
    # Exact duplicates are excluded.
    # ---------------------------------------------------------

    for index, first in enumerate(items):
        for later in items[index + 1:]:
            if (
                first.get("date") != later.get("date")
                or first.get("amount") is None
                or later.get("amount") is None
            ):
                continue

            if money(first["amount"]) != money(later["amount"]):
                continue

            first_description = normalized_description(
                first.get("description")
            )
            later_description = normalized_description(
                later.get("description")
            )

            if not first_description or not later_description:
                continue

            if first_description == later_description:
                continue

            if item_signature(first) == item_signature(later):
                continue

            score = token_sort_ratio(
                first_description,
                later_description,
            )

            if score >= 90:
                flags.append(make_flag(
                    "C5",
                    "clarify",
                    "review",
                    [first["id"], later["id"]],
                    money(later["amount"]),
                    "These entries have similar descriptions with the same date and amount. Please verify them.",
                    [
                        "Both entries are shown for comparison."
                    ],
                    {
                        "similarity_score": score,
                        "item_a": first.get("description"),
                        "item_b": later.get("description"),
                        "date": str(first.get("date") or "-"),
                        "amount": inr(later["amount"]),
                        "review_item_ids": [later["id"]],
                    },
                ))

    # ---------------------------------------------------------
    # C6: Same description and date, but different entries.
    # First entry is only the comparison baseline.
    # ---------------------------------------------------------

    description_groups = defaultdict(list)

    for item in items:
        key = (
            normalized_description(item.get("description")),
            item.get("date"),
        )

        if key[0]:
            description_groups[key].append(item)

    for group in description_groups.values():
        if len(group) < 2:
            continue

        signatures = {
            (
                item.get("qty"),
                item.get("unit_rate"),
                item.get("amount"),
            )
            for item in group
        }

        # If all entries are identical, C4 handles them.
        if len(signatures) == 1:
            continue

        later_items = group[1:]

        flags.append(make_flag(
            "C6",
            "clarify",
            "review",
            [item["id"] for item in group],
            sum((money(item.get("amount")) for item in later_items), ZERO),
            "This description and date appear more than once with different values. Please verify the entries.",
            [
                "The first entry is used as a comparison baseline only."
            ],
            {
                "item": group[0].get("description"),
                "date": str(group[0].get("date") or "-"),
                "count": len(group),
                "review_item_ids": [item["id"] for item in later_items],
            },
        ))

    # ---------------------------------------------------------
    # C7: Item date outside the admission/discharge period.
    # ---------------------------------------------------------

    if admission is not None and discharge is not None:
        for item in items:
            item_date = item.get("date")

            if item_date is None:
                continue

            if item_date < admission or item_date > discharge:
                flags.append(make_flag(
                    "C7",
                    "clarify",
                    "review",
                    [item["id"]],
                    money(item.get("amount")),
                    "This item date is outside the recorded admission and discharge dates. Please verify it.",
                    params={
                        "item": item.get("description"),
                        "date": str(item_date),
                        "admission": str(admission),
                        "discharge": str(discharge),
                        "review_item_ids": [item["id"]],
                    },
                ))

    # ---------------------------------------------------------
    # C8: Room-day quantity exceeds stay duration + allowance.
    # ---------------------------------------------------------

    c8_flag = None

    if admission is not None and discharge is not None:
        room_items = [
            item for item in items if room_line(item)
        ]

        if room_items:
            nights = (discharge - admission).days

            if nights >= 0:
                total_qty = sum(
                    (
                        Decimal(str(item["qty"]))
                        for item in room_items
                        if item.get("qty") is not None
                    ),
                    ZERO,
                )

                rates = [
                    money(item["unit_rate"])
                    for item in room_items
                    if item.get("unit_rate") is not None
                ]

                allowed_days = Decimal(
                    nights + ROOM_DAY_ALLOWANCE
                )

                if rates and total_qty > allowed_days:
                    excess_days = total_qty - allowed_days
                    review_amount = excess_days * min(rates)

                    c8_flag = make_flag(
                        "C8",
                        "clarify",
                        "review",
                        [item["id"] for item in room_items],
                        review_amount,
                        "The total room or bed quantity is above the stay duration plus the default allowance. Room-day counting differs between hospitals; please verify.",
                        [
                            f"Stay nights = {nights}",
                            f"Default allowance = {ROOM_DAY_ALLOWANCE}",
                            f"Room or bed quantity = {total_qty}",
                            f"Amount to review = {inr(review_amount)}",
                        ],
                        {
                            "room_day_allowance": ROOM_DAY_ALLOWANCE,
                            "item": ", ".join(dict.fromkeys(
                                item.get("description") for item in room_items
                            )),
                            "billed": str(total_qty),
                            "nights": nights,
                        },
                    )

                    flags.append(c8_flag)

    # ---------------------------------------------------------
    # Stable ordering and deterministic flag IDs.
    # ---------------------------------------------------------

    check_order = {
        f"C{number}": number
        for number in range(1, 9)
    }

    item_order = {
        item["id"]: index
        for index, item in enumerate(items)
    }

    flags.sort(
        key=lambda flag: (
            check_order[flag["check"]],
            tuple(
                item_order[item_id]
                for item_id in flag["item_ids"]
            ),
        )
    )

    for index, flag in enumerate(flags, start=1):
        flag["id"] = f"f{index}"

    # ---------------------------------------------------------
    # Related flag links.
    # Link shared items and the specified C1/C2/C3 cascade.
    # ---------------------------------------------------------

    for first in flags:
        related = set()

        for second in flags:
            if first["id"] == second["id"]:
                continue

            shared_items = (
                set(first["item_ids"]) & set(second["item_ids"])
            )

            if shared_items:
                related.add(second["id"])

        if first["check"] == "C1":
            if c2_flag is not None:
                if set(first["item_ids"]) & set(c2_flag["item_ids"]):
                    related.add(c2_flag["id"])

        if first["check"] == "C2" and c3_total_flag is not None:
            related.add(c3_total_flag["id"])

        if first["check"] == "C3" and first is c3_total_flag:
            if c2_flag is not None:
                related.add(c2_flag["id"])

        first["related_flag_ids"] = sorted(
            related,
            key=lambda flag_id: int(flag_id[1:]),
        )

    # ---------------------------------------------------------
    # Calculation upper bound.
    # C1 + C2 residual + unexplained C3 total + C3 balance.
    # ---------------------------------------------------------

    calc_total = sum(c1_differences.values(), ZERO)

    if c2_flag is not None and c2_residual > ONE:
        calc_total += c2_residual
        c2_flag["counted_amount"] = f"{c2_residual:.2f}"

    if c3_total_flag is not None:
        consequence = c3_total_flag["params"].get(
            "consequence_of_c2",
            False,
        )

        if not consequence:
            value = money(c3_total_flag["review_amount"])
            calc_total += value
            c3_total_flag["counted_amount"] = f"{value:.2f}"

    if c3_balance_flag is not None:
        value = money(c3_balance_flag["review_amount"])
        calc_total += value
        c3_balance_flag["counted_amount"] = f"{value:.2f}"

    for flag in flags:
        if flag["check"] == "C1":
            flag["counted_amount"] = flag["review_amount"]

    # ---------------------------------------------------------
    # Clarification upper bound.
    # Count each item once, using the largest applicable value.
    # C1 items are excluded.
    # C8 is allocated latest-first after other checks.
    # ---------------------------------------------------------

    candidates = defaultdict(list)

    for flag in flags:
        if flag["kind"] != "clarify":
            continue

        if flag["check"] == "C8":
            continue

        for item_id in flag["params"].get("review_item_ids", []):
            if item_id in c1_ids:
                continue

            candidates[item_id].append(
                (flag, money(item_by_id[item_id].get("amount")))
            )

    counted_by_flag = defaultdict(lambda: ZERO)

    # First attribute the largest non-C8 amount per item.
    for item_id, item_candidates in candidates.items():
        highest = max(value for _, value in item_candidates)

        winners = [
            flag
            for flag, value in item_candidates
            if value == highest
        ]

        winner = min(
            winners,
            key=lambda flag: int(flag["id"][1:]),
        )

        counted_by_flag[winner["id"]] += highest

    # Allocate C8 only from the remaining uncounted line amounts.
    if c8_flag is not None:
        remaining = money(c8_flag["review_amount"])

        room_items = sorted(
            [
                item_by_id[item_id]
                for item_id in c8_flag["item_ids"]
                if item_id in item_by_id
            ],
            key=lambda item: (
                item.get("date") or date.min,
                item_order[item["id"]],
            ),
            reverse=True,
        )

        for item in room_items:
            if remaining <= ZERO:
                break

            item_id = item["id"]

            if item_id in c1_ids:
                continue

            line_amount = money(item.get("amount"))

            already_counted = max(
                (
                    value
                    for _, value in candidates.get(item_id, [])
                ),
                default=ZERO,
            )

            available = max(
                ZERO,
                line_amount - already_counted,
            )

            contribution = min(remaining, available)

            if contribution > ZERO:
                counted_by_flag[c8_flag["id"]] += contribution
                remaining -= contribution

    # Assign counted amounts and calculate the final clarification total.
    clarify_total = ZERO

    for flag in flags:
        if flag["kind"] == "clarify":
            counted = counted_by_flag[flag["id"]]
            flag["counted_amount"] = f"{counted:.2f}"
            flag["counted_amount_display"] = (
                inr(counted)
            )
            clarify_total += counted

    # Update calculation display values consistently.
    for flag in flags:
        counted = money(flag["counted_amount"])
        flag["counted_amount_display"] = (
            inr(counted)
        )

    return {
        "rules_version": RULES_VERSION,
        "summary": {
            "items_checked": len(items),
            "flag_count": len(flags),
            "calc_total": f"{calc_total:.2f}",
            "clarify_total": f"{clarify_total:.2f}",
        },
        "flags": flags,
    }