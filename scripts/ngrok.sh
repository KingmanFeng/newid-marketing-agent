#!/usr/bin/env sh
# 使用 ngrok 快速公网访问（最简单演示方式）
# 首次使用：1) https://dashboard.ngrok.com/signup 注册
#          2) 复制 Authtoken，执行: ngrok config add-authtoken <你的token>
set -e
cd "$(dirname "$0")/.."
PORT="${PORT:-8080}"
LOG="/tmp/marketing_agent.log"

ROOT="$(dirname "$0")/.."
NGROK_BIN=""
if command -v ngrok >/dev/null 2>&1; then
  NGROK_BIN=ngrok
elif [ -x "$ROOT/bin/ngrok" ]; then
  NGROK_BIN="$ROOT/bin/ngrok"
else
  echo "未安装 ngrok，请任选一种方式："
  echo "  brew install ngrok/ngrok/ngrok"
  echo "  或从 https://ngrok.com/download 下载后放到 PATH"
  exit 1
fi

if ! curl -sf "http://127.0.0.1:${PORT}/healthz" >/dev/null 2>&1; then
  echo "正在启动本地服务 (端口 ${PORT})..."
  if [ ! -d .venv ]; then
    echo "请先: python3 -m venv .venv && .venv/bin/pip install -e ."
    exit 1
  fi
  if [ ! -f .env ] && [ -f .env.example ]; then
    cp .env.example .env
    echo "已生成 .env，请编辑并填入 SILICONFLOW_API_KEY"
  fi
  pkill -f "uvicorn app.main:app.*${PORT}" 2>/dev/null || true
  HOST=0.0.0.0 PORT="$PORT" nohup .venv/bin/uvicorn app.main:app --host 0.0.0.0 --port "$PORT" >>"$LOG" 2>&1 &
  sleep 2
  if ! curl -sf "http://127.0.0.1:${PORT}/healthz" >/dev/null; then
    echo "服务启动失败，查看日志: tail -f $LOG"
    exit 1
  fi
  echo "本地服务已就绪: http://127.0.0.1:${PORT}"
fi

echo ""
echo "=========================================="
echo "  正在创建 ngrok 公网隧道..."
echo "  下方 Forwarding 行的 https://xxx.ngrok-free.app"
echo "  即为可分享的公网地址"
echo "=========================================="
echo ""

exec "$NGROK_BIN" http "$PORT" --log=stdout
