#!/usr/bin/env sh
set -e
cd "$(dirname "$0")/.."
echo "推送到 https://github.com/KingmanFeng/newid-marketing-agent"
echo "用户名: KingmanFeng"
echo "密码处请粘贴 GitHub Personal Access Token (勾选 repo 权限)"
echo ""
git push -u origin main
echo ""
echo "推送成功！下一步: https://dashboard.render.com → New → Blueprint → 选择该仓库"
