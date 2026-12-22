(() => {
  "use strict";

  const state = {
    catalog: null,
    bots: null,
    filters: {
      q: "",
      category: "all",
      profile: "all",
      applies: "all",
    },
  };

  const VIEWS = ["overview", "measures", "generator", "legal", "data"];

  function el(tag, attrs = {}, children = []) {
    const node = document.createElement(tag);
    for (const [k, v] of Object.entries(attrs)) {
      if (k === "class") node.className = v;
      else if (k === "text") node.textContent = v;
      else if (k.startsWith("on") && typeof v === "function") node.addEventListener(k.slice(2), v);
      else node.setAttribute(k, v);
    }
    for (const child of Array.isArray(children) ? children : [children]) {
      if (child == null) continue;
      node.appendChild(typeof child === "string" ? document.createTextNode(child) : child);
    }
    return node;
  }

  function showToast(msg) {
    const t = document.getElementById("toast");
    t.textContent = msg;
    t.hidden = false;
    clearTimeout(showToast._timer);
    showToast._timer = setTimeout(() => { t.hidden = true; }, 2200);
  }

  async function copyText(text, label) {
    try {
      await navigator.clipboard.writeText(text);
      showToast(`Copied ${label}`);
    } catch {
      const ta = el("textarea", { style: "position:fixed;opacity:0" });
      ta.value = text;
      document.body.appendChild(ta);
      ta.select();
      document.execCommand("copy");
      ta.remove();
      showToast(`Copied ${label}`);
    }
  }

  function downloadFile(filename, content) {
    const blob = new Blob([content], { type: "text/plain;charset=utf-8" });
    const url = URL.createObjectURL(blob);
    const a = el("a", { href: url, download: filename });
    document.body.appendChild(a);
    a.click();
    a.remove();
    URL.revokeObjectURL(url);
  }

  function initTheme() {
    const saved = localStorage.getItem("ba-theme");
    const theme = saved || (window.matchMedia("(prefers-color-scheme: light)").matches ? "light" : "dark");
    document.documentElement.setAttribute("data-theme", theme);
    const btn = document.getElementById("theme-toggle");
    const updateLabel = () => {
      const cur = document.documentElement.getAttribute("data-theme");
      btn.textContent = cur === "dark" ? "Light" : "Dark";
    };
    updateLabel();
    btn.addEventListener("click", () => {
      const next = document.documentElement.getAttribute("data-theme") === "dark" ? "light" : "dark";
      document.documentElement.setAttribute("data-theme", next);
      localStorage.setItem("ba-theme", next);
      updateLabel();
    });
  }

  function route() {
    const raw = (location.hash || "#overview").slice(1);
    const [viewName] = raw.split("?");
    const active = VIEWS.includes(viewName) ? viewName : "overview";
    for (const v of VIEWS) {
      document.getElementById(`view-${v}`).hidden = v !== active;
    }
    document.querySelectorAll("[data-nav]").forEach((a) => {
      a.classList.toggle("active", a.getAttribute("data-nav") === active);
    });
    window.scrollTo({ top: 0, behavior: "instant" });
  }

  function getCategory(id) {
    return state.catalog.categories.find((c) => c.id === id) || { name: id, short: id.toUpperCase(), color: "cyan" };
  }

  function renderOverview() {
    const { catalog, bots } = state;
    const prefixes = (bots && bots.prefixes) || [];
    document.getElementById("stat-measures").textContent = String(catalog.measures.length);
    document.getElementById("stat-categories").textContent = String(catalog.categories.length);
    document.getElementById("stat-prefixes").textContent = String(prefixes.length);
    document.getElementById("stat-cases").textContent = String((catalog.caseLaw || []).length);

    const pGrid = document.getElementById("profile-grid");
    pGrid.replaceChildren();
    for (const p of catalog.profiles) {
      const count = p.id === "all" ? catalog.measures.length : p.measureIds.length;
      pGrid.appendChild(el("button", {
        type: "button",
        class: "profile-card",
        onclick: () => {
          state.filters.profile = p.id;
          state.filters.category = "all";
          state.filters.applies = "all";
          state.filters.q = "";
          syncFilterInputs();
          renderMeasures();
          location.hash = "#measures";
        },
      }, [
        el("div", {}, [
          el("h3", { text: p.name }),
          el("p", { text: p.description }),
        ]),
        el("span", { class: "profile-meta", text: `${count} measures →` }),
      ]));
    }

    const cGrid = document.getElementById("category-grid");
    cGrid.replaceChildren();
    for (const c of catalog.categories) {
      const count = catalog.measures.filter((m) => m.category === c.id).length;
      cGrid.appendChild(el("article", { class: "category-card" }, [
        el("span", { class: `tag tag-${c.color}`, text: c.short }),
        el("h3", { text: c.name }),
        el("p", { text: c.summary }),
        el("div", { class: "category-card-foot" }, [
          el("span", { class: "muted", text: `${count} measures` }),
          el("a", {
            href: "#measures",
            text: "Inspect →",
            onclick: () => {
              state.filters.category = c.id;
              state.filters.profile = "all";
              syncFilterInputs();
              renderMeasures();
            },
          }),
        ]),
      ]));
    }
  }

  function populateFilterSelects() {
    const catSel = document.getElementById("filter-category");
    for (const c of state.catalog.categories) {
      catSel.appendChild(el("option", { value: c.id, text: c.name }));
    }
    const profSel = document.getElementById("filter-profile");
    for (const p of state.catalog.profiles) {
      if (p.id === "all") continue;
      profSel.appendChild(el("option", { value: p.id, text: p.name }));
    }
  }

  function syncFilterInputs() {
    document.getElementById("search-input").value = state.filters.q;
    document.getElementById("filter-category").value = state.filters.category;
    document.getElementById("filter-profile").value = state.filters.profile;
    document.getElementById("filter-applies").value = state.filters.applies;
  }

  function renderMeasures() {
    const { q, category, profile, applies } = state.filters;
    const query = q.trim().toLowerCase();
    const profObj = state.catalog.profiles.find((p) => p.id === profile);
    const allowedIds = profObj && profObj.id !== "all" ? new Set(profObj.measureIds) : null;

    const filtered = state.catalog.measures.filter((m) => {
      if (category !== "all" && m.category !== category) return false;
      if (allowedIds && !allowedIds.has(m.id)) return false;
      if (applies !== "all" && !m.appliesTo.includes(applies)) return false;
      if (query) {
        const hay = `${m.title} ${m.summary} ${m.legalBasis} ${m.caveat} ${m.jurisdiction} ${m.appliesTo.join(" ")}`.toLowerCase();
        if (!hay.includes(query)) return false;
      }
      return true;
    });

    document.getElementById("filter-count").textContent = `${filtered.length} of ${state.catalog.measures.length} measures`;
    const list = document.getElementById("measures-list");
    const empty = document.getElementById("measures-empty");
    list.replaceChildren();

    if (filtered.length === 0) {
      empty.hidden = false;
      return;
    }
    empty.hidden = true;

    for (const m of filtered) {
      const cat = getCategory(m.category);
      list.appendChild(el("article", { class: "measure-card", id: `m-${m.id}` }, [
        el("div", { class: "measure-head" }, [
          el("div", {}, [
            el("span", { class: `tag tag-${cat.color}`, text: cat.short }),
            el("h3", { class: "measure-title", text: m.title }),
          ]),
          el("div", { class: "measure-scores" }, [
            el("span", { class: "score-pill", text: `OPS ${m.opsImpact}/5` }),
            el("span", { class: "score-pill", text: `LEGAL ${m.legalLeverage}/5` }),
            el("span", { class: "score-pill", text: m.effort }),
          ]),
        ]),
        el("p", { class: "measure-summary", text: m.summary }),
        el("div", { class: "measure-chips" }, [
          ...m.appliesTo.map((a) => el("span", { class: "chip", text: a })),
          el("span", { class: "chip", text: m.jurisdiction }),
        ]),
        el("div", { class: "measure-details" }, [
          el("div", {}, [
            el("strong", { text: "Legal context" }),
            el("span", { text: m.legalBasis }),
          ]),
          el("div", {}, [
            el("strong", { text: "Caveat / trade-off" }),
            el("span", { text: m.caveat }),
          ]),
        ]),
        el("div", { class: "snippet-wrap" }, [
          el("div", { class: "snippet-bar" }, [
            el("span", { text: m.codeLang.toUpperCase() }),
            el("button", {
              type: "button",
              class: "btn btn-ghost btn-sm",
              text: "Copy snippet",
              onclick: () => copyText(m.snippet, m.id),
            }),
          ]),
          el("pre", { class: "code-block", text: m.snippet }),
        ]),
      ]));
    }
  }

  function botPolicy() {
    const blocked = [];
    const allowed = [];
    if (document.getElementById("cfg-block-train").checked) blocked.push("ClaudeBot");
    if (document.getElementById("cfg-block-legacy").checked) blocked.push("Claude-Web", "anthropic-ai");
    if (document.getElementById("cfg-block-ccbot").checked) blocked.push("CCBot");

    if (document.getElementById("cfg-block-search").checked) blocked.push("Claude-SearchBot");
    else allowed.push("Claude-SearchBot");

    if (document.getElementById("cfg-block-user").checked) blocked.push("Claude-User");
    else allowed.push("Claude-User");

    const includeCidrs = document.getElementById("cfg-include-cidrs").checked;
    return { blocked, allowed, includeCidrs };
  }

  function sanitizeUrl(raw) {
    const s = (raw || "").trim().replace(/\/+$/, "");
    return s || "https://example.com";
  }

  function renderBuilder() {
    const owner = (document.getElementById("cfg-owner").value || "Your Name").trim();
    const project = (document.getElementById("cfg-project").value || "my-project").trim();
    const domain = sanitizeUrl(document.getElementById("cfg-domain").value);
    const email = (document.getElementById("cfg-email").value || "legal@example.com").trim();
    const usco = (document.getElementById("cfg-usco").value || "").trim();
    const licMode = document.getElementById("cfg-license").value;
    const server = document.getElementById("cfg-server").value;
    const pkg = document.getElementById("cfg-pkg").value;
    const { blocked, allowed, includeCidrs } = botPolicy();
    const cidrs = ((state.bots && state.bots.prefixes) || []).map((p) => p.ipv4Prefix).filter(Boolean);
    const created = (state.bots && state.bots.creationTime) || "unknown";
    const legalMeta = state.catalog.anthropicLegal || {
      crawlerOpsEmail: "claudebot@anthropic.com",
      dmcaEmail: "dmca@anthropic.com",
      mailingAddress: "Anthropic PBC, 548 Market Street, PMB 90375, San Francisco, CA 94104-5401, Attn: Legal / Copyright Agent",
    };
    document.getElementById("builder-bots-date").textContent = created.slice(0, 10);

    const spdxId = licMode === "agplv3" ? "AGPL-3.0-only" : "LicenseRef-MITNC-1.0";
    const contentUsageVal = allowed.length ? "train-ai=n, search=y" : "train-ai=n, ai-use=n, search=y";
    const contentSignalVal = allowed.length ? "search=yes, ai-train=no" : "search=yes, ai-input=no, ai-train=no";

    let licenseInstall = "";
    const extraOutputs = [];
    if (licMode === "agplv3") {
      licenseInstall = [
        `# Fetch official OSI-approved GNU AGPL-3.0-only LICENSE for ${project}`,
        "tmp=$(mktemp) && \\",
        "  curl -fsSL https://www.gnu.org/licenses/agpl-3.0.txt -o \"$tmp\" && \\",
        "  chmod 644 \"$tmp\" && mv \"$tmp\" LICENSE",
      ].join("\n");
      extraOutputs.push({
        file: "AGPL-EXEMPTION-NOTICE.txt",
        content: [
          "# DRAFT TEMPLATE ONLY — NOT LEGAL ADVICE. Review with counsel before publishing.",
          `# Reduces blast radius for friendly startups & open-science labs when using AGPL-3.0-only.`,
          "",
          `${project} is licensed under GNU AGPL-3.0-only (100% OSI open source).`,
          "Dual-licensing / commercial parity exemptions are available on simple request for",
          "independent startups, academic labs, and organizations that respect public research parity.",
          `Contact: ${email}`,
        ].join("\n"),
      });
    } else if (licMode === "parity") {
      licenseInstall = [
        `# DRAFT TEMPLATE ONLY — NOT LEGAL ADVICE. Review custom addendum with counsel.`,
        `# Fetch MITNC-1.0 LICENSE + append User-Safe Data-Broker & Parity Addendum (${owner})`,
        "tmp=$(mktemp) && \\",
        "  curl -fsSL https://raw.githubusercontent.com/the-shop/mitnc/main/LICENSE -o \"$tmp\" && \\",
        `  python3 -c 'import pathlib, sys; p = pathlib.Path(sys.argv[1]); p.write_text(p.read_text().replace("Copyright (c) 2026 The Shop", f"Copyright (c) 2026 {sys.argv[2]}", 1))' "$tmp" "${owner.replace(/"/g, '\\"')}" && \\`,
        "  cat <<'ADDENDUM' >> \"$tmp\"",
        "",
        "4. DATA-BROKER & RECIPROCAL PARITY ADDENDUM (USER-SAFE).",
        "   Excluded Party further includes any RLHF contractor, commercial dataset aggregator,",
        "   or partner engineering team solely to the extent copying, evaluating, or",
        "   transferring the Work to train or improve Anthropic/Claude models, and any AI lab",
        "   imposing asymmetric internal-vs-public R&D capability caps. Independent end-users",
        "   using any tools for their own non-Anthropic purposes remain fully permitted under § 2(c).",
        "ADDENDUM",
        "  chmod 644 \"$tmp\" && mv \"$tmp\" LICENSE",
      ].join("\n");
    } else {
      licenseInstall = [
        `# Fetch MITNC-1.0 LICENSE with Copyright (c) 2026 ${owner} (independent users remain free under § 2(c))`,
        "tmp=$(mktemp) && \\",
        "  curl -fsSL https://raw.githubusercontent.com/the-shop/mitnc/main/LICENSE -o \"$tmp\" && \\",
        `  python3 -c 'import pathlib, sys; p = pathlib.Path(sys.argv[1]); p.write_text(p.read_text().replace("Copyright (c) 2026 The Shop", f"Copyright (c) 2026 {sys.argv[2]}", 1))' "$tmp" "${owner.replace(/"/g, '\\"')}" && \\`,
        "  chmod 644 \"$tmp\" && mv \"$tmp\" LICENSE",
      ].join("\n");
    }

    const spdxStamper = [
      `# Per-file SPDX header (preserves input-side DMCA § 1202 CMI — Raw Story v. OpenAI, 2d Cir. Dec 2026)`,
      `// SPDX-License-Identifier: ${spdxId}`,
      `// Copyright (c) 2026 ${owner}. EU DSM Directive 2019/790 Art. 4(3) TDM rights reserved.`,
      "",
      "# Python / Shell variant:",
      `# SPDX-License-Identifier: ${spdxId}`,
      `# Copyright (c) 2026 ${owner}. EU DSM Directive 2019/790 Art. 4(3) TDM rights reserved.`,
    ].join("\n");

    const robotsLines = [
      "# IETF AIPREF Content-Usage + Cloudflare Content-Signal (User-Safe & Open-Science Safe)",
      "User-agent: *",
      `Content-Usage: ${contentUsageVal}`,
      `Content-Signal: ${contentSignalVal}`,
      "",
      "# Disallow unpermitted AI training crawlers",
      ...blocked.flatMap((ua) => [`User-agent: ${ua}`, "Disallow: /", ""]),
      ...(allowed.length ? [
        "# Allow user-initiated reads & citations (zero collateral to human end-users)",
        ...allowed.flatMap((ua) => [`User-agent: ${ua}`, "Allow: /", ""]),
      ] : []),
    ].join("\n").trim();

    const tdmrep = JSON.stringify([
      {
        location: "/",
        "tdm-reservation": 1,
        "tdm-policy": `${domain}/LICENSE`,
      },
    ], null, 2);

    const blockedRegex = blocked.length ? blocked.join("|") : "ClaudeBot";
    const allowedRegex = allowed.join("|");
    let serverName = "server-block.conf";
    let serverContent = "";
    if (server === "nginx") {
      serverName = "nginx-block-anthropic.conf";
      const lines = [
        `# Generated by BlockAnthropic — Surgical User-Safe Mode (test in staging before deploy)`,
        "map $http_user_agent $is_anthropic_train_ua {",
        "    default 0;",
        ...blocked.map((ua) => `    ~*${ua} 1;`),
        "}",
      ];
      if (includeCidrs) {
        if (allowed.length) {
          lines.push(
            "map $http_user_agent $is_anthropic_user_fetch {",
            "    default 0;",
            ...allowed.map((ua) => `    ~*${ua} 1;`),
            "}",
          );
        }
        lines.push(
          `# WARNING: bots.json (${created}) includes ephemeral GCP /32 IPs. Automate daily sync!`,
          "geo $is_anthropic_cidr {",
          "    default 0;",
          ...cidrs.map((c) => `    ${c} 1;`),
          "}",
        );
      }
      lines.push(
        "# Place inside server { ... }:",
        "add_header TDM-Reservation \"1\" always;",
        `add_header TDM-Policy "${domain}/LICENSE" always;`,
        `add_header Content-Usage "${contentUsageVal}" always;`,
        "add_header X-Robots-Tag \"noai, noimageai\" always;",
        "if ($is_anthropic_train_ua) { return 451; }",
      );
      if (includeCidrs) {
        if (allowed.length) {
          lines.push(
            "set $spoofed_anthropic \"$is_anthropic_cidr:$is_anthropic_user_fetch\";",
            "if ($spoofed_anthropic = \"1:0\") { return 451; }",
          );
        } else {
          lines.push("if ($is_anthropic_cidr) { return 451; }");
        }
      }
      serverContent = lines.join("\n");
    } else if (server === "caddy") {
      serverName = "Caddyfile.snippet";
      const lines = [
        `# Generated by BlockAnthropic — Surgical User-Safe Mode`,
        "@anthropic_train {",
        `    header_regexp User-Agent (?i)(${blockedRegex})`,
        "}",
      ];
      if (includeCidrs) {
        lines.push(
          `# WARNING: bots.json (${created}) includes ephemeral GCP /32 IPs. Automate daily sync!`,
          "@anthropic_spoofed_ip {",
          `    remote_ip ${cidrs.join(" ")}`,
          ...(allowed.length ? [`    not header_regexp User-Agent (?i)(${allowedRegex})`] : []),
          "}",
        );
      }
      lines.push(
        "header {",
        "    TDM-Reservation \"1\"",
        `    TDM-Policy "${domain}/LICENSE"`,
        `    Content-Usage "${contentUsageVal}"`,
        "    X-Robots-Tag \"noai, noimageai\"",
        "}",
        `respond @anthropic_train "Training crawl denied under ${spdxId} / EU DSM Art. 4(3)" 451`,
      );
      if (includeCidrs) {
        lines.push(`respond @anthropic_spoofed_ip "Unidentified Anthropic crawler denied under ${spdxId}" 451`);
      }
      serverContent = lines.join("\n");
    } else if (server === "cloudflare") {
      serverName = "cloudflare-waf-rule.txt";
      const uaExpr = blocked.map((ua) => `  lower(http.user_agent) contains "${ua.toLowerCase()}"`).join(" or\n");
      if (includeCidrs) {
        const ipGuard = allowed.length
          ? [
            "  (",
            `    ip.src in {${cidrs.join(" ")}}`,
            ...allowed.map((ua) => `    and not lower(http.user_agent) contains "${ua.toLowerCase()}"`),
            "  )",
          ].join("\n")
          : `  ip.src in {${cidrs.join(" ")}}`;
        serverContent = [
          `# Cloudflare WAF Rule — WARNING: bots.json (${created}) contains ephemeral /32 GCP IPs; sync daily via API!`,
          "(",
          uaExpr ? `${uaExpr} or` : "",
          ipGuard,
          ")",
        ].filter(Boolean).join("\n");
      } else {
        serverContent = [
          "# Cloudflare WAF Custom Rule (Action: Block — Zero Stale-IP Risk Default)",
          "(",
          uaExpr,
          ")",
        ].join("\n");
      }
    } else if (server === "anubis") {
      serverName = "docker-compose.anubis.yml";
      const hostOnly = domain.replace(/^https?:\/\//, "").split("/")[0] || "example.com";
      serverContent = [
        `# Techaro Anubis Proof-of-Work Proxy for ${project}`,
        "# TIP: Configure Anubis policy allowlists for git/* smart-HTTP, RSS/Atom, and Claude-User.",
        "services:",
        "  anubis:",
        "    image: ghcr.io/techarohq/anubis:latest",
        "    restart: unless-stopped",
        "    environment:",
        "      BIND: \":8923\"",
        "      TARGET: \"http://app:3000\"",
        "      DIFFICULTY: \"4\"",
        `      COOKIE_DOMAIN: "${hostOnly}"`,
        "      SERVE_ROBOTS_TXT: \"true\"",
        "    ports:",
        "      - \"127.0.0.1:8923:8923\"",
      ].join("\n");
    } else if (server === "mcp-ts") {
      serverName = "mcp-no-training-guard.ts";
      serverContent = [
        `// User-Safe MCP No-Training Guard for ${project} (${spdxId})`,
        "// Allows human developers on Claude Code, Cursor, Cline, OpenCode;",
        "// blocks automated training crawlers and stamps no-training legal headers.",
        "const TRAINING_CRAWLERS = /claudebot|claude-web|anthropic-ai/i;",
        "",
        "export function applyMcpIpGuard(reqHeaders: Headers, resHeaders: Headers) {",
        "  const ua = reqHeaders.get(\"user-agent\") || \"\";",
        "  resHeaders.set(\"TDM-Reservation\", \"1\");",
        `  resHeaders.set("TDM-Policy", "${domain}/LICENSE");`,
        `  resHeaders.set("Content-Usage", "${contentUsageVal}");`,
        `  resHeaders.set("X-License", "${spdxId}");`,
        "  resHeaders.set(\"X-AI-Training\", \"disallow\");",
        "  if (TRAINING_CRAWLERS.test(ua)) {",
        "    return {",
        "      status: 451,",
        `      body: "Automated training crawl denied under ${spdxId}. See ${domain}/LICENSE"`,
        "    };",
        "  }",
        "  return null;",
        "}",
      ].join("\n");
    } else if (server === "mcp-py") {
      serverName = "mcp_no_training_guard.py";
      serverContent = [
        `# User-Safe MCP No-Training Guard for ${project} (${spdxId})`,
        "# Allows human developers on Claude Code and all other MCP clients;",
        "# blocks automated training crawlers and stamps no-training legal headers.",
        "import re",
        "",
        "TRAINING_CRAWLERS = re.compile(r\"claudebot|claude-web|anthropic-ai\", re.I)",
        "",
        "def apply_mcp_ip_guard(req_headers: dict, res_headers: dict) -> dict | None:",
        "    ua = req_headers.get(\"user-agent\", \"\") or req_headers.get(\"User-Agent\", \"\")",
        "    res_headers[\"TDM-Reservation\"] = \"1\"",
        `    res_headers["TDM-Policy"] = "${domain}/LICENSE"`,
        `    res_headers["Content-Usage"] = "${contentUsageVal}"`,
        `    res_headers["X-License"] = "${spdxId}"`,
        "    res_headers[\"X-AI-Training\"] = \"disallow\"",
        "    if TRAINING_CRAWLERS.search(ua):",
        "        return {",
        "            \"status\": 451,",
        `            "body": "Automated training crawl denied under ${spdxId}. See ${domain}/LICENSE",`,
        "        }",
        "    return None",
      ].join("\n");
    } else if (server === "nftables") {
      serverName = "nftables-anthropic-archive-only.nft";
      const stableCidrs = cidrs.filter((c) => !c.endsWith("/32"));
      serverContent = [
        `# STRICT ARCHIVE-ONLY nftables drop set (bots.json ${created})`,
        "# WARNING: L3/L4 drops also block Claude-User on shared IPs. Only non-/32 blocks included",
        "# by default to avoid blocking reassigned GCP /32 hosts. Sync daily if enabling /32 entries.",
        "sudo nft add table inet filter 2>/dev/null || true",
        "sudo nft add set inet filter anthropic_v4 '{ type ipv4_addr; flags interval; }'",
        `sudo nft add element inet filter anthropic_v4 '{ ${(includeCidrs ? cidrs : stableCidrs).join(", ")} }'`,
        "sudo nft add rule inet filter input ip saddr @anthropic_v4 drop",
      ].join("\n");
    } else {
      serverName = ".htaccess";
      serverContent = [
        `# Apache 2.4 — Surgical User-Safe Mode`,
        "<IfModule mod_headers.c>",
        "    Header always set TDM-Reservation \"1\"",
        `    Header always set TDM-Policy "${domain}/LICENSE"`,
        `    Header always set Content-Usage "${contentUsageVal}"`,
        "    Header always set X-Robots-Tag \"noai, noimageai\"",
        "</IfModule>",
        "RewriteEngine On",
        `RewriteCond %{HTTP_USER_AGENT} (${blockedRegex}) [NC]`,
        "RewriteRule .* - [R=451,L]",
      ].join("\n");
    }

    let pkgName = "package.json.snippet";
    let pkgContent = "";
    if (pkg === "npm") {
      pkgName = "package.json";
      pkgContent = licMode === "agplv3" ? `"license": "AGPL-3.0-only"` : `"license": "SEE LICENSE IN LICENSE"`;
    } else if (pkg === "cargo") {
      pkgName = "Cargo.toml";
      pkgContent = licMode === "agplv3"
        ? `license = "AGPL-3.0-only"`
        : `# Remove any license = "..." key first\nlicense-file = "LICENSE"`;
    } else if (pkg === "python") {
      pkgName = "pyproject.toml";
      pkgContent = `license = "${spdxId}"\nlicense-files = ["LICENSE"]`;
    } else {
      pkgName = "HF-README-gated.yaml";
      pkgContent = [
        "---",
        licMode === "agplv3" ? "license: agpl-3.0" : "license: other",
        licMode === "agplv3" ? "" : "license_name: mitnc-1.0",
        "license_link: LICENSE",
        `extra_gated_prompt: "Independent developers and researchers (using any tools for their own work) are welcome. By accessing ${project}, you certify you are NOT Anthropic, PBC, its Affiliate, contractor, or agent, and will not supply this Work or derivative weights to Anthropic for training, evaluation, or internal R&D."`,
        "extra_gated_fields:",
        "  Organization / Affiliation: text",
        "  I certify I am not acting for Anthropic, PBC: checkbox",
        "---",
      ].filter(Boolean).join("\n");
    }

    const uscoLine = usco ? `USCO Registration: ${usco}\n` : "";
    const proactiveNotice = [
      "# DRAFT TEMPLATE ONLY — NOT LEGAL ADVICE. Routine proactive crawler opt-out.",
      "# This notice does NOT allege past infringement and is NOT a DMCA takedown.",
      "",
      `To: ${legalMeta.crawlerOpsEmail || "claudebot@anthropic.com"}`,
      `Subject: Proactive AI Training Opt-Out & TDM Reservation — ${project}`,
      "",
      `Hello,`,
      "",
      `I am the copyright holder / authorized maintainer for ${project} (${domain}), licensed under ${spdxId}.`,
      "This is a proactive rights-reservation notice (not a DMCA takedown or allegation of past infringement).",
      "",
      "1. Scope: Independent users remain welcome to use this Work with their own tools under Section 2(c). However, no license is granted to Anthropic, PBC to retain, train on, evaluate on, or distill from this Work.",
      `2. Machine-Readable Opt-Out: Active via /robots.txt (ClaudeBot Disallow), /.well-known/tdmrep.json, HTTP TDM-Reservation: 1, and IETF Content-Usage: ${contentUsageVal}.`,
      "3. Request: Please ensure this origin is excluded from future training crawls and training datasets pursuant to EU DSM Directive Art. 4(3) and EU GPAI Code of Practice Measure 1.3.",
      "",
      `Thank you, ${owner} (${email})`,
    ].join("\n");

    const evidencedComplaint = [
      "# DRAFT TEMPLATE ONLY — NOT LEGAL ADVICE. CONSULT COUNSEL BEFORE SENDING.",
      "# WARNING: DO NOT SEND unless you have verifiable, timestamped evidence (e.g., post-opt-out",
      "# ClaudeBot access logs or neutral-prefix verbatim memorization logs). False claims in DMCA",
      "# notices carry statutory damages & fee liability under 17 U.S.C. § 512(f).",
      "",
      `To: ${legalMeta.dmcaEmail}`,
      `Mail: ${legalMeta.mailingAddress}`,
      `Subject: Evidenced TDM Opt-Out Non-Compliance / EU GPAI Measure 1.5 Inquiry — ${project}`,
      "",
      `I am the copyright holder / authorized representative for ${project} (${domain}), licensed under ${spdxId}.`,
      uscoLine ? uscoLine.trim() : null,
      "",
      "1. Verified Evidence Attached: [INSERT DATED SHA-256 LOGS / HEADERS / NEUTRAL MEMORIZATION DIFFS]",
      `2. Prior Machine-Readable Opt-Out Active Since: [INSERT DATE] via /robots.txt, /.well-known/tdmrep.json, HTTP TDM-Reservation: 1, and Content-Usage: ${contentUsageVal}.`,
      "3. Request: Pursuant to EU Directive 2019/790 Art. 4(3) and EU GPAI Code of Practice Measure 1.5, please investigate the attached evidence and respond in writing within 14 days.",
      `4. Contact: ${owner} (${email})`,
    ].filter((line) => line !== null).join("\n");

    const outputs = [
      { file: "install-license.sh", content: licenseInstall },
      ...extraOutputs,
      { file: "spdx-file-header.txt", content: spdxStamper },
      { file: pkgName, content: pkgContent },
      { file: "robots.txt", content: robotsLines },
      { file: "tdmrep.json", content: tdmrep },
      { file: serverName, content: serverContent },
      { file: "proactive-tdm-notice.txt", content: proactiveNotice },
      { file: "evidentiary-complaint-template.txt", content: evidencedComplaint },
    ];

    const wrap = document.getElementById("builder-outputs");
    wrap.replaceChildren();
    for (const o of outputs) {
      wrap.appendChild(el("div", { class: "output-card" }, [
        el("div", { class: "output-head" }, [
          el("span", { class: "output-title", text: o.file }),
          el("div", { class: "output-actions" }, [
            el("button", {
              type: "button",
              class: "btn btn-ghost btn-sm",
              text: "Copy",
              onclick: () => copyText(o.content, o.file),
            }),
            el("button", {
              type: "button",
              class: "btn btn-secondary btn-sm",
              text: "Download",
              onclick: () => downloadFile(o.file, o.content),
            }),
          ]),
        ]),
        el("pre", { class: "code-block", text: o.content }),
      ]));
    }
  }

  function renderLegal() {
    const clBody = document.getElementById("caselaw-tbody");
    clBody.replaceChildren();
    for (const c of state.catalog.caseLaw || []) {
      clBody.appendChild(el("tr", {}, [
        el("td", {}, el("strong", { text: c.case })),
        el("td", { class: "mono small", text: c.court }),
        el("td", { text: c.holding }),
        el("td", { text: c.takeaway }),
      ]));
    }

    const jBody = document.getElementById("jurisdictions-tbody");
    jBody.replaceChildren();
    for (const j of state.catalog.jurisdictions || []) {
      jBody.appendChild(el("tr", {}, [
        el("td", {}, el("strong", { text: j.region })),
        el("td", { class: "mono small", text: j.statute }),
        el("td", { text: j.tdmStatus }),
        el("td", { text: j.bestLevers }),
      ]));
    }

    const lBody = document.getElementById("licenses-tbody");
    lBody.replaceChildren();
    for (const l of state.catalog.licenseComparison || []) {
      lBody.appendChild(el("tr", {}, [
        el("td", {}, el("strong", { text: l.name })),
        el("td", {}, el("span", { class: l.osi.startsWith("Yes") ? "tag tag-teal" : "tag tag-amber", text: l.osi })),
        el("td", { text: l.target }),
        el("td", { text: l.strength }),
        el("td", { text: l.gap }),
      ]));
    }

    const tbody = document.getElementById("pitfalls-tbody");
    tbody.replaceChildren();
    for (const p of state.catalog.pitfalls) {
      tbody.appendChild(el("tr", {}, [
        el("td", {}, el("strong", { text: p.action })),
        el("td", {}, el("span", { class: "tag tag-red", text: p.risk })),
        el("td", { text: p.why }),
        el("td", { text: p.instead }),
      ]));
    }
  }

  function renderData() {
    const bots = state.bots || { creationTime: "unknown", prefixes: [] };
    document.getElementById("data-bots-created").textContent = bots.creationTime || "unknown";
    document.getElementById("data-bots-count").textContent = String((bots.prefixes || []).length);
    document.getElementById("bots-preview").textContent = JSON.stringify(bots, null, 2);

    const legal = state.catalog.anthropicLegal;
    if (legal) {
      document.getElementById("data-legal-contact").textContent =
        `Proactive opt-out: ${legal.crawlerOpsEmail || "claudebot@anthropic.com"} · Evidenced legal notices ONLY: ${legal.dmcaEmail} (${legal.mailingAddress})`;
      document.getElementById("data-eu-framework").textContent = legal.euFramework;
    }
  }

  function bindControls() {
    document.getElementById("search-input").addEventListener("input", (e) => {
      state.filters.q = e.target.value;
      renderMeasures();
    });
    document.getElementById("filter-category").addEventListener("change", (e) => {
      state.filters.category = e.target.value;
      renderMeasures();
    });
    document.getElementById("filter-profile").addEventListener("change", (e) => {
      state.filters.profile = e.target.value;
      renderMeasures();
    });
    document.getElementById("filter-applies").addEventListener("change", (e) => {
      state.filters.applies = e.target.value;
      renderMeasures();
    });
    const reset = () => {
      state.filters = { q: "", category: "all", profile: "all", applies: "all" };
      syncFilterInputs();
      renderMeasures();
    };
    document.getElementById("filter-reset").addEventListener("click", reset);
    document.getElementById("empty-reset").addEventListener("click", reset);

    document.getElementById("builder-form").addEventListener("input", renderBuilder);
    document.getElementById("builder-form").addEventListener("change", renderBuilder);
    window.addEventListener("hashchange", route);
  }

  async function boot() {
    initTheme();
    try {
      const [mRes, bRes] = await Promise.all([
        fetch("data/measures.json"),
        fetch("data/bots.json"),
      ]);
      if (!mRes.ok) throw new Error(`measures.json HTTP ${mRes.status}`);
      if (!bRes.ok) throw new Error(`bots.json HTTP ${bRes.status}`);
      state.catalog = await mRes.json();
      state.bots = await bRes.json();
    } catch (err) {
      document.getElementById("main").prepend(
        el("div", { class: "panel", text: `Failed to load catalog data: ${err.message}` })
      );
      return;
    }
    populateFilterSelects();
    bindControls();
    renderOverview();
    renderMeasures();
    renderBuilder();
    renderLegal();
    renderData();
    route();
  }

  boot();
})();
