"""Export or verify the committed OpenAPI snapshot (SOT §4 "OpenAPI alignment").

Usage (from backend/):
    python -m scripts.export_openapi          # write openapi.json
    python -m scripts.export_openapi --check  # exit 1 if openapi.json is stale
"""

import argparse
import json
import sys
from pathlib import Path

from app.main import app

SNAPSHOT = Path(__file__).resolve().parents[1] / "openapi.json"


def render() -> str:
    return json.dumps(app.openapi(), indent=2, sort_keys=True, ensure_ascii=False) + "\n"


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--check", action="store_true", help="fail if the snapshot is stale")
    args = parser.parse_args()

    current = render()
    if args.check:
        if not SNAPSHOT.exists() or SNAPSHOT.read_text(encoding="utf-8") != current:
            print("openapi.json is stale. Run: python -m scripts.export_openapi", file=sys.stderr)
            return 1
        print("openapi.json is up to date.")
        return 0

    SNAPSHOT.write_text(current, encoding="utf-8")
    print(f"Wrote {SNAPSHOT}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
