#!/usr/bin/env bash
set -euo pipefail

REPO_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
MODE="${1:-plugin}"

install_plugin() {
  if ! command -v claude >/dev/null 2>&1; then
    echo "未找到 claude CLI。可改用: ./install.sh --links" >&2
    exit 1
  fi
  claude plugin marketplace add "$REPO_DIR"
  claude plugin install temu-skills@yubudong-skills
  echo
  echo "已按插件方式安装。重启 Claude Code 后生效；更新时先 git pull，再执行:"
  echo "  claude plugin marketplace update yubudong-skills"
  echo "  claude plugin update temu-skills@yubudong-skills"
}

link_skills() {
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
  echo "完成。重启 agent 后生效；更新时在本仓库执行 git pull 即可。"
}

case "$MODE" in
  --links|links)
    shift || true
    link_skills "${1:-$HOME/.claude/skills}"
    ;;
  --plugin|plugin)
    install_plugin
    ;;
  -h|--help|help)
    echo "用法:"
    echo "  ./install.sh                 以 Claude Code 插件方式安装整包（推荐）"
    echo "  ./install.sh --links [目录]  把四个目录链接到 ~/.claude/skills 或指定目录"
    ;;
  *)
    echo "未知参数: $MODE（可用 --links 或 --help）" >&2
    exit 1
    ;;
esac
