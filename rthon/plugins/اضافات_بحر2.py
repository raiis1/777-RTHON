"""
777 RTHON — Unique Commands Extracted from بحر_2000_2.py (Zero Duplicates)
Developer: @QQCQQC | Channel: @Source_R777
"""

from __future__ import annotations

import asyncio
import os
import random
import sys

from telethon.tl.functions.messages import DeleteMessagesRequest

from rthon import rthon_bot
from ..core.managers import edit_or_reply

plugin_category = "الترفيه"

_RANDOM_WORDS_2000 = [
    "بحر 777", "Source_R777", "QQCQQC", "أوكيانوس", "بركان", "نيزك", "مجرة", "سحابة",
    "شعاع", "أفق", "عاصفة", "واحة", "لؤلؤة", "ياقوت", "زمرد", "كهرمان", "شهاب",
    "سراب", "مدار", "غسق", "فجر", "نسيم", "صخر", "بلور", "شراع", "قمة",
]


@rthon_bot.rthon_cmd(pattern="اعادة_تشغيل$", command=("اعادة_تشغيل", plugin_category))
async def restart_2000_cmd(event):
    await edit_or_reply(event, "🔄 **جاري إعادة تشغيل السورس...**\n> 👨‍💻 @QQCQQC | 📢 @Source_R777")
    await asyncio.sleep(1)
    os.execv(sys.executable, [sys.executable] + sys.argv)


@rthon_bot.rthon_cmd(pattern="احصائيات$", command=("احصائيات", plugin_category))
async def stats_2000_cmd(event):
    dialogs = await event.client.get_dialogs()
    groups = sum(1 for d in dialogs if d.is_group)
    channels = sum(1 for d in dialogs if d.is_channel)
    users = sum(1 for d in dialogs if d.is_user)
    await edit_or_reply(
        event,
        f"<blockquote>📊 <b>إحصائيات الحساب — 777 RTHON</b>\n"
        f"• إجمالي المحادثات: <code>{len(dialogs)}</code>\n"
        f"• المستخدمين: <code>{users}</code>\n"
        f"• المجموعات: <code>{groups}</code>\n"
        f"• القنوات: <code>{channels}</code>\n"
        f"</blockquote>\n<blockquote>👨‍💻 @QQCQQC | 📢 @Source_R777</blockquote>",
        parse_mode="html",
    )


@rthon_bot.rthon_cmd(pattern="تنزيل$", command=("تنزيل", plugin_category))
async def demote_2000_cmd(event):
    if not event.is_reply:
        return await edit_or_reply(event, "❌ ردّ على رسالة العضو لتنزيله من الإشراف.")
    reply = await event.get_reply_message()
    try:
        await event.client.edit_admin(event.chat_id, reply.sender_id, is_admin=False)
        await edit_or_reply(event, "✅ تم تنزيل العضو من الإشراف بنجاح.")
    except Exception as exc:
        await edit_or_reply(event, f"❌ فشل التنزيل: `{exc}`")


@rthon_bot.rthon_cmd(pattern="حظر$", command=("حظر", plugin_category))
async def ban_2000_cmd(event):
    if event.is_private:
        return
    if not event.is_reply:
        return await edit_or_reply(event, "❌ ردّ على رسالة العضو لحظرها.")
    reply = await event.get_reply_message()
    try:
        await event.client.edit_permissions(event.chat_id, reply.sender_id, view_messages=False)
        await edit_or_reply(event, "🔨 تم حظر العضو بنجاح.")
    except Exception as exc:
        await edit_or_reply(event, f"❌ فشل الحظر: `{exc}`")


@rthon_bot.rthon_cmd(pattern="الغاء_حظر$", command=("الغاء_حظر", plugin_category))
async def unban_2000_cmd(event):
    if event.is_private:
        return
    if not event.is_reply:
        return await edit_or_reply(event, "❌ ردّ على رسالة العضو لإلغاء الحظر.")
    reply = await event.get_reply_message()
    try:
        await event.client.edit_permissions(event.chat_id, reply.sender_id, view_messages=True)
        await edit_or_reply(event, "✅ تم إلغاء حظر العضو بنجاح.")
    except Exception as exc:
        await edit_or_reply(event, f"❌ فشل إلغاء الحظر: `{exc}`")


@rthon_bot.rthon_cmd(pattern="كتم$", command=("كتم", plugin_category))
async def mute_2000_cmd(event):
    if event.is_private:
        return
    if not event.is_reply:
        return await edit_or_reply(event, "❌ ردّ على رسالة العضو لكتمه.")
    reply = await event.get_reply_message()
    try:
        await event.client.edit_permissions(event.chat_id, reply.sender_id, send_messages=False)
        await edit_or_reply(event, "🤫 تم كتم العضو بنجاح.")
    except Exception as exc:
        await edit_or_reply(event, f"❌ فشل الكتم: `{exc}`")


@rthon_bot.rthon_cmd(pattern="فك_كتم$", command=("فك_كتم", plugin_category))
async def unmute_2000_cmd(event):
    if event.is_private:
        return
    if not event.is_reply:
        return await edit_or_reply(event, "❌ ردّ على رسالة العضو لفك الكتم.")
    reply = await event.get_reply_message()
    try:
        await event.client.edit_permissions(event.chat_id, reply.sender_id, send_messages=True)
        await edit_or_reply(event, "🔊 تم فك الكتم بنجاح.")
    except Exception as exc:
        await edit_or_reply(event, f"❌ فشل فك الكتم: `{exc}`")


@rthon_bot.rthon_cmd(pattern="طرد$", command=("طرد", plugin_category))
async def kick_2000_cmd(event):
    if event.is_private:
        return
    if not event.is_reply:
        return await edit_or_reply(event, "❌ ردّ على رسالة العضو لطرده.")
    reply = await event.get_reply_message()
    try:
        uid = reply.sender_id
        await event.client.edit_permissions(event.chat_id, uid, view_messages=False)
        await asyncio.sleep(2)
        await event.client.edit_permissions(event.chat_id, uid, view_messages=True)
        await edit_or_reply(event, "👢 تم طرد العضو بنجاح.")
    except Exception as exc:
        await edit_or_reply(event, f"❌ فشل الطرد: `{exc}`")


@rthon_bot.rthon_cmd(pattern="بث ([\\s\\S]+)", command=("بث", plugin_category))
async def broadcast_2000_cmd(event):
    text = event.pattern_match.group(1).strip()
    await edit_or_reply(event, "📡 **جاري البث إلى المجموعات والقنوات...**")
    sent = 0
    async for dialog in event.client.iter_dialogs():
        if dialog.is_group or dialog.is_channel:
            try:
                await event.client.send_message(dialog.id, text)
                sent += 1
                await asyncio.sleep(0.8)
            except Exception:
                pass
    await edit_or_reply(event, f"✅ تم البث إلى **`{sent}`** محادثة.\n> 👨‍💻 @QQCQQC | 📢 @Source_R777")


@rthon_bot.rthon_cmd(pattern="حاسبة ([\\s\\S]+)", command=("حاسبة", plugin_category))
async def calc_2000_cmd(event):
    from .الحاسبة import safe_eval_math
    expr = event.pattern_match.group(1).strip()
    try:
        res = safe_eval_math(expr)
        await edit_or_reply(event, f"🧮 `{expr}` = **`{res}`**")
    except Exception as exc:
        await edit_or_reply(event, f"❌ معادلة غير صالحة: `{exc}`")


@rthon_bot.rthon_cmd(pattern="كلمة_عشوائية$", command=("كلمة_عشوائية", plugin_category))
async def random_word_2000_cmd(event):
    await edit_or_reply(event, f"🎲 **كلمة عشوائية:** `{random.choice(_RANDOM_WORDS_2000)}`")


@rthon_bot.rthon_cmd(pattern="حذف_رسائلي (\\d+)$", command=("حذف_رسائلي", plugin_category))
async def del_my_msgs_2000_cmd(event):
    limit = min(int(event.pattern_match.group(1)), 100)
    ids = [m.id async for m in event.client.iter_messages(event.chat_id, from_user="me", limit=limit)]
    if ids:
        await event.client(DeleteMessagesRequest(event.chat_id, ids))
    await edit_or_reply(event, f"🗑️ تم حذف **`{len(ids)}`** من رسائلك.")
