#!/usr/bin/env python3
"""Refresh verified Anthropic crawler CIDRs in both docs/data/bots.json and skills/blockanthropic/references/bots.json."""

from __future__ import annotations

import ipaddress
import json
import os
import pathlib
import sys
import tempfile
import urllib.request

SOURCE_URL = "https://claude.com/crawling/bots.json"
ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT_PATHS = [
    ROOT / "docs" / "data" / "bots.json",
    ROOT / "skills" / "blockanthropic" / "references" / "bots.json",
]


def validate_payload(data: dict) -> dict:
    if not isinstance(data, dict):
        raise ValueError("Expected JSON object from bots.json")
    prefixes = data.get("prefixes")
    if not isinstance(prefixes, list) or not prefixes:
        raise ValueError("Expected non-empty 'prefixes' list")
    cleaned = []
    for item in prefixes:
        if not isinstance(item, dict):
            raise ValueError(f"Invalid prefix entry: {item!r}")
        for key in ("ipv4Prefix", "ipv6Prefix"):
            if key in item:
                net = ipaddress.ip_network(item[key], strict=False)
                cleaned.append({key: str(net)})
    if not cleaned:
        raise ValueError("No valid IPv4/IPv6 prefixes found")
    return {
        "creationTime": str(data.get("creationTime", "")),
        "prefixes": cleaned,
    }


def atomic_write_json(path: pathlib.Path, payload: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp_name = tempfile.mkstemp(dir=path.parent, prefix=".bots.", suffix=".tmp")
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            json.dump(payload, f, indent=2)
            f.write("\n")
        os.chmod(tmp_name, 0o644)
        os.replace(tmp_name, path)
    except Exception:
        if os.path.exists(tmp_name):
            os.unlink(tmp_name)
        raise


def main() -> int:
    req = urllib.request.Request(SOURCE_URL, headers={"User-Agent": "BlockAnthropic/sync"})
    with urllib.request.urlopen(req, timeout=15) as resp:
        raw = json.loads(resp.read().decode("utf-8"))
    validated = validate_payload(raw)
    for out_path in OUT_PATHS:
        atomic_write_json(out_path, validated)
        print(f"Synced {len(validated['prefixes'])} prefixes ({validated['creationTime']}) -> {out_path}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
