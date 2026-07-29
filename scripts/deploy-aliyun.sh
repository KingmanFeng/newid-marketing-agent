#!/usr/bin/env sh
# 阿里云 Ubuntu ECS 一键部署（在服务器上以 root 或 sudo 执行）
set -e

APP_DIR="${APP_DIR:-/opt/newid-marketing-agent}"
REPO="${REPO:-https://github.com/KingmanFeng/newid-marketing-agent.git}"
PORT="${PORT:-8111}"
HOST_PORT="${HOST_PORT:-8111}"
export HOST_PORT

echo "==> NEWID 营销 Agent · 阿里云部署"
echo "    目录: $APP_DIR"
echo ""

if ! command -v docker >/dev/null 2>&1; then
  echo "==> 安装 Docker..."
  apt-get update
  apt-get install -y ca-certificates curl git
  curl -fsSL https://get.docker.com | sh
  systemctl enable docker
  systemctl start docker
fi

if ! docker compose version >/dev/null 2>&1; then
  echo "==> 安装 Docker Compose 插件..."
  apt-get install -y docker-compose-plugin 2>/dev/null || true
fi

if [ ! -d "$APP_DIR/.git" ]; then
  echo "==> 克隆代码..."
  mkdir -p "$(dirname "$APP_DIR")"
  git clone "$REPO" "$APP_DIR"
else
  echo "==> 更新代码..."
  git -C "$APP_DIR" pull --ff-only || true
fi

cd "$APP_DIR"

if [ ! -f .env ]; then
  cp .env.example .env
  echo ""
  echo "请编辑 $APP_DIR/.env ，填入 SILICONFLOW_API_KEY"
  if [ -n "$SILICONFLOW_API_KEY" ]; then
    sed -i.bak "s|^SILICONFLOW_API_KEY=.*|SILICONFLOW_API_KEY=$SILICONFLOW_API_KEY|" .env
    echo "已从环境变量写入 SILICONFLOW_API_KEY"
  else
    echo "示例: nano .env"
    echo "填好后重新运行: sudo $0"
    exit 1
  fi
fi

mkdir -p data
[ -f data/leads.json ] || echo '[]' > data/leads.json

echo "==> 构建并启动容器..."
docker compose up -d --build

sleep 3
if curl -sf "http://127.0.0.1:${PORT}/healthz" >/dev/null; then
  IP=$(curl -s --max-time 3 ifconfig.me 2>/dev/null || curl -s --max-time 3 icanhazip.com 2>/dev/null || echo "你的公网IP")
  echo ""
  echo "=========================================="
  echo "  部署成功"
  echo "  访问: http://${IP}:${PORT}/"
  echo "  健康: http://${IP}:${PORT}/healthz"
  echo "  日志: cd $APP_DIR && docker compose logs -f"
  echo "=========================================="
else
  echo "启动后健康检查失败，请执行: docker compose logs"
  exit 1
fi
