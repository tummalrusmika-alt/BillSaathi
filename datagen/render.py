
from pathlib import Path
from typing import Any
import random

import pymupdf
from PIL import Image, ImageFilter, ImageEnhance


PAGE_WIDTH = 595
PAGE_HEIGHT = 842


def render_bill_pdf(
    bill: dict[str, Any],
    output_path: str | Path,
) -> Path:
    """Render a fictional synthetic bill as a PDF."""

    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)

    document = pymupdf.open()
    layout = bill.get("_layout", "L1")
    items = bill.get("items", [])

    def add_page(title: str):
        page = document.new_page(
            width=PAGE_WIDTH,
            height=PAGE_HEIGHT,
        )
        page.insert_text(
            (40, 45),
            title,
            fontsize=16,
            fontname="hebo",
        )
        page.insert_text(
            (40, 65),
            "SYNTHETIC SAMPLE - NOT A REAL HOSPITAL BILL",
            fontsize=8,
        )
        return page

    def add_item_header(page, y: int):
        columns = [
            (40, "ID"),
            (65, "Date"),
            (135, "Description"),
            (340, "Qty"),
            (385, "Rate"),
            (475, "Amount"),
        ]

        for x, label in columns:
            page.insert_text(
                (x, y),
                label,
                fontsize=8,
                fontname="hebo",
            )

    def add_item_row(page, item: dict, y: int):
        date_text = item.get("date") or "-"

        columns = [
            (40, str(item.get("id") or "-")),
            (65, str(date_text)),
            (135, str(item.get("description") or "-")[:30]),
            (340, str(item.get("qty") if item.get("qty") is not None else "-")),
            (385, str(item.get("unit_rate") or "-")),
            (475, str(item.get("amount") or "-")),
        ]

        for x, value in columns:
            page.insert_text(
                (x, y),
                value,
                fontsize=8,
            )

    if layout == "L3":
        page = add_page(bill.get("hospital") or "Demo Hospital")
        page.insert_text(
            (40, 100),
            "PATIENT BILL - SUMMARY",
            fontsize=12,
        )
        page.insert_text(
            (40, 125),
            f"Bill Number: {bill.get('bill_no', '')}",
        )
        page.insert_text(
            (40, 145),
            f"Admission: {bill.get('admission_date') or '-'}",
        )
        page.insert_text(
            (40, 165),
            f"Discharge: {bill.get('discharge_date') or '-'}",
        )

        page = add_page("DEPARTMENT-WISE ITEM DETAILS")
        y = 105
        add_item_header(page, y)
        y += 22

        for item in items:
            if y > PAGE_HEIGHT - 70:
                page = add_page("CONTINUED ITEM DETAILS")
                y = 105
                add_item_header(page, y)
                y += 22

            add_item_row(page, item, y)
            y += 24

        page = add_page("BILL TOTALS")
        y = 110

    else:
        page = add_page(bill.get("hospital") or "Demo Hospital")
        y = 100

        page.insert_text(
            (40, y),
            f"Bill Number: {bill.get('bill_no', '')}",
        )
        y += 25

        page.insert_text(
            (40, y),
            f"Admission: {bill.get('admission_date') or '-'}",
        )
        y += 20

        page.insert_text(
            (40, y),
            f"Discharge: {bill.get('discharge_date') or '-'}",
        )
        y += 35

        page.insert_text(
            (40, y),
            "ITEM DETAILS",
            fontsize=12,
            fontname="hebo",
        )
        y += 25

        add_item_header(page, y)
        y += 22

        for item in items:
            if y > PAGE_HEIGHT - 170:
                page = add_page("CONTINUED ITEM DETAILS")
                y = 105
                add_item_header(page, y)
                y += 22

            add_item_row(page, item, y)
            y += 25

        page = add_page("BILL TOTALS")
        y = 110

    for label in (
        "subtotal",
        "discount",
        "tax",
        "grand_total",
        "advance",
        "balance",
    ):
        page.insert_text(
            (40, y),
            f"{label.replace('_', ' ').title()}: Rs. {bill.get(label) or '-'}",
            fontsize=10,
        )
        y += 25

    document.save(output_path)
    document.close()

    return output_path


def create_photo_variants(
    pdf_path: str | Path,
    output_prefix: str | Path,
    seed: int = 42,
) -> tuple[Path, Path]:
    """Create good and poor JPEG photos from a rendered PDF."""

    pdf_path = Path(pdf_path)
    output_prefix = Path(output_prefix)
    output_prefix.parent.mkdir(parents=True, exist_ok=True)

    document = pymupdf.open(pdf_path)
    page = document[0]

    pixmap = page.get_pixmap(
        matrix=pymupdf.Matrix(2, 2),
        alpha=False,
    )

    image = Image.frombytes(
        "RGB",
        (pixmap.width, pixmap.height),
        pixmap.samples,
    )
    document.close()

    good_path = output_prefix.with_name(
        output_prefix.name + "_photo_good.jpg"
    )
    poor_path = output_prefix.with_name(
        output_prefix.name + "_photo_poor.jpg"
    )

    image.save(good_path, "JPEG", quality=92)

    rng = random.Random(seed)

    poor = image.filter(
        ImageFilter.GaussianBlur(radius=1.2)
    )
    poor = ImageEnhance.Contrast(poor).enhance(0.85)

    angle = rng.uniform(-3.0, 3.0)

    poor = poor.rotate(
        angle,
        resample=Image.Resampling.BICUBIC,
        expand=False,
        fillcolor="white",
    )

    poor.save(
        poor_path,
        "JPEG",
        quality=rng.randint(40, 60),
    )

    return good_path, poor_path


def render_dataset() -> None:
    base_dir = Path(__file__).resolve().parents[1]

    for folder_name in ("dev", "heldout"):
        folder = base_dir / "data" / folder_name

        for truth_path in sorted(
            folder.glob("bill_*_truth.json")
        ):
            import json

            record = json.loads(
                truth_path.read_text(encoding="utf-8")
            )

            bill = record["bill"]

            number = int(bill["bill_no"][1:])
            bill["_layout"] = (
                "L1",
                "L2",
                "L3",
            )[(number - 1) // 10]

            pdf_path = folder / f"bill_{number:03d}.pdf"

            render_bill_pdf(
                bill,
                pdf_path,
            )

            create_photo_variants(
                pdf_path,
                folder / f"bill_{number:03d}",
                seed=number,
            )

    print(
        "Rendered PDF, good photo and poor photo for each bill."
    )


if __name__ == "__main__":
    render_dataset()
