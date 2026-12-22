# Legal Matrix, Case Law (2025–2026) & Risk Reference

> Educational reference, not legal advice. Cite these authorities accurately when explaining trade-offs to users.

## Core Design Constraint: Target Unpermitted Lab Ingestion, Never End-Users

Aligned with `MITNC-1.0` Section 2(c):
- Independent developers, students, and researchers using Claude or Claude Code for their own non-Anthropic work are **not** the target and should **not** be blocked.
- Every legal and technical lever below targets **Anthropic, PBC's own unpermitted training, post-training, RLHF, evaluation, distillation, bulk scraping, and internal R&D pipelines**.

## 1. Landmark 2025–2026 Case Law

| Case | Court / Date | Key Holding | Operational Implication |
| --- | --- | --- | --- |
| **Bartz v. Anthropic** | N.D. Cal. (2025–2026) | Training on *lawfully acquired* copies held transformative fair use; acquiring/retaining *unauthorized* copies (shadow libraries) was NOT fair use -> **$1.5B settlement** (final approval 2026). | Open unauthenticated URLs give Anthropic corporate pipelines the "lawful access" predicate. Cut off unpermitted acquisition via exclusion licenses + clickwrap/auth gates. |
| **Reddit v. Anthropic** | U.S. (2025–2026) | State-law **breach of contract, trespass to chattels, unjust enrichment, unfair competition** over ToS-violating scraping are **NOT preempted** by 17 U.S.C. § 301. | Fair use defends Copyright, NOT Breach of Contract. Use affirmative user-safe clickwrap (HF Gated Repos, API key ToS, signed downloads). |
| **Doe 1 v. GitHub** | 9th Cir. (Sept 16, 2026) | Dismissed **output-side** DMCA § 1202(b) CMI claims (newly generated code "never contained CMI"); OSS license breach-of-contract claims avoid § 301 preemption. | Do not rely on output-side § 1202 claims. Focus on contractual conditions and input-side CMI. |
| **Raw Story Media v. OpenAI** | 2d Cir. (Dec 4, 2026) | Vacated dismissal on Article III standing for **input-side** DMCA § 1202(b) CMI stripping during scraping/ingestion. | Stamp `SPDX-License-Identifier` and copyright notices in **every source file**, not only root `LICENSE`. |
| **Kneschke v. LAION** | Higher Regional Court of Hamburg (Dec 10, 2025; before BGH) | Plain **natural-language prose** opt-outs do NOT satisfy EU DSM Art. 4(3) / § 44b UrhG — opt-outs MUST be machine-readable. | Prose `MITNC-1.0` alone on GitHub likely fails EU TDM opt-out. Pair with `robots.txt`, `tdmrep.json`, `TDM-Reservation: 1`, and IETF `Content-Usage: train-ai=n, search=y`. |
| **GEMA v. OpenAI** | Munich I Regional Court (Nov 11, 2025, 42 O 14139/24; on appeal) | First-instance ruling held durable **memorization in model weights** = copyright reproduction (§ 16 UrhG) outside TDM exceptions when output verbatim (appealed to Munich Higher Regional Court). | If upheld on appeal, neutral-prefix verbatim audits paired with benign provenance canaries may support EU reproduction claims. |

## 2. Five-Jurisdiction Levers

- **United States:** Pre-register core works at `eco.copyright.gov` (~$45–$65 within 3 months of publication) to unlock 17 U.S.C. §§ 412/504 statutory damages ($750–$30,000; up to **$150,000/work willful**) + attorney's fees. Add clickwrap ToS (*Reddit*) and auth/token gates (**DMCA § 1201** — strict liability, no fair use defense).
- **European Union:** Anthropic **signed the EU GPAI Code of Practice (July 2025)** (Measures 1.1–1.5: no paywall circumvention, honor `robots.txt` & machine-readable opt-outs, output safeguards, mandatory rightsholder Point of Contact & complaint handling). **EU AI Office enforcement & Art. 101 fines (up to €15M or 3% global turnover) are active since August 2, 2026.**
- **United Kingdom:** March 2026 UK Government Report **officially dropped** broad commercial TDM opt-out plans; CDPA § 29A stays strictly non-commercial research. Strongest Western copyright posture.
- **Singapore:** Copyright Act 2021 § 244 (Computational Data Analysis) explicitly requires **lawful access**. Gating + exclusion removes the statutory safe harbor for unpermitted ingestion.
- **Japan:** Art. 30-4 permits non-enjoyment TDM **EXCEPT** where it *"unreasonably prejudices the interests of the copyright owner"* (e.g., scraping paid AI/RAG datasets). Publishing commercial training pricing or **HTTP 402 Pay-Per-Crawl** for training bots triggers both US Factor 4 market harm and Japan's proviso.

## 3. License Comparison & Loopholes

| Strategy | OSI? | Strengths | Loopholes / Trade-Offs |
| --- | --- | --- | --- |
| **MITNC-1.0** (`LicenseRef-MITNC-1.0`) | No (fails OSD #5/#6) | Explicitly keeps independent end-users (even using Claude tools) free under § 2(c); triggers FOSSA/Snyk/Black Duck/cargo-deny review inside Anthropic. | `>50%` Affiliate clause does not automatically cover third-party RLHF vendors/data brokers/cloud-partner training pipelines. Rejected by strict OSI distros. |
| **AGPL-3.0-only** (+ optional Parity Dual-License) | **Yes (100% OSI)** | Big Tech OSPOs enforce zero-tolerance bans on AGPLv3 inside hosted cloud/eval infrastructure (§ 13) without disrupting individual developers. | Affects all commercial SaaS unless paired with commercial exemptions for parity-compliant labs. |
| **MITNC + Data-Broker/Parity Addendum** | No | Closes third-party data-broker/partner training pass-through and triggers on asymmetric R&D caps while preserving § 2(c) user freedom. | Novel wording; have counsel review if planning litigation. |

## 4. Risk Summary to Disclose to Every User

1. **Chain of title:** Switching a multi-contributor repo without written consent cannot legally relicense past third-party commits.
2. **No retroactive weight erasure:** Opt-outs stop future ingestion; past weights require memorization proof (*GEMA*) or formal removal requests.
3. **Ecosystem trade-offs:** Non-OSI licenses lose inclusion in Debian/Fedora/strict corporate allowlists; blocking `CCBot` also excludes open academic labs relying solely on Common Crawl; L3 `nftables` CIDR drops also drop `Claude-User` on shared IPs (use L7 surgical rules instead on public docs).
4. **Litigation economics:** Individual lawsuits are expensive; collective multi-repo evidence and EU AI Office Art. 53 dossiers deliver the highest legal ROI per dollar.
