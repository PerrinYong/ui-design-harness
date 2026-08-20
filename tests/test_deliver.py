from __future__ import annotations

import importlib.util
import json
import sys
import tempfile
import unittest
import zipfile
from pathlib import Path
from unittest.mock import patch

from PIL import Image


MODULE_PATH = Path(__file__).resolve().parents[1] / "tools" / "deliver.py"
SPEC = importlib.util.spec_from_file_location("deliver", MODULE_PATH)
assert SPEC and SPEC.loader
deliver = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(deliver)


class DeliveryInterfaceTests(unittest.TestCase):
    def setUp(self) -> None:
        self.tempdir = tempfile.TemporaryDirectory()
        self.root = Path(self.tempdir.name)
        self.workspace_root = self.root / "workspace"
        self.template = self.workspace_root / "_template"
        (self.template / "anchors").mkdir(parents=True)
        (self.template / "work").mkdir()
        (self.template / "output" / "assets").mkdir(parents=True)
        (self.template / "output" / "ui").mkdir()
        (self.template / "brief.md").write_text("# Brief\n", encoding="utf-8")
        (self.template / "style.md").write_text("# Style\n", encoding="utf-8")
        (self.template / "anchors" / "README.md").write_text("# Anchors\n", encoding="utf-8")
        self.constants = patch.multiple(
            deliver,
            REPO_ROOT=self.root,
            WORKSPACE_ROOT=self.workspace_root,
            TEMPLATE=self.template,
        )
        self.constants.start()

    def tearDown(self) -> None:
        self.constants.stop()
        self.tempdir.cleanup()

    def test_init_prompt_collect_and_pack(self) -> None:
        anchor = self.root / "reference.png"
        Image.new("RGB", (64, 64), "red").save(anchor)

        initialized = deliver.init_job(
            "launch-page",
            "Build a launch page.",
            style_text="Quiet editorial minimalism.",
            anchors=[anchor],
        )
        self.assertEqual(initialized["workspace"], "workspace/launch-page")
        workspace = self.workspace_root / "launch-page"
        job = json.loads((workspace / ".job.json").read_text(encoding="utf-8"))
        self.assertEqual(job["anchors"], ["anchors/01-reference.png"])
        self.assertEqual(job["profile"], "ui-canvas")
        self.assertEqual(
            json.loads((workspace / "delivery-spec.json").read_text(encoding="utf-8"))["profile"],
            "ui-canvas",
        )
        self.assertTrue((workspace / "review.json").is_file())
        self.assertIn("launch-page", deliver.build_prompt("launch-page"))
        comparison = workspace / "work" / "directions.png"
        Image.new("RGB", (1200, 800), "white").save(comparison)
        with self.assertRaises(deliver.JobError):
            deliver.build_prompt("launch-page", "continue", "Chosen direction")
        deliver.record_approval(
            "launch-page", "direction", "Perrin",
            choice="Chosen direction", evidence=["work/directions.png"],
        )
        self.assertIn(
            "Chosen direction",
            deliver.build_prompt("launch-page", "continue", "Chosen direction"),
        )

        delivery = workspace / "output" / "delivery"
        (delivery / "ui").mkdir(parents=True)
        (delivery / "assets").mkdir()
        (delivery / "DESIGN.md").write_text("# Design\n", encoding="utf-8")
        (delivery / "README.md").write_text("# Delivery\n", encoding="utf-8")
        (delivery / "ui" / "index.html").write_text("<!doctype html>", encoding="utf-8")
        Image.new("RGB", (390, 844), "white").save(delivery / "ui" / "home-mobile.png")
        Image.new("RGB", (1440, 900), "white").save(delivery / "ui" / "home-desktop.png")
        (delivery / "assets" / "mark.svg").write_text("<svg/>", encoding="utf-8")

        manifest = deliver.collect_delivery("launch-page")
        self.assertTrue(manifest["complete"])
        self.assertEqual(len(manifest["screenshots"]), 2)
        packed = deliver.pack_delivery("launch-page")
        archive = self.root / packed["archive"]
        self.assertTrue(archive.is_file())
        with zipfile.ZipFile(archive) as bundle:
            self.assertIn("manifest.json", bundle.namelist())
            self.assertIn("ui/index.html", bundle.namelist())

    def test_collect_rejects_incomplete_delivery(self) -> None:
        deliver.init_job("incomplete", "Build it.")
        delivery = self.workspace_root / "incomplete" / "output" / "delivery"
        (delivery / "ui").mkdir(parents=True)
        (delivery / "README.md").write_text("# Delivery\n", encoding="utf-8")
        (delivery / "ui" / "index.html").write_text("<!doctype html>", encoding="utf-8")
        Image.new("RGB", (390, 844), "white").save(delivery / "ui" / "only-one.png")

        manifest = deliver.collect_delivery("incomplete")
        self.assertFalse(manifest["complete"])
        self.assertIn("DESIGN.md", manifest["missing"])
        self.assertTrue(any("at least two" in item for item in manifest["missing"]))
        with self.assertRaises(deliver.JobError):
            deliver.pack_delivery("incomplete")

    def test_collect_detects_corrupt_screenshot(self) -> None:
        deliver.init_job("corrupt", "Build it.")
        delivery = self.workspace_root / "corrupt" / "output" / "delivery"
        (delivery / "ui").mkdir(parents=True)
        (delivery / "DESIGN.md").write_text("# Design\n", encoding="utf-8")
        (delivery / "README.md").write_text("# Delivery\n", encoding="utf-8")
        (delivery / "ui" / "index.html").write_text("<!doctype html>", encoding="utf-8")
        Image.new("RGB", (390, 844), "white").save(delivery / "ui" / "home-mobile.png")
        (delivery / "ui" / "home-desktop.png").write_bytes(b"not an image")

        manifest = deliver.collect_delivery("corrupt")
        self.assertFalse(manifest["complete"])
        self.assertEqual(manifest["invalid_screenshots"], ["ui/home-desktop.png"])

    def test_project_name_cannot_escape_workspace(self) -> None:
        for project in ("", ".", "..", "../outside", "nested/name", "CON", "bad name"):
            with self.subTest(project=project):
                with self.assertRaises(deliver.JobError):
                    deliver._workspace(project)

    def test_init_rejects_corrupt_anchor(self) -> None:
        anchor = self.root / "broken.png"
        anchor.write_bytes(b"not an image")
        with self.assertRaises(deliver.JobError):
            deliver.init_job("broken-anchor", "Build it.", anchors=[anchor])
        self.assertFalse((self.workspace_root / "broken-anchor").exists())

    def test_runtime_passes_prompt_safely_without_shell(self) -> None:
        deliver.init_job("runtime-test", "Build it.")
        with self.assertRaises(deliver.JobError):
            deliver.run_agent("runtime-test", "runtime --prompt {prompt}")
        with patch.object(deliver.subprocess, "run") as run:
            run.return_value.returncode = 0
            code = deliver.run_agent(
                "runtime-test",
                'runtime --repo "{repo}" --prompt-file "{prompt_file}"',
            )
        self.assertEqual(code, 0)
        args, kwargs = run.call_args
        self.assertIsInstance(args[0], list)
        self.assertFalse(kwargs["shell"])
        self.assertIn("runtime-test", kwargs["input"])
        self.assertTrue(kwargs["text"])
        self.assertTrue(kwargs["env"]["UI_DESIGN_PROMPT_FILE"].endswith(".prompt-start.txt"))

    def test_production_app_gate_rejects_visual_prototype(self) -> None:
        deliver.init_job("prototype", "Build an app.", profile="production-app")
        workspace = self.workspace_root / "prototype"
        delivery = workspace / "output" / "delivery"
        (delivery / "ui").mkdir(parents=True)
        (delivery / "assets").mkdir()
        (delivery / "DESIGN.md").write_text("# Design\n", encoding="utf-8")
        (delivery / "README.md").write_text("# Delivery\n", encoding="utf-8")
        (delivery / "ui" / "index.html").write_text("<!doctype html>", encoding="utf-8")
        Image.new("RGB", (390, 844), "white").save(delivery / "ui" / "home-mobile.png")
        Image.new("RGB", (1440, 1000), "white").save(delivery / "ui" / "home-desktop.png")
        (delivery / "delivery-spec.json").write_text(
            (workspace / "delivery-spec.json").read_text(encoding="utf-8"), encoding="utf-8"
        )

        manifest = deliver.collect_delivery("prototype")
        self.assertFalse(manifest["complete"])
        self.assertEqual(manifest["profile"], "production-app")
        self.assertTrue(any("screens" in item for item in manifest["missing"]))
        self.assertIn("ui/package.json", manifest["missing"])
        self.assertIn("assets/README.md", manifest["missing"])

    def test_production_app_gate_accepts_complete_evidence(self) -> None:
        deliver.init_job("production", "Build an app.", profile="production-app")
        workspace = self.workspace_root / "production"
        delivery = workspace / "output" / "delivery"
        ui = delivery / "ui"
        assets = delivery / "assets"
        (ui / "src").mkdir(parents=True)
        (ui / "tests").mkdir()
        (ui / "screenshots").mkdir()
        for group in ("brand", "icons", "art"):
            (assets / group).mkdir(parents=True)
            (assets / group / "sample.svg").write_text("<svg/>", encoding="utf-8")
        (assets / "README.md").write_text("# Asset consumers\n", encoding="utf-8")
        (delivery / "DESIGN.md").write_text("# Design\n", encoding="utf-8")
        (delivery / "README.md").write_text("# Delivery\n", encoding="utf-8")
        screens = []
        for screen_id in ("home", "flow", "records"):
            capture = f"ui/screenshots/{screen_id}-mobile.png"
            Image.new("RGB", (390, 844), "white").save(delivery / capture)
            screens.append({"id": screen_id, "route": f"/#{screen_id}", "captures": [capture]})
        spec = {
            "schema": 2,
            "profile": "production-app",
            "creative_mode": "hybrid",
            "visual_master_screens": ["home", "flow", "records"],
            "visual_acceptance_required": True,
            "screens": screens,
            "flows": [{"id": "core", "steps": ["home", "flow", "records"]}],
            "viewports": [
                {"name": "mobile", "width": 390, "height": 844},
                {"name": "desktop", "width": 1440, "height": 1000},
            ],
            "required_states": ["normal", "loading", "empty", "error"],
            "asset_groups": ["brand", "icons", "art"],
            "visual_rules": [
                {
                    "id": "tabbar-pinned",
                    "type": "edge-alignment",
                    "selector": "[data-ui='tabbar']",
                    "edge": "bottom",
                }
            ],
        }
        (delivery / "delivery-spec.json").write_text(json.dumps(spec), encoding="utf-8")
        (workspace / "delivery-spec.json").write_text(json.dumps(spec), encoding="utf-8")
        (ui / "index.html").write_text("<!doctype html>", encoding="utf-8")
        (ui / "package.json").write_text(
            json.dumps({"scripts": {"build": "build", "test": "test"}}), encoding="utf-8"
        )
        (ui / "src" / "main.js").write_text("export {};", encoding="utf-8")
        (ui / "tests" / "app.test.js").write_text("// test", encoding="utf-8")
        (ui / "qa-report.json").write_text(
            json.dumps({
                "profile": "production-app",
                "checks": {"build": "passed", "tests": "passed", "browser": "passed"},
                "screens": ["home", "flow", "records"],
                "flows": ["core"],
                "visual_rules": [
                    {
                        "screen": "home",
                        "viewport": "mobile",
                        "id": "tabbar-pinned",
                        "type": "edge-alignment",
                        "status": "passed",
                    }
                ],
                "errors": [],
            }),
            encoding="utf-8",
        )

        before_review = deliver.collect_delivery("production")
        self.assertTrue(before_review["technical_complete"], before_review["technical_missing"])
        self.assertEqual(before_review["quality_gate"]["visual_rules"], ["tabbar-pinned"])
        self.assertFalse(before_review["visual_accepted"])
        self.assertFalse(before_review["complete"])

        qa_path = ui / "qa-report.json"
        qa = json.loads(qa_path.read_text(encoding="utf-8"))
        qa_without_visual_rules = dict(qa)
        qa_without_visual_rules.pop("visual_rules")
        qa_path.write_text(json.dumps(qa_without_visual_rules), encoding="utf-8")
        missing_visual_rule = deliver.collect_delivery("production")
        self.assertFalse(missing_visual_rule["technical_complete"])
        self.assertIn(
            "qa missing passed visual rules: tabbar-pinned",
            missing_visual_rule["technical_missing"],
        )
        qa_path.write_text(json.dumps(qa), encoding="utf-8")

        bypass_spec = dict(spec, visual_acceptance_required=False)
        (delivery / "delivery-spec.json").write_text(json.dumps(bypass_spec), encoding="utf-8")
        bypass = deliver.collect_delivery("production")
        self.assertFalse(bypass["technical_complete"])
        self.assertIn(
            "delivery-spec.json visual_acceptance_required=true", bypass["technical_missing"]
        )
        (delivery / "delivery-spec.json").write_text(json.dumps(spec), encoding="utf-8")

        comparison = workspace / "work" / "directions.png"
        Image.new("RGB", (1200, 800), "white").save(comparison)
        deliver.record_approval(
            "production", "direction", "Perrin",
            choice="B", evidence=["work/directions.png"],
        )
        self.assertIn("B", deliver.build_prompt("production", "master"))
        with self.assertRaises(deliver.JobError):
            deliver.build_prompt("production", "build")
        master_evidence = [
            f"output/delivery/ui/screenshots/{screen_id}-mobile.png"
            for screen_id in ("home", "flow", "records")
        ]
        deliver.record_approval(
            "production", "visual-master", "Perrin", evidence=master_evidence,
        )
        self.assertIn("全部页面", deliver.build_prompt("production", "build"))
        final_evidence = [
            f"ui/screenshots/{screen_id}-mobile.png"
            for screen_id in ("home", "flow", "records")
        ]
        deliver.record_approval(
            "production", "final", "Perrin", evidence=final_evidence,
        )

        manifest = deliver.collect_delivery("production")
        self.assertTrue(manifest["complete"], manifest["missing"])
        self.assertTrue(manifest["technical_complete"])
        self.assertTrue(manifest["visual_accepted"])
        self.assertEqual(manifest["quality_gate"]["flows"], 1)
        self.assertEqual(manifest["quality_gate"]["asset_groups"], ["art", "brand", "icons"])

        deliver.record_approval(
            "production", "direction", "Perrin",
            choice="B refined", evidence=["work/directions.png"],
        )
        invalidated = deliver.collect_delivery("production")
        self.assertFalse(invalidated["visual_accepted"])
        deliver.record_approval(
            "production", "visual-master", "Perrin", evidence=master_evidence,
        )
        deliver.record_approval(
            "production", "final", "Perrin", evidence=final_evidence,
        )

        Image.new("RGB", (390, 844), "black").save(
            delivery / "ui" / "screenshots" / "home-mobile.png"
        )
        stale = deliver.collect_delivery("production")
        self.assertTrue(stale["technical_complete"])
        self.assertFalse(stale["visual_accepted"])
        self.assertTrue(any("stale" in item for item in stale["visual_missing"]))


if __name__ == "__main__":
    unittest.main()
