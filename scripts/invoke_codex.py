#!/usr/bin/env python3
"""Cross-platform non-interactive wrapper for invoking OpenAI Codex CLI in team-mode roles."""
from __future__ import annotations

import argparse
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

ROLE_CONFIG = {
    "explorer": {
        "sandbox": "read-only",
        "model": "gpt-6-luna",
        "effort": "medium",
        "service_tier": "fast",
        "preamble": (
            "[Role: Explorer] 你正在小队模式下担任只读侦察兵。仅探索并梳理代码结构、关键符号与问题线索，"
            "不要修改任何文件，返回精炼、带文件路径与行号的结构化结论。"
        ),
    },
    "executor": {
        "sandbox": "workspace-write",
        "model": "gpt-6-luna",
        "effort": "xhigh",
        "service_tier": None,
        "preamble": (
            "[Role: Executor] 你正在小队模式下担任施工队（独立执行者）。仅在授权的工作目录内修改明确指派的目标文件，"
            "完成后简要汇报修改内容、验证方式与结果，不要改动无关文件。"
        ),
    },
    "reviewer": {
        "sandbox": "read-only",
        "model": "gpt-6.1-sol",
        "effort": "high",
        "service_tier": None,
        "preamble": (
            "[Role: Reviewer] 你正在小队模式下担任质检（独立审查官）。请保持客观中立视角检查目标代码或改动，"
            "重点排查逻辑缺陷、边界条件、安全与性能隐患，按严重程度列出问题与改进建议。"
        ),
    },
    "expert": {
        "sandbox": "workspace-write",
        "model": None,
        "effort": None,
        "service_tier": None,
        "preamble": (
            "[Role: ExpertAdvisor] 你正在小队模式下担任外援专家。针对复杂架构决策、疑难故障或专项自动化任务，"
            "独立给出可落地的方案或直接完成验证后的交付。"
        ),
    },
    "image": {
        "sandbox": "workspace-write",
        "model": None,
        "effort": None,
        "service_tier": None,
        "preamble": (
            "[Role: ImageGenerator] 你正在小队模式下担任生图专员（使用 Codex 默认 GPT 6 Luna 路由）。"
            "请直接使用内置图像生成工具生成真实图片并保存到指定输出路径；若工具不可用，如实说明原因，禁止伪造占位文件。"
        ),
    },
}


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
    parser = argparse.ArgumentParser(description="Invoke codex exec safely via stdin pipe with team-mode roles.")
    parser.add_argument("--prompt", required=True, help="Task prompt for Codex.")
    parser.add_argument(
        "--role",
        default="executor",
        choices=list(ROLE_CONFIG.keys()),
        help="Team-mode role to assign (default: executor).",
    )
    parser.add_argument("--cwd", default=".", help="Working directory (-C) for Codex.")
    parser.add_argument(
        "--sandbox",
        default=None,
        choices=["read-only", "workspace-write", "danger-full-access"],
        help="Optional sandbox override (defaults to role's recommended sandbox).",
    )
    parser.add_argument("--model", default=None, help="Optional model override (-m). Defaults to role's model.")
    parser.add_argument(
        "--effort",
        default=None,
        choices=["low", "medium", "high", "xhigh"],
        help="Optional reasoning effort override (defaults to role's effort).",
    )
    parser.add_argument("--output", default=None, help="Optional file path to save Codex's last message (-o).")
    parser.add_argument("--timeout", type=int, default=300, help="Timeout in seconds (default: 300).")
    args = parser.parse_args()

    codex_bin = find_codex()
    cwd_path = str(Path(args.cwd).resolve())
    role_spec = ROLE_CONFIG[args.role]
    sandbox = args.sandbox or role_spec["sandbox"]
    model = args.model if args.model is not None else role_spec["model"]
    effort = args.effort if args.effort is not None else role_spec["effort"]
    service_tier = role_spec["service_tier"]
    full_prompt = f"{role_spec['preamble']}\n\n[Task]\n{args.prompt}"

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
        sandbox,
        "-C",
        cwd_path,
        "-o",
        out_path,
    ]
    if model:
        cmd.extend(["-m", model])
    if effort:
        cmd.extend(["-c", f'model_reasoning_effort="{effort}"'])
    if service_tier:
        cmd.extend(["-c", f'service_tier="{service_tier}"'])
    cmd.append("-")

    try:
        proc = subprocess.run(
            cmd,
            input=full_prompt,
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
