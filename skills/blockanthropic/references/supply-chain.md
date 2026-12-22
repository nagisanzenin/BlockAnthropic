# Hidden Training Supply Chain & Verified Anthropic Contacts

Blocking `ClaudeBot` alone still leaks code, documentation, and research into pretraining and post-training corpora through five indirect channels — all of which can be sealed **without harming human readers or independent users of Claude**:

## 1. Five Indirect Training Pipelines

1. **Common Crawl (`CCBot` — Opt-In Only):**
   - Primary upstream web dump for frontier LLM pretraining — **AND** for open-weight academic models (OLMo, EleutherAI, FineWeb, university research).
   - **Mitigation:** Kept **OFF by default** so open science is unaffected; enable `--block-ccbot` and review Common Crawl's official CCBot guide (`https://commoncrawl.org/ccbot`) only if you intentionally accept that trade-off (or offer open labs direct downloads).
2. **Software Heritage & BigCode (*The Stack* / *The Stack v2*):**
   - Code archives harvest public GitHub/GitLab repos universally.
   - **Mitigation:** Check your repos on Hugging Face *"Am I in The Stack?"* (`https://huggingface.co/spaces/bigcode/in-the-stack`) and file a BigCode opt-out. Using `LicenseRef-MITNC-1.0` also causes permissive-license allowlist filters to skip the repository.
3. **Commercial AI Data-Broker Scrapers:**
   - Frontier labs license bulk scraped web corpora from third-party data brokers (`Diffbot`, `Bytespider`, etc.).
   - **Mitigation:** Disallow commercial bulk data-broker bots in `/robots.txt` alongside `Content-Usage: train-ai=n, search=y` and `TDM-Reservation: 1` — keeping normal search engines, snippets, and human discovery completely intact.
4. **arXiv Licensing (`CC BY 4.0` Trap):**
   - Choosing `CC BY 4.0` grants Anthropic an irrevocable, royalty-free commercial training license.
   - **Mitigation:** Select **arXiv's default perpetual, non-exclusive license to distribute** (author retains copyright) and host companion code, datasets, and benchmarks externally under `LicenseRef-MITNC-1.0` + Hugging Face Gated Clickwrap.
5. **Consumer Claude & Claude Code Opt-Out Training:**
   - Anthropic moved consumer tiers (Free/Pro/Max + Claude Code) to opt-out training on coding sessions (API, Enterprise, Bedrock, and Vertex default to zero training).
   - **Mitigation:** Never ban contributors who use Claude — simply add a friendly privacy reminder in `CONTRIBUTING.md` asking consumer-tier contributors to toggle off *Help improve Claude* and optionally set `CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC=1`.

## 2. Verified Anthropic Legal & Infrastructure Contacts

- **Two-Track Notice Discipline (17 U.S.C. § 512(f) Safe):**
  - **Track A — Proactive Opt-Out (NO infringement alleged):** `claudebot@anthropic.com` (explicitly NOT a DMCA takedown).
  - **Track B — Evidenced Legal / Copyright Notices ONLY (counsel review recommended):** `dmca@anthropic.com` (`Anthropic PBC, 548 Market Street, PMB 90375, San Francisco, CA 94104-5401, Attn: Legal / Copyright Agent`). Never flood DMCA channels without concrete timestamped evidence.
- **Official Crawler Prefix Feed:** `https://claude.com/crawling/bots.json` (local snapshot in `./bots.json`)
- **Crawler Roles (Surgical Separation):**
  - **BLOCK (Training):** `ClaudeBot`, legacy `Claude-Web`, `anthropic-ai`, plus any `bots.json` CIDR spoofing a non-user UA.
  - **ALLOW (User-Initiated, Zero Collateral):** `Claude-User` (live user-requested fetch, non-training per Anthropic docs) and `Claude-SearchBot` (search citations) — always served with `TDM-Reservation: 1` and `Content-Usage: train-ai=n, search=y`.
- **EU Regulatory Framework:** Anthropic signed the EU GPAI Code of Practice (July 2025). Cite Copyright Chapter Measures 1.2–1.5 and EU AI Act Art. 53(1)(c) in written notices; archive responses for 14 days for EU AI Office dossiers.

## 3. Evidentiary Log & EU AI Office Dossier Checklist

- Proof of copyright ownership / standing (signed git tags, `git shortlog`, domain TLS/WHOIS, optional USCO registration #).
- Dated `curl -sSI` captures proving HTTP `TDM-Reservation: 1`, `TDM-Policy`, and `Content-Usage: train-ai=n, search=y`.
- Dated copies of `/robots.txt` and `/.well-known/tdmrep.json`.
- Daily SHA-256 hashed server access logs showing `ClaudeBot` or disguised `bots.json` hits **after** opt-out went live (exclude `Claude-User` / human IPs).
- Copy of factual notice sent to `dmca@anthropic.com` + delivery receipt and 14-day response log.
- Neutral-prefix memorization test logs (model ID, UTC timestamp, raw output, diff vs. original, SHA-256 hash) if invoking *GEMA v. OpenAI*.
