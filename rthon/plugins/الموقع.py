"""
777 RTHON — Location / Map Finder (Native Async Nominatim — Zero Extra Deps)
Developer: @QQCQQC | Channel: @Source_R777
"""

from __future__ import annotations

import urllib.parse
import aiohttp
from telethon.tl import types

from rthon import rthon_bot
from ..core.managers import edit_delete, edit_or_reply
from ..helpers import reply_id

plugin_category = "الادوات"


@rthon_bot.rthon_cmd(
    pattern=r"الموقع\s+([\s\S]+)",
    command=("الموقع", plugin_category),
    info={
        "header": "إرسال خريطة الموقع الجغرافي لأي مدينة أو منطقة",
        "الاسـتخـدام": "{tr}الموقع بغداد",
    },
)
async def gps(event):
    reply_to_id = await reply_id(event)
    input_str = event.pattern_match.group(1).strip()
    catevent = await edit_or_reply(event, "📍 **جاري البحث عن الموقع على الخريطة...**")
    url = (
        "https://nominatim.openstreetmap.org/search"
        f"?q={urllib.parse.quote(input_str)}&format=json&limit=1"
    )
    headers = {"User-Agent": "777-RTHON-Userbot/5.0 (@Source_R777)"}
    try:
        async with aiohttp.ClientSession(headers=headers) as session:
            async with session.get(url, timeout=aiohttp.ClientTimeout(total=12)) as resp:
                data = await resp.json(content_type=None)
        if not data:
            return await edit_delete(catevent, "❌ لم يتم العثور على هذا الموقع، جرّب اسماً أوضح.")
        lat = float(data[0]["lat"])
        lon = float(data[0]["lon"])
        disp = data[0].get("display_name", input_str)
        await event.client.send_file(
            event.chat_id,
            file=types.InputMediaGeoPoint(types.InputGeoPoint(lat, lon)),
            caption=f"📍 **الموقع:** `{input_str}`\n🗺️ `{disp[:140]}`",
            reply_to=reply_to_id,
        )
        await catevent.delete()
    except Exception as exc:
        await edit_delete(catevent, f"❌ تعذر جلب الموقع: `{exc}`")
