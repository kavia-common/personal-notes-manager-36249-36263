"""
Utility to generate and persist OpenAPI spec to interfaces/openapi.json.

Run:
    python -m src.api.generate_openapi
"""
import json
from pathlib import Path

from .main import app


def main() -> None:
    interfaces_dir = Path(__file__).resolve().parents[2] / "interfaces"
    interfaces_dir.mkdir(parents=True, exist_ok=True)
    out_path = interfaces_dir / "openapi.json"
    with out_path.open("w", encoding="utf-8") as f:
        json.dump(app.openapi(), f, indent=2)
    print(f"Wrote OpenAPI to {out_path}")


if __name__ == "__main__":
    main()
