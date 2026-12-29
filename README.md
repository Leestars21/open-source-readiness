# Open Source Readiness

帮助 Codex 审查开源风险、设计 README，并用证据核验发布条件。

中文 · [English](README.en.md) · [开始使用](#开始使用) · [安装](#安装) · [设计指南](references/documentation-engineering.md) · [反馈](https://github.com/Leestars21/open-source-readiness/issues)

## 从问题到可执行的建议

**合成审查样例** · 以下为自包含输入。

请求：检查下面的 README，找出新用户开始使用时缺少的信息。

```markdown
# Sample Toolkit
A local file-conversion tool.

## Build
python -m build
```

- **问题：** 缺少首次转换入口。
- **证据：** 输入只有用途与构建命令。
- **建议：** 核实安装，补经过验证的转换命令和输出。
- **未验：** 未实际运行或审查发布条件，不能证明可公开。

## 开始使用

安装后，在目标项目里直接说明要做的工作。先从一个 README 和一条用户路径开始：

```text
使用 $open-source-readiness 整理当前项目的 README。
根据项目类型展示真实成果，让新用户能找到首次使用入口。
实际阅读合适的开源参考，检查中英文、窄屏和深浅主题。
只改文档与必要资源，保留内部资料；不推送，不发布。
完成后简要反馈实际检查和未验项。
```

你会得到适合项目的首页、相关文档更新和可复核的检查结果。桌面软件用真实界面，CLI 用命令与输出，Skill 用请求与成果，资源项目用分类索引；详见 [项目类型与证明方式](references/documentation-engineering.md#按项目类型选择证明方式)。

## 选择工作范围

| 需要完成什么 | Skill 如何处理 |
| --- | --- |
| 判断能否公开 | 只读审查文件、历史、隐私、许可与分发，给证据和优先建议 · Mode A |
| 先制定整改方案 | 给出文件级修改、依赖和验收条件，暂不实施 · Mode B |
| 整理或修复项目 | 在明确范围内修改，同步说明并验证 · Mode C |
| 验收指定版本 | 对确定提交与资产判断通过、未通过或证据不足 · Mode D |
| 设计 README 与治理文档 | 重建读者路径、成果展示与文案，实际检查渲染 |
| 完整开源筹备 | 整理隐私、结构与文档，再验收；明确要求上传时进入私有上传流程 |

适用于首次开源、私有仓库准备公开，以及现有开源项目的发布准备。评估请求默认只读；明确的整理请求直接进入其实施范围。普通业务开发、一般代码审查和单篇文档润色不自动触发完整治理。

<details>
<summary>只读审查与私有上传的调用示例</summary>

只读审查：

```text
使用 $open-source-readiness 执行 Mode A。
检查当前文件、全部可访问历史和拟分发内容，不修改项目。
给出覆盖说明、主要风险、优先建议和需要我决定的事项。
```

完整筹备并私有上传：

```text
使用 $open-source-readiness 将当前项目整理为可供后续公开的仓库。
完成本地隐私扫描、历史检查、README 和必要文档整理与验证，
然后上传到我的 GitHub 账号，明确创建 Private 仓库。
未经授权不得改 Public、发布 Release、选择许可证或重写原始历史。
如历史包含私人资料，在独立目录建立干净发布仓库，保留原项目。
```

“准备开源”和“验收通过”分别是任务目标与结论，不自动授权上传、公开或正式发布。具体流程见 [干净发布树与私有上传](references/private-staging.md)。

</details>

## 安装

需要支持 Agent Skills 的 Codex 环境。将仓库根目录作为完整 Skill 安装，保留 `SKILL.md`、`agents/`、`references/` 和 `scripts/`。

可以把以下请求交给 Codex：

```text
请从 https://github.com/Leestars21/open-source-readiness 安装根目录中的
open-source-readiness Skill 到我的用户级 Skill 目录。
先检查同名目录，已有安装时说明现状并保留现有内容。
```

也可以下载或克隆仓库，放入当前环境支持的用户级 Skill 目录。支持 `~/.codex/skills` 的环境使用 `~/.codex/skills/open-source-readiness/`；Windows 对应 `%USERPROFILE%\.codex\skills\open-source-readiness\`。源码也可通过目录链接使用，先核对已有安装与链接目标。

安装后，在新会话检查 `$open-source-readiness` 是否可用。已经打开的会话可以明确要求读取安装目录的 `SKILL.md`。

## 隐私与操作边界

隐私保护包含模型上下文。先在本地扫描、过滤和脱敏，再读取适合进入模型的内容；只输出脱敏位置、类型、数量和覆盖缺口。私有上传采用与未来公开相同的隐私标准。

[本地扫描器](references/privacy-scan.md) 使用 Python 标准库，检查工作树、索引、可达 Git 历史、提交说明和作者身份的审阅需求。它不发送网络请求、不试用凭据、不执行被审查项目。二进制、截图、LFS、子模块及缺失历史另行核查；候选命中不代表秘密有效，零命中不证明可以公开。

原项目、历史和有价值的内部资料保留在分发范围之外。`.gitignore` 无法清除已跟踪内容与历史。许可证由维护者决定；私有上传、转公开、历史改写和正式 Release 分别核对授权。

## 深入了解

[文档工程指南](references/documentation-engineering.md) 包含首屏与文案、不同项目的证明方式、素材隐私、[下载与安装](references/documentation-engineering.md#下载与安装的决策路径)、[徽章与许可](references/documentation-engineering.md#徽章与许可)、GitHub 原生版式，以及桌面、窄屏、深浅主题和中英文的具体验收。按任务读取相关章节，保留项目特点，先用代表性试点验证再推广。

| 文档 | 何时阅读 |
| --- | --- |
| [Skill 入口](SKILL.md) | 了解任务路由、证据与授权边界 |
| [审查清单](references/audit-checklist.md) | 核对隐私、历史、许可、工程与分发领域 |
| [报告模板](references/report-template.md) | 需要完整的 12 节审查报告时 |
| [发布验收](references/release-gate.md) | 验收确定提交与资产 |
| [本仓库规范](AGENTS.md) | 维护 Skill、文档和检查入口 |

普通任务在会话中简要交付，后续维护更新已有文档。

## 开发与反馈

Skill 指令无需安装依赖。本地扫描需要 Python 3.11+ 和 Git，文档校验另需 PyYAML 6.0.3：

```text
python -m pip install PyYAML==6.0.3
python scripts/validate_skill.py
python -m unittest discover -s scripts -p "test_*.py"
```

GitHub Actions 运行相同的文档检查和脚本测试，覆盖元数据、必要文件、Markdown 链接与锚点、图片引用，以及扫描器的输出脱敏和历史行为。静态检查与目标项目的运行、隐私和视觉审查分别验证。

通过 [Issues](https://github.com/Leestars21/open-source-readiness/issues) 反馈误触发、文档或证据缺口，也欢迎 PR。修改时同步中英文 README 和相关入口，附相称的验证证据，反馈只包含脱敏信息。

本 Skill 使用 [MIT 许可证](LICENSE)；该许可不替被审查的项目选择许可证。
