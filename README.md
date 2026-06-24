# xmind-qa-testcases

一个 Claude Code / Agent Skill：上传 `.xmind` 文件（或 XMind 截图），自动解析节点树，按「整体/局部 × 正向/反向」四象限设计测试用例，并直接导出为带样式的 Excel (`.xlsx`)。

## 功能

- 解析 `.xmind` 文件（支持新版 `content.json` 与旧版 `content.xml`），输出缩进式节点树
- 按场景法 / 边界值 / 等价类设计高覆盖率测试用例
- 导出 8 列标准 Excel：功能模块 / 测试层级 / 用例类型 / 测试标题 / 前置条件 / 测试步骤 / 预期结果 / 实际结果
- 步骤与预期结果在单元格内自动换行，`实际结果` 列留空供手工填写

## 安装

把本仓库克隆到 Claude Code 的 skills 目录即可：

```bash
git clone <本仓库地址> ~/.claude/skills/xmind-qa-testcases
```

依赖 Python 与 `openpyxl`：

```bash
python3 -m pip install --user openpyxl
```

## 使用

在 Claude Code 中发送 `.xmind` 文件并说「生成测试用例」，或手动调用 `/xmind-qa-testcases`。
默认导出到当前工作区的 `测试用例/<脑图名>测试用例.xlsx`。

## 目录结构

```
SKILL.md                  指令与工作流
scripts/parse_xmind.py    解析 .xmind，输出节点树
scripts/build_xlsx.py     用例 JSON -> 带样式 .xlsx
```
