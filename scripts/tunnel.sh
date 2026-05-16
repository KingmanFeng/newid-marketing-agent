#!/usr/bin/env sh
# 本机快速公网体验（无需买服务器）
# 需先安装 cloudflared: brew install cloudflared
set -e
cd "$(dirname "$0")/.."
PORT="${PORT:-8080}"

if ! curl -sf "http://127.0.0.1:${PORT}/healthz" >/dev/null 2>&1; then
  echo "本地服务未运行，正在启动..."
  HOST=0.0.0.0 PORT="$PORT" nohup .venv/bin/uvicorn app.main:app --host 0.0.0.0 --port "$PORT" >/tmp/marketing_agent.log 2>&1 &
  sleep 2
fi

if ! command -v cloudflared >/dev/null 2>&1; then
  echo "请先安装 cloudflared: brew install cloudflared"
  echo "或访问 https://developers.cloudflare.com/cloudflare-one/connections/connect-networks/downloads/"
  exit 1
fi

echo "正在创建公网隧道，请把下方 https://xxx.trycloudflare.com 链接发给体验者..."
exec cloudflared tunnel --url "http://127.0.0.1:${PORT}"
