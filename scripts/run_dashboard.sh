#!/usr/bin/env bash
set -euo pipefail

PROJECT_ROOT="/Users/jiem/Documents/New project/Car Sales Data Anaylist"
VENV_PATH="$PROJECT_ROOT/.venv"
PORT="${1:-8510}"

if [[ ! -x "$VENV_PATH/bin/python" ]]; then
  python3 -m venv "$VENV_PATH"
  "$VENV_PATH/bin/pip" install --upgrade pip
  "$VENV_PATH/bin/pip" install streamlit plotly pandas openpyxl jinja2 pydantic python-docx
fi

"$VENV_PATH/bin/python" "$PROJECT_ROOT/scripts/build_workbench_marts.py"
exec "$VENV_PATH/bin/streamlit" run "$PROJECT_ROOT/src/ui/dashboard_app.py" \
  --server.headless false \
  --server.port "$PORT" \
  --browser.gatherUsageStats false
