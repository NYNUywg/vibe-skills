#!/bin/bash
# install.sh — 在任何一台 Mac 上装好这套 Vibe 知识视频 skill（可重复运行，幂等）
# 用法：bash install.sh [目标根目录，默认 ~/gpt-ada-vibe]
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
ROOT="${1:-$HOME/gpt-ada-vibe}"
SKILLS=(vibe-zhishi vibe-baodian vibe-baopu vibe-douyin vibe-zhishi-full)

mkdir -p "$HOME/.claude/skills" "$HOME/.config/opencode/skills" "$ROOT"
for s in "${SKILLS[@]}"; do
  rm -rf "$HOME/.claude/skills/$s"
  cp -R "$HERE/skills/$s" "$HOME/.claude/skills/$s"
  rm -rf "$HOME/.config/opencode/skills/$s"
  # opencode 从 ~/.config/opencode/skills 读；软链到 ~/.claude/skills 的同一份
  ln -s "$HOME/.claude/skills/$s" "$HOME/.config/opencode/skills/$s"
  rm -rf "$ROOT/.claude/skills/$s"
  mkdir -p "$ROOT/.claude/skills"
  cp -R "$HERE/skills/$s" "$ROOT/.claude/skills/$s"
done

# 轻量参考工程：gpt-ada 的源码（无渲染产物、无 wav；wav 用脚本重生成）
if [ -d "$HERE/repo/videos/gpt-ada" ]; then
  mkdir -p "$ROOT/videos"
  if [ ! -d "$ROOT/videos/gpt-ada" ]; then
    cp -R "$HERE/repo/videos/gpt-ada" "$ROOT/videos/gpt-ada"
  else
    echo "keep existing $ROOT/videos/gpt-ada (source files not overwritten)"
  fi
  cp -n "$HERE/repo/batch.json" "$ROOT/batch.json" 2>/dev/null || true
  cp -n "$HERE/repo/README.md" "$ROOT/README.md" 2>/dev/null || true
fi

echo "skills installed → ~/.claude/skills/  (linked into ~/.config/opencode/skills/)"
echo "workspace        → $ROOT"
echo
echo "check tools:"
for t in node npx ffmpeg ffprobe uv python3; do
  if command -v "$t" >/dev/null 2>&1; then echo "  ok   $t"; else echo "  MISS $t   (brew install ffmpeg uv node)"; fi
done
command -v browse >/dev/null 2>&1 && echo "  ok   browse (browser relay; browser publishing only)" || echo "  opt  browse — only needed to publish in the real browser; run: browse install"
echo
echo "next: open opencode, say: 「按 vibe-zhishi-full 的流程，给我做一个新选题的视频」"
