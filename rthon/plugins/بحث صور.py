# -*- coding: utf-8 -*-
"""
777 RTHON — Fast Multi-Source Image Search Plugin (.صور)
"""

from __future__ import annotations

import asyncio
import html
import io

from telethon.errors.rpcerrorlist import MediaEmptyError

from rthon import rthon_bot
from ..core.managers import edit_or_reply
from ..helpers.google_image_download import download_image_bytes, search_image_urls
from ..helpers.utils import reply_id

plugin_category = "البحث"


@rthon_bot.rthon_cmd(
    pattern=r"(?:صور|صورة|صوره)(?:\s+([\s\S]+))?$",
    command=("صور", plugin_category),
    info={
        "header": "للبحث عن الصور وتحميلها فوراً (حتى 10 صور)",
        "الاستخدام": ["{tr}صور <كلمة البحث>", "{tr}صور <العدد> <كلمة البحث>", "{tr}صور <كلمة البحث> <العدد>"],
        "مثال": ["{tr}صور سيارات", "{tr}صور 5 انمي", "{tr}صور قطط 4"],
    },
)
async def img_sampler(event):
    reply_to_id = await reply_id(event)
    raw = (event.pattern_match.group(1) or "").strip()

    if not raw and event.is_reply:
        rep = await event.get_reply_message()
        raw = (rep.text or "").strip() if rep else ""

    if not raw:
        return await edit_or_reply(
            event,
            "<b>🖼️ طريقة استخدام أمر الصور</b>\n"
            "<blockquote>• اكتب: <code>.صور سيارات</code>\n"
            "• أو حدد العدد (1-10): <code>.صور 5 انمي</code> أو <code>.صور انمي 5</code>\n"
            "• أو بالرد على نص بأمر <code>.صور</code></blockquote>",
            parse_mode="html",
        )

    parts = raw.split()
    lim = 4
    if len(parts) >= 2 and parts[0].isdigit():
        lim = max(1, min(10, int(parts[0])))
        query = " ".join(parts[1:])
    elif len(parts) >= 2 and parts[-1].isdigit():
        lim = max(1, min(10, int(parts[-1])))
        query = " ".join(parts[:-1])
    else:
        query = raw

    status_msg = await edit_or_reply(
        event,
        f"🔎 <b>جاري البحث عن {lim} صور لـ:</b> <code>{html.escape(query)}</code> ...",
        parse_mode="html",
    )

    urls = await asyncio.to_thread(search_image_urls, query, lim)
    if not urls:
        return await status_msg.edit(
            "❌ <b>لم يتم العثور على صور لهذه الكلمة.</b>\n"
            "<blockquote>جرّب كلمة بحث أبسط أو بالإنجليزية.</blockquote>",
            parse_mode="html",
        )

    files: list[io.BytesIO] = []
    for u in urls:
        if len(files) >= lim:
            break
        raw_bytes = await asyncio.to_thread(download_image_bytes, u)
        if raw_bytes:
            bio = io.BytesIO(raw_bytes)
            bio.name = f"rthon_img_{len(files) + 1}.jpg"
            files.append(bio)

    if not files:
        return await status_msg.edit(
            "❌ <b>تعذر تحميل الصور من المصدر حالياً، حاول مرة أخرى.</b>",
            parse_mode="html",
        )

    caption = f"🖼️ <b>نتائج البحث عن:</b> <code>{html.escape(query)}</code> ({len(files)} صور)"
    try:
        await event.client.send_file(
            event.chat_id,
            files,
            caption=caption,
            reply_to=reply_to_id,
            parse_mode="html",
        )
    except MediaEmptyError:
        for fobj in files:
            try:
                fobj.seek(0)
                await event.client.send_file(event.chat_id, fobj, reply_to=reply_to_id)
            except MediaEmptyError:
                pass
    try:
        await status_msg.delete()
    except Exception:
        pass
