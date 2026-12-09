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

`dqtx-agy-codex` 把这套调用封装成标准 Skill 和零依赖 Python 包装脚本，让你在 Antigravity 对话里直接说一句 **“让 Codex 去做这个”**，就能稳定调度本机 Codex CLI 完成任务并把结果带回来。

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
py -3 -X utf8 scripts/invoke_codex.py --cwd "D:\your\project" --sandbox workspace-write --prompt "修复登录校验空指针问题"
```

```bash
# macOS / Linux
python3 scripts/invoke_codex.py --cwd "/path/to/project" --sandbox read-only --prompt "审查代码潜在问题"
```

### 常用参数

| 参数 | 说明 | 默认值 |
| :--- | :--- | :--- |
| `--prompt` | 派发给 Codex 的任务描述（通过 `stdin` 传入） | 必填 |
| `--cwd` | Codex 执行任务的工作根目录 | `.` |
| `--sandbox` | 沙箱权限（`read-only` / `workspace-write` / `danger-full-access`） | `workspace-write` |
| `--model` | 临时覆盖默认模型（不传则使用 `~/.codex/config.toml` 配置） | 默认配置 |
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
