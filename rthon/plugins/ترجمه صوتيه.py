"""
777 RTHON — Google Voice Translation / TTS (Zero-Dependency Resilient Edition)
Commands:
  .صوت جوجل ar/en (reply to text)
  .صوت جوجل ar ; مرحبا بكم
Developer: @QQCQQC | Channel: @Source_R777
"""

from __future__ import annotations

import os
import subprocess
import urllib.parse
from datetime import datetime

import aiohttp

from rthon import rthon_bot
from ..core.managers import edit_delete, edit_or_reply
from . import deEmojify, reply_id

plugin_category = "الخدمات"

_TTS_LANGS = {
    "عربي": "ar",
    "انكليزي": "en",
    "انجليزي": "en",
    "تركي": "tr",
    "فرنسي": "fr",
    "الماني": "de",
    "اسباني": "es",
    "روسي": "ru",
}


async def _download_tts_mp3(text: str, lang: str, out_path: str) -> None:
    # Try optional gTTS first if installed, otherwise use direct Google Translate TTS API
    try:
        from gtts import gTTS  # type: ignore

        tts = gTTS(text, lang=lang)
        tts.save(out_path)
        return
    except Exception:
        pass

    chunks = []
    cur = text.strip()
    while cur:
        chunks.append(cur[:180])
        cur = cur[180:].strip()

    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
        "Referer": "https://translate.google.com/",
    }
    audio_bytes = bytearray()
    async with aiohttp.ClientSession(headers=headers) as session:
        for ch in chunks[:5]:
            url = (
                "https://translate.google.com/translate_tts"
                f"?ie=UTF-8&client=tw-ob&tl={urllib.parse.quote(lang)}&q={urllib.parse.quote(ch)}"
            )
            async with session.get(url, timeout=aiohttp.ClientTimeout(total=12)) as resp:
                if resp.status != 200:
                    raise RuntimeError(f"HTTP {resp.status}")
                audio_bytes.extend(await resp.read())

    if not audio_bytes:
        raise RuntimeError("لم يتم استلام صوت من الخدمة")
    with open(out_path, "wb") as f:
        f.write(audio_bytes)


@rthon_bot.rthon_cmd(
    pattern=r"صوت جوجل(?:\s|$)([\s\S]*)",
    command=("صوت جوجل", plugin_category),
    info={
        "header": "تحويل النص إلى رسالة صوتية بعدة لغات",
        "usage": ["{tr}صوت جوجل ar ; مرحبا", "{tr}صوت جوجل ar (بالرد)"],
    },
)
async def google_tts_cmd(event):
    input_str = (event.pattern_match.group(1) or "").strip()
    start = datetime.now()
    reply_to_id = await reply_id(event)

    if ";" in input_str:
        lan, text = input_str.split(";", 1)
    elif "|" in input_str:
        lan, text = input_str.split("|", 1)
    elif event.reply_to_msg_id:
        previous_message = await event.get_reply_message()
        text = (previous_message.message or previous_message.raw_text or "").strip()
        lan = input_str or "ar"
    else:
        if not input_str:
            return await edit_delete(event, "❌ **ردّ على رسالة أو اكتب:** `.صوت جوجل ar ; نص الرسالة`")
        parts = input_str.split(None, 1)
        if len(parts) == 2 and (parts[0].lower() in _TTS_LANGS or len(parts[0]) == 2):
            lan, text = parts[0], parts[1]
        else:
            lan = "ar" if any("\u0600" <= c <= "\u06ff" for c in input_str) else "en"
            text = input_str

    text = deEmojify(text.strip())
    if not text:
        return await edit_delete(event, "❌ لا يوجد نص لتحويله إلى صوت.")

    lan = _TTS_LANGS.get(lan.strip().lower(), lan.strip().lower() or "ar")
    catevent = await edit_or_reply(event, "🎙️ **جاري تحويل النص إلى صوت...**")
    os.makedirs("./temp", exist_ok=True)
    mp3_path = f"./temp/tts_{event.id}.mp3"
    opus_path = f"./temp/tts_{event.id}.ogg"

    try:
        await _download_tts_mp3(text, lan, mp3_path)
        send_path = mp3_path
        try:
            subprocess.check_output(
                [
                    "ffmpeg", "-y", "-i", mp3_path,
                    "-map", "0:a", "-codec:a", "libopus",
                    "-b:a", "64k", "-vbr", "on", opus_path,
                ],
                stderr=subprocess.STDOUT,
            )
            send_path = opus_path
        except Exception:
            send_path = mp3_path

        ms = max(1, (datetime.now() - start).seconds)
        await event.client.send_file(
            event.chat_id,
            send_path,
            reply_to=reply_to_id,
            allow_cache=False,
            voice_note=True,
        )
        await edit_delete(catevent, f"✅ تم تحويل النص إلى صوت خلال `{ms}` ثانية.", time=4)
    except Exception as exc:
        await edit_delete(catevent, f"❌ تعذر التحويل الصوتي: `{exc}`", time=7)
    finally:
        for fp in (mp3_path, opus_path):
            if os.path.isfile(fp):
                try:
                    os.remove(fp)
                except OSError:
                    pass
