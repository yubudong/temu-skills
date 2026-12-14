# Temu AI Skills

一套用于 **Temu 服装设计与商品生图** 的 Claude Code 技能包，内含通用 **Codex 生图** 技能。仓库同时是一个 Claude Code 插件市场：可以整包安装，也可以只取用其中某个分技能。

> 这些是工作流与经验规则，不是平台官方规范。Temu 的图片规格、类目规则与审核要求以卖家后台当前提示为准，生图完成也不代表一定通过审核。

## 仓库结构

```
temu-skills/
├── .claude-plugin/
│   ├── plugin.json          # 技能包清单
│   └── marketplace.json     # 插件市场清单
├── temu-design/             # 分技能：设计与提示词
├── temu-imagegen/           # 分技能：商品生图与验收
├── codex-imagegen/          # 分技能：通用 Codex 生图
├── temu-shared/             # 共用依赖，不是独立技能
├── install.sh
├── README.md
└── LICENSE
```

| 目录 | 作用 |
|---|---|
| `temu-design/` | 从参考图或文字做服装设计：主题分析、方向提案、系列规划、正面/背面/模特三份完整中文提示词、改款与版本同步、完成后归档。 |
| `temu-imagegen/` | Temu 商品图制作与验收：正/背/模特主图、片图与标准码试套流程、高清印花母稿、P49 肩部与领口标准、文件规格与命名。 |
| `codex-imagegen/` | 通用 Codex 生图：任意题材的生成与参考图编辑，含 `scripts/generate.py`，用 Codex 内置 `image_gen` 产出并精确回收本次线程的图片。 |
| `temu-shared/` | **共用依赖**。`temu-design` 与 `temu-imagegen` 共用场景、底版、交接与清理规则，以及童装圆领长短袖底版规格。不是独立技能。 |

每个分技能都有自己的 `SKILL.md`，单独触发、单独修改。改一个分技能不会影响其他分技能；`temu-shared/` 是两个 Temu 技能共同引用的规则，改动会同时影响这两个。

## 环境要求

- 能加载 `SKILL.md` 的 agent（推荐 Claude Code 2.x）。
- 实际生图：本机 `codex` CLI 已安装并登录，且内置 `image_gen` 可用。技能本身不共享账号、额度或登录状态。
- `codex-imagegen/scripts/generate.py`：Python 3 与 Pillow。

## 安装方式一：整包装为 Claude Code 插件（推荐）

在 Claude Code 中直接添加市场并安装：

```text
/plugin marketplace add yubudong/temu-skills
/plugin install temu-skills@yubudong-skills
```

或者用本地克隆的仓库：

```bash
git clone https://github.com/yubudong/temu-skills.git
cd temu-skills
./install.sh
```

`install.sh` 默认执行上面两条插件命令。

更新（清单不固定版本号，按 commit 跟踪；每次 push 后执行）：

```text
/plugin marketplace update yubudong-skills
/reload-plugins
```

也可以在 shell 中直接更新：

```bash
claude plugin update temu-skills@yubudong-skills
```

三个技能会以 `temu-skills:temu-design`、`temu-skills:temu-imagegen`、`temu-skills:codex-imagegen` 的形式加载，各自保留独立描述与触发条件。

## 安装方式二：只取用单个分技能

### 只需 `codex-imagegen`

它完全独立，不需要 `temu-shared/`：

```bash
git clone --depth 1 https://github.com/yubudong/temu-skills.git
cp -R temu-skills/codex-imagegen ~/.claude/skills/
```

### 需要 `temu-design` 或 `temu-imagegen`

这两个技能共用 `temu-shared/`，必须一起安装并保持同级：

```bash
git clone --filter=blob:none --sparse https://github.com/yubudong/temu-skills.git
cd temu-skills
git sparse-checkout set temu-design temu-imagegen temu-shared
```

然后把这三个目录复制或链接到 `~/.claude/skills/`：

```bash
ln -s "$PWD/temu-design" "$HOME/.claude/skills/temu-design"
ln -s "$PWD/temu-imagegen" "$HOME/.claude/skills/temu-imagegen"
ln -s "$PWD/temu-shared" "$HOME/.claude/skills/temu-shared"
```

只做设计不实际生图时，可以只装 `temu-design` + `temu-shared`。

### 手动链接全部技能

```bash
./install.sh --links
```

默认链接到 `~/.claude/skills`，也可以指定目录：

```bash
./install.sh --links /path/to/skills
```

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
