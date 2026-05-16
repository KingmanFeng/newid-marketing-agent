# GitHub + Render 部署步骤

> GitHub 用户名：**KingmanFeng**  
> 邮箱：`Fy472401680@gmail.com`  
> 仓库地址：`https://github.com/KingmanFeng/newid-marketing-agent`

---

## 第一步：在 GitHub 创建仓库

1. 浏览器打开 [https://github.com/new](https://github.com/new) 并登录（邮箱 `Fy472401680@gmail.com`）
2. 仓库名建议：`newid-marketing-agent`
3. 选择 **Public**（Render 免费版连接公开仓库更方便）
4. **不要**勾选 “Add a README”（本地已有代码）
5. 点击 **Create repository**

记下仓库地址：`https://github.com/KingmanFeng/newid-marketing-agent.git`

---

## 第二步：推送本地代码

在终端执行（把 `你的用户名` 换成真实 GitHub 用户名）：

```bash
cd "/Users/jiangjianghui/工作文件/cursor-agent/marketing_agent"

git init
git add .
git status   # 确认没有 .env 文件被加入

git commit -m "feat: NEWID 智能座舱营销 Agent，支持 Render 部署"

git branch -M main
git remote add origin https://github.com/KingmanFeng/newid-marketing-agent.git
git push -u origin main
```

首次 push 会要求登录 GitHub（浏览器或 Personal Access Token）。

### 使用 Personal Access Token 登录

1. GitHub → Settings → Developer settings → Personal access tokens → Tokens (classic)
2. Generate new token，勾选 `repo`
3. 复制 token，push 时密码处粘贴 token

---

## 第三步：Render 部署

1. 打开 [https://dashboard.render.com](https://dashboard.render.com) 并注册/登录（可用 GitHub 账号一键登录）
2. 点击 **New +** → **Blueprint**
3. 连接刚创建的 GitHub 仓库 `newid-marketing-agent`
4. Render 会读取仓库根目录的 `render.yaml`
5. 在环境变量页面填写（必填）：
   - **`SILICONFLOW_API_KEY`** = 你的硅基流动 Key（与本地 `.env` 中相同）
6. 点击 **Apply** / **Deploy**

约 5～10 分钟构建完成后，页面会显示：

**`https://newid-marketing-agent-xxxx.onrender.com`**

把该链接发给他人即可体验。

---

## 第四步：验证

访问：

```
https://你的域名/healthz
```

应看到 `"api_configured": true`。

---

## 常见问题

| 问题 | 处理 |
|------|------|
| 冷启动慢 | 免费版休眠后首次打开需等待 30～60 秒 |
| 构建失败 | 查看 Render Logs，确认 `Dockerfile` 在仓库根目录 |
| 对话无响应 | 检查 Render 环境变量 `SILICONFLOW_API_KEY` 是否填写 |
| 留资不保存 | 免费容器重启后 JSON 会清空，正式环境需挂载数据库 |

---

## 安全提醒

- **切勿**把 `.env` 或 API Key 提交到 GitHub
- 若 Key 曾泄露，请到硅基流动控制台轮换
