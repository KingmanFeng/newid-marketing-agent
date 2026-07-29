# 阿里云部署指南（端口 8111）

公网 IP 示例：`47.90.222.138`  
访问地址：`http://47.90.222.138:8111/`

---

## 第一步：阿里云控制台 · 安全组

1. 登录 [ECS 控制台](https://ecs.console.aliyun.com/)
2. 找到你的实例 → **安全组** → **配置规则** → **入方向** → **手动添加**
3. 添加两条（若已有 22 可跳过 SSH）：

| 端口 | 协议 | 授权对象 |
|------|------|----------|
| 22 | TCP | 你的办公 IP 或 0.0.0.0/0 |
| **8111** | TCP | 0.0.0.0/0 |

保存。

---

## 第二步：Workbench 远程连接

1. 实例页 → **远程连接** → **Workbench** → **立即登录**
2. 看到 `root@...#` 提示符

---

## 第三步：安装 Docker（首次执行）

```bash
apt-get update
apt-get install -y ca-certificates curl git
curl -fsSL https://get.docker.com | sh
systemctl enable docker
systemctl start docker
docker --version
```

---

## 第四步：下载代码

```bash
cd /opt
git clone https://github.com/KingmanFeng/newid-marketing-agent.git
cd newid-marketing-agent
git pull
```

若已克隆过：

```bash
cd /opt/newid-marketing-agent
git pull
```

---

## 第五步：配置 API Key

```bash
cp .env.example .env
nano .env
```

修改这一行（必填）：

```env
SILICONFLOW_API_KEY=sk-你的真实密钥
```

可选确认：

```env
HOST=0.0.0.0
PORT=8080
```

保存：`Ctrl+O` 回车 → `Ctrl+X`

---

## 第六步：指定端口 8111 并启动

```bash
cd /opt/newid-marketing-agent
export HOST_PORT=8111
mkdir -p data
echo '[]' > data/leads.json 2>/dev/null || true
docker compose up -d --build
```

等待 3～8 分钟（首次构建较慢）。

---

## 第七步：检查是否成功

```bash
docker compose ps
curl -s http://127.0.0.1:8111/healthz
```

应返回 `"status":"ok"` 且 `"api_configured":true`。

浏览器打开：

- http://47.90.222.138:8111/
- http://47.90.222.138:8111/healthz

---

## 日常命令

```bash
cd /opt/newid-marketing-agent

# 查看日志
docker compose logs -f

# 重启
docker compose restart

# 更新代码后
git pull
export HOST_PORT=8111
docker compose up -d --build

# 停止
docker compose down
```

---

## 开机自启

Docker 已 `enable` 后，容器配置了 `restart: unless-stopped`，重启 ECS 后会自动拉起。

验证：`reboot` 后等 2 分钟再访问 healthz。

---

## 常见问题

| 问题 | 处理 |
|------|------|
| 浏览器打不开 | 检查安全组 **8111** 是否放行 |
| api_configured false | 检查 `.env` 里 API Key |
| 端口被占用 | `ss -tlnp \| grep 8111` 查看占用 |
| 改端口 | `export HOST_PORT=新端口` 后 `docker compose up -d` |
