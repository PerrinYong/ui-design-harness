#!/usr/bin/env python3
"""Programmatic entry points for driving a delivery (Mode B in docs/execution-modes.md).

Deterministic only: materialize job inputs, emit the standard driving prompt,
and validate/inventory the delivery. The Agent runtime stays external.

CLI:
  python tools/deliver.py init    --project NAME --prompt TEXT [--style-file F] [--style-text T] [--anchor IMG ...]
  python tools/deliver.py prompt  --project NAME [--phase start|continue] [--direction TEXT]
  python tools/deliver.py run     --project NAME --agent-cmd TEMPLATE [--phase ...] [--direction ...]
  python tools/deliver.py collect --project NAME
  python tools/deliver.py pack    --project NAME

Importable: init_job(), build_prompt(), run_agent(), collect_delivery(), pack_delivery().
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import shlex
import shutil
import subprocess
import sys
import zipfile
from datetime import datetime, timezone
from pathlib import Path

from PIL import Image, UnidentifiedImageError

REPO_ROOT = Path(__file__).resolve().parent.parent
WORKSPACE_ROOT = REPO_ROOT / "workspace"
TEMPLATE = WORKSPACE_ROOT / "_template"

ANCHOR_EXTENSIONS = {".png", ".jpg", ".jpeg", ".webp", ".gif", ".bmp", ".tif", ".tiff", ".avif"}
PAGE_EXTENSIONS = {".html", ".htm"}
SCREENSHOT_EXTENSIONS = {".png", ".webp", ".jpg", ".jpeg"}
PROJECT_PATTERN = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._-]{0,63}$")
WINDOWS_RESERVED_NAMES = {
    "CON", "PRN", "AUX", "NUL",
    *(f"COM{index}" for index in range(1, 10)),
    *(f"LPT{index}" for index in range(1, 10)),
}


class JobError(Exception):
    """Expected, user-facing error."""


def _now() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def _workspace(project: str) -> Path:
    if (
        not PROJECT_PATTERN.fullmatch(project)
        or project in {".", ".."}
        or project.split(".", 1)[0].upper() in WINDOWS_RESERVED_NAMES
    ):
        raise JobError(f"Invalid project name: {project!r}")
    workspace = (WORKSPACE_ROOT / project).resolve()
    if workspace.parent != WORKSPACE_ROOT.resolve():
        raise JobError(f"Project must stay directly inside workspace/: {project!r}")
    return workspace


# ---------------------------------------------------------------- init

def init_job(
    project: str,
    prompt: str,
    style_text: str | None = None,
    style_file: Path | None = None,
    anchors: list[Path] | None = None,
) -> dict:
    """Materialize a workspace from the template with the job inputs."""
    if not prompt.strip():
        raise JobError("Prompt must not be empty.")
    workspace = _workspace(project)
    if workspace.exists():
        raise JobError(f"Workspace already exists: {workspace}")
    if not TEMPLATE.is_dir():
        raise JobError(f"Template missing: {TEMPLATE}")

    if style_file is not None:
        if not style_file.is_file():
            raise JobError(f"Style file not found: {style_file}")
        style_text = style_file.read_text(encoding="utf-8")

    anchor_paths: list[Path] = []
    for anchor in anchors or []:
        if not anchor.is_file():
            raise JobError(f"Anchor not found: {anchor}")
        if anchor.suffix.casefold() not in ANCHOR_EXTENSIONS:
            raise JobError(f"Unsupported anchor format: {anchor}")
        try:
            with Image.open(anchor) as reference:
                reference.verify()
                if reference.width < 1 or reference.height < 1:
                    raise ValueError("empty image dimensions")
        except (OSError, UnidentifiedImageError, ValueError) as exc:
            raise JobError(f"Anchor is not a valid decodable image: {anchor}") from exc
        anchor_paths.append(anchor)

    shutil.copytree(TEMPLATE, workspace)

    brief = workspace / "brief.md"
    brief.write_text(
        brief.read_text(encoding="utf-8")
        + f"\n---\n\n## Request (job input)\n\n{prompt.strip()}\n",
        encoding="utf-8",
    )

    if style_text and style_text.strip():
        style = workspace / "style.md"
        style.write_text(
            style.read_text(encoding="utf-8")
            + f"\n---\n\n## Art Direction (job input)\n\n{style_text.strip()}\n",
            encoding="utf-8",
        )

    copied: list[str] = []
    for index, anchor in enumerate(anchor_paths, start=1):
        target = workspace / "anchors" / f"{index:02d}-{anchor.name}"
        shutil.copy2(anchor, target)
        copied.append(str(target.relative_to(workspace)).replace("\\", "/"))

    job = {
        "schema": 1,
        "project": project,
        "created_at": _now(),
        "prompt": prompt.strip(),
        "style_provided": bool(style_text and style_text.strip()),
        "anchors": copied,
    }
    (workspace / ".job.json").write_text(
        json.dumps(job, ensure_ascii=False, indent=2), encoding="utf-8"
    )

    return {
        "workspace": str(workspace.relative_to(REPO_ROOT)).replace("\\", "/"),
        "anchors": copied,
        "next": f"python tools/deliver.py prompt --project {project}",
    }


# ---------------------------------------------------------------- prompt

START_PROMPT = """\
在 `workspace/{project}` 中按 `docs/pipeline.md` 执行一次完整交付，遵循 `prompts/` 中的三个核心提示。
UNDERSTAND：读取 `brief.md`、`style.md` 和锚定图，生成单文件 `output/DESIGN.md`（frontmatter tokens + 散文式视觉理由），需要澄清的问题一次问完。
DIVERGE：用 HTML/CSS/SVG（占位图形，不烧图像模型）构建 3 个概念上真正不同的方向草稿，截图并 contact sheet 并置，pairwise 比较后给出你的偏好与理由，然后停下等待方向选择。
"""

CONTINUE_PROMPT = """\
在 `workspace/{project}` 中继续交付。方向决定：{direction}
BUILD：按选定方向用代码构建全部核心页面，艺术素材按界面实际需要 just-in-time 生产（按 `docs/model-routing.md` 三档路由，先占位后生成）。
SEE & REFINE：每页强制「截图—与 DESIGN.md 和锚定图比较—每轮只修 1–3 个最高影响问题」循环，覆盖关键状态与目标视口（至少 mobile + desktop）。
DELIVER：从实际 UI 反向归集素材系统，打包 `output/delivery/`（DESIGN.md、ui/ 含各视口截图、assets/、README.md），
然后运行 `python tools/deliver.py collect --project {project}` 生成 manifest 并确认 complete=true。
全程遵守成本纪律（cheap breadth, expensive convergence），在 LOG 记录实际 API 成本，完成后停下等待验收。
"""


def build_prompt(project: str, phase: str = "start", direction: str | None = None) -> str:
    workspace = _workspace(project)
    if not workspace.is_dir():
        raise JobError(f"Workspace not found: {workspace}. Run init first.")
    if phase == "start":
        return START_PROMPT.format(project=project)
    if phase == "continue":
        return CONTINUE_PROMPT.format(
            project=project, direction=(direction or "沿用上一轮人工选定的方向").strip()
        )
    raise JobError(f"Unknown phase: {phase!r} (use start | continue)")


# ---------------------------------------------------------------- run

def run_agent(
    project: str,
    agent_cmd: str,
    phase: str = "start",
    direction: str | None = None,
) -> int:
    """Invoke an external Agent runtime with the standard prompt.

    agent_cmd is an argv-like template with placeholders:
      {prompt_file}  path to a file containing the prompt
      {repo} {workspace} {project}
    Example: my-runtime --repo "{repo}" --prompt-file "{prompt_file}"
    The prompt is also sent over stdin and its file path is exposed as
    UI_DESIGN_PROMPT_FILE, so runtimes do not need a prompt-file option.
    The runtime is fully replaceable; this function is just deterministic glue.
    """
    prompt = build_prompt(project, phase, direction)
    workspace = _workspace(project)
    prompt_file = workspace / f".prompt-{phase}.txt"
    prompt_file.write_text(prompt, encoding="utf-8")
    if "{prompt}" in agent_cmd:
        raise JobError("Inline {prompt} is unsafe; use stdin or the {prompt_file} placeholder.")
    try:
        command = agent_cmd.format(
            prompt_file=str(prompt_file),
            repo=str(REPO_ROOT),
            workspace=str(workspace),
            project=project,
        )
    except KeyError as exc:
        raise JobError(f"Unknown placeholder in --agent-cmd: {exc}") from exc
    argv = shlex.split(command, posix=True)
    if not argv:
        raise JobError("--agent-cmd resolved to an empty command.")
    print(f"[deliver] phase={phase} project={project}", file=sys.stderr)
    try:
        environment = os.environ.copy()
        environment["UI_DESIGN_PROMPT_FILE"] = str(prompt_file)
        completed = subprocess.run(
            argv,
            shell=False,
            cwd=REPO_ROOT,
            input=prompt,
            text=True,
            env=environment,
        )
    except OSError as exc:
        raise JobError(f"Could not start Agent runtime: {exc}") from exc
    return completed.returncode


# ---------------------------------------------------------------- collect

def _sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1 << 20), b""):
            digest.update(chunk)
    return digest.hexdigest()


def collect_delivery(project: str) -> dict:
    """Validate output/delivery and write manifest.json. Returns the manifest."""
    workspace = _workspace(project)
    delivery = workspace / "output" / "delivery"
    if not delivery.is_dir():
        raise JobError(f"Delivery directory not found: {delivery}")

    files: list[dict] = []
    pages: list[str] = []
    screenshots: list[str] = []
    invalid_screenshots: list[str] = []
    assets: list[str] = []

    for path in sorted(delivery.rglob("*")):
        if not path.is_file() or path.name == "manifest.json":
            continue
        rel = str(path.relative_to(delivery)).replace("\\", "/")
        files.append({"path": rel, "bytes": path.stat().st_size, "sha256": _sha256(path)})
        suffix = path.suffix.casefold()
        if suffix in PAGE_EXTENSIONS and rel.startswith("ui/"):
            pages.append(rel)
        elif suffix in SCREENSHOT_EXTENSIONS and rel.startswith("ui/"):
            screenshots.append(rel)
            try:
                with Image.open(path) as screenshot:
                    screenshot.verify()
                    if screenshot.width < 1 or screenshot.height < 1:
                        raise ValueError("empty image dimensions")
            except (OSError, UnidentifiedImageError, ValueError):
                invalid_screenshots.append(rel)
        elif rel.startswith("assets/"):
            assets.append(rel)

    missing: list[str] = []
    if not (delivery / "DESIGN.md").is_file():
        missing.append("DESIGN.md")
    if not (delivery / "README.md").is_file():
        missing.append("README.md")
    if not pages:
        missing.append("ui/*.html (at least one page)")
    if len(screenshots) < 2:
        missing.append("ui/*.png|webp (at least two target-viewport screenshots)")
    if invalid_screenshots:
        missing.append("valid screenshots: " + ", ".join(invalid_screenshots))

    manifest = {
        "schema": 1,
        "project": project,
        "generated_at": _now(),
        "complete": not missing,
        "missing": missing,
        "design": "DESIGN.md" if (delivery / "DESIGN.md").is_file() else None,
        "pages": pages,
        "screenshots": screenshots,
        "invalid_screenshots": invalid_screenshots,
        "assets": assets,
        "files": files,
    }
    (delivery / "manifest.json").write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    return manifest


# ---------------------------------------------------------------- pack

def pack_delivery(project: str) -> dict:
    """Zip a complete delivery for download. Runs collect first; refuses incomplete."""
    manifest = collect_delivery(project)
    if not manifest["complete"]:
        raise JobError(f"Delivery incomplete, cannot pack. Missing: {manifest['missing']}")
    workspace = _workspace(project)
    delivery = workspace / "output" / "delivery"
    archive = workspace / "output" / f"{project}-delivery.zip"
    if archive.exists():
        archive.unlink()
    with zipfile.ZipFile(archive, "w", zipfile.ZIP_DEFLATED) as bundle:
        for path in sorted(delivery.rglob("*")):
            if path.is_file():
                bundle.write(path, path.relative_to(delivery))
    return {
        "archive": str(archive.relative_to(REPO_ROOT)).replace("\\", "/"),
        "bytes": archive.stat().st_size,
        "sha256": _sha256(archive),
        "files": len(manifest["files"]) + 1,
    }


# ---------------------------------------------------------------- CLI

def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = parser.add_subparsers(dest="command", required=True)

    p_init = sub.add_parser("init", help="Materialize a workspace from job inputs.")
    p_init.add_argument("--project", required=True)
    p_init.add_argument("--prompt", required=True)
    p_init.add_argument("--style-file", type=Path)
    p_init.add_argument("--style-text")
    p_init.add_argument("--anchor", action="append", type=Path, default=[])

    p_prompt = sub.add_parser("prompt", help="Print the standard driving prompt.")
    p_prompt.add_argument("--project", required=True)
    p_prompt.add_argument("--phase", choices=["start", "continue"], default="start")
    p_prompt.add_argument("--direction", help="Chosen direction feedback for the continue phase.")

    p_run = sub.add_parser("run", help="Invoke an external Agent runtime with the standard prompt.")
    p_run.add_argument("--project", required=True)
    p_run.add_argument(
        "--agent-cmd",
        required=True,
        help='Argv template; prompt is sent via stdin and {prompt_file} is also available.',
    )
    p_run.add_argument("--phase", choices=["start", "continue"], default="start")
    p_run.add_argument("--direction")

    p_collect = sub.add_parser("collect", help="Validate delivery and write manifest.json.")
    p_collect.add_argument("--project", required=True)

    p_pack = sub.add_parser("pack", help="Zip a complete delivery for download.")
    p_pack.add_argument("--project", required=True)

    args = parser.parse_args(argv)
    try:
        if args.command == "init":
            result = init_job(
                args.project,
                args.prompt,
                style_text=args.style_text,
                style_file=args.style_file,
                anchors=args.anchor,
            )
            print(json.dumps(result, ensure_ascii=False, indent=2))
        elif args.command == "prompt":
            print(build_prompt(args.project, args.phase, args.direction))
        elif args.command == "run":
            return run_agent(args.project, args.agent_cmd, args.phase, args.direction)
        elif args.command == "collect":
            manifest = collect_delivery(args.project)
            print(json.dumps(manifest, ensure_ascii=False, indent=2))
            return 0 if manifest["complete"] else 1
        elif args.command == "pack":
            print(json.dumps(pack_delivery(args.project), ensure_ascii=False, indent=2))
    except JobError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
