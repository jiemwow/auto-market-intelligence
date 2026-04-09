#!/usr/bin/env python3
"""Basic HTTP-level checks for candidate data sources."""

from __future__ import annotations

import json
from pathlib import Path

import requests
from bs4 import BeautifulSoup


ROOT = Path(__file__).resolve().parents[1]
CONFIG_PATH = ROOT / "config" / "candidate_sources.json"


def inspect_url(url: str) -> dict:
    result = {
        "status_code": None,
        "final_url": None,
        "content_type": None,
        "length": None,
        "table_count": None,
        "tr_count": None,
        "title": None,
        "flags": [],
        "error": None,
    }
    try:
        resp = requests.get(url, timeout=30, headers={"User-Agent": "Mozilla/5.0"})
        html = resp.text
        soup = BeautifulSoup(html, "html.parser")
        result["status_code"] = resp.status_code
        result["final_url"] = resp.url
        result["content_type"] = resp.headers.get("content-type")
        result["length"] = len(html)
        result["table_count"] = html.lower().count("<table")
        result["tr_count"] = html.lower().count("<tr")
        result["title"] = soup.title.get_text(" ", strip=True) if soup.title else None
        for keyword in ("登录", "注册", "销量", "车型", "Model Y", "比亚迪", "会员", "付费"):
            if keyword in html:
                result["flags"].append(keyword)
    except Exception as exc:  # pragma: no cover - network behavior
        result["error"] = str(exc)
    return result


def main() -> None:
    sources = json.loads(CONFIG_PATH.read_text())
    results = []
    for source in sources:
        entry = {
            "source_id": source["source_id"],
            "name": source["name"],
            "url": source["url"],
            "parser_status": source["parser_status"],
            "inspection": inspect_url(source["url"]),
        }
        results.append(entry)
    print(json.dumps(results, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
