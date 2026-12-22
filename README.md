# BlockAnthropic

**A lawful, user-safe rights-reservation playbook, static bundle builder, and installable Agent Skill helping indie developers and researchers opt out of unpermitted AI training, evaluation, distillation, and scraping by Anthropic, PBC — without disrupting independent end-users of Anthropic products or open-science labs.**

**[Live Playbook & Bundle Builder](https://nagisanzenin.github.io/BlockAnthropic/)** · **[Case Law & Pitfalls](https://nagisanzenin.github.io/BlockAnthropic/#legal)** · **[Agent Skill](skills/blockanthropic/SKILL.md)** · **[Disclaimer](DISCLAIMER.md)**

[![Catalog: 46 Measures / 8 Angles](https://img.shields.io/badge/Catalog-46%20Measures%20%C2%B7%208%20Angles-E5FF00?style=flat&labelColor=111319)](#3-action-by-action-impact--what-happens-when-a-dev-or-researcher-takes-each-step)
[![Policy: Zero End-User Collateral](https://img.shields.io/badge/Policy-Zero%20End--User%20Collateral-2CE6A6?style=flat&labelColor=111319)](#1-stance-what-this-project-is--and-is-not)
[![Agent Skill: Ready](https://img.shields.io/badge/Agent%20Skill-skills%2Fblockanthropic-00E5FF?style=flat&labelColor=111319)](#option-a--load-as-an-agent-skill-fastest)

> **Legal Disclaimer ([DISCLAIMER.md](DISCLAIMER.md)):** Everything in this repository is provided **"AS IS"** for educational and technical reference — **not legal advice**, and it creates no attorney-client relationship. Case law cited below includes trial and intermediate appellate rulings subject to ongoing appeals. Draft templates are starting points for review with qualified IP counsel. Users are solely responsible for factual accuracy (including 17 U.S.C. § 512(f)) and testing configurations before deployment.

---

## 1. Stance (What This Project Is — and Is Not)

- **Target unpermitted corporate training & R&D ingestion — NEVER end-users or open science.** Aligned with `MITNC-1.0` Section 2(c), our defaults preserve workflows for independent developers, students, and researchers who use Claude or Claude Code, AND preserve open-weight academic datasets:
  - **Blocked by default:** `ClaudeBot`, legacy `Claude-Web`, and `anthropic-ai` (declared training crawlers).
  - **Allowed by default:** `Claude-User` (user-initiated live reads), `Claude-SearchBot` (search citations), human Claude Code MCP clients, human search snippets, **`CCBot` (Common Crawl)** for open academic labs (opt-in only), and **ephemeral GCP `/32` IPs** in static configs (opt-in only with automated daily sync).
- **Pro-open science, pro-reciprocal parity, strictly lawful.** Public builders and researchers should be able to choose their licensing and TDM boundaries clearly when a lab restricts public research while retaining uncapped internal models.
- **Zero abuse, zero sabotage, zero harassment.** This project strictly rejects malware, exploits, tarpits, CFAA-risking tricks, broad cloud ASN blocks, inbox flooding / baseless DMCA filings, and interference with third-party contracts.
- **Total accuracy on labels.** `MITNC-1.0` is **source-available**, not OSI-approved open source (it fails Open Source Definition #5/#6). If you require 100% OSI compliance, use **`AGPL-3.0-only`** paired with an open-research/startup exemption note.

---

## 2. Why This Exists

### Reported Context (2025–2026)
- **December 18, 2026 — LLM Pretraining Safeguards:** Anthropic published *Expanding our safeguards on AI research*, stating that starting with its next Opus model it will block public users from LLM pretraining research across all model sizes (training data, tokenizers, architectures, optimizers, scaling studies) and slow public AI R&D improvements past Claude Fable 5.2 / Opus 5.5 — while keeping its **own internal research models uncapped**.
- **Earlier Asymmetric Access Policies (2025–2026):** Followed the April 2026 **Mythos / Project Glasswing** split (restricting frontier cybersecurity capabilities behind vetted consortium access), biosecurity classifiers affecting legitimate life-science prompts, and shifting consumer Claude / Claude Code tiers to opt-out training defaults.

### Why Relying Only on a Prose `MITNC-1.0` File Has Gaps
`MITNC-1.0` is a clear starting point (especially Section 2(c) protecting independent users), but 2025–2026 case law and technical realities leave **seven gaps** if used alone:

| Gap when using `MITNC-1.0` alone | How `BlockAnthropic` addresses it (zero end-user collateral) |
| --- | --- |
| **1. EU machine-readability (*Kneschke v. LAION*, Hamburg Dec 10, 2025, appealed to BGH):** Court concluded plain prose in a `LICENSE`/ToS did not satisfy EU DSM Art. 4(3). | Pairs your license with machine-readable `robots.txt` (`ClaudeBot Disallow`, `Claude-User Allow`), **IETF AIPREF `Content-Usage: train-ai=n, search=y`**, `/.well-known/tdmrep.json`, and HTTP `TDM-Reservation: 1`. |
| **2. U.S. acquisition & statutory-damages hurdles (*Bartz v. Anthropic*, \$1.5B settlement; 17 U.S.C. § 412):** Unauthenticated public URLs invite fair-use arguments; unregistered works forfeit § 504 statutory damages. | Pairs exclusion with **User-Safe Clickwrap / HF Gated Repos** (*Reddit v. Anthropic* non-preempted state contract claims + DMCA § 1201 access gates) and **timely USCO registration** (~\$45–\$65). |
| **3. Output-side DMCA § 1202 failed (*Doe 1 v. GitHub*, 9th Cir. Sept 16, 2026).** | Stamps **per-file SPDX & copyright headers** to preserve **input-side § 1202(b)** CMI records (Article III standing recognized in *Raw Story v. OpenAI*, 2d Cir. Dec 4, 2026). |
| **4. Non-OSI compatibility friction** (Debian, Fedora, strict corporate allowlists). | Provides **`AGPL-3.0-only` + Open/Startup Exemption (100% OSI)** alongside `MITNC-1.0` and draft Data-Broker/Parity addenda. |
| **5. `>50% Affiliate` boundary** may not cover third-party RLHF vendors or commercial data brokers. | Offers a user-safe **Data-Broker & Training-Partner Draft Addendum** (for counsel review) preserving § 2(c) end-user freedom. |
| **6. Indirect training pipelines:** arXiv `CC BY 4.0`, commercial data-broker scrapers, consumer Claude opt-out sessions, BigCode/*The Stack*, and optional Common Crawl. | Addresses each feeder with explicit trade-off disclosures so open-science corpora are never cut unintentionally. |
| **7. Missing audit trail & DMCA § 512(f) risk.** | Provides hashed training-crawler log scripts, neutral-prefix memorization audits (*GEMA*, on appeal), and **two strictly separated notice templates** (routine proactive opt-out to `claudebot@anthropic.com` vs. counsel-reviewed evidenced complaints). |

For complete citations and appellate status notes, read [RESEARCH.md](RESEARCH.md).

---

## 3. Action-by-Action Impact — What Happens When a Dev or Researcher Takes Each Step

Every measure in `BlockAnthropic` has a **specific, verifiable mechanism** and a **known blast radius**. Use this table to pick only the actions whose exact impact and trade-off fit your project:

| Action Taken | Best For | Immediate Operational Effect | Legal / Compliance Impact | Blast Radius (Who Is Affected?) |
| --- | --- | --- | --- | --- |
| **1. Audit git provenance (`git shortlog`) + adopt `MITNC-1.0`** | Solo/new GitHub repos & libraries | Declares clear scope exclusion against Anthropic training/eval/R&D while § 2(c) keeps independent users free. | Establishes copyright/contract scope boundary for new commits; prevents defective standing from unauthorized relicensing. | **Narrow:** Affects Anthropic corporate use & strict OSI-only distros. Zero impact on independent devs (even Claude users). |
| **2. Adopt `AGPL-3.0-only` + Open/Startup Exemption** | Libraries, SDKs, eval harnesses needing **100% OSI** | Stays 100% OSI-compliant across Debian/Fedora/registries while triggering standard Big Tech OSPO restrictions on hosted AGPL services (§ 13). | Battle-tested copyleft enforcement; corporate compliance offices routinely bar AGPL dependencies from proprietary hosted pipelines. | **Controlled:** Companion exemption keeps friendly startups & open-science labs unaffected; zero impact on individual users. |
| **3. Update package manifests (`LicenseRef-MITNC-1.0`) + per-file SPDX headers** | npm, Rust, Python, Go, Docker packages | Every source file and SBOM carries explicit machine-parseable license and copyright metadata. | Flags dependencies automatically in **FOSSA, Snyk, Black Duck, `cargo-deny`**; preserves **input-side DMCA § 1202(b)** CMI records (*Raw Story*, 2d Cir. Dec 2026). | **Zero collateral:** Publish a 3-line `deny.toml`/FOSSA allowlist note so non-Anthropic teams pass CI cleanly. |
| **4. Timely US Copyright Office registration (~\$45–\$65)** | Flagship repos, benchmarks, datasets, papers | Zero code/UX change; takes ~20 min at `eco.copyright.gov` within 3 months of release. | Mandatory statutory gate (17 U.S.C. § 412) preserving eligibility for **§ 504 statutory damages (up to \$150k/work willful) + attorneys' fees** in US federal court. | **Zero collateral:** Purely administrative protection. |
| **5. Deploy user-safe `robots.txt` + `/.well-known/tdmrep.json` + HTTP `TDM-Reservation: 1` & `Content-Usage: train-ai=n, search=y`** | Self-hosted docs, blogs, websites, Forgejo | Instructs `ClaudeBot`, `Claude-Web`, and `anthropic-ai` not to crawl for training while allowing `Claude-User`, `Claude-SearchBot`, and search engines. | Satisfies EU DSM Art. 4(3) machine-readability (*Kneschke v. LAION*, on appeal) and directly invokes Anthropic's adopted **EU GPAI Code (Measure 1.3)** & **EU AI Act Art. 53/101** (fines up to €15M / 3% global turnover active Aug 2, 2026). | **Zero collateral:** Human readers, SEO, `Claude-User`, and open Common Crawl labs all continue working normally. |
| **6. Surgical HTTP `451` / `402` on Nginx / Caddy / Cloudflare WAF** | Self-hosted sites, docs, APIs | Hard-blocks declared training crawlers (`ClaudeBot`, `Claude-Web`, `anthropic-ai`) at the edge before consuming origin bandwidth; optionally emits HTTP `402` commercial licensing terms. | Creates clean timestamped server logs proving actual notice; HTTP `402` documents active licensing market value (relevant to US Factor 4 & Japan Art. 30-4 proviso). | **Zero collateral (default):** Defaults to UA/RFC 9421 matching only (no static GCP `/32` IPs unless auto-synced daily), so reassigned cloud IPs and `Claude-User` are never blocked. |
| **7. Deploy Anubis PoW proxy (with `git/*` & RSS allowlists)** | Self-hosted Git forges (Forgejo/GitLab) & docs hit by spoofed scrapers | Forces bulk headless/residential-proxy scrapers that ignore `robots.txt` to solve SHA-256 Hashcash challenges; human browsers pass in <1s. | Raises scraping CPU cost drastically; programmatically defeating cryptographic access gates may implicate DMCA § 1201. | **Minimal if configured properly:** Allowlist `git/*` smart-HTTP, RSS feeds, and optionally `Claude-User` so CLI workflows stay smooth. |
| **8. Hugging Face Gated Clickwrap / Signed Release Downloads / API-Key ToS** | High-value datasets, benchmarks, model weights, APIs | Requires a 1-click affirmative agreement (welcoming independent users while excluding Anthropic corporate training/eval) before download or key issuance. | Establishes explicit notice & mutual assent — supporting non-preempted **state Breach of Contract** (*Reddit v. Anthropic*) and **DMCA § 1201** access controls (no fair use defense) + Singapore § 244 lawful-access boundaries. | **Low friction:** One-time click for logged-in independent researchers; zero restriction on independent tools. |
| **9. Add MCP No-Training Header & Crawler Guard** | Public remote MCP servers & developer APIs | Stamps `TDM-Reservation: 1`, `Content-Usage: train-ai=n`, `X-License: LicenseRef-MITNC-1.0`, and `X-AI-Training: disallow` on every response while blocking `ClaudeBot` scraping. | Puts Anthropic on continuous machine-readable notice that tool outputs and schemas carry no training or retention license. | **Zero collateral:** Independent developers using **Claude Code**, Cursor, Cline, or OpenCode continue using your MCP server normally. |
| **10. Keep arXiv default non-exclusive license (avoid `CC BY 4.0`)** | LLM pretraining, bio, cybersec, and ML researchers | Zero reader impact — everyone can still read and cite your arXiv paper freely. | Prevents granting commercial AI labs an irrevocable, royalty-free training license; keeps copyright, USCO, and EU memorization claims available. | **Zero collateral** for readers; check journal open-access requirements before submission. |
| **11. Add tool-neutral `CONTRIBUTING.md` + consumer Claude privacy tip** | Multi-contributor GitHub repos | Welcomes contributors using any editor/AI tool while verifying non-Anthropic agency and reminding consumer-tier Claude users to disable *Help improve Claude* (`CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC=1`). | Protects clean git chain of title and reduces accidental session-data donation from consumer Free/Pro/Max accounts. | **Zero collateral:** Never bans or polices contributors' personal tools. |
| **12. Optional: Opt out of `CCBot` (Common Crawl) / BigCode (*The Stack*)** | Sites/repos wanting strict exclusion from shared public corpora | Removes future snapshots from Common Crawl (`CCBot` + Opt-Out Ledger) and/or future *The Stack* releases. | Seals major indirect pretraining corpora and records a timestamped public opt-out entry. | **Broader trade-off (OPT-IN ONLY):** Also excludes open-weight academic models (OLMo, EleutherAI, StarCoder) unless you offer them direct access. |
| **13. Hash training-bot logs + benign canaries + neutral memorization audit + Track A/B notices** | Self-hosted origins, flagship datasets, benchmarks | Preserves daily SHA-256 logs of `ClaudeBot` hits; lets you send a polite **Proactive Opt-Out (`claudebot@anthropic.com`)** OR — strictly if concrete evidence appears — a counsel-reviewed complaint (`dmca@anthropic.com` / EU AI Office). | Converts passive opt-outs into admissible regulatory/legal records (including *GEMA v. OpenAI* memorization evidence, on appeal) while avoiding § 512(f) bad-faith DMCA liability. | **Zero collateral** when Track A (proactive opt-out) and Track B (evidenced complaint) are strictly separated. |

### Honest Summary of Limits
- **Does NOT retroactively erase past model weights:** Opt-outs govern future crawling and ingestion; pre-existing weights require verifiable memorization evidence (*GEMA*, on appeal) or formal removal requests.
- **Does NOT replace legal counsel or guarantee court outcomes:** Appellate litigation (*Bartz*, *Reddit*, *Kneschke*, *GEMA*, *Raw Story*) is still active. The highest-leverage, lowest-cost compliance path for indie developers is **layered technical hygiene + EU AI Act Art. 53/101 machine-readable reservations + collective adoption**.

---

## 4. How to Use It

### Option A — Load as an Agent Skill (Fastest)
This repository ships a ready-to-use **Agent Skill** at [`skills/blockanthropic/`](skills/blockanthropic/SKILL.md) with two executable Python helpers (`audit_repo.py` and `generate_bundle.py`) and bundled verified CIDRs (`references/bots.json`).

**Install into your coding agent:**
- **Universal Skills CLI (`skills.sh`):**
  ```bash
  npx skills add nagisanzenin/BlockAnthropic
  ```
- **Antigravity / Workspace Skill (`.agents/skills/`):**
  ```bash
  mkdir -p .agents/skills && cp -R /path/to/BlockAnthropic/skills/blockanthropic .agents/skills/blockanthropic
  ```
- **Global Antigravity / Agent Skill (`~/.gemini/config/skills/`):**
  ```bash
  mkdir -p ~/.gemini/config/skills && cp -R /path/to/BlockAnthropic/skills/blockanthropic ~/.gemini/config/skills/blockanthropic
  ```

**Then prompt your agent inside any target project:**
> *"Use the `blockanthropic` skill to audit this repo, explain the exact impact and trade-offs of each option, and generate a user-safe protection bundle."*

---

### Option B — Use the Static Web UI (`docs/`)
Run locally or host via GitHub Pages (`main` / `/docs`):

```bash
python3 -m http.server 8000 --directory docs
```

- **Overview (`#overview`)**: Pick from 6 quick-start profiles.
- **Measures (`#measures`)**: Search and filter all **46 measures across 8 angles**.
- **Bundle Builder (`#generator`)**: Safe defaults (`ClaudeBot` blocked; `Claude-User`, `Claude-SearchBot`, `CCBot`, and static GCP `/32` CIDRs all left safe/opt-in by default) + strictly separated `proactive-tdm-notice.txt` and `evidentiary-complaint-template.txt`.
- **Case Law & Pitfalls (`#legal`)**: Inspect the 2025–2026 Case Law Table (with appellate status), 5-Jurisdiction Matrix, License Comparison, and 10 Pitfalls.

---

### Option C — Indie Dev Quick-Start Tiers

- **Tier 1 (5 min — GitHub Repo):** Run `git shortlog -sn --all` → adopt `MITNC-1.0` or `AGPL-3.0-only` (+ exemption note) → update package manifest + per-file SPDX headers → add tool-neutral `CONTRIBUTING.md` + CI SPDX check → register on `mitncpulse.dev`.
- **Tier 2 (+10 min — Docs / Site / MCP):** Deploy user-safe `/robots.txt` (`ClaudeBot Disallow`, `Claude-User Allow`, `Content-Usage: train-ai=n, search=y`), `/.well-known/tdmrep.json`, HTTP `TDM-Reservation: 1`, surgical HTTP `451` (UA/RFC 9421 default; add `bots.json` CIDRs only with daily auto-sync), and MCP No-Training Header Guard.
- **Tier 3 (+15–30 min — Datasets / Papers / Flagship Code):** Keep arXiv default non-exclusive license (avoid `CC BY 4.0`) → enable Hugging Face Gated Clickwrap → register flagship original work at `eco.copyright.gov` (~\$45–\$65 within 3 months) → archive daily hashed `ClaudeBot` logs → optionally send polite `proactive-tdm-notice.txt` to `claudebot@anthropic.com` (and review [commoncrawl.org/ccbot](https://commoncrawl.org/ccbot) if you also opt out of `CCBot`).

---

## 5. Risks, Trade-Offs & Hard Legal Red Lines

See [DISCLAIMER.md](DISCLAIMER.md) for the full scope and warranty notice. Key practical risks:

1. **OSI & Ecosystem Trade-Off:** `MITNC-1.0` is source-available, not OSI open source. Use `AGPL-3.0-only` + Open/Startup Exemption when 100% OSI status is required.
2. **Chain-of-Title Standing:** Never relicense external contributors' past commits without written consent.
3. **Stale Cloud `/32` IPs:** `bots.json` includes single-host GCP `/32` IPs (`34.162.x.x/32`). Static copy-paste IP rules can block innocent reassigned hosts months later — keep CIDR rules **opt-in and auto-synced daily** via `scripts/sync_bots.py`.
4. **Open-Science Corpus Trade-Off:** Blocking `CCBot` or opting out of *The Stack* also affects open-weight academic models — kept **opt-in (off by default)** for that reason.
5. **17 U.S.C. § 512(f) & Bad-Faith Notices:** Never send DMCA takedowns or infringement claims without verifiable, counsel-reviewed evidence. Use `proactive-tdm-notice.txt` (`claudebot@anthropic.com`) for routine opt-outs.
6. **Hard Red Lines (Never Do):** No malware, exploits, zip bombs, or CFAA-risking tarpits; no broad AWS/GCP/Cloudflare ASN blocks; no disrupting independent Claude / Claude Code end-users; no assuming `robots.txt` inside a GitHub repo governs `github.com`.

---

## 6. Repository Structure & Maintenance

```text
├── LICENSE                                # MITNC-1.0 (source-available, user-safe § 2(c))
├── README.md                              # Stance, why, per-action impact, how-to & risks
├── DISCLAIMER.md                          # Non-UPL, AS-IS warranty & non-abuse policy
├── RESEARCH.md                            # Full 2025-2026 legal & technical research dossier
├── PLAN.md                                # Roadmap & launch checklist
├── docs/                                  # Static web playbook & Bundle Builder (GitHub Pages)
│   ├── index.html, styles.css, app.js
│   └── data/
│       ├── measures.json                  # 8 angles, 46 measures, 6 profiles, legal matrices
│       └── bots.json                      # Verified CIDRs from claude.com/crawling/bots.json
├── skills/blockanthropic/                 # Installable Agent Skill
│   ├── SKILL.md                           # Progressive-disclosure user-safe agent runbook
│   ├── scripts/audit_repo.py              # Read-only stack & git provenance auditor
│   ├── scripts/generate_bundle.py         # Offline user-safe bundle generator CLI
│   └── references/                        # legal-matrix.md, supply-chain.md, bots.json
├── scripts/sync_bots.py                   # Atomic daily CIDR refresher (docs + skill)
├── tests/test_catalog.py                  # Schema, CIDR, HTML hook & skill smoke tests
└── .github/workflows/sync-bots.yml        # Daily GitHub Actions CIDR sync + test gate
```

### Run Tests & Sync CIDRs Locally

```bash
python3 -m unittest discover -s tests -v
node --check docs/app.js
python3 scripts/sync_bots.py
```

## See Also
- [DISCLAIMER.md](DISCLAIMER.md) · [RESEARCH.md](RESEARCH.md) · [PLAN.md](PLAN.md) · [skills/blockanthropic/SKILL.md](skills/blockanthropic/SKILL.md)
- [the-shop/mitnc](https://github.com/the-shop/mitnc) · [nagisanzenin/mitnc-pulse](https://github.com/nagisanzenin/mitnc-pulse)
