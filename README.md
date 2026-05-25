# NEWID 智能座舱营销 Agent

一汽-大众 NEWID 车型智能座舱营销对话系统：根据用户**座位**（主驾/副驾/后排）与**性别**个性化介绍亮点，支持网页对话、留资收集与管理导出。

## 功能

- 基于本地 `data/knowledge.md` 知识库（NEWID 智能座舱亮点）进行 RAG 式上下文注入
- 硅基流动大模型（OpenAI 兼容 API），网页顶部可切换 8 款常用模型
- 主驾侧重驾驶/智驾；副驾侧重娱乐舒适；后排侧重空间与家庭体验
- 对话中引导留资，支持表单提交与对话自动识别姓名+手机号
- **语音播报**：基于开源 [edge-tts](https://github.com/rany2/edge-tts) 中文神经语音，回复完成后自动朗读，可切换音色
- 留资管理：全部记录 / 姓名 / 手机号 / 性别分栏查看，一键导出 CSV

## 公网快速体验（推荐 ngrok）

```bash
./scripts/ngrok.sh
```

详见 [NGROK.md](./NGROK.md)。其他方式见 [DEPLOY.md](./DEPLOY.md)。

## 快速启动

```bash
cd marketing_agent
python3 -m venv .venv
source .venv/bin/activate
pip install -e .
cp .env.example .env
# 编辑 .env，填入 SILICONFLOW_API_KEY 和模型名
uvicorn app.main:app --host 127.0.0.1 --port 8080 --reload
```

浏览器打开：**http://127.0.0.1:8080**

## 环境变量

| 变量 | 说明 |
|------|------|
| `SILICONFLOW_API_KEY` | 硅基流动 API Key（必填） |
| `SILICONFLOW_BASE_URL` | 默认 `https://api.siliconflow.cn/v1` |
| `SILICONFLOW_MODEL` | 默认模型 ID，网页中可手动切换 |
| `SILICONFLOW_TEMPERATURE` | 默认 0.75 |
| `SILICONFLOW_MAX_TOKENS` | 默认 2048 |

## API

- `POST /api/v1/chat` — 对话
- `GET/POST /api/v1/leads` — 留资列表/新增
- `GET /api/v1/leads/export?view=all|name|phone|gender` — 导出 CSV
- `DELETE /api/v1/leads/{id}` — 删除记录
- `GET /api/v1/models` — 可选模型列表
- `GET /api/v1/tts/voices` — 播报音色列表
- `POST /api/v1/tts` — 文本转语音（MP3）
- `GET /healthz` — 健康检查

### 可选模型（网页下拉切换）

DeepSeek V3（默认）、DeepSeek V2.5、Qwen2.5 72B/32B/7B、GLM-4 9B、Llama 3.1 70B、DeepSeek R1

留资数据保存在 `data/leads.json`。
