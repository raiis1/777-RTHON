# -*- coding: utf-8 -*-
"""
777 RTHON — Telegram Message & Media Utilities
New commands: message details, reaction summary, pinned messages,
media statistics, and chat export.
"""
from __future__ import annotations

import html
import io
from collections import Counter
from datetime import datetime

from telethon.tl.types import InputMessagesFilterPinned

from rthon import rthon_bot
from ..core.managers import edit_delete, edit_or_reply

plugin_category = "إدارة الرسائل والميديا"
RIGHTS_BOX = "<blockquote>👨‍💻 @QQCQQC | 📢 @Source_R777</blockquote>"


def _box(lines: list[str], expandable: bool = False) -> str:
    tag = "<blockquote expandable>" if expandable else "<blockquote>"
    return tag + "\n".join(lines) + "</blockquote>"


def _media_kind(message) -> str:
    if getattr(message, "photo", None):
        return "صور"
    if getattr(message, "sticker", None):
        return "ملصقات"
    if getattr(message, "voice", None):
        return "بصمات صوتية"
    if getattr(message, "video", None) or getattr(message, "video_note", None):
        return "فيديو"
    if getattr(message, "audio", None):
        return "ملفات صوتية"
    if getattr(message, "document", None):
        return "ملفات"
    if getattr(message, "media", None):
        return "وسائط أخرى"
    return "نصوص"


@rthon_bot.rthon_cmd(
    pattern=r"تفاصيل الرسالة$",
    command=("تفاصيل الرسالة", plugin_category),
    info={"header": "يعرض بيانات الرسالة التي ترد عليها", "الاستخدام": "{tr}تفاصيل الرسالة بالرد"},
)
async def message_details_cmd(event):
    msg = await event.get_reply_message()
    if not msg:
        return await edit_delete(event, "❌ رد على رسالة أولاً حتى أعرض تفاصيلها.")
    sender = await msg.get_sender() if msg.sender_id else None
    name = " ".join(filter(None, [
        getattr(sender, "first_name", None),
        getattr(sender, "last_name", None),
    ])) or "غير معروف"
    username = getattr(sender, "username", None)
    media = _media_kind(msg)
    date = msg.date.strftime("%Y-%m-%d %H:%M:%S") if msg.date else "غير متاح"
    lines = [
        f"• رقم الرسالة: <code>{msg.id}</code>",
        f"• المرسل: <b>{html.escape(name)}</b>" + (f" (@{html.escape(username)})" if username else ""),
        f"• معرف المرسل: <code>{msg.sender_id or '—'}</code>",
        f"• التاريخ: <code>{date}</code>",
        f"• نوع المحتوى: <code>{media}</code>",
        f"• عدد المشاهدات: <code>{getattr(msg, 'views', None) or 0}</code>",
        f"• إعادة التوجيه: <code>{getattr(msg, 'forwards', None) or 0}</code>",
        f"• الرد على رسالة: <code>{msg.reply_to_msg_id or '—'}</code>",
        f"• تم التعديل: <code>{'نعم' if msg.edit_date else 'لا'}</code>",
        f"• معرف المحادثة: <code>{event.chat_id}</code>",
    ]
    await edit_or_reply(event, "<b>🧾 تفاصيل الرسالة</b>\n" + _box(lines) + "\n" + RIGHTS_BOX, parse_mode="html")


@rthon_bot.rthon_cmd(
    pattern=r"تفاعلات الرسالة$",
    command=("تفاعلات الرسالة", plugin_category),
    info={"header": "يعرض ملخص التفاعلات وعدد كل تفاعل على الرسالة", "الاستخدام": "{tr}تفاعلات الرسالة بالرد"},
)
async def message_reactions_cmd(event):
    msg = await event.get_reply_message()
    if not msg:
        return await edit_delete(event, "❌ رد على الرسالة المطلوبة.")
    reactions = getattr(getattr(msg, "reactions", None), "results", None) or []
    if not reactions:
        return await edit_or_reply(event, "ℹ️ لا توجد تفاعلات ظاهرة على هذه الرسالة.")
    lines = []
    for item in reactions[:30]:
        reaction = getattr(item, "reaction", None)
        emoji = getattr(reaction, "emoticon", None) or getattr(reaction, "document_id", None) or "تفاعل"
        lines.append(f"• {html.escape(str(emoji))} — <code>{getattr(item, 'count', 0)}</code>")
    total = sum(getattr(item, "count", 0) for item in reactions)
    await edit_or_reply(
        event,
        f"<b>❤️ تفاعلات الرسالة</b>\n" + _box([f"• مجموع التفاعلات: <code>{total}</code>", *lines], expandable=True) + "\n" + RIGHTS_BOX,
        parse_mode="html",
    )


@rthon_bot.rthon_cmd(
    pattern=r"المثبتة(?:\s+(\d+))?$",
    command=("المثبتة", plugin_category),
    info={"header": "يعرض أحدث الرسائل المثبتة في المحادثة الحالية", "الاستخدام": "{tr}المثبتة [عدد]"},
)
async def pinned_messages_cmd(event):
    limit = max(1, min(50, int(event.pattern_match.group(1) or "15")))
    lines = []
    try:
        async for msg in event.client.iter_messages(
            event.chat_id, limit=limit, filter=InputMessagesFilterPinned()
        ):
            preview = (msg.raw_text or f"[{_media_kind(msg)}]").replace("\n", " ").strip()
            preview = html.escape(preview[:100] or "[رسالة بدون نص]")
            date = msg.date.strftime("%m-%d %H:%M") if msg.date else "—"
            lines.append(f"• <code>#{msg.id}</code> | <code>{date}</code>\n  {preview}")
    except Exception as exc:
        return await edit_delete(event, f"❌ تعذر جلب المثبتات: <code>{html.escape(str(exc)[:180])}</code>", parse_mode="html")
    if not lines:
        return await edit_or_reply(event, "ℹ️ لم أعثر على رسائل مثبتة في هذه المحادثة.")
    await edit_or_reply(
        event,
        f"<b>📌 الرسائل المثبتة — {len(lines)}</b>\n" + _box(lines, expandable=True) + "\n" + RIGHTS_BOX,
        parse_mode="html",
    )


@rthon_bot.rthon_cmd(
    pattern=r"احصاء الوسائط(?:\s+(\d+))?$",
    command=("احصاء الوسائط", plugin_category),
    info={"header": "يحصي أنواع الرسائل والوسائط ضمن آخر عدد تحدده", "الاستخدام": "{tr}احصاء الوسائط [عدد]"},
)
async def media_stats_cmd(event):
    limit = max(10, min(1000, int(event.pattern_match.group(1) or "200")))
    counts: Counter = Counter()
    scanned = 0
    try:
        async for msg in event.client.iter_messages(event.chat_id, limit=limit):
            scanned += 1
            counts[_media_kind(msg)] += 1
    except Exception as exc:
        return await edit_delete(event, f"❌ تعذر إكمال الإحصاء: <code>{html.escape(str(exc)[:180])}</code>", parse_mode="html")
    order = ["صور", "فيديو", "ملفات", "ملفات صوتية", "بصمات صوتية", "ملصقات", "وسائط أخرى", "نصوص"]
    lines = [f"• {kind}: <code>{counts[kind]}</code>" for kind in order]
    lines.insert(0, f"• الرسائل المفحوصة: <code>{scanned}</code>")
    await edit_or_reply(
        event,
        "<b>📊 إحصاء الوسائط</b>\n" + _box(lines) + "\n" + RIGHTS_BOX,
        parse_mode="html",
    )


@rthon_bot.rthon_cmd(
    pattern=r"تصدير المحادثة(?:\s+(\d+))?$",
    command=("تصدير المحادثة", plugin_category),
    info={"header": "ينشئ ملف TXT بآخر رسائل المحادثة الحالية", "الاستخدام": "{tr}تصدير المحادثة [عدد]"},
)
async def export_chat_cmd(event):
    limit = max(10, min(1000, int(event.pattern_match.group(1) or "200")))
    status = await edit_or_reply(event, f"📦 <b>جاري تجهيز آخر {limit} رسالة...</b>", parse_mode="html")
    rows = []
    try:
        async for msg in event.client.iter_messages(event.chat_id, limit=limit, reverse=True):
            date = msg.date.strftime("%Y-%m-%d %H:%M:%S") if msg.date else "Unknown date"
            sender = str(msg.sender_id or "Unknown")
            body = (msg.raw_text or "").replace("\x00", "").strip()
            if not body:
                body = f"[{_media_kind(msg)}]"
            rows.append(f"[{date}] sender={sender} message_id={msg.id}\n{body}\n")
    except Exception as exc:
        return await status.edit(f"❌ فشل تصدير المحادثة: <code>{html.escape(str(exc)[:180])}</code>", parse_mode="html")
    if not rows:
        return await status.edit("ℹ️ لا توجد رسائل لتصديرها.")
    data = "\n".join(rows).encode("utf-8")
    file_obj = io.BytesIO(data)
    file_obj.name = f"777_RTHON_chat_{event.chat_id}.txt"
    await event.client.send_file(
        event.chat_id,
        file_obj,
        caption=f"<b>✅ تم تصدير {len(rows)} رسالة إلى ملف TXT.</b>\n<blockquote>احفظ الملف بمكان آمن؛ قد يحتوي على معلومات خاصة بالمحادثة.</blockquote>",
        reply_to=event.reply_to_msg_id,
        parse_mode="html",
    )
    await status.delete()
