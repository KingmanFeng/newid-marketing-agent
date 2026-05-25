#!/usr/bin/env sh
# GitHub 登录（二选一）
set -e
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
GH="${ROOT}/bin/gh"
[ -x "$GH" ] || GH=gh
export GH_CONFIG_DIR="${GH_CONFIG_DIR:-$ROOT/.gh}"
mkdir -p "$GH_CONFIG_DIR"

if [ -n "$GITHUB_TOKEN" ]; then
  echo "使用 GITHUB_TOKEN 登录..."
  printf '%s\n' "$GITHUB_TOKEN" | "$GH" auth login --with-token
  "$GH" auth setup-git
  echo "登录成功"
  exit 0
fi

echo "浏览器登录 GitHub（推荐）..."
echo "若未自动打开，请访问 https://github.com/login/device 并输入终端显示的验证码"
exec "$GH" auth login --hostname github.com --git-protocol https --web
