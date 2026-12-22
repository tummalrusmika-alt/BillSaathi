
import json
import os
from pathlib import Path
from typing import Any

from extraction.pipeline import ExtractionPipeline


BASE_DIR = Path(__file__).resolve().parents[1]
DEV_DIR = BASE_DIR / "data" / "dev"
PREDICTIONS_DIR = BASE_DIR / "eval" / "predictions"
FAILURES_PATH = BASE_DIR / "eval" / "prediction_failures.json"


def save_json(path: Path, data: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)

    with path.open("w", encoding="utf-8") as file:
        json.dump(
            data,
            file,
            indent=2,
            ensure_ascii=False,
            default=str,
        )


def is_valid_prediction(path: Path) -> bool:
    """Check whether an existing prediction is usable."""
    if not path.exists():
        return False

    try:
        with path.open("r", encoding="utf-8") as file:
            data = json.load(file)

        return (
            isinstance(data, dict)
            and isinstance(data.get("bill"), dict)
            and data.get("sample_data") is not True
        )

    except (json.JSONDecodeError, OSError):
        return False


def main() -> None:
    pdf_files = sorted(DEV_DIR.glob("bill_*.pdf"))

    if not pdf_files:
        raise FileNotFoundError(
            f"No development PDF files found in: {DEV_DIR}"
        )

    PREDICTIONS_DIR.mkdir(parents=True, exist_ok=True)

    pipeline = ExtractionPipeline()

    failures = []
    successful = 0
    skipped = 0

    previous_cache_setting = os.environ.get("USE_CACHE")
    os.environ["USE_CACHE"] = "0"

    try:
        for pdf_path in pdf_files:

            prediction_path = (
                PREDICTIONS_DIR
                / f"{pdf_path.stem}_prediction.json"
            )

            # Preserve valid predictions from earlier runs.
            if is_valid_prediction(prediction_path):
                skipped += 1
                print(
                    f"SKIPPED: {pdf_path.name} "
                    "(valid prediction already exists)"
                )
                continue

            try:
                file_bytes = pdf_path.read_bytes()

                result = pipeline.extract(file_bytes)

                if result.get("sample_data") is True:
                    raise ValueError(
                        "Sample data returned instead of real extraction"
                    )

                if not isinstance(result.get("bill"), dict):
                    raise ValueError(
                        "Extraction result does not contain a valid bill"
                    )

                save_json(prediction_path, result)

                successful += 1
                print(f"SUCCESS: {pdf_path.name}")

            except Exception as exc:
                failure = {
                    "file": pdf_path.name,
                    "error_type": type(exc).__name__,
                    "error_code": getattr(exc, "code", None),
                    "details": getattr(exc, "details", {}),
                    "message": str(exc),
                }

                failures.append(failure)

                print(
                    f"FAILED: {pdf_path.name} "
                    f"({type(exc).__name__})"
                )
                print(
                    f"  Error code: "
                    f"{getattr(exc, 'code', None)}"
                )
                print(
                    f"  Details: "
                    f"{getattr(exc, 'details', {})}"
                )

    finally:
        # Restore the original cache setting.
        if previous_cache_setting is None:
            os.environ.pop("USE_CACHE", None)
        else:
            os.environ["USE_CACHE"] = previous_cache_setting

    # Save the latest failure report.
    save_json(FAILURES_PATH, failures)

    total_predictions = sum(
        1
        for path in PREDICTIONS_DIR.glob("*_prediction.json")
        if is_valid_prediction(path)
    )

    print("\nExtraction prediction summary")
    print(f"PDF files: {len(pdf_files)}")
    print(f"New successful: {successful}")
    print(f"Already available: {skipped}")
    print(f"Failed this run: {len(failures)}")
    print(f"Total valid predictions: {total_predictions}")
    print(f"Predictions: {PREDICTIONS_DIR}")
    print(f"Failure report: {FAILURES_PATH}")


if __name__ == "__main__":
    main()
