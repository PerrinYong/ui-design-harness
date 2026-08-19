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
        self.assertIn("launch-page", deliver.build_prompt("launch-page"))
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


if __name__ == "__main__":
    unittest.main()
