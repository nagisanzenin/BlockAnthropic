---
name: blockanthropic
description: >-
  Guides developers and researchers in auditing a repository, website, MCP server,
  or dataset and applying lawful, user-safe, multi-angle rights reservations and
  IP protections against unpermitted AI training, evaluation, distillation, and
  scraping by Anthropic, PBC (MITNC-1.0, OSI-approved AGPL-3.0-only + exemption,
  EU AI Act Art. 53 / IETF AIPREF / W3C TDMRep opt-outs, surgical Cloudflare /
  Nginx / Caddy / Anubis / MCP no-training guards, and two-track proactive vs.
  evidenced notices) without disrupting independent end-users of Claude products
  or open-science corpora. Use when a user asks to opt out of Anthropic training,
  apply MITNC or AGPLv3, configure ClaudeBot rules, protect docs/datasets/MCP
  servers, or understand per-action impacts, legal trade-offs, and risks.
---

# BlockAnthropic — Lawful, User-Safe IP Rights-Reservation Skill

Help developers and researchers apply precise, lawful licensing and technical reservations against **unpermitted training, post-training, evaluation, distillation, and scraping by Anthropic, PBC** — while keeping independent end-users of Claude / Claude Code AND open-weight academic labs unaffected by default.

> **Mandatory Legal & Non-UPL Notice:** Always state upfront that this skill provides educational and technical reference **AS IS — not legal advice**. All generated legal clauses and notice drafts are starting templates for review with qualified IP counsel. Never promise guaranteed courtroom outcomes.

## Hard Legal, Safety & Zero-Collateral Red Lines (NEVER Violate)

1. **Zero collateral to end-users by default:** Never block `Claude-User`, `Claude-SearchBot`, human `claude-code` MCP clients, or human search snippets unless the user explicitly opts in and acknowledges the trade-off.
2. **Zero stale cloud-IP collateral:** Never hardcode ephemeral GCP `/32` IPs from `bots.json` into static Nginx/Caddy/Cloudflare configs unless the user explicitly enables automated daily syncing (`scripts/sync_bots.py`). Default to User-Agent + RFC 9421 + HTTP headers.
3. **Zero accidental open-science collateral:** Keep `CCBot` (Common Crawl) **opt-in (off by default)** because blocking Common Crawl also affects open-weight academic models (OLMo, EleutherAI, FineWeb, university research).
4. **Never send DMCA notices without verifiable evidence (17 U.S.C. § 512(f)):** Always separate **Track A (`proactive-tdm-notice.txt` → `claudebot@anthropic.com`, explicitly NOT a DMCA claim)** from **Track B (`evidentiary-complaint-template.txt` → `dmca@anthropic.com`, ONLY when concrete hashed evidence exists AND counsel has reviewed it)**.
5. **No offensive countermeasures or broad ASN blocks:** Never generate malware, exploits, zip bombs, prompt injections, CFAA-risking tarpits, or broad AWS/GCP/Cloudflare ASN blocks.
6. **No silent relicensing of third-party commits & accurate labels:** Always run `audit_repo.py` (`git shortlog`) first; never call `MITNC-1.0` "OSI Open Source" (it is *source-available*; offer `AGPL-3.0-only` + Open/Startup Exemption for 100% OSI).

## Workflow (Follow in Order)

### Step 1: Audit the Target Workspace (Read-Only)
```bash
python3 skills/blockanthropic/scripts/audit_repo.py /path/to/target/repo
```
Inspect `license`, `git.multi_contributor_risk`, `ecosystems`, `web_configs`, `mcp_detected`, `existing_protections`, `warnings`, and `advisories`.

### Step 2: Present a Per-Action Impact & Trade-Off Plan
Before editing any file, present a concise table showing **each recommended action**, its **concrete operational & legal impact**, and its **exact blast radius / trade-off** (load [references/legal-matrix.md](./references/legal-matrix.md) and [references/supply-chain.md](./references/supply-chain.md) as needed):

- **License choice:**
  - `MITNC-1.0` (`LicenseRef-MITNC-1.0`): permissive for everyone (including independent Claude users under § 2(c)); *source-available* (non-OSI).
  - `AGPL-3.0-only` + `AGPL-EXEMPTION-NOTICE.txt`: **100% OSI open source**; leverages corporate OSPO AGPL restrictions while keeping friendly startups/open labs unaffected via exemption notice.
  - `MITNC-1.0` + draft Data-Broker/Parity Addendum: starting draft for counsel review.
- **GitHub / Package:** Manifest SPDX + per-file SPDX headers (input-side DMCA § 1202 per *Raw Story*, 2d Cir. Dec 2026) + tool-neutral `CONTRIBUTING.md` (with friendly consumer Claude privacy opt-out note) + CI SPDX/TDM check.
- **Self-Hosted Docs / Site / Forge:** User-safe `robots.txt` (`ClaudeBot Disallow`, `Claude-User Allow`, `Claude-SearchBot Allow`, `Content-Usage: train-ai=n, search=y`), `/.well-known/tdmrep.json`, HTTP `TDM-Reservation: 1`, surgical HTTP `451` (UA/RFC 9421 default; opt-in CIDRs only with daily sync), optional Anubis PoW (with `git/*` & RSS allowlists).
- **MCP / API:** User-safe **MCP No-Training Header Guard** (`TDM-Reservation: 1`, `Content-Usage: train-ai=n`, `X-License: LicenseRef-MITNC-1.0`; allows human `claude-code` users) + clickwrap API-key Terms.
- **Datasets / Papers / Benchmarks:** Hugging Face Gated Clickwrap, keep **arXiv default non-exclusive license** (avoid `CC BY 4.0`), timely USCO registration (~$45–$65 within 3 months under 17 U.S.C. §§ 412/504), benign canaries, and two-track notices.

### Step 3: Generate Customized User-Safe Artifacts
```bash
python3 skills/blockanthropic/scripts/generate_bundle.py \
  --owner "Owner Name" \
  --project "project-name" \
  --domain "https://example.com" \
  --email "legal@example.com" \
  --license mitnc \
  --server nginx \
  --pkg npm \
  --out ./blockanthropic-bundle
```

Flags (safe defaults are ALL zero-collateral):
- `--license`: `mitnc`, `agplv3` (also writes `AGPL-EXEMPTION-NOTICE.txt`), `parity`
- `--server`: `nginx`, `caddy`, `cloudflare`, `anubis`, `mcp-ts`, `mcp-py`, `nftables`, `apache`
- `--pkg`: `npm`, `cargo`, `python`, `hf`
- `--usco`: Optional USCO registration number
- `--include-cidrs`: Opt-in ONLY when automated daily syncing (`scripts/sync_bots.py`) is configured (off by default to prevent stale GCP `/32` IP collateral)
- `--block-ccbot`: Opt-in ONLY if user explicitly accepts excluding open-weight Common Crawl labs (off by default)
- `--block-user-fetch`: Opt-in ONLY if user explicitly wants to also block `Claude-User` & `Claude-SearchBot` (off by default)

### Step 4: Apply Approved Changes & Verify
1. Verify `LICENSE` copyright/SPDX integrity (atomic write; never truncate on fetch failure).
2. Verify manifest syntax (`package.json`, `Cargo.toml`, `pyproject.toml`) and generated config/code syntax (`node --check`, `python3 -m py_compile`, `nginx -t`).
3. Re-run `audit_repo.py` to confirm applied controls.
4. Report clearly: **applied actions & their exact impact, verified checks, manual follow-ups** (USCO, BigCode/Common Crawl, sending only Track A proactive opt-out unless concrete evidence exists), and **residual risks**.
