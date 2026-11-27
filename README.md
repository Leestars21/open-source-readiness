# Open Source Readiness

中文 | [English](README.en.md)

项目主页：[Leestars21/open-source-readiness](https://github.com/Leestars21/open-source-readiness)

用于软件项目开源准备与发布审查的 Codex Skill。适合首次开源、私有仓库准备公开、已有开源项目发布前检查，以及 GitHub、GitLab 等平台的开源成熟度评估。支持不同操作系统、语言、技术栈和项目规模。

采用 [MIT 许可证](LICENSE)。

## 能力与工作模式

审查范围包括公开边界、隐私与凭据、Git 历史、LFS/子模块/Release 资产、许可证和第三方资源、文档与安装体验、测试与 CI、社区协作及构建来源。

| 模式 | 交付 | 操作边界 |
| --- | --- | --- |
| A · Audit Only，默认 | 完整证据报告、文件分类、优先整改建议 | 只读，不修改项目 |
| B · Remediation Plan | 文件级计划、依赖、优先级和验收标准 | 只制定计划 |
| C · Remediation | 分阶段执行与验证记录 | 仅执行明确批准的计划 |
| D · Release Gate | 通过／未通过／证据不足的发布条件判断 | 默认只读，验收与发布授权分开 |

报告使用 P0–P3 分级，分别标明已确认、疑似或待核验。完整报告包含 12 个领域；文件分类为 Public As-Is、Public After Modification、Private Only、History Cleanup Required、Needs Owner Decision。

## 使用条件

需要支持 Agent Skills 的 Codex 环境。基本流程无需额外脚本或依赖；Git 审查需要现有 Git 或可访问的历史证据。托管平台信息、LFS 内容、发行包和 CI 记录无法取得时，报告会明确列出覆盖缺口。

本 Skill 不要求安装指定扫描器，也不默认使用第三方扫描平台。实际构建、测试或安装验证需要明确授权与适当的隔离环境。

## 安装与跨项目调用

### 方式一：让 Codex 安装

复制以下提示词给 Codex：

```text
请从 https://github.com/Leestars21/open-source-readiness 安装仓库根目录中的 Skill，
名称为 open-source-readiness，安装到我的用户级 Skill 目录。
先检查同名目录；如果已存在，不要覆盖，先说明现状。
```

### 方式二：手动安装

下载或克隆该仓库，将包含 `SKILL.md` 的整个目录复制为用户级 Skill 目录中的 `open-source-readiness/`，保留 `agents/` 和 `references/`。用户级发现路径以当前 Codex 环境为准；支持 `~/.codex/skills` 的环境可使用 `~/.codex/skills/open-source-readiness`，Windows 对应 `%USERPROFILE%\.codex\skills\open-source-readiness`。

安装后开启新 Codex 会话，检查是否能找到 `$open-source-readiness`。已经打开的会话可以直接要求读取该目录的 `SKILL.md`，随后指定模式和目标项目。

### 从源码目录使用

也可以保留源码目录，并在用户级 Skill 目录建立指向它的目录链接。修改任一路径会作用于同一份文件；移动或删除源码目录会使链接失效。建立链接前检查同名 Skill，不覆盖已有目录。

## 使用示例

```text
使用 $open-source-readiness 对当前项目执行 Mode A。
目标是首次开源，只读审查当前文件、全部可访问历史及计划分发内容，输出完整报告。
```

```text
使用 $open-source-readiness，基于上一份审查报告执行 Mode B。
给出文件级整改计划、依赖和验收标准，先不要修改。
```

```text
使用 $open-source-readiness 执行 Mode C。
我批准计划中的 T-001 和 T-002；只修改其中列出的文件并完成对应验证。
```

```text
使用 $open-source-readiness 对指定版本执行 Mode D：Release Gate。
核验整改证据和发行资产，列出尚未解决的阻断项。
```

“帮我判断这个私有仓库是否可以公开”会使用默认只读审查。普通功能开发、一般代码审查、仅整理发布说明不会自动触发完整开源审查。

## 验证

运行仓库校验需要 Python 3.11+ 和 PyYAML 6.0.3；使用 Skill 本身不需要这些开发依赖。

```text
python -m pip install PyYAML==6.0.3
python scripts/validate_skill.py
```

校验覆盖 YAML、许可证元数据、必要文件、相对文档链接与 12 节报告结构。GitHub Actions 在提交和 PR 中运行相同校验。已有 Skill Creator 的环境也可以使用其 `scripts/quick_validate.py`。

实际使用检查还应覆盖四模式的授权边界、正反向触发，以及当前文件清理和历史处理的区别；静态校验不能代替项目审查证据。

## 贡献与反馈

欢迎通过 [Issues](https://github.com/Leestars21/open-source-readiness/issues) 反馈触发错误、证据缺口或操作边界问题，也可以提交 PR。修改时保持四模式与授权边界清楚、参考文件可发现，并同步中英文用户说明；提交前运行上述校验。

公开反馈只附脱敏信息，不上传真实凭据、私有源码、个人数据、完整数据库、论文附件或未经授权的材料。
