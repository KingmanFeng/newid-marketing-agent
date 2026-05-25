#!/usr/bin/env sh
# GitHub 推送 + Render 部署引导（需先完成 gh auth login）
set -e
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT"
GH="${ROOT}/bin/gh"
[ -x "$GH" ] || GH=gh
export GH_CONFIG_DIR="${GH_CONFIG_DIR:-$ROOT/.gh}"
mkdir -p "$GH_CONFIG_DIR"

echo "==> 检查 GitHub 登录..."
if ! "$GH" auth status >/dev/null 2>&1; then
  echo "未登录 GitHub，请先执行："
  echo "  $GH auth login --hostname github.com --git-protocol https --web"
  exit 1
fi

echo "==> 配置 git 使用 gh 凭据..."
"$GH" auth setup-git

echo "==> 推送代码到 origin/main..."
git push -u origin main

echo ""
echo "==> GitHub 推送完成"
echo "仓库: https://github.com/KingmanFeng/newid-marketing-agent"
echo ""
echo "==> 下一步：Render 部署"
echo "1. 打开 https://dashboard.render.com/blueprints"
echo "2. New Blueprint → 连接仓库 KingmanFeng/newid-marketing-agent"
echo "3. 填写环境变量 SILICONFLOW_API_KEY（硅基流动 Key）"
echo "4. Apply / Deploy，约 5～10 分钟后获得 https://xxx.onrender.com"
echo ""
echo "也可在浏览器打开 Blueprint 创建页（需已登录 Render）："
echo "  https://dashboard.render.com/select-repo?type=blueprint"
