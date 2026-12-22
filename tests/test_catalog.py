import json
import pathlib
import subprocess
import sys
import tempfile
import unittest

ROOT = pathlib.Path(__file__).resolve().parent.parent
SKILL_DIR = ROOT / "skills" / "blockanthropic"
sys.path.insert(0, str(ROOT / "scripts"))
import sync_bots  # noqa: E402


class CatalogIntegrityTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.catalog = json.loads((ROOT / "docs/data/measures.json").read_text(encoding="utf-8"))
        cls.bots = json.loads((ROOT / "docs/data/bots.json").read_text(encoding="utf-8"))
        cls.html = (ROOT / "docs/index.html").read_text(encoding="utf-8")

    def test_disclaimer_and_root_license_and_no_pii_or_dead_links(self) -> None:
        disc = (ROOT / "DISCLAIMER.md").read_text(encoding="utf-8")
        self.assertIn("Not Legal Advice", disc)
        self.assertIn("512(f)", disc)
        lic = (ROOT / "LICENSE").read_text(encoding="utf-8")
        self.assertIn("LicenseRef-MITNC-1.0", lic)
        self.assertIn("Copyright (c) 2026 nagisanzenin", lic)
        for p in ROOT.rglob("*"):
            if ".git" in p.parts or "__pycache__" in p.parts or not p.is_file():
                continue
            if p.name == "test_catalog.py":
                continue
            txt = p.read_text(encoding="utf-8", errors="ignore")
            self.assertNotIn("commoncrawl.org/opt-out", txt, f"Dead 404 Common Crawl link in {p}")
            self.assertNotIn("@gmail.com", txt, f"Personal email leaked in {p}")
            self.assertNotIn("/Users/", txt, f"Local host path leaked in {p}")

    def test_categories_and_measures_cross_references(self) -> None:
        cat_ids = {c["id"] for c in self.catalog["categories"]}
        self.assertGreaterEqual(len(cat_ids), 8)
        measure_ids = [m["id"] for m in self.catalog["measures"]]
        self.assertEqual(len(measure_ids), len(set(measure_ids)), "Duplicate measure IDs")
        self.assertGreaterEqual(len(measure_ids), 40)

        valid_applies = {"GitHub", "Self-Hosted", "Docs", "Package", "Dataset", "MCP"}
        for m in self.catalog["measures"]:
            self.assertIn(m["category"], cat_ids)
            self.assertTrue(1 <= m["opsImpact"] <= 5)
            self.assertTrue(1 <= m["legalLeverage"] <= 5)
            self.assertTrue(set(m["appliesTo"]).issubset(valid_applies), f"Unexpected appliesTo in {m['id']}")
            self.assertTrue(m["snippet"].strip())

    def test_profiles_reference_valid_measures(self) -> None:
        mset = {m["id"] for m in self.catalog["measures"]}
        for p in self.catalog["profiles"]:
            for mid in p["measureIds"]:
                self.assertIn(mid, mset, f"Missing measure {mid} in profile {p['id']}")

    def test_legal_tables_populated(self) -> None:
        self.assertGreaterEqual(len(self.catalog["caseLaw"]), 6)
        self.assertGreaterEqual(len(self.catalog["jurisdictions"]), 5)
        self.assertGreaterEqual(len(self.catalog["licenseComparison"]), 3)
        self.assertGreaterEqual(len(self.catalog["pitfalls"]), 10)
        self.assertEqual(self.catalog["anthropicLegal"]["dmcaEmail"], "dmca@anthropic.com")
        self.assertEqual(self.catalog["anthropicLegal"]["crawlerOpsEmail"], "claudebot@anthropic.com")

    def test_bots_json_valid_and_synced_to_skill(self) -> None:
        validated = sync_bots.validate_payload(self.bots)
        self.assertGreaterEqual(len(validated["prefixes"]), 1)
        skill_bots = json.loads((SKILL_DIR / "references/bots.json").read_text(encoding="utf-8"))
        self.assertEqual(self.bots, skill_bots, "Skill bots.json is out of sync with docs/data/bots.json")

    def test_html_dom_hooks_and_zero_collateral_defaults(self) -> None:
        required_ids = [
            "stat-measures",
            "stat-categories",
            "stat-prefixes",
            "stat-cases",
            "profile-grid",
            "category-grid",
            "measures-list",
            "builder-outputs",
            "caselaw-tbody",
            "jurisdictions-tbody",
            "licenses-tbody",
            "pitfalls-tbody",
            "bots-preview",
        ]
        for dom_id in required_ids:
            self.assertIn(f'id="{dom_id}"', self.html, f"Missing HTML id={dom_id}")
        # Zero-collateral defaults: Claude-User, Claude-SearchBot, CCBot, and static CIDRs MUST be unchecked by default
        for opt_in_id in ("cfg-block-user", "cfg-block-search", "cfg-block-ccbot", "cfg-include-cidrs"):
            self.assertIn(f'id="{opt_in_id}" type="checkbox">', self.html, f"{opt_in_id} must be unchecked by default")


class AgentSkillTests(unittest.TestCase):
    def test_skill_frontmatter_and_references(self) -> None:
        skill_md = (SKILL_DIR / "SKILL.md").read_text(encoding="utf-8")
        self.assertTrue(skill_md.startswith("---\n"))
        self.assertIn("name: blockanthropic", skill_md)
        self.assertIn("description:", skill_md)
        for rel in (
            "references/legal-matrix.md",
            "references/supply-chain.md",
            "references/bots.json",
            "scripts/audit_repo.py",
            "scripts/generate_bundle.py",
        ):
            self.assertTrue((SKILL_DIR / rel).is_file(), f"Missing skill asset: {rel}")

    def test_audit_repo_script_smoke(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = pathlib.Path(td)
            (root / "package.json").write_text('{"dependencies":{"@modelcontextprotocol/sdk":"1.0.0"}}', encoding="utf-8")
            (root / "CLAUDE.md").write_text("# workspace notes", encoding="utf-8")
            proc = subprocess.run(
                [sys.executable, str(SKILL_DIR / "scripts/audit_repo.py"), str(root)],
                capture_output=True,
                text=True,
                check=True,
            )
            report = json.loads(proc.stdout)
            self.assertIn("npm", report["ecosystems"])
            self.assertTrue(report["mcp_detected"])
            self.assertIn("CLAUDE.md", report["claude_tool_files"])
            self.assertTrue(report["advisories"])
            self.assertIn("mcp-tooling", report["recommended_profiles"])

    def test_generate_bundle_zero_collateral_and_two_track_notices(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            out_dir = pathlib.Path(td) / "bundle"
            subprocess.run(
                [
                    sys.executable,
                    str(SKILL_DIR / "scripts/generate_bundle.py"),
                    "--owner",
                    "Jane Doe",
                    "--project",
                    "demo-app",
                    "--domain",
                    "https://demo.example.com",
                    "--email",
                    "jane@example.com",
                    "--usco",
                    "TXu-1-234-567",
                    "--license",
                    "agplv3",
                    "--server",
                    "nginx",
                    "--pkg",
                    "npm",
                    "--out",
                    str(out_dir),
                ],
                capture_output=True,
                text=True,
                check=True,
            )
            # AGPL exemption notice emitted to avoid hurting friendly startups
            self.assertTrue((out_dir / "AGPL-EXEMPTION-NOTICE.txt").is_file())
            # Default nginx omits ephemeral GCP /32 IPs unless --include-cidrs is passed
            nginx = (out_dir / "nginx-block-anthropic.conf").read_text(encoding="utf-8")
            self.assertNotIn("34.162.", nginx)
            # Default robots.txt blocks ClaudeBot, allows Claude-User & Claude-SearchBot, does NOT block CCBot
            robots = (out_dir / "robots.txt").read_text(encoding="utf-8")
            self.assertIn("User-agent: ClaudeBot\nDisallow: /", robots)
            self.assertIn("User-agent: Claude-User\nAllow: /", robots)
            self.assertIn("User-agent: Claude-SearchBot\nAllow: /", robots)
            self.assertNotIn("CCBot", robots)
            # Two-track notices cleanly separated
            proactive = (out_dir / "proactive-tdm-notice.txt").read_text(encoding="utf-8")
            self.assertIn("claudebot@anthropic.com", proactive)
            self.assertIn("NOT a DMCA takedown", proactive)
            self.assertNotIn("dmca@anthropic.com", proactive)
            evidenced = (out_dir / "evidentiary-complaint-template.txt").read_text(encoding="utf-8")
            self.assertIn("dmca@anthropic.com", evidenced)
            self.assertIn("512(f)", evidenced)
            self.assertIn("CONSULT COUNSEL BEFORE SENDING", evidenced)
            self.assertIn("TXu-1-234-567", evidenced)


if __name__ == "__main__":
    unittest.main()
