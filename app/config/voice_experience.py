"""可语音体验功能及示范话术（须与 data/knowledge.md 语音体验章节一致）。"""

WAKE_WORD = "你好大众"

# 功能名 -> 示范指令（不含唤醒词；完整口令为「你好大众，{utterance}」）
VOICE_UTTERANCES: dict[str, str] = {
    "AI智慧桌面": "打开导航",
    "AI出行管家": "帮我规划韩国3日游路线",
    "AI用车助手": "帮我规划一下充电路线",
    "AI旅途伙伴": "放一部适合小孩看的动画片",
    "AI情感伴侣": "陪我聊两句",
    "全场景智能语音交互": "打开空调",
    "沉浸式听唱一体": "播放周杰伦的歌",
    "情景模式": "打开小憩模式",
}


def format_voice_experience_guide() -> str:
    lines = [
        f"车内语音唤醒词：**{WAKE_WORD}**",
        "当回复中**重点介绍**以下任一声可体验功能时，须在该功能说明后**另起一句**引导体验，格式：",
        f"「您可以通过喊：{WAKE_WORD}，……，进行体验。」（口令须与下表一致或按场景合理替换目的地/内容，勿编造知识库未支持的能力。）",
        "",
        "| 功能名 | 示范口令（喊出完整句子） |",
        "| --- | --- |",
    ]
    for name, utterance in VOICE_UTTERANCES.items():
        full = f"{WAKE_WORD}，{utterance}"
        lines.append(f"| {name} | {full} |")
    return "\n".join(lines)
