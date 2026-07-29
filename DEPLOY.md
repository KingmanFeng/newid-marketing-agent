# 公网部署指南

让别人通过互联网访问 NEWID 营销 Agent，可选以下方式。

## 方式一：Cloudflare 隧道（最快，适合演示）

无需购买服务器，约 1 分钟获得公网 HTTPS 链接。

```bash
cd marketing_agent
source .venv/bin/activate
# 确保 .env 已配置 SILICONFLOW_API_KEY
HOST=0.0.0.0 uvicorn app.main:app --port 8080 &

# 安装隧道工具（仅需一次）
brew install cloudflared

# 生成公网链接
chmod +x scripts/tunnel.sh
./scripts/tunnel.sh
```

终端会输出类似 `https://xxxx.trycloudflare.com` 的地址，发给他人即可体验。

> 注意：本机关机或关闭隧道后链接失效；免费隧道域名每次可能变化。

---

## 方式二：阿里云 ECS（推荐，效果最接近本地）

详见 **[DEPLOY_ALIYUN.md](./DEPLOY_ALIYUN.md)**（购买 ECS、安全组、一键 Docker 部署、域名 HTTPS）。

```bash
# 在服务器上
git clone https://github.com/KingmanFeng/newid-marketing-agent.git /opt/newid-marketing-agent
cd /opt/newid-marketing-agent
cp .env.example .env && nano .env   # 填入 SILICONFLOW_API_KEY
docker compose up -d --build
```

## 方式三：Docker（其他云服务器 / 轻量主机）

适用于腾讯云、AWS 等任意 Linux 服务器。

```bash
cd marketing_agent
cp .env.example .env   # 填入 SILICONFLOW_API_KEY
docker compose up -d --build
```

- 访问：`http://服务器公网IP:8080`
- 建议前面加 Nginx 反向代理并配置 HTTPS 域名
- 留资数据持久化在 `data/leads.json`（已通过 volume 挂载）

仅构建镜像：

```bash
docker build -t newid-marketing-agent .
docker run -d -p 8080:8080 --env-file .env newid-marketing-agent
```

---

## 方式四：Render（免费托管，自动 HTTPS）

1. 将代码推送到 GitHub
2. 打开 [render.com](https://render.com) → New → Blueprint
3. 选择仓库中的 `marketing_agent/render.yaml`
4. 在控制台设置环境变量 **`SILICONFLOW_API_KEY`**（必填）
5. Deploy 完成后获得 `https://xxx.onrender.com`

免费套餐冷启动约 30～60 秒，适合轻量演示。

### 为什么 Render 上回复不如本地？如何对齐？

| 原因 | 说明 | 处理办法 |
|------|------|----------|
| **跨境网络** | Render 机房多在欧美，访问 `api.siliconflow.cn` 延迟高，流式易慢/截断 | 优先用 **Fly.io 香港（hkg）** 或国内云主机 Docker |
| **请求超时** | Render 免费版 HTTP 请求约 **30 秒** 上限，长回复可能被掐断 | 升级 Starter；或对话用同一模型、缩短首轮问题测试 |
| **冷启动** | 免费服务闲置后休眠，首条请求慢、体验差 | 访问前先打开 `/healthz` 预热；或设 `minInstances=1`（付费） |
| **环境变量不全** | 未配 `TEMPERATURE`/`MAX_TOKENS` 会与本地 `.env` 不一致 | 与本地 `.env.example` 逐项对齐（见 `render.yaml`） |
| **知识库未加载** | 镜像未包含 `data/knowledge.md` 时模型只能瞎编/拒答 | 部署后访问 `/healthz`，确认 `knowledge_loaded: true` |
| **会话记忆丢失** | 免费实例磁盘不持久，重启后会话记忆/留资清空 | Starter 挂载 Disk 到 `/app/data` |
| **语音差异** | Edge-TTS 在海外更易失败 | 与回复质量无关；国内机房部署 TTS 更稳 |

**与本地效果一致的最小清单：**

1. `SILICONFLOW_API_KEY`、模型、`SILICONFLOW_TEMPERATURE=0.75`、`SILICONFLOW_MAX_TOKENS=2048` 与本地相同  
2. 打开 `https://你的域名/healthz`，确认 `api_configured`、`knowledge_loaded` 均为 true  
3. 网页选**同一模型**（默认 DeepSeek V3）  
4. 尽量部署在**离中国近的区域**（推荐 `fly.toml` 的 `hkg`）  
5. 需要多轮记忆与留资长期保存 → Render Starter + Disk 或自有服务器 Docker volume  

---

## 方式五：Fly.io（香港节点，延迟较低）

```bash
cd marketing_agent
fly launch --no-deploy
fly secrets set SILICONFLOW_API_KEY=你的密钥
fly deploy
```

部署后执行 `fly open` 打开公网地址。

---

## 环境变量（云平台必填）

| 变量 | 说明 |
|------|------|
| `SILICONFLOW_API_KEY` | 硅基流动 API Key（必填） |
| `SILICONFLOW_MODEL` | 默认 `deepseek-ai/DeepSeek-V3` |
| `HOST` | 固定 `0.0.0.0` |
| `PORT` | 平台通常自动注入，默认 `8080` |

切勿将 `.env` 提交到 Git；仅在平台「Secrets / Environment」中配置。

---

## 安全建议

1. 演示环境勿在页面暴露 API Key
2. 正式对外建议加访问密码或 IP 白名单（Nginx `auth_basic`）
3. 定期轮换硅基流动 API Key
4. 留资数据含手机号，注意隐私合规与存储安全

---

## 健康检查

部署后访问：

```
https://你的域名/healthz
```

应返回 `{"status":"ok","api_configured":true,...}`。
