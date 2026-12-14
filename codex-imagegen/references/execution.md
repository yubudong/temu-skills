# 执行通用 Codex 生图

## 本机入口

依赖：已登录且具备内置生图能力的 Codex CLI、Python 3、Pillow。本机 2026-12-09 检查版本为 Codex 0.167.2、Pillow 12.2.0，`image_generation` 为 stable/true。不读取认证文件，不自动安装依赖或切换 API。

将下列技能根目录替换为当前技能的真实路径；提示词与参考图都使用绝对路径。提示词文件必须明确各参考图的角色、用户原意及业务约束。

```bash
python3 -I '<技能真实目录>/scripts/generate.py' \
  --prompt-file '/absolute/task/prompt.md' \
  --out '/absolute/task/output.png' \
  --ref '/absolute/reference.png' \
  --timeout-sec 600
```

`--ref` 可重复，无参考图时省略。每次生成一张，多张分别调用。脚本返回 JSON，输出实际路径、像素、格式、大小、SHA-256、本次线程 ID 及任务日志目录。实际格式若为 JPEG/WebP，会使用对应扩展名，调用方必须读取返回路径。`visual_review: pending` 表示尚需调用方目视验收。

脚本使用 Codex 的已有默认模型配置，不承诺图像模型的具体版本。CLI 不在 PATH 时，配置当前进程的正确 PATH 或报告阻碍，不修改全局配置。

## 取图与并发

脚本通过本次 `codex exec --json` 的 `thread.started.thread_id` 绑定产物，只读取 `$CODEX_HOME/generated_images/<thread_id>/`；未设置 CODEX_HOME 时使用 `~/.codex`。不读取会话历史、不扫描其他新增线程、不选最大或最新图片。

限定本次新线程只有一个可解码图片候选。缺失、多候选、失败事件或不兼容存储布局都明确失败，不猜图。校验实际格式与可解码性，以不覆盖方式发布到输出路径。每个调用独立日志目录，可以并发调用；业务上的主参考依赖仍需先完成再扩展。

使用 `workspace-write` 沙箱，不绕过审批。超时终止本次进程组，保留日志与已生成产物，便于定位；不自动重试消耗额度。输出目录应为本次任务专用目录，不是共享技能目录。

## 验证范围

本次整合验证 CLI 参数、功能开关、Python 依赖，并以离线图片和合成事件验证线程解析、格式、输出归属、拒绝覆盖及多候选失败。不声称完成真实生图联调。

线程图片目录是现有上游实现使用的约定，尚未通过当前账号的真实生成验证。如果当前 Codex 改变存储方式，脚本会失败并保留日志；不得退回扫描所有会话。首次真实任务需确认原生工具可用、线程存储布局与实际交付。

## 整合来源

- Pi 原 `gpt-image-2`：沿用提示词、重复参考参数与 Codex 订阅路线；未复用其全局新增会话差集、最大 base64 图片提取逻辑。
- 此前的文章配图技能中有一份指向 baoyu Codex wrapper 的说明，但该安装中没有 wrapper；本技能改为自包含的通用实现。
- 线程目录定位思路参考 JimLiu/baoyu-skills 的 `baoyu-codex-imagegen`，提交 `ca703c2d7c2c4399a1dc0cf82224f8551e05a96d`；本脚本为本地重新实现，不使用其 danger-full-access、旧目标校验、全局锁或缓存机制。
- 此前 `codex-imagegen-bridge` 的授权、参考交接与验收约定合并进本技能，旧入口撤下，避免多个重复触发源。
