# -*- coding: utf-8 -*-
"""
777 RTHON — Alive & Status Plugin (الفحص.py)
Developer: @QQCQQC | Channel: @Source_R777
"""

from __future__ import annotations

import os
import random
import re
import time
from datetime import datetime
from platform import python_version

from telethon import version
from telethon.errors.rpcerrorlist import (
    MediaEmptyError,
    WebpageCurlFailedError,
    WebpageMediaEmptyError,
)
from telethon.events import CallbackQuery

from rthon import StartTime, rthon_bot, rthonversion

from ..Config import Config
from ..core.managers import edit_or_reply
from ..helpers.functions import check_data_base_heal_th, get_readable_time, rthonalive
from ..helpers.utils import reply_id
from ..sql_helper.globals import gvarstatus
from . import mention

plugin_category = "العروض"
STATS = gvarstatus("Z_STATS") or "فحص"


def _resolve_alive_pic() -> str:
    custom = gvarstatus("ALIVE_PIC")
    if custom:
        return custom
    for p in ("TRalls/media/alive_777.jpg", "TRallstests/media/alive_777.jpg"):
        if os.path.isfile(p):
            return p
    return "TRallstests/media/alive_777.jpg"


zed_temp = """<b>{ALIVE_TEXT}</b>
<blockquote>• {Z_EMOJI} <b>قاعدة البيانات:</b> تعمل بنجاح ✓
• {Z_EMOJI} <b>إصدار السورس:</b> <code>v{zdver}</code>
• {Z_EMOJI} <b>التيليثون:</b> <code>{telever}</code> | <b>بايثون:</b> <code>{pyver}</code>
• {Z_EMOJI} <b>مدة التشغيل:</b> <code>{uptime}</code>
• {Z_EMOJI} <b>السرعة (Ping):</b> <code>{ping:.1f} ms</code></blockquote>
<blockquote>👨‍💻 @QQCQQC | 📢 @Source_R777</blockquote>"""


@rthon_bot.rthon_cmd(pattern=f"{STATS}$")
async def amireallyalive(event):
    reply_to_id = await reply_id(event)
    uptime = await get_readable_time(int(time.time() - StartTime))
    start = datetime.now()
    rthon_event = await edit_or_reply(event, "**⚡ جاري فحص سورس 777 RTHON ...**")
    ms = (datetime.now() - start).microseconds / 1000
    _, check_sgnirts = check_data_base_heal_th()
    Z_EMOJI = gvarstatus("ALIVE_EMOJI") or "✦"
    ALIVE_TEXT = gvarstatus("ALIVE_TEXT") or "⚡ سـورس 777 RTHON يعمل بنجاح واستقرار"
    RTHON_IMG = _resolve_alive_pic()
    custom_tpl = gvarstatus("ALIVE_TEMPLATE")
    tpl = custom_tpl or zed_temp
    parse_mode = None if custom_tpl else "html"
    caption = tpl.format(
        ALIVE_TEXT=ALIVE_TEXT,
        Z_EMOJI=Z_EMOJI,
        mention=mention,
        uptime=uptime,
        telever=version.__version__,
        zdver=rthonversion,
        pyver=python_version(),
        dbhealth=check_sgnirts,
        ping=ms,
    )
    if RTHON_IMG:
        picks = [x for x in RTHON_IMG.split() if x.startswith(("http://", "https://")) or os.path.isfile(x)]
        pic = random.choice(picks) if picks else None
        if pic:
            try:
                await event.client.send_file(
                    event.chat_id,
                    pic,
                    caption=caption,
                    reply_to=reply_to_id,
                    parse_mode=parse_mode,
                )
                await rthon_event.delete()
                return
            except (WebpageMediaEmptyError, MediaEmptyError, WebpageCurlFailedError):
                pass
    await edit_or_reply(rthon_event, caption, parse_mode=parse_mode)


@rthon_bot.rthon_cmd(
    pattern="الفحص$",
    command=("الفحص", plugin_category),
    info={"header": "التحقق من عمل البوت بخاصية الإنلاين", "الاستخدام": ["{tr}الفحص"]},
)
async def amireallyialive(event):
    Z_EMOJI = gvarstatus("ALIVE_EMOJI") or "✦"
    zed_caption = (
        "**⚡ سـورس 777 RTHON يعمل بنجاح ✓**\n"
        f"**{Z_EMOJI} التيليثون:** `{version.__version__}`\n"
        f"**{Z_EMOJI} الإصدار:** `v{rthonversion}`\n"
        f"**{Z_EMOJI} البايثون:** `{python_version()}`\n"
        f"**{Z_EMOJI} المستخدم:** {mention}\n"
        "> 👨‍💻 @QQCQQC | 📢 @Source_R777"
    )
    results = await event.client.inline_query(Config.TG_BOT_USERNAME, zed_caption)
    await results[0].click(event.chat_id)
    await event.delete()


@rthon_bot.tgbot.on(CallbackQuery(data=re.compile(b"stats")))
async def on_plug_in_callback_query_handler(event):
    statstext = await rthonalive(StartTime)
    await event.answer(statstext, cache_time=0, alert=True)
