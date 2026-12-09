---
name: dqtx-agy-codex
description: 让 Antigravity 作为主控 Agent，参照 team-mode 协作分工模式（Explorer / Executor / Reviewer / ExpertAdvisor / Image），通过非交互命令行（codex exec）将编程、调研、独立审查或生图任务派发给本机 OpenAI Codex CLI（默认 gpt-6-luna）执行并回收验收结果。当用户说“让 Codex 去做”“派给 Codex”“让 Codex 审查/调研/生图”时使用。
license: MIT
---

# dqtx-agy-codex（Team Mode 协作版）

采用 **主控统筹（Antigravity）+ 分角色派发（Codex CLI）** 的协作模式：主控负责拆解任务、划定文件写入边界与最终验收；Codex 作为独立子代理，按指定角色在隔离环境中执行并汇报结果。

## 分工角色与派发原则

按最小化派发原则，一次只派发完成子任务所需的最小角色：

| 角色 (`--role`) | 模型 / 推理档位 | 默认沙箱 | 适用场景与职责边界 |
| :--- | :--- | :--- | :--- |
| `explorer` | `gpt-6-luna` / `medium` / `fast` | `read-only` | 侦察兵：大代码库摸底、找文件与符号线索，只读不写 |
| `executor` | `gpt-6-luna` / `xhigh` | `workspace-write` | 施工队：目标与文件归属明确时独立实现、写代码/测试 |
| `reviewer` | `gpt-6.1-sol` / `high` | `read-only` | 质检：保持独立视角审查缺陷与风险，默认不改源文件 |
| `expert` | 不固定（派发时按需 `--model` 指定） | `workspace-write` | 外援专家：复杂架构决策、疑难攻关、复杂自动化 |
| `image` | 默认 GPT 6 Luna 路由（不额外覆盖） | `workspace-write` | 生图专员：调用内置生图工具生成真实图片并落盘 |

### 主控必守纪律

1. **明确文件所有权**：派发 `executor` / `expert` / `image` 时，在任务中写清允许写入的路径，避免与主控当前编辑冲突。
2. **保持独立视角**：派发 `reviewer` 时只给待审范围与验收标准，不暗示“你帮我看看是不是这里错了”。
3. **默认模型策略**：不额外覆盖模型时，直接使用本机 `~/.codex/config.toml` 默认模型（如 `gpt-6-luna`），包括生图任务。
4. **主控最终验收**：Codex 返回结果后，主控必须核对目标文件是否存在、内容或测试是否通过，再向用户汇报。

## 调用方式

### 方式一：使用内置包装脚本（推荐）

脚本会自动注入对应角色约束、通过 `stdin` 管道传入任务（避免 Windows PowerShell 卡在 `Reading additional input from stdin...`），并回收最终回复：

```powershell
# Windows (PowerShell)
py -3 -X utf8 scripts/invoke_codex.py --role executor --cwd "D:\your\project" --prompt "为 src/auth.py 补充边界单元测试，仅修改 tests/test_auth.py"

# 独立代码审查（只读）
py -3 -X utf8 scripts/invoke_codex.py --role reviewer --cwd "D:\your\project" --prompt "审查最近改动是否存在空指针、越界或安全隐患"

# 生成图片（默认使用 GPT 6 Luna）
py -3 -X utf8 scripts/invoke_codex.py --role image --cwd "C:\Users\Administrator\Desktop" --prompt "生成一张猫躺在沙发上的图片，保存到当前目录 cat-on-sofa.png"
```

macOS / Linux 将 `py -3 -X utf8` 替换为 `python3` 即可。

### 方式二：直接调用 `codex exec`

```powershell
$prompt | codex exec --skip-git-repo-check -s workspace-write -C "D:\path\to\dir" -o "codex_result.txt" -
```

## 续接同一会话

若需让同一个 Codex 角色继续补充或修复，使用 `resume` 续接上下文：

```bash
echo "根据审查意见继续修复边界用例" | codex exec resume --last -
```
