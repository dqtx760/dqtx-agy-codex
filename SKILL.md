---
name: dqtx-agy-codex
description: 让 Antigravity 作为主控 Agent，参照 team-mode 协作分工模式（Explorer / Executor / Reviewer / ExpertAdvisor / Image），通过非交互命令行（codex exec）将编程、调研、独立审查或生图任务派发给本机 OpenAI Codex CLI（默认 gpt-6-luna）执行并回收验收结果。当用户说“让 Codex 去做”“派给 Codex”“让 Codex 审查/调研/生图”时使用。
license: MIT
---

# dqtx-agy-codex（Team Mode 协作版）

采用 **主控统筹（Antigravity）+ 分角色派发（Codex CLI）** 的协作模式：主控负责拆解任务、划定文件写入边界与最终验收；Codex 作为独立子代理，按指定角色在隔离环境中执行并汇报结果。

## 分工角色与派发原则

按最小化派发原则，一次只派发完成子任务所需的最小角色：

| 角色 (`--role`) | 默认沙箱 | 适用场景 | 职责边界 |
| :--- | :--- | :--- | :--- |
| `explorer` | `read-only` | 大型代码库摸底、依赖梳理、问题定位 | 只读调研，返回结构化发现，不改文件 |
| `executor` | `workspace-write` | 目标与文件归属明确的编码、脚本、修复 | 仅修改主控指定的目标文件/目录 |
| `reviewer` | `read-only` | 独立代码审查、验收检查 | 保持独立视角（不引导预设答案），指出缺陷与风险 |
| `expert` | `workspace-write` | 复杂架构决策、疑难排错、复杂自动化 | 给出独立方案或直接完成专项攻坚 |
| `image` | `workspace-write` | 生成配图、封面、插画并保存到指定路径 | 默认使用 Codex 内置生图（`gpt-6-luna`），落盘真实图片 |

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
