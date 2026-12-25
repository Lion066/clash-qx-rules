#!/usr/bin/env python3
"""Fetch MetaCubeX/meta-rules-dat geosite YAML files and convert to Quantumult X .list files."""

from __future__ import annotations

import pathlib
import sys
import time
import urllib.error
import urllib.request
from datetime import datetime, timezone

BASE_URLS = (
    "https://raw.githubusercontent.com/MetaCubeX/meta-rules-dat/meta/geo/geosite",
    "https://cdn.jsdelivr.net/gh/MetaCubeX/meta-rules-dat@meta/geo/geosite",
)
OUT_DIR = pathlib.Path(__file__).resolve().parent.parent / "quantumultx"

# output_name -> MetaCubeX geosite basename (without .yaml)
RULES: dict[str, str] = {
    "OpenAI": "openai",
    "Claude": "anthropic",
    "Copilot": "github-copilot",
    "Gemini": "google-gemini",
    "Perplexity": "perplexity",
    "MetaAI": "meta-ai",
    "PayPal": "paypal",
    "Notion": "notion",
    "Spotify": "spotify",
    "Facebook": "facebook",
    "Instagram": "instagram",
    "Threads": "threads",
    "TikTok": "tiktok",
    "Apple": "apple",
    "Amazon": "amazon",
    "Microsoft": "microsoft",
    "GlobalMedia": "category-media",
    "Global": "geolocation-!cn",
    "ChinaMax": "cn",
}


def fetch_text(url: str, retries: int = 3) -> str:
    last_exc: Exception | None = None
    for attempt in range(1, retries + 1):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "clash-qx-rules/1.0"})
            with urllib.request.urlopen(req, timeout=30) as resp:
                return resp.read().decode("utf-8")
        except urllib.error.HTTPError as exc:
            last_exc = exc
            if exc.code not in (429, 500, 502, 503, 504) or attempt == retries:
                break
        except (urllib.error.URLError, TimeoutError, OSError) as exc:
            last_exc = exc
            if attempt == retries:
                break
        time.sleep(2**attempt)
    assert last_exc is not None
    raise last_exc


def fetch_rule_yaml(source_name: str) -> str:
    errors: list[str] = []
    for base_url in BASE_URLS:
        url = f"{base_url}/{source_name}.yaml"
        try:
            return fetch_text(url)
        except Exception as exc:
            errors.append(f"{url} -> {exc}")
    raise RuntimeError("; ".join(errors))


def convert_payload_to_qx(yaml_text: str) -> tuple[list[str], int]:
    """Parse minimal MetaCubeX geosite YAML payload list without external dependencies."""
    in_payload = False
    qx_lines: list[str] = []
    skipped = 0
    seen: set[str] = set()

    for raw in yaml_text.splitlines():
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        if line == "payload:":
            in_payload = True
            continue
        if not in_payload or not line.startswith("-"):
            continue

        item = line[1:].strip().strip("'\"")
        if not item:
            continue

        if item.startswith("+."):
            out = f"HOST-SUFFIX,{item[2:]}"
        elif item.startswith("."):
            out = f"HOST-SUFFIX,{item[1:]}"
        elif item.startswith("full:"):
            out = f"HOST,{item[5:]}"
        elif item.startswith("DOMAIN-SUFFIX,"):
            out = f"HOST-SUFFIX,{item.split(',', 1)[1]}"
        elif item.startswith("DOMAIN,"):
            out = f"HOST,{item.split(',', 1)[1]}"
        elif item.startswith("DOMAIN-KEYWORD,"):
            out = f"HOST-KEYWORD,{item.split(',', 1)[1]}"
        elif "*" in item or item.startswith("regexp:") or item.startswith("KEYWORD,"):
            skipped += 1
            continue
        else:
            out = f"HOST,{item}"

        if out not in seen:
            seen.add(out)
            qx_lines.append(out)

    return qx_lines, skipped


def main() -> int:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    updated_at = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    has_error = False

    for out_name, source_name in RULES.items():
        try:
            raw_yaml = fetch_rule_yaml(source_name)
        except Exception as exc:
            print(f"[ERROR] {out_name}: {exc}", file=sys.stderr)
            has_error = True
            continue
        time.sleep(0.2)

        rules, skipped = convert_payload_to_qx(raw_yaml)
        if not rules:
            print(f"[ERROR] {out_name} produced 0 rules", file=sys.stderr)
            has_error = True
            continue

        header = [
            f"# {out_name} (Quantumult X)",
            f"# Source: MetaCubeX/meta-rules-dat (meta) -> geo/geosite/{source_name}.yaml",
            f"# Updated: {updated_at}",
            f"# Rules: {len(rules)} (skipped: {skipped})",
            "",
        ]
        target = OUT_DIR / f"{out_name}.list"
        target.write_text("\n".join(header + rules) + "\n", encoding="utf-8", newline="\n")
        print(f"[OK] {out_name:12s} <- {source_name:16s} : {len(rules):6d} rules (skipped {skipped})")

    return 1 if has_error else 0


if __name__ == "__main__":
    raise SystemExit(main())
