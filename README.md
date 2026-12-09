<p align="center">
  <img src="./assets/readme/hero.svg" width="100%" alt="dqtx-agy-codex：让 Antigravity 一键通过非交互管道调用本机 OpenAI Codex CLI 执行任务并回收结果">
</p>

<p align="center">
  <strong>Antigravity ➔ OpenAI Codex CLI 跨 Agent 委派技能</strong> · 零第三方依赖 · Windows / macOS / Linux 通用
</p>

---

## 解决什么问题

在 Antigravity 里直接用命令行调 `codex exec "prompt"` 时，很容易踩中两个坑：

1. **PowerShell 后台卡死**：直接把任务作为参数传给 `codex exec`，在非交互后台任务里会停在 `Reading additional input from stdin...` 一直挂起；
2. **非 Git 目录报错**：在桌面或普通文件夹跑任务会被默认的 Git 仓库检查拦截。

`dqtx-agy-codex` 参照 `team-mode` 分工模式封装了标准 Skill 和零依赖 Python 包装脚本：由 **Antigravity 作为主控 Agent** 负责拆解任务、划定写入边界并做最终验收；**Codex CLI** 按角色（`explorer` / `executor` / `reviewer` / `expert` / `image`）在隔离环境中独立执行并回传结果，生图与执行默认使用本机配置的 `gpt-6-luna` 模型。

---

## 团队分工模式（Team Mode）

| 角色 (`--role`) | 模型 / 推理档位 | 默认沙箱 | 职责定位 |
| :--- | :--- | :--- | :--- |
| `explorer` | `gpt-6-luna` / `medium` / `fast` | `read-only` | 侦察兵：大型代码库摸底、定位关键路径与线索 |
| `executor` | `gpt-6-luna` / `xhigh` | `workspace-write` | 施工队：按明确文件归属独立编写代码、补测试 |
| `reviewer` | `gpt-6.1-sol` / `high` | `read-only` | 质检：保持客观中立视角检查缺陷与风险 |
| `expert` | 不固定（按需 `--model` 指定） | `workspace-write` | 外援专家：处理复杂架构决策、疑难排错或自动化 |
| `image` | 默认 GPT 6 Luna 路由 | `workspace-write` | 生图专员：调用内置生图工具生成真实图片并落盘 |

---

## 工作机制

<p align="center">
  <img src="./assets/readme/workflow.svg" width="100%" alt="dqtx-agy-codex 工作机制：主 Agent 派单后通过 stdin 管道传参给 codex exec，并在沙箱执行后落盘回收结果">
</p>

---

## 安装方式

### 前置依赖

1. **OpenAI Codex CLI**：已安装并完成登录（`codex --version` 可用，默认读取 `~/.codex/config.toml` 配置的模型）
2. **Python 3.9+**（仅使用标准库，无需安装任何第三方包）

### 安装 Skill

**方式一：通过 `skills` CLI 全局安装**

```bash
npx skills add https://github.com/dqtx760/dqtx-agy-codex --global
```

**方式二：手动克隆到全局 Skill 目录**

```bash
# 通用 Agent Skills 目录（Antigravity / Codex 等均可识别）
git clone https://github.com/dqtx760/dqtx-agy-codex.git ~/.agents/skills/dqtx-agy-codex
```

> Windows PowerShell 对应路径为 `"$env:USERPROFILE\.agents\skills\dqtx-agy-codex"`。

---

## 使用示例

安装好以后，直接在 Antigravity 对话中指派任务即可：

- 「让 Codex 帮我给当前项目补全单元测试」
- 「派 Codex 生成一张猫躺在沙发上的图片放到桌面」
- 「用 Codex 只读审查一下 `src/` 目录的潜在问题」

也可以直接在终端调用包装脚本：

```powershell
# Windows (PowerShell)
py -3 -X utf8 scripts/invoke_codex.py --role executor --cwd "D:\your\project" --prompt "修复登录校验空指针问题"

# 独立审查（只读）
py -3 -X utf8 scripts/invoke_codex.py --role reviewer --cwd "D:\your\project" --prompt "审查最近改动是否存在边界缺陷"

# 生成图片（默认 GPT 6 Luna）
py -3 -X utf8 scripts/invoke_codex.py --role image --cwd "C:\Users\Administrator\Desktop" --prompt "生成猫躺在沙发上的图片保存到 cat-on-sofa.png"
```

```bash
# macOS / Linux
python3 scripts/invoke_codex.py --role reviewer --cwd "/path/to/project" --prompt "审查代码潜在问题"
```

### 常用参数

| 参数 | 说明 | 默认值 |
| :--- | :--- | :--- |
| `--prompt` | 派发给 Codex 的任务描述（通过 `stdin` 传入） | 必填 |
| `--role` | 分配的小队角色（`executor` / `explorer` / `reviewer` / `expert` / `image`） | `executor` |
| `--cwd` | Codex 执行任务的工作根目录 | `.` |
| `--sandbox` | 可选沙箱覆盖（默认自动匹配对应角色的推荐沙箱） | 按角色自动匹配 |
| `--model` | 临时覆盖模型（不传则按角色自动匹配；`image` 走默认 GPT 6 Luna 路由） | 按角色自动匹配 |
| `--effort` | 临时覆盖推理档位（`low` / `medium` / `high` / `xhigh`） | 按角色自动匹配 |
| `--output` | 指定最终回复保存路径（不传则自动使用临时文件并打印） | 自动临时文件 |

## 👨‍💻 关于我

**大强同学（Derek Zhao）**
AI 工具与工作流实践者 · GitHub 开源项目作者

我在 Windows、AI Agent、Obsidian 和个人网站这些真实场景里，
把能跑通的工具、Skill 和流程，整理成可复用的开源项目与交付方案。

- 文章与工具：[dqtx.cc](https://www.dqtx.cc/) · [os.dqtx.cc](https://os.dqtx.cc/) · [blog.dqtx.cc](https://blog.dqtx.cc/)
- 关注更新：[B 站](https://space.bilibili.com/491358682/upload/video) · [YouTube](https://www.youtube.com/@dqtx760/videos) · [即刻](https://web.okjike.com/u/24236868-c3e9-49ef-ab93-93a60e1a25db) · [CSDN](https://blog.csdn.net/2402_82616859?type=blog)
- 公众号：微信搜索「大强同学」

![](./assets/readme/wechat-qr.webp)

卡在安装、配置、报错，或想把 AI 接进自己的工作流，可以直接找我。

## 许可证

[MIT](LICENSE)
