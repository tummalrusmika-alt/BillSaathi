
from pathlib import Path

ROOT = Path(__file__).resolve().parent

KEEP_FILES = {
    "schemas.py",
    "eval/run_eval.py",
    "eval/metrics.py",
    "eval/predict_dev.py",
    "eval/predict_heldout.py",
    "eval/heldout.py",
    "eval/results.md",
    "eval/heldout_results.md",
}

KEEP_DIRS = {
    "extraction",
    "datagen",
    "data/dev",
    "data/heldout",
}

EXCLUDE_PARTS = {
    ".git", ".venv", "venv", "__pycache__",
    ".pytest_cache", ".mypy_cache", "node_modules"
}

EXCLUDE_PREFIXES = {
    "eval/heldout_predictions/",
    "eval/predictions_before_date_fix/",
    "eval/category_prompt_backup/",
}

keep = []
review = []
exclude = []

for path in ROOT.rglob("*"):
    if not path.is_file():
        continue

    rel = path.relative_to(ROOT).as_posix()

    if any(part in EXCLUDE_PARTS for part in path.parts):
        exclude.append(rel)
    elif rel == ".env" or rel.endswith(".pyc"):
        exclude.append(rel)
    elif any(rel.startswith(prefix) for prefix in EXCLUDE_PREFIXES):
        exclude.append(rel)
    elif rel in KEEP_FILES or any(
        rel.startswith(folder + "/") for folder in KEEP_DIRS
    ):
        keep.append(rel)
    else:
        review.append(rel)

for heading, files in (
    ("KEEP", keep),
    ("REVIEW BEFORE COMMIT", review),
    ("EXCLUDE", exclude),
):
    print(f"\n--- {heading} ({len(files)}) ---")
    for name in sorted(files):
        print(name)

print("\nReport complete. No files were changed.")
