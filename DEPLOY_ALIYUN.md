# 阿里云 ECS 部署指南

在阿里云上部署后，访问国内硅基流动 API 延迟低，**对话效果与本地基本一致**。

---

## 一、你需要提前准备

| 项目 | 说明 |
|------|------|
| 阿里云账号 | [https://www.aliyun.com](https://www.aliyun.com) |
| 硅基流动 API Key | [https://cloud.siliconflow.cn](https://cloud.siliconflow.cn) 注册并创建 Key |
| GitHub 仓库（可选） | `https://github.com/KingmanFeng/newid-marketing-agent` 已在用可跳过上传代码 |
| 域名（可选） | 没有域名可直接用 `http://公网IP:8080` |

---

## 二、购买并配置 ECS（控制台操作）

### 1. 创建实例

1. 阿里云控制台 → **云服务器 ECS** → **创建实例**
2. 推荐配置（演示够用）：
   - 地域：**华东 / 华北**（离用户近即可）
   - 镜像：**Ubuntu 22.04 64 位**
   - 规格：**2 核 2 GiB** 起（语音功能建议 2 核 4 GiB）
   - 系统盘：40 GiB
   - 公网：**分配公网 IPv4**，带宽按量或固定 1～5 Mbps
3. 登录方式：设置 **root 密码** 或绑定 **SSH 密钥**（推荐密钥）
4. 安全组：勾选放通 **22（SSH）**；部署后再放通 **8080**（或后面改用 80/443）

### 2. 安全组放通端口

**网络与安全** → **安全组** → 入方向 → **手动添加**：

| 端口 | 授权对象 | 用途 |
|------|----------|------|
| 22 | 你的办公 IP（或 0.0.0.0/0 仅测试） | SSH |
| 8080 | 0.0.0.0/0 | 直接访问 Agent（演示） |
| 80 / 443 | 0.0.0.0/0 | 配置域名 + HTTPS 时再加 |

记下实例 **公网 IP**，例如 `47.96.xxx.xxx`。

---

## 三、SSH 登录服务器

在你 **本机 Mac 终端** 执行（把 IP 和用户名换成你的）：

```bash
ssh root@47.96.xxx.xxx
```

首次登录若提示指纹，输入 `yes`。

---

## 四、一键部署（在服务器上执行）

登录服务器后，**整段复制执行**：

```bash
# 1. 安装 Docker（Ubuntu）
apt-get update
apt-get install -y ca-certificates curl git
curl -fsSL https://get.docker.com | sh
systemctl enable docker
systemctl start docker

# 2. 拉取代码
cd /opt
git clone https://github.com/KingmanFeng/newid-marketing-agent.git
cd newid-marketing-agent

# 3. 配置环境变量（必改 API Key）
cp .env.example .env
nano .env   # 把 SILICONFLOW_API_KEY= 改成你的真实 Key，Ctrl+O 保存，Ctrl+X 退出

# 4. 构建并启动
docker compose up -d --build

# 5. 查看状态
docker compose ps
docker compose logs -f --tail 50
```

浏览器访问：**http://你的公网IP:8080**

健康检查：**http://你的公网IP:8080/healthz**  
应看到 `"api_configured": true`, `"knowledge_loaded": true`。

---

## 五、使用项目自带脚本（可选）

若仓库里已有 `scripts/deploy-aliyun.sh`，在服务器上：

```bash
cd /opt/newid-marketing-agent
chmod +x scripts/deploy-aliyun.sh
sudo ./scripts/deploy-aliyun.sh
```

按提示输入硅基流动 API Key 即可。

---

## 六、日常运维命令

```bash
cd /opt/newid-marketing-agent

# 查看日志
docker compose logs -f

# 重启
docker compose restart

# 更新代码后重新部署
git pull
docker compose up -d --build

# 停止
docker compose down
```

数据目录 `./data/`（留资、会话记忆）已挂载到宿主机，重启容器**不会丢失**。

---

## 七、绑定域名 + HTTPS（可选）

1. 域名解析：A 记录指向 ECS 公网 IP  
2. 安装 Nginx：

```bash
apt-get install -y nginx certbot python3-certbot-nginx
```

3. Nginx 配置示例 `/etc/nginx/sites-available/newid`：

```nginx
server {
    listen 80;
    server_name agent.你的域名.com;

    location / {
        proxy_pass http://127.0.0.1:8080;
        proxy_http_version 1.1;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
        proxy_buffering off;          # 流式对话必须关缓冲
        proxy_read_timeout 300s;
    }
}
```

```bash
ln -s /etc/nginx/sites-available/newid /etc/nginx/sites-enabled/
nginx -t && systemctl reload nginx
certbot --nginx -d agent.你的域名.com
```

之后用 **https://agent.你的域名.com** 访问，安全组可关闭 8080 对外，只留 80/443。

---

## 八、环境变量说明（与本地一致）

在服务器 `/opt/newid-marketing-agent/.env` 中配置：

```env
SILICONFLOW_API_KEY=sk-你的密钥
SILICONFLOW_BASE_URL=https://api.siliconflow.cn/v1
SILICONFLOW_MODEL=deepseek-ai/DeepSeek-V3
SILICONFLOW_TEMPERATURE=0.75
SILICONFLOW_MAX_TOKENS=2048
SILICONFLOW_ASR_MODEL=FunAudioLLM/SenseVoiceSmall
HOST=0.0.0.0
PORT=8080
```

**切勿**把 `.env` 提交到 GitHub。

---

## 九、常见问题

| 现象 | 处理 |
|------|------|
| 浏览器打不开 | 检查安全组是否放通 8080；`docker compose ps` 是否为 running |
| 对话报错 | `docker compose logs` 看是否余额不足或 Key 错误；检查 `/healthz` |
| 效果不如本地 | 确认 `knowledge_loaded: true`；模型与本地 `.env` 一致 |
| 语音失败 | 国内服务器一般正常；看日志里 edge-tts 是否报错 |
| 更新不生效 | `git pull && docker compose up -d --build` |

---

## 十、你需要发给我的信息（若要我远程协助排查）

不用给密码。只需：

1. 公网 IP  
2. `/healthz` 返回的 JSON（可打码 Key）  
3. `docker compose logs --tail 30` 报错片段（如有）

我可以根据日志帮你看配置是否齐全。
