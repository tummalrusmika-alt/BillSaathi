
import json
import os
from pathlib import Path
from typing import Any


CACHE_DIR = Path(__file__).parent / "cache"


class CacheManager:

    def __init__(self, cache_dir: Path = CACHE_DIR):
        self.cache_dir = Path(cache_dir)
        self.cache_dir.mkdir(parents=True, exist_ok=True)

    def save(self, cache_name: str, data: dict[str, Any]) -> None:
        if not cache_name.endswith(".json"):
            cache_name += ".json"

        path = self.cache_dir / cache_name

        with path.open("w", encoding="utf-8") as file:
            json.dump(data, file, indent=2, ensure_ascii=False)

    def load(self, cache_name: str) -> dict[str, Any] | None:
        if not cache_name.endswith(".json"):
            cache_name += ".json"

        path = self.cache_dir / cache_name

        if not path.exists():
            return None

        with path.open("r", encoding="utf-8") as file:
            return json.load(file)

    def get_demo_result(self) -> dict[str, Any] | None:
        return self.load("demo_extraction.json")

    @staticmethod
    def cache_enabled() -> bool:
        return os.getenv("USE_CACHE", "0").strip() == "1"
