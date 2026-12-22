# BlockAnthropic — Roadmap & Execution Plan

## Goal

Give open-source and source-available developers a single, legally rigorous, multi-angle hub to protect their IP and restrict **Anthropic, PBC** access—combining copyright & contract law, USCO registration, statutory EU/UK/JP/SG TDM frameworks, hidden data supply-chain sealing, edge/PoW/MCP blocking, SBOM friction, evidentiary logging, and collective pressure.

## Non-Negotiable Principles

1. **Lawful & Court-Defensible:** Grounded in verified 2025–2026 case law (*Bartz v. Anthropic*, *Reddit v. Anthropic*, *Doe 1 v. GitHub*, *Raw Story v. OpenAI*, *Kneschke v. LAION*, *GEMA v. OpenAI*) and active EU AI Act Art. 53/101 rules. Zero malware, tarpits, exploits, bad-faith DMCA 512(f) filings, or unauthorized relicensing.
2. **Zero Collateral to End-Users:** Target ONLY Anthropic's unpermitted training, evaluation, scraping, and internal R&D pipelines (`ClaudeBot`, spoofed `bots.json` IPs, `CCBot`, data brokers) — never disrupt independent developers who happen to use Claude (`Claude-User`, `Claude-SearchBot`, human Claude Code MCP clients) and never block broad AWS/GCP ASNs.
3. **Full-Stack Anti-Ingestion Leverage:** Seal hidden training supply chains (`CCBot`, BigCode/*The Stack*, commercial data brokers, arXiv `CC BY`, consumer Claude opt-out training) and enforce legal/compliance boundaries (USCO § 412, EU AI Act Art. 53/101, SBOM/AGPLv3 OSPO bans, clickwrap/DMCA § 1201, MCP no-training headers).
4. **Zero-Cost Static Architecture:** Pure HTML/CSS/JS + JSON hosted on GitHub Pages (`docs/`) plus an installable Agent Skill (`skills/blockanthropic/`).

## Phases

### Phase 1 — Foundation (Done)
- [x] Static site (`docs/index.html`, `docs/styles.css`, `docs/app.js`) with dark/light theme and responsive layout (390 px+).
- [x] Verified `docs/data/bots.json` snapshot synced from `https://claude.com/crawling/bots.json` + atomic `scripts/sync_bots.py` updater.

### Phase 2 — Deep Legal & Technical Hardening (v2 — Done)
- [x] Full legal & operational research dossier ([RESEARCH.md](RESEARCH.md)) backed by 2025–2026 court rulings and global statutes.
- [x] Expanded catalog (`docs/data/measures.json` v2): **8 angles**, **46 measures**, **6 quick profiles**, **6 landmark cases**, **5-jurisdiction comparison matrix**, **license strategy comparison** (`MITNC-1.0` vs OSI `AGPLv3` vs `Reciprocal Parity` + `>50%` cloud-reseller loophole), and **8 legal pitfalls**.
- [x] Upgraded **Bundle Builder (`#generator`)** and **Agent Skill (`skills/blockanthropic/`)** with user-safe defaults: IETF AIPREF `Content-Usage: train-ai=n, search=y`, surgical `ClaudeBot` + spoofed-CIDR blocking (keeping `Claude-User` & `Claude-SearchBot` allowed), per-file SPDX headers (*Raw Story* § 1202), Anubis PoW Docker Compose, user-safe MCP No-Training Header Guard (TS/Py), HF Gated Clickwrap card, `AGPLv3` option, and verified `dmca@anthropic.com` + EU GPAI Measure 1.5 notice.
- [x] Automated daily `bots.json` refresh workflow (`.github/workflows/sync-bots.yml`) and catalog/schema/JS validation suite (`tests/test_catalog.py`).

### Phase 3 — Launch & GitHub Pages
- [ ] Visual QA pass across desktop (1280 px) and mobile (390 px) in both dark and light themes.
- [ ] Enable GitHub Pages from `main` / `/docs` and enforce HTTPS.
- [ ] Cross-link with `the-shop/mitnc` and `nagisanzenin/mitnc-pulse`.
- [ ] Switch repo visibility from `private` to `public` once owner approves launch copy.

### Phase 4 — Ecosystem & Legal Review
- [ ] Client-side one-click ZIP export in Bundle Builder (zero external server).
- [ ] Community PR checklist requiring legal citation + caveat + zero CFAA/tort risk for every new measure.
- [ ] Periodic legal counsel review stamps for templates and EU AI Office complaint checklists.
