#!/usr/bin/env python3
"""Offline user-safe bundle generator for the BlockAnthropic agent skill.

Defaults are strictly zero-collateral:
- Blocks only declared Anthropic training crawlers (ClaudeBot, Claude-Web, anthropic-ai)
- Keeps Claude-User, Claude-SearchBot, human MCP / Claude Code users, and CCBot (open science) allowed
- Omits ephemeral GCP /32 CIDRs from static configs unless --include-cidrs is explicitly enabled
- Separates routine proactive TDM opt-out (claudebot@anthropic.com) from evidenced complaints (dmca@anthropic.com)
- Emits AGPL-EXEMPTION-NOTICE.txt when --license agplv3 is selected
"""

from __future__ import annotations

import argparse
import json
import pathlib
import sys

BOTS_PATH = pathlib.Path(__file__).resolve().parent.parent / "references" / "bots.json"
CRAWLER_OPS_EMAIL = "claudebot@anthropic.com"
DMCA_EMAIL = "dmca@anthropic.com"
MAILING_ADDRESS = (
    "Anthropic PBC, 548 Market Street, PMB 90375, "
    "San Francisco, CA 94104-5401, Attn: Legal / Copyright Agent"
)


def load_bots() -> tuple[str, list[str]]:
    data = json.loads(BOTS_PATH.read_text(encoding="utf-8"))
    created = str(data.get("creationTime", "unknown"))
    cidrs = [p["ipv4Prefix"] for p in data.get("prefixes", []) if "ipv4Prefix" in p]
    return created, cidrs


def build_bundle(args: argparse.Namespace) -> dict[str, str]:
    created, cidrs = load_bots()
    owner = args.owner.strip() or "Your Name"
    project = args.project.strip() or "my-project"
    domain = (args.domain.strip().rstrip("/")) or "https://example.com"
    email = args.email.strip() or "legal@example.com"
    usco = (args.usco or "").strip()
    spdx = "AGPL-3.0-only" if args.license == "agplv3" else "LicenseRef-MITNC-1.0"

    blocked = ["ClaudeBot", "Claude-Web", "anthropic-ai"]
    if args.block_ccbot:
        blocked.append("CCBot")

    allowed = []
    if args.block_user_fetch:
        blocked.extend(["Claude-SearchBot", "Claude-User"])
    else:
        allowed.extend(["Claude-SearchBot", "Claude-User"])

    content_usage = "train-ai=n, search=y" if allowed else "train-ai=n, ai-use=n, search=y"
    content_signal = "search=yes, ai-train=no" if allowed else "search=yes, ai-input=no, ai-train=no"

    bundle: dict[str, str] = {}

    if args.license == "agplv3":
        lic_sh = "\n".join([
            f"# Fetch official OSI-approved GNU AGPL-3.0-only LICENSE for {project}",
            "tmp=$(mktemp) && \\",
            '  curl -fsSL https://www.gnu.org/licenses/agpl-3.0.txt -o "$tmp" && \\',
            '  chmod 644 "$tmp" && mv "$tmp" LICENSE',
        ])
        bundle["AGPL-EXEMPTION-NOTICE.txt"] = "\n".join([
            "# DRAFT TEMPLATE ONLY — NOT LEGAL ADVICE. Review with counsel before publishing.",
            "# Reduces blast radius for friendly startups & open-science labs when using AGPL-3.0-only.",
            "",
            f"{project} is licensed under GNU AGPL-3.0-only (100% OSI open source).",
            "Dual-licensing / commercial parity exemptions are available on simple request for",
            "independent startups, academic labs, and organizations that respect public research parity.",
            f"Contact: {email}",
        ]) + "\n"
    elif args.license == "parity":
        escaped = owner.replace('"', '\\"')
        lic_sh = "\n".join([
            "# DRAFT TEMPLATE ONLY — NOT LEGAL ADVICE. Review custom addendum with counsel.",
            f"# Fetch MITNC-1.0 + User-Safe Data-Broker & Parity Addendum ({owner})",
            "tmp=$(mktemp) && \\",
            '  curl -fsSL https://raw.githubusercontent.com/the-shop/mitnc/main/LICENSE -o "$tmp" && \\',
            f'  python3 -c \'import pathlib, sys; p = pathlib.Path(sys.argv[1]); p.write_text(p.read_text().replace("Copyright (c) 2026 The Shop", f"Copyright (c) 2026 {{sys.argv[2]}}", 1))\' "$tmp" "{escaped}" && \\',
            "  cat <<'ADDENDUM' >> \"$tmp\"",
            "",
            "4. DATA-BROKER & RECIPROCAL PARITY ADDENDUM (USER-SAFE).",
            "   Excluded Party further includes any RLHF contractor, commercial dataset aggregator,",
            "   or partner engineering team solely to the extent copying, evaluating, or",
            "   transferring the Work to train or improve Anthropic/Claude models, and any AI lab",
            "   imposing asymmetric internal-vs-public R&D capability caps. Independent end-users",
            "   using any tools for their own non-Anthropic purposes remain fully permitted under § 2(c).",
            "ADDENDUM",
            '  chmod 644 "$tmp" && mv "$tmp" LICENSE',
        ])
    else:
        escaped = owner.replace('"', '\\"')
        lic_sh = "\n".join([
            f"# Fetch MITNC-1.0 LICENSE with Copyright (c) 2026 {owner} (independent users remain free under § 2(c))",
            "tmp=$(mktemp) && \\",
            '  curl -fsSL https://raw.githubusercontent.com/the-shop/mitnc/main/LICENSE -o "$tmp" && \\',
            f'  python3 -c \'import pathlib, sys; p = pathlib.Path(sys.argv[1]); p.write_text(p.read_text().replace("Copyright (c) 2026 The Shop", f"Copyright (c) 2026 {{sys.argv[2]}}", 1))\' "$tmp" "{escaped}" && \\',
            '  chmod 644 "$tmp" && mv "$tmp" LICENSE',
        ])

    spdx_header = "\n".join([
        f"// SPDX-License-Identifier: {spdx}",
        f"// Copyright (c) 2026 {owner}. EU DSM Directive 2019/790 Art. 4(3) TDM rights reserved.",
        "",
        "# Python / Shell variant:",
        f"# SPDX-License-Identifier: {spdx}",
        f"# Copyright (c) 2026 {owner}. EU DSM Directive 2019/790 Art. 4(3) TDM rights reserved.",
    ])

    robots_lines = [
        "# IETF AIPREF Content-Usage + Cloudflare Content-Signal (User-Safe & Open-Science Safe)",
        "User-agent: *",
        f"Content-Usage: {content_usage}",
        f"Content-Signal: {content_signal}",
        "",
        "# Disallow unpermitted AI training crawlers",
    ]
    for ua in blocked:
        robots_lines.extend([f"User-agent: {ua}", "Disallow: /", ""])
    if allowed:
        robots_lines.append("# Allow user-initiated reads & citations (zero collateral to end-users)")
        for ua in allowed:
            robots_lines.extend([f"User-agent: {ua}", "Allow: /", ""])
    robots_txt = "\n".join(robots_lines).strip()

    tdmrep_json = json.dumps(
        [{"location": "/", "tdm-reservation": 1, "tdm-policy": f"{domain}/LICENSE"}],
        indent=2,
    )

    blocked_regex = "|".join(blocked)
    allowed_regex = "|".join(allowed)
    if args.server == "nginx":
        srv_name = "nginx-block-anthropic.conf"
        lines = [
            "# Generated by BlockAnthropic skill — Surgical User-Safe Mode (test in staging before deploy)",
            "map $http_user_agent $is_anthropic_train_ua {",
            "    default 0;",
            *[f"    ~*{ua} 1;" for ua in blocked],
            "}",
        ]
        if args.include_cidrs:
            if allowed:
                lines.extend([
                    "map $http_user_agent $is_anthropic_user_fetch {",
                    "    default 0;",
                    *[f"    ~*{ua} 1;" for ua in allowed],
                    "}",
                ])
            lines.extend([
                f"# WARNING: bots.json ({created}) contains ephemeral GCP /32 IPs. Automate daily sync!",
                "geo $is_anthropic_cidr {",
                "    default 0;",
                *[f"    {c} 1;" for c in cidrs],
                "}",
            ])
        lines.extend([
            "# Inside server { ... }:",
            'add_header TDM-Reservation "1" always;',
            f'add_header TDM-Policy "{domain}/LICENSE" always;',
            f'add_header Content-Usage "{content_usage}" always;',
            'add_header X-Robots-Tag "noai, noimageai" always;',
            "if ($is_anthropic_train_ua) { return 451; }",
        ])
        if args.include_cidrs:
            if allowed:
                lines.extend([
                    'set $spoofed_anthropic "$is_anthropic_cidr:$is_anthropic_user_fetch";',
                    'if ($spoofed_anthropic = "1:0") { return 451; }',
                ])
            else:
                lines.append("if ($is_anthropic_cidr) { return 451; }")
        srv_body = "\n".join(lines)
    elif args.server == "caddy":
        srv_name = "Caddyfile.snippet"
        lines = [
            "# Generated by BlockAnthropic skill — Surgical User-Safe Mode",
            "@anthropic_train {",
            f"    header_regexp User-Agent (?i)({blocked_regex})",
            "}",
        ]
        if args.include_cidrs:
            lines.extend([
                f"# WARNING: bots.json ({created}) contains ephemeral GCP /32 IPs. Automate daily sync!",
                "@anthropic_spoofed_ip {",
                f"    remote_ip {' '.join(cidrs)}",
                *([f"    not header_regexp User-Agent (?i)({allowed_regex})"] if allowed else []),
                "}",
            ])
        lines.extend([
            "header {",
            '    TDM-Reservation "1"',
            f'    TDM-Policy "{domain}/LICENSE"',
            f'    Content-Usage "{content_usage}"',
            '    X-Robots-Tag "noai, noimageai"',
            "}",
            f'respond @anthropic_train "Training crawl denied under {spdx} / EU DSM Art. 4(3)" 451',
        ])
        if args.include_cidrs:
            lines.append(f'respond @anthropic_spoofed_ip "Unidentified Anthropic crawler denied under {spdx}" 451')
        srv_body = "\n".join(lines)
    elif args.server == "cloudflare":
        srv_name = "cloudflare-waf-rule.txt"
        ua_expr = " or\n".join(f'  lower(http.user_agent) contains "{ua.lower()}"' for ua in blocked)
        if args.include_cidrs:
            if allowed:
                ip_guard = "\n".join([
                    "  (",
                    f"    ip.src in {{{' '.join(cidrs)}}}",
                    *[f'    and not lower(http.user_agent) contains "{ua.lower()}"' for ua in allowed],
                    "  )",
                ])
            else:
                ip_guard = f"  ip.src in {{{' '.join(cidrs)}}}"
            srv_body = "\n".join([
                f"# Cloudflare WAF Rule — WARNING: bots.json ({created}) contains ephemeral /32 GCP IPs; sync daily via API!",
                "(",
                f"{ua_expr} or",
                ip_guard,
                ")",
            ])
        else:
            srv_body = "\n".join([
                "# Cloudflare WAF Custom Rule (Action: Block — Zero Stale-IP Risk Default)",
                "(",
                ua_expr,
                ")",
            ])
    elif args.server == "anubis":
        srv_name = "docker-compose.anubis.yml"
        host = domain.split("://", 1)[-1].split("/", 1)[0] or "example.com"
        srv_body = "\n".join([
            f"# Techaro Anubis Proof-of-Work Proxy for {project}",
            "# TIP: Configure Anubis allowlists for git/* smart-HTTP, RSS/Atom, and Claude-User.",
            "services:",
            "  anubis:",
            "    image: ghcr.io/techarohq/anubis:latest",
            "    restart: unless-stopped",
            "    environment:",
            '      BIND: ":8923"',
            '      TARGET: "http://app:3000"',
            '      DIFFICULTY: "4"',
            f'      COOKIE_DOMAIN: "{host}"',
            '      SERVE_ROBOTS_TXT: "true"',
            "    ports:",
            '      - "127.0.0.1:8923:8923"',
        ])
    elif args.server == "mcp-ts":
        srv_name = "mcp-no-training-guard.ts"
        srv_body = "\n".join([
            f"// User-Safe MCP No-Training Guard for {project} ({spdx})",
            "// Allows human developers on Claude Code, Cursor, Cline, OpenCode;",
            "// blocks automated training crawlers and stamps no-training legal headers.",
            "const TRAINING_CRAWLERS = /claudebot|claude-web|anthropic-ai/i;",
            "",
            "export function applyMcpIpGuard(reqHeaders: Headers, resHeaders: Headers) {",
            '  const ua = reqHeaders.get("user-agent") || "";',
            '  resHeaders.set("TDM-Reservation", "1");',
            f'  resHeaders.set("TDM-Policy", "{domain}/LICENSE");',
            f'  resHeaders.set("Content-Usage", "{content_usage}");',
            f'  resHeaders.set("X-License", "{spdx}");',
            '  resHeaders.set("X-AI-Training", "disallow");',
            "  if (TRAINING_CRAWLERS.test(ua)) {",
            "    return {",
            "      status: 451,",
            f'      body: "Automated training crawl denied under {spdx}. See {domain}/LICENSE"',
            "    };",
            "  }",
            "  return null;",
            "}",
        ])
    elif args.server == "mcp-py":
        srv_name = "mcp_no_training_guard.py"
        srv_body = "\n".join([
            f"# User-Safe MCP No-Training Guard for {project} ({spdx})",
            "# Allows human developers on Claude Code and all other MCP clients;",
            "# blocks automated training crawlers and stamps no-training legal headers.",
            "import re",
            "",
            'TRAINING_CRAWLERS = re.compile(r"claudebot|claude-web|anthropic-ai", re.I)',
            "",
            "def apply_mcp_ip_guard(req_headers: dict, res_headers: dict) -> dict | None:",
            '    ua = req_headers.get("user-agent", "") or req_headers.get("User-Agent", "")',
            '    res_headers["TDM-Reservation"] = "1"',
            f'    res_headers["TDM-Policy"] = "{domain}/LICENSE"',
            f'    res_headers["Content-Usage"] = "{content_usage}"',
            f'    res_headers["X-License"] = "{spdx}"',
            '    res_headers["X-AI-Training"] = "disallow"',
            "    if TRAINING_CRAWLERS.search(ua):",
            "        return {",
            '            "status": 451,',
            f'            "body": "Automated training crawl denied under {spdx}. See {domain}/LICENSE",',
            "        }",
            "    return None",
        ])
    elif args.server == "nftables":
        srv_name = "nftables-anthropic-archive-only.nft"
        stable_cidrs = [c for c in cidrs if not c.endswith("/32")]
        selected_cidrs = cidrs if args.include_cidrs else stable_cidrs
        srv_body = "\n".join([
            f"# STRICT ARCHIVE-ONLY nftables drop set (bots.json {created})",
            "# WARNING: L3/L4 drops also drop Claude-User on shared IPs. Only non-/32 blocks included",
            "# by default to avoid blocking reassigned GCP /32 hosts. Sync daily if enabling /32 entries.",
            "sudo nft add table inet filter 2>/dev/null || true",
            "sudo nft add set inet filter anthropic_v4 '{ type ipv4_addr; flags interval; }'",
            f"sudo nft add element inet filter anthropic_v4 '{{ {', '.join(selected_cidrs)} }}'",
            "sudo nft add rule inet filter input ip saddr @anthropic_v4 drop",
        ])
    else:
        srv_name = ".htaccess"
        srv_body = "\n".join([
            "# Apache 2.4 — Surgical User-Safe Mode",
            "<IfModule mod_headers.c>",
            '    Header always set TDM-Reservation "1"',
            f'    Header always set TDM-Policy "{domain}/LICENSE"',
            f'    Header always set Content-Usage "{content_usage}"',
            '    Header always set X-Robots-Tag "noai, noimageai"',
            "</IfModule>",
            "RewriteEngine On",
            f"RewriteCond %{{HTTP_USER_AGENT}} ({blocked_regex}) [NC]",
            "RewriteRule .* - [R=451,L]",
        ])

    if args.pkg == "npm":
        pkg_name = "package.json.snippet"
        pkg_body = '"license": "AGPL-3.0-only"' if args.license == "agplv3" else '"license": "SEE LICENSE IN LICENSE"'
    elif args.pkg == "cargo":
        pkg_name = "Cargo.toml.snippet"
        pkg_body = 'license = "AGPL-3.0-only"' if args.license == "agplv3" else '# Remove any license = "..." key\nlicense-file = "LICENSE"'
    elif args.pkg == "python":
        pkg_name = "pyproject.toml.snippet"
        pkg_body = f'license = "{spdx}"\nlicense-files = ["LICENSE"]'
    else:
        pkg_name = "HF-README-gated.yaml"
        lines = [
            "---",
            "license: agpl-3.0" if args.license == "agplv3" else "license: other",
        ]
        if args.license != "agplv3":
            lines.append("license_name: mitnc-1.0")
        lines.extend([
            "license_link: LICENSE",
            f'extra_gated_prompt: "Independent developers and researchers (using any tools for their own work) are welcome. By accessing {project}, you certify you are NOT Anthropic, PBC, its Affiliate, contractor, or agent, and will not supply this Work or derivative weights to Anthropic for training, evaluation, or internal R&D."',
            "extra_gated_fields:",
            "  Organization / Affiliation: text",
            "  I certify I am not acting for Anthropic, PBC: checkbox",
            "---",
        ])
        pkg_body = "\n".join(lines)

    proactive_notice = "\n".join([
        "# DRAFT TEMPLATE ONLY — NOT LEGAL ADVICE. Routine proactive crawler opt-out.",
        "# This notice does NOT allege past infringement and is NOT a DMCA takedown.",
        "",
        f"To: {CRAWLER_OPS_EMAIL}",
        f"Subject: Proactive AI Training Opt-Out & TDM Reservation — {project}",
        "",
        "Hello,",
        "",
        f"I am the copyright holder / authorized maintainer for {project} ({domain}), licensed under {spdx}.",
        "This is a proactive rights-reservation notice (not a DMCA takedown or allegation of past infringement).",
        "",
        "1. Scope: Independent users remain welcome to use this Work with their own tools under Section 2(c). However, no license is granted to Anthropic, PBC to retain, train on, evaluate on, or distill from this Work.",
        f"2. Machine-Readable Opt-Out: Active via /robots.txt (ClaudeBot Disallow), /.well-known/tdmrep.json, HTTP TDM-Reservation: 1, and IETF Content-Usage: {content_usage}.",
        "3. Request: Please ensure this origin is excluded from future training crawls and training datasets pursuant to EU DSM Directive Art. 4(3) and EU GPAI Code of Practice Measure 1.3.",
        "",
        f"Thank you, {owner} ({email})",
    ])

    evidenced_lines = [
        "# DRAFT TEMPLATE ONLY — NOT LEGAL ADVICE. CONSULT COUNSEL BEFORE SENDING.",
        "# WARNING: DO NOT SEND unless you have verifiable, timestamped evidence (e.g., post-opt-out",
        "# ClaudeBot access logs or neutral-prefix verbatim memorization logs). False claims in DMCA",
        "# notices carry statutory damages & fee liability under 17 U.S.C. § 512(f).",
        "",
        f"To: {DMCA_EMAIL}",
        f"Mail: {MAILING_ADDRESS}",
        f"Subject: Evidenced TDM Opt-Out Non-Compliance / EU GPAI Measure 1.5 Inquiry — {project}",
        "",
        f"I am the copyright holder / authorized representative for {project} ({domain}), licensed under {spdx}.",
    ]
    if usco:
        evidenced_lines.append(f"USCO Registration: {usco}")
    evidenced_lines.extend([
        "",
        "1. Verified Evidence Attached: [INSERT DATED SHA-256 LOGS / HEADERS / NEUTRAL MEMORIZATION DIFFS]",
        f"2. Prior Machine-Readable Opt-Out Active Since: [INSERT DATE] via /robots.txt, /.well-known/tdmrep.json, HTTP TDM-Reservation: 1, and Content-Usage: {content_usage}.",
        "3. Request: Pursuant to EU Directive 2019/790 Art. 4(3) and EU GPAI Code of Practice Measure 1.5, please investigate the attached evidence and respond in writing within 14 days.",
        f"4. Contact: {owner} ({email})",
    ])

    bundle["install-license.sh"] = lic_sh + "\n"
    bundle["spdx-file-header.txt"] = spdx_header + "\n"
    bundle[pkg_name] = pkg_body + "\n"
    bundle["robots.txt"] = robots_txt + "\n"
    bundle["tdmrep.json"] = tdmrep_json + "\n"
    bundle[srv_name] = srv_body + "\n"
    bundle["proactive-tdm-notice.txt"] = proactive_notice + "\n"
    bundle["evidentiary-complaint-template.txt"] = "\n".join(evidenced_lines) + "\n"
    return bundle


def main() -> int:
    parser = argparse.ArgumentParser(description="Generate customized zero-collateral BlockAnthropic defense bundle.")
    parser.add_argument("--owner", default="Your Name")
    parser.add_argument("--project", default="my-project")
    parser.add_argument("--domain", default="https://example.com")
    parser.add_argument("--email", default="legal@example.com")
    parser.add_argument("--usco", default="")
    parser.add_argument("--license", choices=("mitnc", "agplv3", "parity"), default="mitnc")
    parser.add_argument(
        "--server",
        choices=("nginx", "caddy", "cloudflare", "anubis", "mcp-ts", "mcp-py", "nftables", "apache"),
        default="nginx",
    )
    parser.add_argument("--pkg", choices=("npm", "cargo", "python", "hf"), default="npm")
    parser.add_argument(
        "--include-cidrs",
        action="store_true",
        help="Opt-in ONLY (requires daily auto-sync): include bots.json CIDRs including ephemeral GCP /32 IPs",
    )
    parser.add_argument(
        "--block-ccbot",
        action="store_true",
        help="Opt-in ONLY: also disallow CCBot in robots.txt (also affects open-weight Common Crawl labs)",
    )
    parser.add_argument(
        "--block-user-fetch",
        action="store_true",
        help="Opt-in ONLY: also block Claude-User and Claude-SearchBot (off by default to protect end-users)",
    )
    parser.add_argument("--out", help="Optional output directory to write generated files")
    args = parser.parse_args()

    bundle = build_bundle(args)
    if args.out:
        out_dir = pathlib.Path(args.out)
        out_dir.mkdir(parents=True, exist_ok=True)
        for name, content in bundle.items():
            (out_dir / name).write_text(content, encoding="utf-8")
        print(f"Wrote {len(bundle)} files to {out_dir.resolve()}")
    else:
        print(json.dumps(bundle, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
