#!/usr/bin/env python3
"""Read-only repository auditor for the BlockAnthropic agent skill.

Inspects a target directory to detect:
- Git contributor count & chain-of-title risk before relicensing
- Existing LICENSE classification (MIT, Apache, GPL, AGPL, MITNC, missing)
- Package ecosystems (npm, Cargo, Python, Go, Docker, Hugging Face)
- Web/edge configs (Nginx, Caddy, Apache, Cloudflare) & MCP server indicators
- Existing protections (robots.txt, tdmrep.json, CONTRIBUTING.md)
- Friendly consumer-tier telemetry advisory if .claude/ or CLAUDE.md is present
  (never flags or bans independent users' tool choices!)
"""

from __future__ import annotations

import json
import pathlib
import subprocess
import sys


def run_git(repo: pathlib.Path, args: list[str]) -> str | None:
    try:
        proc = subprocess.run(
            ["git", "-C", str(repo), *args],
            capture_output=True,
            text=True,
            timeout=10,
            check=False,
        )
        return proc.stdout.strip() if proc.returncode == 0 else None
    except (OSError, subprocess.SubprocessError):
        return None


def classify_license(repo: pathlib.Path) -> dict:
    for name in ("LICENSE", "LICENSE.md", "LICENSE.txt", "COPYING"):
        p = repo / name
        if p.is_file():
            text = p.read_text(encoding="utf-8", errors="ignore")
            low = text.lower()
            kind = "custom/unknown"
            if "licenseref-mitnc-1.0" in low or "mit + no claude" in low:
                kind = "MITNC-1.0"
            elif "gnu affero general public license" in low:
                kind = "AGPL-3.0"
            elif "apache license" in low and "version 2.0" in low:
                kind = "Apache-2.0"
            elif "gnu general public license" in low:
                kind = "GPL"
            elif "mit license" in low or "permission is hereby granted, free of charge" in low:
                kind = "MIT"
            elif "bsd" in low:
                kind = "BSD"
            return {"file": name, "detected": kind}
    return {"file": None, "detected": "NONE"}


def detect_contributors(repo: pathlib.Path) -> dict:
    out = run_git(repo, ["shortlog", "-sne", "--all"])
    if out is None:
        return {"is_git": False, "contributor_count": 0, "multi_contributor_risk": False, "top_contributors": []}
    lines = [ln.strip() for ln in out.splitlines() if ln.strip()]
    return {
        "is_git": True,
        "contributor_count": len(lines),
        "multi_contributor_risk": len(lines) > 1,
        "top_contributors": lines[:10],
    }


def scan_repo(repo: pathlib.Path) -> dict:
    ecosystems = []
    if (repo / "package.json").is_file():
        ecosystems.append("npm")
    if (repo / "Cargo.toml").is_file():
        ecosystems.append("cargo")
    if (repo / "pyproject.toml").is_file() or (repo / "setup.py").is_file():
        ecosystems.append("python")
    if (repo / "go.mod").is_file():
        ecosystems.append("go")
    if (repo / "Dockerfile").is_file():
        ecosystems.append("docker")
    readme = repo / "README.md"
    if readme.is_file():
        rtxt = readme.read_text(encoding="utf-8", errors="ignore")
        if rtxt.startswith("---\n") and ("license:" in rtxt[:800] or "datasets:" in rtxt[:800]):
            ecosystems.append("huggingface")

    web_configs = []
    if any(repo.glob("*nginx*.conf")) or (repo / "nginx.conf").is_file():
        web_configs.append("nginx")
    if (repo / "Caddyfile").is_file():
        web_configs.append("caddy")
    if (repo / ".htaccess").is_file():
        web_configs.append("apache")
    if (repo / "wrangler.toml").is_file() or (repo / "wrangler.jsonc").is_file() or (repo / "wrangler.json").is_file():
        web_configs.append("cloudflare")

    mcp_detected = False
    for candidate in ("package.json", "pyproject.toml", "Cargo.toml"):
        cp = repo / candidate
        if cp.is_file():
            txt = cp.read_text(encoding="utf-8", errors="ignore").lower()
            if "modelcontextprotocol" in txt or "fastmcp" in txt or "mcp-sdk" in txt:
                mcp_detected = True

    protections = {
        "robots_txt": any((repo / p).is_file() for p in ("robots.txt", "public/robots.txt", "docs/robots.txt", "static/robots.txt")),
        "tdmrep_json": any((repo / p).is_file() for p in (".well-known/tdmrep.json", "public/.well-known/tdmrep.json", "docs/.well-known/tdmrep.json")),
        "contributing_md": (repo / "CONTRIBUTING.md").is_file(),
    }

    claude_tool_files = []
    if (repo / "CLAUDE.md").exists():
        claude_tool_files.append("CLAUDE.md")
    if (repo / ".claude").exists():
        claude_tool_files.append(".claude/")

    license_info = classify_license(repo)
    contrib = detect_contributors(repo)

    warnings = []
    advisories = []
    if contrib["multi_contributor_risk"] and license_info["detected"] not in ("MITNC-1.0", "AGPL-3.0", "NONE"):
        warnings.append(
            f"Multi-contributor repo ({contrib['contributor_count']} authors) currently under {license_info['detected']}. "
            "Do NOT claim to relicense past third-party commits without written consent; apply new license only to new releases or obtain contributor sign-off."
        )
    if claude_tool_files:
        advisories.append(
            f"Detected developer tool files ({', '.join(claude_tool_files)}). Independent users remain 100% free to use Claude tools under MITNC-1.0 § 2(c); "
            "just add a friendly note in CONTRIBUTING.md reminding consumer-tier users to keep 'Help improve Claude' toggled OFF."
        )

    recommended_profiles = ["github-repo"]
    if web_configs or protections["robots_txt"] or (repo / "docs").is_dir() or (repo / "public").is_dir():
        recommended_profiles.append("self-hosted")
    if mcp_detected:
        recommended_profiles.append("mcp-tooling")
    if "huggingface" in ecosystems:
        recommended_profiles.append("research-dataset")

    return {
        "target": str(repo.resolve()),
        "license": license_info,
        "git": contrib,
        "ecosystems": ecosystems,
        "web_configs": web_configs,
        "mcp_detected": mcp_detected,
        "existing_protections": protections,
        "claude_tool_files": claude_tool_files,
        "recommended_profiles": recommended_profiles,
        "warnings": warnings,
        "advisories": advisories,
    }


def main() -> int:
    target = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else ".")
    if not target.exists():
        print(json.dumps({"error": f"Path does not exist: {target}"}), file=sys.stderr)
        return 1
    print(json.dumps(scan_repo(target), indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
