"""Art style preset loader & registry (`styles/*.yaml`)."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import yaml

REPO_ROOT = Path(__file__).resolve().parent.parent
STYLES_DIR = REPO_ROOT / "styles"


def list_styles(styles_dir: Path | None = None) -> list[str]:
    root = styles_dir or STYLES_DIR
    if not root.exists():
        return []
    return sorted(p.stem for p in root.glob("*.yaml"))


def load_style(style_id: str, styles_dir: Path | None = None) -> dict[str, Any]:
    root = styles_dir or STYLES_DIR
    p = root / f"{style_id}.yaml"
    if not p.exists():
        avail = ", ".join(list_styles(root)) or "(none)"
        raise FileNotFoundError(f"Style '{style_id}' not found at {p}. Available styles: {avail}")
    data = yaml.safe_load(p.read_text(encoding="utf-8"))
    for req_key in ("id", "name", "prompts", "captions"):
        if req_key not in data:
            raise ValueError(f"Style '{style_id}' missing required key '{req_key}'")
    return data
