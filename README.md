# Temu AI Skills

一套用于 **Temu 服装设计与商品生图** 的 agent 技能集，同时包含一个通用的 **Codex 生图**技能。适用于 Claude Code，以及任何能读取 `SKILL.md` 的 agent（Codex、Pi、DeepSeek harness 等）。

> 这些是工作流与经验规则，不是平台官方规范。Temu 的图片规格、类目规则与审核要求以卖家后台当前提示为准，生图完成也不代表一定通过审核。

## 包含的技能

| 目录 | 作用 |
|---|---|
| `temu-design/` | 从参考图或文字做服装设计：主题分析、方向提案、系列规划、正面/背面/模特三份完整中文提示词、改款与版本同步、完成后归档。 |
| `temu-imagegen/` | Temu 商品图制作与验收：正/背/模特主图、片图与标准码试套流程、高清印花母稿、P49 肩部与领口标准、文件规格与命名。 |
| `codex-imagegen/` | 通用 Codex 生图：任意题材的生成与参考图编辑，含 `scripts/generate.py`，用 Codex 内置 `image_gen` 产出并精确回收本次线程的图片。 |
| `temu-shared/` | **必需依赖**。`temu-design` 与 `temu-imagegen` 共用的场景、底版、交接与清理规则，以及童装圆领长短袖底版规格。 |

`temu-design` 和 `temu-imagegen` 通过 `../temu-shared/` 相对路径引用共用规则，因此四个目录必须放在同一级。

## 环境要求

- 能加载 `SKILL.md` 的 agent（推荐 Claude Code）。
- 实际生图：本机 `codex` CLI 已安装并登录，且内置 `image_gen` 可用。技能本身不共享账号、额度或登录状态。
- `codex-imagegen/scripts/generate.py`：Python 3 与 Pillow。

## 安装

### macOS / Linux

```bash
git clone https://github.com/yubudong/temu-skills.git
cd temu-skills
./install.sh              # 默认链接到 ~/.claude/skills
```

也可以指定目录：

```bash
./install.sh /path/to/skills
```

`install.sh` 使用符号链接，之后 `git pull` 即可更新。也可以手动把四个目录复制或链接到 `~/.claude/skills/`。

### Windows

把 `temu-design/`、`temu-imagegen/`、`codex-imagegen/`、`temu-shared/` 四个目录复制到 `%USERPROFILE%\.claude\skills\` 下（保持同级）。

## 上手

- 设计新图：直接说需求，由 `temu-design` 进入；确认提示词后再由 `temu-imagegen` 实际生图。
- 只做商品图：“为这款做 Temu 主图” / “只补模特图”，会走 `temu-imagegen`。
- 非 Temu 生图：任何插画、封面、商品图、海报请求由 `codex-imagegen` 走 Codex。
- 生图统一由 Codex 执行，不自动改用其他供应商。无法连接 Codex 时技能会明确报告阻碍，而不是假装完成。

## 使用说明

- **修改授权**：技能文档要求对技能文件的每次修改都取得明确授权；执行任务不等于修改授权。
- **素材**：`temu-imagegen/assets/` 是领口、肩部、后领等结构参考裁图，用于提示词绑定和验收对照。
- **开源副本的处理**：公开版本已把原始本机绝对路径与个人称谓做通用化处理，不影响工作流规则。
- **隐私**：技能不读取 Codex 认证文件；生成与任务记录都留在任务目录。

## License

MIT，见 [LICENSE](LICENSE)。
