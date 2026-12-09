---
name: dqtx-agy-codex
description: 让 Antigravity 或其他 AI Agent 通过非交互命令行（codex exec）将编程、脚本、调研或内置生图任务派发给本机 OpenAI Codex CLI 执行并回收结果。当用户说“让 Codex 去做”“派给 Codex”“用 Codex 跑一下”或需要跨 Agent 委派任务时使用。
license: MIT
---

# dqtx-agy-codex

通过本机已登录的 OpenAI Codex CLI（`codex exec`）把子任务委派给 Codex 执行，并稳定回收执行结果。

## 前置条件

1. 本机已安装 `codex` CLI（可通过 `codex --version` 验证）并完成登录。
2. 确定目标工作目录（非 Git 目录需加 `--skip-git-repo-check`）。

## 核心调用方式（避坑要点）

在 Windows PowerShell 或自动化子进程中调用 `codex exec` 时，**务必通过标准输入（`stdin`）传入提示词并附带末尾参数 `-`**，避免进程卡在 `Reading additional input from stdin...`：

### 方式一：使用内置跨平台包装脚本（推荐）

```bash
python3 scripts/invoke_codex.py --cwd "<目标工作目录>" --sandbox workspace-write --prompt "<任务描述>"
```

Windows 也可用：

```powershell
py -3 -X utf8 scripts/invoke_codex.py --cwd "<目标工作目录>" --sandbox workspace-write --prompt "<任务描述>"
```

### 方式二：直接调用 `codex exec`

**Windows (PowerShell)：**

```powershell
$prompt = @"
你的任务描述...
"@
$prompt | codex exec --skip-git-repo-check -s workspace-write -C "D:\path\to\dir" -o "codex_result.txt" -
```

**macOS / Linux (Bash)：**

```bash
codex exec --skip-git-repo-check -s workspace-write -C "/path/to/dir" -o "codex_result.txt" - <<'EOF'
你的任务描述...
EOF
```

## 常用参数说明

| 参数 | 说明 | 常用值 |
| :--- | :--- | :--- |
| `-` | 从 `stdin` 读取提示词并在 `EOF` 后立即执行 | 必传（放在末尾） |
| `--skip-git-repo-check` | 允许在非 Git 仓库目录执行（如桌面、临时目录） | 建议带上 |
| `-s`, `--sandbox` | 沙箱权限控制 | `read-only`（只读分析）/ `workspace-write`（可写文件） |
| `-C`, `--cd` | 指定 Codex 的工作根目录 | 项目目录或目标文件夹 |
| `-m`, `--model` | 覆盖默认模型 | 留空则使用 `~/.codex/config.toml` 默认配置 |
| `-o`, `--output-last-message` | 将 Codex 的最终回复写入指定文件 | 便于脚本精确读取结果 |

## 续接同一会话

如果需要基于上一次 Codex 执行继续追问或修改，可在原命令基础上使用 `resume`：

```bash
echo "继续补充单元测试" | codex exec resume --last -
```
