# ngrok 快速公网访问（最简单）

无需 GitHub / Render，本机 1 条命令即可生成公网链接。

## 一键启动

```bash
cd marketing_agent
chmod +x scripts/ngrok.sh
./scripts/ngrok.sh
```

终端里会出现类似：

```text
Forwarding   https://xxxx.ngrok-free.app -> http://localhost:8080
```

把 **`https://xxxx.ngrok-free.app`** 发给别人即可体验。

## 首次使用（若提示需要 Authtoken）

1. 免费注册：https://dashboard.ngrok.com/signup  
2. 复制页面上的 **Authtoken**  
3. 执行（二选一）：

```bash
# ngrok v3
ngrok config add-authtoken <你的token>

# 或项目自带的 v2 二进制
./bin/ngrok authtoken <你的token>
```

然后重新运行 `./scripts/ngrok.sh`。

## 前提

- 已配置 `marketing_agent/.env` 中的 **`SILICONFLOW_API_KEY`**
- 本机保持终端窗口不要关闭（关闭后公网链接失效）

## 说明

- 免费版 ngrok 域名每次重启可能变化
- 访客首次打开可能有 ngrok 提示页，点击 **Visit Site** 继续
- 项目已内置 `bin/ngrok`（macOS），也可自行 `brew install ngrok/ngrok/ngrok`
