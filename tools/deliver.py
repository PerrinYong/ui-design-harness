#!/usr/bin/env python3
"""Programmatic entry points for driving a delivery (Mode B in docs/execution-modes.md).

Deterministic only: materialize job inputs, emit the standard driving prompt,
and validate/inventory the delivery. The Agent runtime stays external.

CLI:
  python tools/deliver.py init    --project NAME --prompt TEXT [--style-file F] [--style-text T] [--anchor IMG ...]
  python tools/deliver.py prompt  --project NAME [--phase start|master|build|review]
  python tools/deliver.py approve --project NAME --stage direction|visual-master|final ...
  python tools/deliver.py run     --project NAME --agent-cmd TEMPLATE [--phase ...]
  python tools/deliver.py collect --project NAME
  python tools/deliver.py pack    --project NAME

Importable: init_job(), build_prompt(), record_approval(), run_agent(), collect_delivery(), pack_delivery().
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
DELIVERY_PROFILES = {"ui-canvas", "production-app"}
PRODUCTION_STATES = {"normal", "loading", "empty", "error"}
CREATIVE_MODES = {"code-first", "hybrid"}
REVIEW_STAGES = {"direction", "visual-master", "final"}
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


def _empty_review() -> dict:
    return {
        "schema": 1,
        "direction": {"status": "pending"},
        "visual-master": {"status": "pending"},
        "final": {"status": "pending"},
    }


def _load_review(workspace: Path) -> dict:
    path = workspace / "review.json"
    if not path.is_file():
        review = _empty_review()
        path.write_text(json.dumps(review, ensure_ascii=False, indent=2), encoding="utf-8")
        return review
    try:
        review = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, UnicodeError, json.JSONDecodeError) as exc:
        raise JobError(f"Review ledger is not valid JSON: {path}") from exc
    if not isinstance(review, dict):
        raise JobError(f"Review ledger must be an object: {path}")
    return review


def _safe_relative_file(base: Path, raw: str, label: str) -> Path:
    candidate = (base / raw).resolve()
    try:
        candidate.relative_to(base.resolve())
    except ValueError as exc:
        raise JobError(f"{label} must stay inside {base}: {raw!r}") from exc
    if not candidate.is_file():
        raise JobError(f"{label} not found: {candidate}")
    return candidate


def _image_evidence(base: Path, paths: list[str], minimum: int, label: str) -> list[dict]:
    unique = list(dict.fromkeys(item.strip() for item in paths if item.strip()))
    if len(unique) < minimum:
        raise JobError(f"{label} needs at least {minimum} image evidence file(s).")
    evidence: list[dict] = []
    for raw in unique:
        target = _safe_relative_file(base, raw, label)
        if target.suffix.casefold() not in SCREENSHOT_EXTENSIONS:
            raise JobError(f"{label} must be PNG/WebP/JPEG: {target}")
        try:
            with Image.open(target) as image:
                image.verify()
                if image.width < 1 or image.height < 1:
                    raise ValueError("empty image dimensions")
        except (OSError, UnidentifiedImageError, ValueError) as exc:
            raise JobError(f"{label} is not a decodable image: {target}") from exc
        evidence.append({
            "path": str(target.relative_to(base.resolve())).replace("\\", "/"),
            "sha256": _sha256(target),
        })
    return evidence


# ---------------------------------------------------------------- init

def init_job(
    project: str,
    prompt: str,
    style_text: str | None = None,
    style_file: Path | None = None,
    anchors: list[Path] | None = None,
    profile: str = "ui-canvas",
) -> dict:
    """Materialize a workspace from the template with the job inputs."""
    if not prompt.strip():
        raise JobError("Prompt must not be empty.")
    if profile not in DELIVERY_PROFILES:
        raise JobError(f"Unknown delivery profile: {profile!r}")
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
        "schema": 3,
        "project": project,
        "profile": profile,
        "created_at": _now(),
        "prompt": prompt.strip(),
        "style_provided": bool(style_text and style_text.strip()),
        "anchors": copied,
    }
    (workspace / ".job.json").write_text(
        json.dumps(job, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    delivery_spec = {
        "schema": 2,
        "profile": profile,
        "creative_mode": "hybrid" if profile == "production-app" else "code-first",
        "visual_master_screens": [],
        "visual_acceptance_required": profile == "production-app",
        "screens": [],
        "flows": [],
        "viewports": [
            {"name": "mobile", "width": 390, "height": 844},
            {"name": "desktop", "width": 1440, "height": 1000},
        ],
        "required_states": sorted(PRODUCTION_STATES) if profile == "production-app" else ["normal"],
        "asset_groups": [],
        "visual_rules": [],
    }
    (workspace / "delivery-spec.json").write_text(
        json.dumps(delivery_spec, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    (workspace / "review.json").write_text(
        json.dumps(_empty_review(), ensure_ascii=False, indent=2), encoding="utf-8"
    )

    return {
        "workspace": str(workspace.relative_to(REPO_ROOT)).replace("\\", "/"),
        "anchors": copied,
        "profile": profile,
        "next": f"python tools/deliver.py prompt --project {project} --phase start",
    }


# ---------------------------------------------------------------- prompt

START_PROMPT = """\
在 `workspace/{project}` 中按 `docs/pipeline.md` 执行一次完整交付，遵循 `prompts/` 中的三个核心提示。
交付等级：`{profile}`。UNDERSTAND 的第一步是完成 `delivery-spec.json`：锁定全部 screens、routes、关键 flows、真实 states、viewports、visual_master_screens、creative_mode 和实际需要的 asset groups；不得用聊天中的模糊表述替代范围锁。
若是现有产品重构，先运行并截图当前实现，在 brief.md 锁定功能、流程、按钮、合规文案和已确认素材；所有方向使用相同内容。为已确认的遮挡、间距、视口包含和贴边关系填写可选 visual_rules。
UNDERSTAND：读取 `brief.md`、`style.md` 和锚定图，生成单文件 `output/DESIGN.md`（frontmatter tokens + 散文式视觉理由），需要澄清的问题一次问完。
DIVERGE：先区分锚定图的身份常量、可迁移规律、不应复制的表面元素和来源风险，再构建 3 个概念上真正不同的方向草稿。`code-first` 用 HTML/CSS/SVG 与占位艺术；`hybrid` 可为决定构图和气质的关键艺术使用 FAST 草图，但界面结构仍用代码。截图并 contact sheet 并置，pairwise 比较后给出你的偏好与理由，然后停下等待用户选择。
不得把锚定图、Agent 自己的偏好或历史方向说明当作用户选择。用户明确回复后，由人或编排器运行 `python tools/deliver.py approve --project {project} --stage direction --reviewer <name> --choice <direction> --evidence <contact-sheet>` 记录选择。
"""

MASTER_PROMPT = """\
在 `workspace/{project}` 中继续 `{profile}` 交付。已记录的人审方向：{direction}
VISUAL MASTER：只实现 `delivery-spec.json.visual_master_screens` 指定的至少 3 个代表性页面。先定义主视觉、业务锚点、主行动、导航与留白的 Composition Contract；用真实排版、真实内容密度、接近最终的关键艺术和核心组件建立视觉母版；不得先扩展成全量 App。
SEE & REFINE：每页强制「截图—与 DESIGN.md 和锚定图比较—每轮只修 1–3 个最高影响问题」循环，覆盖关键状态与目标视口（至少 mobile + desktop）。
将视觉母版截图并置，列出与锚定图仍存在的 1–3 个最大差距，然后停下等待用户确认。不得继续 BUILD，不得自行记录 visual-master approval。
"""

BUILD_PROMPT = """\
在 `workspace/{project}` 中继续 `{profile}` 交付。方向与视觉母版均已由用户明确接受。
BUILD：保护已接受视觉母版的构图与语言，用代码构建 delivery-spec 的全部页面、流程与状态；先复用已确认素材，确认缺口后才 just-in-time 生成。不要创造第二套首页、修改锁定文案或用新概念替换母版。
SEE & REFINE：运行真实 UI，逐屏截图；检查图片与页面的边缘、色场、裁切、纹理和响应式融合，执行 visual_rules；使用独立 critic 上下文（可用时不得由同一 builder 自我终审），每轮只修 1–3 个最高影响问题，并回归已接受母版。
DELIVER：从实际 UI 反向归集素材系统，打包 `output/delivery/`。production-app 必须包含可构建源码、路由、状态、测试、逐屏截图、资产消费者说明和 qa-report.json。
完成后运行 `python tools/deliver.py prompt --project {project} --phase review` 准备最终视觉验收；在用户接受前，不得声称 complete=true 或打包。
"""

REVIEW_PROMPT = """\
对 `workspace/{project}` 的 `{profile}` 交付执行最终视觉验收准备。运行 UI，按 delivery-spec 的 visual_master_screens 和核心流程生成可直接比较的逐屏截图与 contact sheet。
只报告可见结果：范围是否完整、与已接受母版是否一致、当前最高影响的 1–3 个问题。不要用 build/test/QA 通过替代审美判断。
如仍有问题，局部修订并重新截图；准备完成后停下等待用户明确接受。不得自行执行 final approval。
用户接受后，由人或编排器运行 `python tools/deliver.py approve --project {project} --stage final --reviewer <name> --evidence <delivery-relative-screen> ...`，再 collect 与 pack。
"""


def build_prompt(project: str, phase: str = "start", direction: str | None = None) -> str:
    workspace = _workspace(project)
    if not workspace.is_dir():
        raise JobError(f"Workspace not found: {workspace}. Run init first.")
    job_file = workspace / ".job.json"
    job = json.loads(job_file.read_text(encoding="utf-8")) if job_file.is_file() else {}
    profile = job.get("profile", "ui-canvas")
    if phase == "start":
        return START_PROMPT.format(project=project, profile=profile)
    review = _load_review(workspace)
    if phase in {"continue", "master"}:
        selected = review.get("direction", {})
        if selected.get("status") != "accepted" or not selected.get("choice"):
            raise JobError("Direction has not been explicitly approved in review.json.")
        if direction and direction.strip() != str(selected["choice"]).strip():
            raise JobError("--direction conflicts with the approved direction in review.json.")
        return MASTER_PROMPT.format(project=project, profile=profile, direction=selected["choice"])
    if phase in {"build", "review"}:
        master = review.get("visual-master", {})
        if master.get("status") != "accepted":
            raise JobError("Visual master has not been explicitly approved in review.json.")
        template = BUILD_PROMPT if phase == "build" else REVIEW_PROMPT
        return template.format(project=project, profile=profile)
    raise JobError(f"Unknown phase: {phase!r} (use start | master | build | review)")


def record_approval(
    project: str,
    stage: str,
    reviewer: str,
    *,
    choice: str | None = None,
    evidence: list[str] | None = None,
    notes: str | None = None,
) -> dict:
    """Record an explicit human review decision with hashed visual evidence."""
    if stage not in REVIEW_STAGES:
        raise JobError(f"Unknown review stage: {stage!r}")
    if not reviewer.strip():
        raise JobError("Reviewer must not be empty.")
    workspace = _workspace(project)
    review = _load_review(workspace)
    spec_path = workspace / "delivery-spec.json"
    try:
        spec = json.loads(spec_path.read_text(encoding="utf-8"))
    except (OSError, UnicodeError, json.JSONDecodeError) as exc:
        raise JobError(f"delivery-spec.json is not valid: {spec_path}") from exc
    masters = spec.get("visual_master_screens", [])
    master_count = len(masters) if isinstance(masters, list) else 0
    provided = evidence or []

    if stage == "direction":
        if not choice or not choice.strip():
            raise JobError("Direction approval requires --choice.")
        hashed = _image_evidence(workspace, provided, 1, "direction comparison evidence")
        review["direction"] = {
            "status": "accepted", "review_kind": "human", "reviewer": reviewer.strip(),
            "reviewed_at": _now(), "choice": choice.strip(), "evidence": hashed,
            "notes": notes.strip() if notes else None,
        }
        review["visual-master"] = {"status": "pending"}
        review["final"] = {"status": "pending"}
    elif stage == "visual-master":
        if review.get("direction", {}).get("status") != "accepted":
            raise JobError("Approve a direction before approving visual masters.")
        minimum = max(3 if spec.get("profile") == "production-app" else 1, master_count)
        hashed = _image_evidence(workspace, provided, minimum, "visual master evidence")
        review["visual-master"] = {
            "status": "accepted", "review_kind": "human", "reviewer": reviewer.strip(),
            "reviewed_at": _now(), "evidence": hashed,
            "notes": notes.strip() if notes else None,
        }
        review["final"] = {"status": "pending"}
    else:
        if review.get("visual-master", {}).get("status") != "accepted":
            raise JobError("Approve visual masters before final visual acceptance.")
        delivery = workspace / "output" / "delivery"
        if not delivery.is_dir():
            raise JobError(f"Delivery directory not found: {delivery}")
        delivered_spec = delivery / "delivery-spec.json"
        spec_sha256 = None
        if spec.get("profile") == "production-app":
            if not delivered_spec.is_file():
                raise JobError(f"Delivered scope missing: {delivered_spec}")
            try:
                delivered_scope = json.loads(delivered_spec.read_text(encoding="utf-8"))
            except (OSError, UnicodeError, json.JSONDecodeError) as exc:
                raise JobError(f"Delivered scope is not valid JSON: {delivered_spec}") from exc
            if delivered_scope != spec:
                raise JobError("Workspace and delivered delivery-spec.json differ; sync scope first.")
            spec_sha256 = _sha256(delivered_spec)
        minimum = max(3 if spec.get("profile") == "production-app" else 1, master_count)
        hashed = _image_evidence(delivery, provided, minimum, "final visual evidence")
        review["final"] = {
            "status": "accepted", "review_kind": "human", "reviewer": reviewer.strip(),
            "reviewed_at": _now(), "evidence": hashed,
            "delivery_spec_sha256": spec_sha256,
            "notes": notes.strip() if notes else None,
        }

    (workspace / "review.json").write_text(
        json.dumps(review, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    delivery_review = workspace / "output" / "delivery" / "review.json"
    if delivery_review.parent.is_dir():
        delivery_review.write_text(
            json.dumps(review, ensure_ascii=False, indent=2), encoding="utf-8"
        )
    return review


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


def _read_json(path: Path, label: str, errors: list[str]) -> dict:
    if not path.is_file():
        errors.append(label)
        return {}
    try:
        value = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, UnicodeError, json.JSONDecodeError):
        errors.append(f"valid {label}")
        return {}
    if not isinstance(value, dict):
        errors.append(f"object-shaped {label}")
        return {}
    return value


def _validate_production_delivery(delivery: Path, spec: dict, errors: list[str]) -> dict:
    """Validate evidence that distinguishes a production app from a visual prototype."""
    screens = spec.get("screens", [])
    flows = spec.get("flows", [])
    viewports = spec.get("viewports", [])
    raw_states = spec.get("required_states", [])
    states = set(str(item) for item in raw_states) if isinstance(raw_states, list) else set()
    asset_groups = spec.get("asset_groups", [])
    creative_mode = spec.get("creative_mode")
    visual_masters = spec.get("visual_master_screens", [])
    visual_rules = spec.get("visual_rules", [])

    if spec.get("profile") != "production-app":
        errors.append("delivery-spec.json profile=production-app")
    if creative_mode not in CREATIVE_MODES:
        errors.append("delivery-spec.json creative_mode (code-first or hybrid)")
    if spec.get("visual_acceptance_required") is not True:
        errors.append("delivery-spec.json visual_acceptance_required=true")
    if not isinstance(screens, list) or len(screens) < 3:
        errors.append("delivery-spec.json screens (at least three)")
        screens = []
    if not isinstance(flows, list) or not flows:
        errors.append("delivery-spec.json flows (at least one end-to-end flow)")
    if not isinstance(viewports, list) or len(viewports) < 2:
        errors.append("delivery-spec.json viewports (mobile and desktop)")
    if not PRODUCTION_STATES.issubset(states):
        errors.append("delivery-spec.json required_states (normal/loading/empty/error)")
    if (
        not isinstance(asset_groups, list)
        or not all(isinstance(item, str) and item for item in asset_groups)
        or len(set(asset_groups)) < 3
    ):
        errors.append("delivery-spec.json asset_groups (at least three real groups)")
        asset_groups = []
    if not isinstance(visual_rules, list):
        errors.append("delivery-spec.json visual_rules must be an array")
        visual_rules = []
    valid_rule_types = {"no-overlap", "gap", "edge-alignment", "within-viewport"}
    visual_rule_ids: list[str] = []
    for rule in visual_rules:
        if (
            not isinstance(rule, dict)
            or not isinstance(rule.get("id"), str)
            or not rule["id"].strip()
            or rule.get("type") not in valid_rule_types
        ):
            errors.append("every visual rule needs a non-empty id and supported type")
            continue
        visual_rule_ids.append(rule["id"])
    if len(set(visual_rule_ids)) != len(visual_rule_ids):
        errors.append("delivery-spec.json visual rule ids must be unique")

    screen_ids: list[str] = []
    for screen in screens:
        if not isinstance(screen, dict) or not screen.get("id") or not screen.get("route"):
            errors.append("every screen needs id and route")
            continue
        screen_id = str(screen["id"])
        screen_ids.append(screen_id)
        captures = screen.get("captures", [])
        if not isinstance(captures, list) or not captures:
            errors.append(f"screen {screen_id} captures")
            continue
        for capture in captures:
            target = delivery / str(capture)
            if not target.is_file():
                errors.append(f"capture {capture}")

    if (
        not isinstance(visual_masters, list)
        or not all(isinstance(item, str) and item for item in visual_masters)
        or len(set(visual_masters)) < 3
    ):
        errors.append("delivery-spec.json visual_master_screens (at least three)")
        visual_masters = []
    unknown_masters = sorted(set(str(item) for item in visual_masters) - set(screen_ids))
    if unknown_masters:
        errors.append("visual master screens not declared: " + ", ".join(unknown_masters))

    assets_readme = delivery / "assets" / "README.md"
    if not assets_readme.is_file():
        errors.append("assets/README.md")
    for group in sorted(set(str(item) for item in asset_groups)):
        group_dir = delivery / "assets" / group
        if not group_dir.is_dir() or not any(path.is_file() for path in group_dir.rglob("*")):
            errors.append(f"assets/{group}/ (non-empty)")

    ui = delivery / "ui"
    package = _read_json(ui / "package.json", "ui/package.json", errors)
    scripts = package.get("scripts", {}) if package else {}
    for script in ("build", "test"):
        if not isinstance(scripts, dict) or not scripts.get(script):
            errors.append(f"ui/package.json scripts.{script}")
    source_dir = ui / "src"
    if not source_dir.is_dir() or not any(path.is_file() for path in source_dir.rglob("*")):
        errors.append("ui/src/ production source")
    tests_dir = ui / "tests"
    if not tests_dir.is_dir() or not any(path.is_file() for path in tests_dir.rglob("*")):
        errors.append("ui/tests/ automated tests")

    qa = _read_json(ui / "qa-report.json", "ui/qa-report.json", errors)
    checks = qa.get("checks", {}) if qa else {}
    if qa and qa.get("profile") != "production-app":
        errors.append("ui/qa-report.json profile=production-app")
    for check in ("build", "tests", "browser"):
        if not isinstance(checks, dict) or checks.get(check) != "passed":
            errors.append(f"ui/qa-report.json checks.{check}=passed")
    if qa and qa.get("errors"):
        errors.append("ui/qa-report.json errors must be empty")
    reported_visual_rules = qa.get("visual_rules", []) if qa else []
    if visual_rule_ids:
        if not isinstance(reported_visual_rules, list):
            errors.append("ui/qa-report.json visual_rules must be an array")
            reported_visual_rules = []
        passed_rule_ids = {
            str(item.get("id"))
            for item in reported_visual_rules
            if isinstance(item, dict) and item.get("status") == "passed"
        }
        failed_rule_ids = {
            str(item.get("id"))
            for item in reported_visual_rules
            if isinstance(item, dict) and item.get("status") != "passed"
        }
        missing_rule_ids = sorted(set(visual_rule_ids) - passed_rule_ids)
        if missing_rule_ids:
            errors.append("qa missing passed visual rules: " + ", ".join(missing_rule_ids))
        if failed_rule_ids:
            errors.append("qa failed visual rules: " + ", ".join(sorted(failed_rule_ids)))
    tested_screens = set(qa.get("screens", [])) if qa else set()
    missing_screens = sorted(set(screen_ids) - tested_screens)
    if missing_screens:
        errors.append("qa missing screens: " + ", ".join(missing_screens))
    flow_ids = {
        str(flow.get("id"))
        for flow in flows
        if isinstance(flow, dict) and flow.get("id")
    } if isinstance(flows, list) else set()
    tested_flows = set(str(item) for item in qa.get("flows", [])) if qa else set()
    missing_flows = sorted(flow_ids - tested_flows)
    if missing_flows:
        errors.append("qa missing flows: " + ", ".join(missing_flows))

    return {
        "screens": screen_ids,
        "flows": len(flows) if isinstance(flows, list) else 0,
        "asset_groups": sorted(set(str(item) for item in asset_groups)),
        "creative_mode": creative_mode,
        "visual_master_screens": list(visual_masters),
        "visual_rules": sorted(set(visual_rule_ids)),
        "qa": qa,
    }


def _validate_visual_acceptance(delivery: Path, spec: dict, errors: list[str]) -> dict:
    review = _read_json(delivery / "review.json", "review.json", errors)
    final = review.get("final", {}) if review else {}
    if final.get("status") != "accepted" or final.get("review_kind") != "human":
        errors.append("final human visual acceptance")
    if not final.get("reviewer") or not final.get("reviewed_at"):
        errors.append("final visual reviewer and reviewed_at")
    delivered_spec = delivery / "delivery-spec.json"
    if delivered_spec.is_file() and final.get("delivery_spec_sha256") != _sha256(delivered_spec):
        errors.append("stale final approval scope")
    evidence = final.get("evidence", []) if isinstance(final, dict) else []
    masters = spec.get("visual_master_screens", [])
    minimum = max(
        3 if spec.get("profile") == "production-app" else 1,
        len(masters) if isinstance(masters, list) else 0,
    )
    if not isinstance(evidence, list) or len(evidence) < minimum:
        errors.append(f"final visual evidence (at least {minimum} images)")
        evidence = []
    verified: list[str] = []
    for item in evidence:
        if not isinstance(item, dict) or not item.get("path") or not item.get("sha256"):
            errors.append("final visual evidence entries with path and sha256")
            continue
        raw = str(item["path"])
        try:
            target = _safe_relative_file(delivery, raw, "final visual evidence")
        except JobError:
            errors.append(f"final visual evidence file {raw}")
            continue
        if _sha256(target) != item["sha256"]:
            errors.append(f"stale final visual evidence {raw}")
            continue
        verified.append(raw)
    return {
        "required": bool(spec.get("visual_acceptance_required")),
        "accepted": not errors,
        "reviewer": final.get("reviewer"),
        "reviewed_at": final.get("reviewed_at"),
        "evidence": verified,
    }


def collect_delivery(project: str) -> dict:
    """Validate output/delivery and write manifest.json. Returns the manifest."""
    workspace = _workspace(project)
    delivery = workspace / "output" / "delivery"
    if not delivery.is_dir():
        raise JobError(f"Delivery directory not found: {delivery}")

    job = _read_json(workspace / ".job.json", ".job.json", [])
    profile = job.get("profile", "ui-canvas")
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

    technical_missing: list[str] = []
    if not (delivery / "DESIGN.md").is_file():
        technical_missing.append("DESIGN.md")
    if not (delivery / "README.md").is_file():
        technical_missing.append("README.md")
    if not pages:
        technical_missing.append("ui/*.html (at least one page)")
    if len(screenshots) < 2:
        technical_missing.append("ui/*.png|webp (at least two target-viewport screenshots)")
    if invalid_screenshots:
        technical_missing.append("valid screenshots: " + ", ".join(invalid_screenshots))

    quality_gate: dict = {"profile": profile}
    spec: dict = {}
    if profile == "production-app":
        spec = _read_json(
            delivery / "delivery-spec.json", "delivery-spec.json", technical_missing
        )
        quality_gate.update(
            _validate_production_delivery(delivery, spec, technical_missing)
        )

    visual_required = bool(spec.get("visual_acceptance_required")) if spec else False
    visual_missing: list[str] = []
    visual_gate = {"required": visual_required, "accepted": not visual_required}
    if visual_required:
        visual_gate = _validate_visual_acceptance(delivery, spec, visual_missing)
    missing = technical_missing + visual_missing
    technical_complete = not technical_missing
    visual_accepted = not visual_missing

    manifest = {
        "schema": 2,
        "project": project,
        "profile": profile,
        "generated_at": _now(),
        "technical_complete": technical_complete,
        "visual_accepted": visual_accepted,
        "complete": technical_complete and visual_accepted,
        "missing": missing,
        "technical_missing": technical_missing,
        "visual_missing": visual_missing,
        "design": "DESIGN.md" if (delivery / "DESIGN.md").is_file() else None,
        "pages": pages,
        "screenshots": screenshots,
        "invalid_screenshots": invalid_screenshots,
        "assets": assets,
        "quality_gate": quality_gate,
        "visual_gate": visual_gate,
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
    p_init.add_argument(
        "--profile",
        choices=sorted(DELIVERY_PROFILES),
        default="ui-canvas",
        help="ui-canvas for design prototypes; production-app for shippable application frontends.",
    )

    p_prompt = sub.add_parser("prompt", help="Print the standard driving prompt.")
    p_prompt.add_argument("--project", required=True)
    phases = ["start", "master", "build", "review", "continue"]
    p_prompt.add_argument("--phase", choices=phases, default="start")
    p_prompt.add_argument("--direction", help="Compatibility check for the approved direction.")

    p_approve = sub.add_parser("approve", help="Record an explicit human visual review decision.")
    p_approve.add_argument("--project", required=True)
    p_approve.add_argument("--stage", choices=sorted(REVIEW_STAGES), required=True)
    p_approve.add_argument("--reviewer", required=True)
    p_approve.add_argument("--choice", help="Required for the direction stage.")
    p_approve.add_argument("--evidence", action="append", default=[])
    p_approve.add_argument("--notes")

    p_run = sub.add_parser("run", help="Invoke an external Agent runtime with the standard prompt.")
    p_run.add_argument("--project", required=True)
    p_run.add_argument(
        "--agent-cmd",
        required=True,
        help='Argv template; prompt is sent via stdin and {prompt_file} is also available.',
    )
    p_run.add_argument("--phase", choices=phases, default="start")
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
                profile=args.profile,
            )
            print(json.dumps(result, ensure_ascii=False, indent=2))
        elif args.command == "prompt":
            print(build_prompt(args.project, args.phase, args.direction))
        elif args.command == "approve":
            print(json.dumps(record_approval(
                args.project, args.stage, args.reviewer,
                choice=args.choice, evidence=args.evidence, notes=args.notes,
            ), ensure_ascii=False, indent=2))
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
