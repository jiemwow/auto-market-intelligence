#!/usr/bin/env python3
"""Build UI-focused marts for the analysis workbench."""

from __future__ import annotations

import json
import sys
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from src.ui.dashboard_data import write_workbench_marts


def main() -> None:
    summary = write_workbench_marts()
    print(json.dumps(summary, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
