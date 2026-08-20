#!/usr/bin/env python3
"""Preflight check: verify the environment can run a full delivery."""

from __future__ import annotations

import importlib.util
import shutil
import subprocess
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent

RESULTS: list[tuple[bool, str, str]] = []  # (ok, name, detail/fix)


def check(name: str, ok: bool, detail: str, fix: str = "") -> None:
    RESULTS.append((ok, name, detail if ok else f"{detail}  ->  {fix}" if fix else detail))


def run(cmd: list[str], cwd: Path | None = None) -> tuple[bool, str]:
    try:
        proc = subprocess.run(
            cmd, capture_output=True, text=True, timeout=60, cwd=cwd or REPO_ROOT
        )
        out = (proc.stdout or proc.stderr).strip().splitlines()
        return proc.returncode == 0, out[0] if out else ""
    except (OSError, subprocess.TimeoutExpired) as exc:
        return False, str(exc)


def main() -> int:
    # Python
    version = sys.version_info
    check(
        "python",
        version >= (3, 10),
        f"{version.major}.{version.minor}.{version.micro}",
        "Install Python 3.10+",
    )

    # Pillow
    has_pil = importlib.util.find_spec("PIL") is not None
    check(
        "pillow",
        has_pil,
        "installed" if has_pil else "missing",
        "python -m pip install -r tools/requirements.txt",
    )

    # images.py loads
    if has_pil:
        ok, msg = run([sys.executable, str(REPO_ROOT / "tools" / "images.py"), "--help"])
        check("tools/images.py", ok, "ok" if ok else msg)

    # git
    git = shutil.which("git")
    ok, msg = run(["git", "--version"]) if git else (False, "not found")
    check("git", ok, msg, "Install git")

    # Node
    node = shutil.which("node")
    ok, msg = run(["node", "--version"]) if node else (False, "not found")
    check("node", ok, msg, "Install Node.js 18+ (required for browser capture)")

    # Playwright package
    pw_ok = (REPO_ROOT / "tools" / "node_modules" / "playwright").is_dir()
    check(
        "playwright package",
        pw_ok,
        "installed" if pw_ok else "missing",
        "npm install --prefix tools",
    )

    # Chromium browser
    if pw_ok and node:
        probe = (
            "import('playwright').then(async ({chromium}) => {"
            "const b = await chromium.launch(); await b.close();"
            "console.log('launchable'); })"
            ".catch(e => { console.error(e.message.split('\\n')[0]); process.exit(1); })"
        )
        ok, msg = run(
            ["node", "--input-type=module", "-e", probe],
            cwd=REPO_ROOT / "tools",
        )
        check(
            "chromium",
            ok,
            msg,
            "npx --prefix tools playwright install chromium",
        )

    # Browser and layout tools
    if node:
        for script in ("capture-page.mjs", "verify-ui.mjs", "layout-rules.mjs"):
            ok, msg = run(["node", "--check", str(REPO_ROOT / "tools" / script)])
            check(f"tools/{script}", ok, "ok" if ok else msg)
        ok, msg = run([
            "node", "--test",
            str(REPO_ROOT / "tools" / "tests" / "layout-rules.test.mjs"),
        ])
        check("tools layout tests", ok, "ok" if ok else msg)

    # Workspace template integrity
    template = REPO_ROOT / "workspace" / "_template"
    required = [
        "brief.md", "style.md", "delivery-spec.json", "review.json",
        "anchors", "work", "output",
    ]
    missing = [name for name in required if not (template / name).exists()]
    check(
        "workspace template",
        not missing,
        "complete" if not missing else f"missing: {', '.join(missing)}",
        "git checkout -- workspace/_template",
    )

    # Core docs
    docs = ["docs/pipeline.md", "docs/delivery-standard.md", "docs/model-routing.md", "AGENTS.md"]
    missing_docs = [d for d in docs if not (REPO_ROOT / d).is_file()]
    check(
        "core docs",
        not missing_docs,
        "complete" if not missing_docs else f"missing: {', '.join(missing_docs)}",
        "git checkout -- " + " ".join(missing_docs) if missing_docs else "",
    )

    # Report
    width = max(len(name) for _, name, _ in RESULTS)
    failed = 0
    for ok, name, detail in RESULTS:
        mark = "PASS" if ok else "FAIL"
        if not ok:
            failed += 1
        print(f"  [{mark}] {name.ljust(width)}  {detail}")

    print()
    if failed:
        print(f"{failed} check(s) failed. Fix the items above, then rerun:")
        print("  python tools/preflight.py")
        return 1
    print("All checks passed. The environment is ready for a full delivery.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
