"""Edge-TTS 开源语音库支持的中文音色（https://github.com/rany2/edge-tts）。"""

from typing import List

from pydantic import BaseModel


class VoiceOption(BaseModel):
    id: str
    name: str
    gender: str = ""
    tag: str = ""


TTS_VOICES: List[VoiceOption] = [
    VoiceOption(
        id="zh-CN-XiaoxiaoNeural",
        name="晓晓",
        gender="女",
        tag="推荐",
    ),
    VoiceOption(
        id="zh-CN-XiaoyiNeural",
        name="晓伊",
        gender="女",
        tag="温柔",
    ),
    VoiceOption(
        id="zh-CN-YunxiNeural",
        name="云希",
        gender="男",
        tag="阳光",
    ),
    VoiceOption(
        id="zh-CN-YunjianNeural",
        name="云健",
        gender="男",
        tag="沉稳",
    ),
    VoiceOption(
        id="zh-CN-YunyangNeural",
        name="云扬",
        gender="男",
        tag="新闻",
    ),
]

DEFAULT_VOICE = TTS_VOICES[0].id
