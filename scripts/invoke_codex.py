#!/usr/bin/env python3
"""Cross-platform non-interactive wrapper for invoking OpenAI Codex CLI (codex exec)."""
from __future__ import annotations

import argparse
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile


def find_codex() -> str:
    found = shutil.which("codex")
    if found:
        return found
    if os.name == "nt":
        candidate = Path(os.environ.get("LOCALAPPDATA", "")) / "Programs" / "OpenAI" / "Codex" / "bin" / "codex.exe"
        if candidate.is_file():
            return str(candidate)
    raise FileNotFoundError("未找到 codex CLI，请先安装 OpenAI Codex CLI 并确保其在 PATH 中。")


def main() -> int:
    parser = argparse.ArgumentParser(description="Invoke codex exec safely via stdin pipe.")
    parser.add_argument("--prompt", required=True, help="Task prompt for Codex.")
    parser.add_argument("--cwd", default=".", help="Working directory (-C) for Codex.")
    parser.add_argument(
        "--sandbox",
        default="workspace-write",
        choices=["read-only", "workspace-write", "danger-full-access"],
        help="Sandbox policy (default: workspace-write).",
    )
    parser.add_argument("--model", default=None, help="Optional model override (-m).")
    parser.add_argument("--output", default=None, help="Optional file path to save Codex's last message (-o).")
    parser.add_argument("--timeout", type=int, default=300, help="Timeout in seconds (default: 300).")
    args = parser.parse_args()

    codex_bin = find_codex()
    cwd_path = str(Path(args.cwd).resolve())

    tmp_out: Path | None = None
    out_path = args.output
    if not out_path:
        fd, name = tempfile.mkstemp(prefix="dqtx-codex-", suffix=".txt")
        os.close(fd)
        tmp_out = Path(name)
        out_path = str(tmp_out)

    cmd = [
        codex_bin,
        "exec",
        "--skip-git-repo-check",
        "-s",
        args.sandbox,
        "-C",
        cwd_path,
        "-o",
        out_path,
    ]
    if args.model:
        cmd.extend(["-m", args.model])
    cmd.append("-")

    try:
        proc = subprocess.run(
            cmd,
            input=args.prompt,
            text=True,
            encoding="utf-8",
            timeout=args.timeout,
        )
        out_file = Path(out_path)
        if out_file.is_file():
            content = out_file.read_text(encoding="utf-8").strip()
            if content:
                print("\n=== Codex Final Message ===")
                print(content)
        return proc.returncode
    finally:
        if tmp_out and tmp_out.exists():
            tmp_out.unlink(missing_ok=True)


if __name__ == "__main__":
    sys.exit(main())
