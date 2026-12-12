# Open Source Readiness

中文 · [English](README.en.md)

帮助 Codex 审查和整理软件项目的开源条件，完成文档治理、发布验收，以及明确授权的 GitHub 私有仓库上传。

[项目主页](https://github.com/Leestars21/open-source-readiness) · [使用示例](#使用示例) · [安装](#安装) · [文档工程](references/documentation-engineering.md) · [隐私扫描](references/privacy-scan.md) · [反馈](https://github.com/Leestars21/open-source-readiness/issues)

## 选择需要的工作

| 任务 | 工作范围 |
| --- | --- |
| 只读审查 · Mode A | 检查文件、Git 历史、隐私、许可与分发条件，给出证据和优先建议 |
| 整改计划 · Mode B | 制定文件级方案、依赖和验收标准，暂不修改 |
| 整理与整改 · Mode C | 按明确范围修改、同步说明并进行必要验证 |
| 发布验收 · Mode D | 对确定提交与资产判断通过、未通过或证据不足 |
| 文档工程专项 | 整理 README、文档结构与维护规则，限定为文档和必要配置 |
| 完整开源筹备 | 整理隐私、结构与文档，完成验收；明确要求上传时再准备私有仓库 |

适用于首次开源、私有仓库准备公开，以及已有开源项目的发布准备。普通业务开发、一般代码审查和单篇文档润色不自动触发完整治理。

## 使用示例

安装后，在目标项目中直接说明要做的工作和边界。

文档专项：

```text
使用 $open-source-readiness 整理当前项目的 README 和公开文档。
实际阅读适合本项目的成熟开源仓库，重建用户与开发者的文档导航，
保留有价值的内部资料，更新项目 AGENTS.md，并检查最终渲染效果。
只修改文档及必要维护配置，不改业务逻辑、不推送、不重写历史。
完成后在会话中简要反馈，不生成长篇治理报告。
```

完整筹备并私有上传：

```text
使用 $open-source-readiness 将当前项目整理为可供后续公开的仓库，
完成本地隐私扫描、Git 历史检查、README 和必要文档整理与验证，
然后上传到我的 GitHub 账号，明确创建 Private 仓库。
未经授权不得改 Public、发布 Release、选择许可证或重写原始历史。
如历史包含私人资料，在独立目录建立干净发布仓库，保留原项目。
```

只读审查：

```text
使用 $open-source-readiness 执行 Mode A。
检查当前文件、全部可访问历史和拟分发内容，不修改项目。
给出覆盖说明、主要风险、优先建议和需要我决定的事项。
```

明确的整理请求会进入实施范围，无需另行批准每个常规步骤。评估请求默认只读；“准备开源”本身不授权上传、公开或正式发布。

## 安装

需要支持 Agent Skills 的 Codex 环境。将仓库根目录作为一个完整 Skill 安装，保留 `SKILL.md`、`agents/`、`references/` 和 `scripts/`。

可以将以下请求交给 Codex：

```text
请从 https://github.com/Leestars21/open-source-readiness 安装根目录中的
open-source-readiness Skill 到我的用户级 Skill 目录。
先检查同名目录，已有安装时说明现状并保留现有内容。
```

也可以下载或克隆仓库，复制到当前环境支持的用户级 Skill 目录。支持 `~/.codex/skills` 的环境可使用 `~/.codex/skills/open-source-readiness/`；Windows 对应 `%USERPROFILE%\.codex\skills\open-source-readiness\`。源码目录也可通过目录链接使用，建立链接前检查同名安装。

安装后在新会话检查 `$open-source-readiness` 是否可用。已经打开的会话可明确要求读取安装目录中的 `SKILL.md`。

## 隐私与操作边界

隐私保护包含模型上下文。先用本地脚本扫描、过滤和脱敏，再读取可以进入模型的内容；输出仅含脱敏位置、类型、数量和覆盖缺口。即使上传私有仓库，也按未来公开的标准处理。

附带的 [本地扫描器](references/privacy-scan.md) 使用 Python 标准库，可检查工作树、可达 Git 历史、提交说明和作者身份的审阅需求。它不发送网络请求、不验证凭据，也不执行被审查项目。二进制、截图、LFS、子模块、缺失历史及超限内容需要另外核验；候选命中不代表秘密有效，零命中不证明可以公开。

`.gitignore` 无法清除已跟踪内容和历史。涉及私人资料时优先保留原项目，在独立目录整理允许分发的源码和资源。许可证由维护者决定；私有上传、转公开、历史改写和正式 Release 分别确认授权。

## 文档与维护方式

README 面向第一次进入项目的用户；详细内容按用户、开发者、贡献者和 AI Agent 的需要组织。参考项目的选择、Diátaxis 的应用、真实截图、自然写作、内部资料保留和渲染检查见 [文档工程指南](references/documentation-engineering.md)。

普通任务在会话中简要交付。需要完整审查报告时，可以使用包含 12 节的模板；后续开发优先更新现有文档，避免持续添加阶段总结和验收记录。

- [Skill 入口与任务路径](SKILL.md)
- [详细审查清单](references/audit-checklist.md)
- [完整审查报告模板](references/report-template.md)
- [最终发布验收](references/release-gate.md)
- [干净发布树与私有上传](references/private-staging.md)
- [本仓库维护规则](AGENTS.md)

## 开发与反馈

Skill 指令本身不要求安装依赖；本地扫描需要 Python 3.11+ 和 Git，文档校验另需 PyYAML 6.0.3。使用环境中的 Python 运行：

```text
python -m pip install PyYAML==6.0.3
python scripts/validate_skill.py
python -m unittest discover -s scripts -p "test_*.py"
```

GitHub Actions 运行相同的文档检查和脚本测试。检查范围包括元数据、必要文件、Markdown 链接与锚点、图片引用，以及扫描器的输出脱敏和历史覆盖行为；静态检查不代替对目标项目的真实审查。

通过 [Issues](https://github.com/Leestars21/open-source-readiness/issues) 反馈误触发、文档或证据缺口，也欢迎 PR。修改任务路径或边界时同步中英文 README，保持参考资料可发现，并附必要的验证证据。反馈只包含脱敏信息。

本 Skill 使用 [MIT 许可证](LICENSE)；该许可不替被审查的项目选择许可证。
