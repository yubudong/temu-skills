#!/usr/bin/env bash
set -euo pipefail

REPO_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
TARGET="${1:-$HOME/.claude/skills}"

mkdir -p "$TARGET"

for skill in temu-design temu-imagegen codex-imagegen temu-shared; do
  if [ ! -d "$REPO_DIR/$skill" ]; then
    echo "缺少目录: $REPO_DIR/$skill" >&2
    exit 1
  fi
  if [ -e "$TARGET/$skill" ] || [ -L "$TARGET/$skill" ]; then
    echo "已存在，跳过: $TARGET/$skill（如需替换请先手动移除）" >&2
    continue
  fi
  ln -s "$REPO_DIR/$skill" "$TARGET/$skill"
  echo "已链接: $TARGET/$skill -> $REPO_DIR/$skill"
done

echo
echo "完成。重新启动 agent 后生效；更新时在本仓库执行 git pull 即可。"
