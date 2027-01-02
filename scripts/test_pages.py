"""Offline regression tests for the Pages build."""

import json
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest
from unittest.mock import patch
import xml.etree.ElementTree as ET

import yaml

import generate_nexus_card as cards
import validate_world as validator


class PassportTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name).resolve()
        self.docs = self.root / "docs"
        self.docs.mkdir()
        self.registry = self.docs / "builders.json"
        self.directory = self.docs / "cards"
        self.enterContext(patch.object(cards, "BUILDERS_FILE", self.registry))
        self.enterContext(patch.object(cards, "CARDS_DIR", self.directory))
        self.enterContext(patch.object(validator, "ROOT", self.root))
        self.enterContext(patch.object(validator, "REQUIRED_FILES", []))
        self.enterContext(patch("builtins.print"))

    def register(self, *entries):
        self.registry.write_text(json.dumps({"architects": entries}), encoding="utf-8")

    def test_invalid_handles_fail_in_both_commands(self):
        outside = self.docs / "other.svg"
        outside.write_text("<svg/>", encoding="utf-8")
        for handle in ("../other", r"..\other", "", "A" * 40, "NUL", None):
            with self.subTest(handle=handle):
                self.register({"handle": handle})
                with self.assertRaises(ValueError):
                    cards.main()
                self.assertEqual(validator.main(), 1)
                self.assertEqual(outside.read_text(encoding="utf-8"), "<svg/>")

    def test_redirected_card_or_directory_is_rejected(self):
        outside = self.root / "other"
        outside.mkdir()
        target = outside / "Alice.svg"
        target.write_text("<svg/>", encoding="utf-8")
        self.register({"handle": "Alice"})
        if os.name == "nt":
            # Windows 一般帳號也能建立 junction 與硬連結。
            subprocess.run(["node", "-e", "require('fs').symlinkSync(process.argv[1], process.argv[2], 'junction')",
                            str(outside), str(self.directory)], check=True)
        else:
            self.directory.symlink_to(outside, target_is_directory=True)
        with self.assertRaises(ValueError):
            cards.main()
        self.assertEqual(validator.main(), 1)
        if os.name == "nt":
            self.directory.rmdir()
        else:
            self.directory.unlink()
        self.directory.mkdir()
        card = self.directory / "Alice.svg"
        if os.name == "nt":
            card.hardlink_to(target)
        else:
            card.symlink_to(target)
        with self.assertRaises(ValueError):
            cards.main()
        self.assertEqual(validator.main(), 1)
        self.assertEqual(target.read_text(encoding="utf-8"), "<svg/>")

    def test_validate_before_replacing_existing_cards(self):
        self.register({"handle": "Seed-1", "display_name": "甲 & <乙>"})
        cards.main()
        card = self.directory / "Seed-1.svg"
        original = card.read_bytes()
        self.assertIn("甲 & <乙>", "".join(ET.fromstring(original).itertext()))
        self.assertEqual(validator.main(), 0)
        self.register({"handle": "Seed-1"}, {"handle": "Bob", "role": "bad\x01"})
        with self.assertRaises(ValueError):
            cards.main()
        self.assertEqual(card.read_bytes(), original)
        self.assertFalse((self.directory / "Bob.svg").exists())
        card.write_text("<svg>", encoding="utf-8")
        self.assertEqual(validator.main(), 1)


class HomepageTests(unittest.TestCase):
    def test_job_permissions_and_action_pins(self):
        root = Path(__file__).resolve().parents[1]
        workflow = yaml.safe_load((root / ".github/workflows/deploy-pages.yml").read_text(encoding="utf-8"))
        jobs = workflow["jobs"]
        self.assertEqual(workflow["permissions"], {})
        self.assertEqual(jobs["build-and-sync"]["permissions"], {"contents": "write", "pages": "read"})
        self.assertEqual(jobs["deploy"]["permissions"], {"pages": "write", "id-token": "write"})
        for job in jobs.values():
            for step in job["steps"]:
                if "uses" in step:
                    self.assertRegex(step["uses"], r"@[0-9a-f]{40}$")

    def test_literal_titles_survive_two_syncs(self):
        root = Path(__file__).resolve().parents[1]
        with tempfile.TemporaryDirectory(dir=root) as tmp:
            site = Path(tmp)
            script = site / "scripts/update_pages_data.mjs"
            script.parent.mkdir()
            shutil.copyfile(root / "scripts" / script.name, script)
            docs = site / "docs"
            (docs / "data").mkdir(parents=True)
            (docs / "builders.json").write_text("{}", encoding="utf-8")
            title = "A $& $1 $2 $$ <tag>"
            telemetry = {"open_prs": [{"title": title, "number": 1, "updated_at": "2026-01-01",
                                       "author": "Alice", "url": "https://example.org/1"}]}
            (docs / "data/telemetry.json").write_text(json.dumps(telemetry), encoding="utf-8")
            pages = ["index.html", "en/index.html", "ja/index.html"]
            for page in pages:
                (docs / page).parent.mkdir(exist_ok=True)
                shutil.copyfile(root / "docs" / page, docs / page)
            for run in range(2):
                subprocess.run(["node", str(script)], env={**os.environ, "OFFLINE": "1"}, check=True)
                rendered = [(docs / page).read_text(encoding="utf-8") for page in pages]
                for html in rendered:
                    self.assertEqual(html.count("<!-- BOT:START:RFC_LIST -->"), 1)
                    self.assertEqual(html.count("<!-- BOT:END:RFC_LIST -->"), 1)
                    self.assertIn("A $&amp; $1 $2 $$ &lt;tag&gt;", html)
                if run:
                    self.assertEqual(rendered, previous)
                previous = rendered


if __name__ == "__main__":
    unittest.main()
