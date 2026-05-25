#!/usr/bin/env sh
# 一键生成本地服务的公网地址（无需 ngrok 账号）
# 优先 localtunnel，可选 cloudflared
set -e
cd "$(dirname "$0")/.."
PORT="${PORT:-8080}"
LOG="/tmp/marketing_agent.log"

start_server() {
  if curl -sf "http://127.0.0.1:${PORT}/healthz" >/dev/null 2>&1; then
    return 0
  fi
  echo "正在启动本地服务..."
  [ -f .env ] || { [ -f .env.example ] && cp .env.example .env; }
  pkill -f "uvicorn app.main:app.*${PORT}" 2>/dev/null || true
  HOST=0.0.0.0 PORT="$PORT" nohup .venv/bin/uvicorn app.main:app --host 0.0.0.0 --port "$PORT" >>"$LOG" 2>&1 &
  sleep 2
  curl -sf "http://127.0.0.1:${PORT}/healthz" >/dev/null || {
    echo "启动失败: tail -f $LOG"
    exit 1
  }
}

start_localtunnel() {
  pkill -f "localtunnel.*${PORT}" 2>/dev/null || true
  sleep 1
  rm -f /tmp/lt.log
  npx --yes localtunnel --port "$PORT" 2>&1 | tee /tmp/lt.log &
  for _ in 1 2 3 4 5 6 7 8 9 10; do
    sleep 2
    URL=$(grep -o 'https://[a-z0-9-]*\.loca\.lt' /tmp/lt.log 2>/dev/null | head -1)
    if [ -n "$URL" ]; then
      echo ""
      echo "=========================================="
      echo "  公网地址: $URL"
      echo "  发给他人即可访问（首次可能需点 Continue）"
      echo "  按 Ctrl+C 停止隧道"
      echo "=========================================="
      echo ""
      wait
      exit 0
    fi
  done
  echo "localtunnel 启动失败，见 /tmp/lt.log"
  return 1
}

start_cloudflared() {
  CF="$PWD/bin/cloudflared"
  command -v cloudflared >/dev/null 2>&1 && CF=cloudflared
  [ -x "$CF" ] || return 1
  echo "使用 Cloudflare 隧道..."
  exec "$CF" tunnel --url "http://127.0.0.1:${PORT}"
}

start_server
if command -v npx >/dev/null 2>&1; then
  start_localtunnel || start_cloudflared
else
  start_cloudflared || {
    echo "请安装 Node.js (npx) 或 cloudflared"
    exit 1
  }
fi
