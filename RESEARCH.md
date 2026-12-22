# BlockAnthropic — Deep Legal & Operational Research Dossier (Dec 2026)

> **Disclaimer:** Educational and technical reference compiled for software developers and researchers — **not legal advice**. Consult qualified intellectual property counsel in your jurisdiction before relicensing multi-contributor repositories or initiating formal legal proceedings.

## 1. Context & Trigger (2025–2026)

On **December 18, 2026**, Anthropic Co-Founder and Responsible Scaling Officer Sam McCandlish published *Expanding our safeguards on AI research*, announcing that beginning with its next Opus model Anthropic will block public users from conducting **LLM pretraining research** across all model sizes (training data, tokenizers, model architectures, optimizers, and scaling studies) and intentionally slow public AI R&D improvements past Claude Fable 5.2 / Opus 5.5 — while keeping its **own internal research models uncapped**.

This followed earlier 2025–2026 capability asymmetries and restrictions, including **Claude Mythos / Project Glasswing** (April 2026 dual-release Fable vs. Mythos split locking advanced cybersecurity behind vetted consortium access), aggressive biology/biosecurity classifiers causing false positives on legitimate researchers, and stricter consumer/Claude Code opt-out training defaults.

The core strategic question for open-source and independent developers: **How do you stop Anthropic, PBC's questionable or unpermitted training, evaluation, scraping, and internal R&D use of your IP while standing on 100% lawful ground — and WITHOUT disrupting independent end-users who happen to use Claude products?**

---

## 2. U.S. Case Law Reality (2025–2026): Where Legal Leverage Actually Lives

Relying solely on a GitHub `LICENSE` file without understanding 2025–2026 U.S. rulings leaves major blind spots:

1. ***Bartz v. Anthropic* (N.D. Cal., 2025–2026 — \$1.5B Settlement):**
   - Judge William Alsup granted summary judgment holding that training an LLM on **lawfully acquired** copies is transformative fair use under 17 U.S.C. § 107.
   - **Crucially**, however, downloading and retaining **unlawfully acquired copies** (shadow libraries) was **NOT** fair use — driving a historic **\$1.5 billion** class action settlement (final approval 2026).
   - **Actionable Takeaway:** Leaving code, docs, and datasets open on unauthenticated public URLs hands Anthropic the *Bartz* "lawful access" predicate. Cutting off lawful access (license scope exclusion + gated clickwrap + auth controls) directly targets the exact boundary *Bartz* drew.

2. ***Reddit v. Anthropic* (2025–2026 — Breach of Contract Survives Preemption):**
   - The court held that state-law claims — **breach of contract, trespass to chattels, unjust enrichment, and unfair competition** — arising from automated scraping in violation of Terms of Service and technical blocks are **NOT preempted** by federal Copyright Act § 301.
   - **Actionable Takeaway:** Fair use is a copyright defense, **not** a defense to breach of contract. Placing enforceable **clickwrap agreements** (e.g., Hugging Face Gated Repositories, API key Terms, gated release tarballs) in front of high-value assets opens an independent state-law contract front.

3. ***Doe 1 v. GitHub* (9th Cir., Sept 16, 2026) vs. *Raw Story Media v. OpenAI* (2d Cir., Dec 4, 2026):**
   - In *Doe 1 v. GitHub*, the Ninth Circuit affirmed dismissal of **output-side** DMCA § 1202(b) CMI claims (newly generated code "never contained CMI"), while confirming OSS license **breach-of-contract** claims avoid § 301 preemption.
   - Conversely, in *Raw Story Media v. OpenAI* (Dec 4, 2026), the Second Circuit vacated dismissal on Article III standing, preserving **input-side** DMCA § 1202(b) claims alleging intentional stripping of Copyright Management Information *during scraping and ingestion*.
   - **Actionable Takeaway:** Stamp `SPDX-License-Identifier` and copyright notices into **every individual source file**, not merely a single root `LICENSE`.

4. **U.S. Copyright Office Pre-Registration (17 U.S.C. §§ 412 & 504):**
   - Under § 412, authors **cannot recover statutory damages (\$750–\$30,000, up to \$150,000/work for willful infringement) or attorneys' fees** unless the work was registered **before** infringement commenced (or within 3 months of first publication).
   - Registering flagship repositories, datasets, and benchmarks at `eco.copyright.gov` (~\$45–\$65) transforms enforcement leverage before any dispute begins.

5. **DMCA § 1201 (Anti-Circumvention — No Fair Use Defense):**
   - Plain public HTML is not an access control, whereas login gates, signed release URLs, API tokens, and Proof-of-Work / bot-mitigation gates act as technological protection measures (TPMs). Circumventing an effective TPM triggers strict liability under 17 U.S.C. § 1201 independently of copyright fair use.

---

## 3. European Union: Live Regulatory Teeth Since August 2, 2026

- **Anthropic Signed the EU GPAI Code of Practice (July 2025):** Under EU AI Act **Article 53(1)(c)** and the Code's **Copyright Chapter (Measures 1.1–1.5)**, signatories commit to:
  - Never circumvent paywalls or effective technological protection measures (Measure 1.2);
  - Honor **`robots.txt`** and standardized **machine-readable TDM opt-outs** (Measure 1.3);
  - Implement technical output safeguards against infringing reproduction (Measure 1.4);
  - Maintain a **designated rightsholder Point of Contact & formal complaints process** (Measure 1.5).
- **Active Fines:** As of **August 2, 2026**, the European AI Office holds full enforcement power under **Article 101** — administrative fines up to **€15 million or 3% of global annual turnover**.
- ***Kneschke v. LAION* (Higher Regional Court of Hamburg, Dec 10, 2025; appealed to BGH):** Held that **natural-language opt-outs in plain prose do NOT satisfy EU DSM Art. 4(3) / § 44b UrhG**. Reservations **must be machine-readable**. A prose `LICENSE` file alone on GitHub is therefore legally insufficient in the EU without companion machine-readable markers (`robots.txt`, `/.well-known/tdmrep.json`, HTTP `TDM-Reservation: 1`, and **IETF AIPREF `Content-Usage: train-ai=n, ai-use=n`**).
- ***GEMA v. OpenAI* (Munich I Regional Court, Nov 11, 2025, Case No. 42 O 14139/24; appealed to Munich Higher Regional Court):** First-instance ruling holding that durable **memorization inside model weights is copyright reproduction (§ 16 UrhG)** and that TDM exceptions **do NOT shield verbatim regurgitation in outputs**. If upheld on appeal, benign provenance canaries + neutral-prefix memorization audits may support EU reproduction claims.

---

## 4. Global Jurisdictional Arbitrage (UK, Singapore, Japan)

- **United Kingdom (March 2026 Government Report):** Formally **abandoned** plans to introduce a broad commercial TDM opt-out exception. CDPA 1988 § 29A remains strictly limited to non-commercial research — giving UK authors and UK-hosted assets one of the strongest anti-scraping copyright postures worldwide.
- **Singapore (Copyright Act 2021 § 244 — Computational Data Analysis):** Commercial CDA/AI training safe harbor **explicitly requires lawful access**. Access gating and exclusion licenses remove the prerequisite.
- **Japan (Copyright Act Art. 30-4 Proviso):** Broad non-enjoyment TDM exception **does not apply** where exploitation *"unreasonably prejudices the interests of the copyright owner"* — ACA guidance explicitly cites scraping databases/datasets marketed for commercial AI licensing or RAG. Publishing a commercial licensing fee schedule or enabling **Cloudflare Pay-Per-Crawl (`HTTP 402`)** activates both US Fair Use Factor 4 market harm and Japan's Art. 30-4 proviso.

---

## 5. Hidden Training Supply Chain (Why Blocking Only `ClaudeBot` Leaks)

1. **Common Crawl (`CCBot`):** Primary upstream pretraining corpus. Block `CCBot` in `robots.txt` **and** file domain exclusion in the **Common Crawl Opt-Out Ledger** (zero impact on human browsing or `Claude-User`).
2. **Software Heritage & BigCode (*The Stack* / *The Stack v2*):** Check repos via Hugging Face *"Am I in The Stack?"* and file BigCode opt-out requests; using non-permissive `LicenseRef-MITNC-1.0` also causes automated permissive-license allowlists to skip the repo.
3. **Commercial AI Data-Broker Scrapers:** Frontier labs purchase bulk web corpora from third-party scrapers (`Diffbot`, `Bytespider`, etc.). Disallow bulk data-broker bots alongside `Content-Usage: train-ai=n, search=y` and `TDM-Reservation: 1` without breaking human search snippets.
4. **arXiv Preprints:** Selecting `CC BY 4.0` grants Anthropic an irrevocable commercial training license. Authors should retain **arXiv's default non-exclusive license to distribute** and host code/datasets/benchmarks externally behind user-safe gated/MITNC origins.
5. **Consumer Claude / Claude Code Opt-Out Training:** Anthropic shifted consumer tiers (Free/Pro/Max + Claude Code) to opt-out training on coding sessions. Never ban contributors who use Claude — simply add a friendly privacy reminder in `CONTRIBUTING.md` (`CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC=1` + disable *Help improve Claude*).

---

## 6. `MITNC-1.0` Loopholes & Strategic License Alternatives

- **Loophole 1 — `>50% Voting Control` Affiliate Gap:** `MITNC-1.0` § 2(a)(i) defines Affiliate via `>50%` control, which does **not** automatically encompass minority investors or cloud distributors (**AWS Bedrock**, **Google Vertex AI**). Add a targeted ecosystem/data-broker clarification covering access performed to operate, train, or evaluate Claude models.
- **Loophole 2 — Non-OSI Rejection:** Because `MITNC-1.0` discriminates against a named entity, it fails Open Source Definition #5/#6.
  - **100% OSI Alternative — `AGPLv3` (+ Optional Parity Dual-License):** Big Tech legal offices (including Google's public OSPO ban, AWS, and AI SaaS compliance teams) enforce **zero-tolerance bans** on AGPLv3 because § 13 (Remote Network Interaction) creates viral source-disclosure risk across hosted cloud/API/eval/MCP pipelines.
- **Alternative 3 — Reciprocal Capability Parity License:** Behavior-triggered termination applying to *any* AI lab maintaining asymmetric internal-vs-public R&D caps (LLM pretraining, bio, cybersec) — immune to corporate rebrands or shell entities.

---

## 7. High-Leverage Surgical Technical Controls (2025–2026)

- **Surgical Crawler Separation (`ClaudeBot` vs. `Claude-User`):** Block `ClaudeBot`, legacy `Claude-Web`/`anthropic-ai`, and disguised requests from verified `bots.json` CIDRs with HTTP `451`, while passing honest `Claude-User` and `Claude-SearchBot` fetches with `TDM-Reservation: 1` and `Content-Usage: train-ai=n, search=y`.
- **MCP No-Training Header & Crawler Guard:** Welcome human developers using Claude Code or any other MCP client while stamping `TDM-Reservation: 1`, `Content-Usage: train-ai=n`, and `X-License: LicenseRef-MITNC-1.0` on every HTTP/SSE response and dropping `ClaudeBot` scraping.
- **Anubis (Techaro Go Proof-of-Work Reverse Proxy):** Imposes lightweight SHA-256 Hashcash challenges (<1s for human browsers; prohibitive CPU cost for bulk headless and residential-proxy scrapers spoofing User-Agents).
- **Web Bot Auth (IETF RFC 9421):** Verify cryptographic `Signature-Agent` / `Signature-Input` HTTP message signatures tied to operator JWKS directories rather than relying solely on rotating IP lists.
- **Enterprise SBOM / SCA Compliance Friction:** Declaring `LicenseRef-MITNC-1.0` (or `AGPL-3.0-only`) in manifests and per-file headers triggers mandatory legal gates inside Anthropic's own engineering/eval pipelines (**FOSSA**, **Snyk**, **Black Duck**, **`cargo-deny`**) while giving independent non-Anthropic teams an easy allowlist.

---

## 8. Verified Anthropic Legal & Operational Contacts (Two-Track)

- **Track A — Routine Proactive Crawler Opt-Out (NOT a DMCA claim):** `claudebot@anthropic.com`
- **Track B — Evidenced Copyright / DMCA Agent ONLY (consult counsel; 17 U.S.C. § 512(f)):** `dmca@anthropic.com` — Anthropic PBC, 548 Market Street, PMB 90375, San Francisco, CA 94104-5401, Attn: Legal / Copyright Agent
- **Crawler Infrastructure & Official IP Feed:** `https://claude.com/crawling/bots.json` (contains ephemeral GCP `/32` IPs — use IP matching ONLY with automated daily syncing)
- **EU Regulatory Channel:** EU AI Office / GPAI Code of Practice Copyright Chapter Measure 1.5 (submit ONLY when backed by objective, reproducible evidence)
