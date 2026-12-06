# -*- coding: utf-8 -*-
"""
777 RTHON — Safe Rate-Limited Member Invite Plugin (اضافة اعضاء.py)
محصّن بالكامل لحماية الحساب من الحظر والقيود (فاصل 4 ثوانٍ + حد آمن 15 عضو/عملية + توقف فوري عند PeerFlood).
Developer: @QQCQQC | Channel: @Source_R777
"""

from __future__ import annotations

import asyncio

from telethon.errors import (
    ChannelInvalidError,
    ChannelPrivateError,
    ChannelPublicGroupNaError,
    FloodWaitError,
    PeerFloodError,
    UserPrivacyRestrictedError,
)
from telethon.tl import functions
from telethon.tl.functions.channels import GetFullChannelRequest
from telethon.tl.functions.messages import GetFullChatRequest

from rthon import rthon_bot
from ..core.managers import edit_or_reply
from ..sql_helper.globals import gvarstatus

plugin_category = "الادوات"
ZADD = gvarstatus("Z_ADD") or "ضيف"
SAFE_MAX_INVITES = 15
SAFE_INVITE_DELAY = 4.0


async def get_chatinfo(event):
    chat = (event.pattern_match.group(1) or "").strip()
    if chat:
        try:
            chat = int(chat)
        except ValueError:
            pass
    if not chat:
        if event.reply_to_msg_id:
            replied_msg = await event.get_reply_message()
            if replied_msg and replied_msg.fwd_from and replied_msg.fwd_from.channel_id is not None:
                chat = replied_msg.fwd_from.channel_id
        else:
            chat = event.chat_id
    try:
        return await event.client(GetFullChatRequest(chat))
    except Exception:
        try:
            return await event.client(GetFullChannelRequest(chat))
        except (ChannelInvalidError, ChannelPublicGroupNaError):
            await event.reply("❌ لم يتم العثور على المجموعة أو القناة.")
            return None
        except ChannelPrivateError:
            await event.reply("❌ لا يمكن سحب الأعضاء من مجموعة خاصة.")
            return None
        except Exception:
            await event.reply("❌ رابط أو معرف المجموعة غير صحيح.")
            return None


@rthon_bot.rthon_cmd(pattern=f"{ZADD} ?(.*)")
async def safe_invite_users(event):
    if event.is_private:
        return await edit_or_reply(event, "❌ هذا الأمر يعمل داخل المجموعات فقط.")
    eva = await edit_or_reply(
        event,
        f"<b>🛡️ بدء الإضافة الآمنة للأعضاء (الحد الآمن: {SAFE_MAX_INVITES} عضو بفاصل {int(SAFE_INVITE_DELAY)}ث لحماية حسابك)</b>",
        parse_mode="html",
    )
    info = await get_chatinfo(event)
    if not info:
        return
    chat = await event.get_chat()
    s = 0
    f = 0
    stop_reason = ""

    async for user in event.client.iter_participants(info.full_chat.id, limit=120):
        if s >= SAFE_MAX_INVITES:
            stop_reason = f"تم بلوغ الحد الآمن ({SAFE_MAX_INVITES}) لحماية حسابك من الحظر."
            break
        if getattr(user, "bot", False) or getattr(user, "deleted", False):
            continue
        try:
            await event.client(functions.channels.InviteToChannelRequest(channel=chat, users=[user.id]))
            s += 1
            await asyncio.sleep(SAFE_INVITE_DELAY)
        except PeerFloodError:
            stop_reason = "تم الإيقاف فوراً تلقائياً بسبب تنبيه PeerFlood من تليغرام لحماية حسابك."
            break
        except FloodWaitError as fw:
            stop_reason = f"تم الإيقاف تلقائياً (FloodWait {fw.seconds}ث) لحماية حسابك."
            break
        except UserPrivacyRestrictedError:
            f += 1
        except Exception:
            f += 1

    note = f"\n• ملاحظة الأمان: <i>{stop_reason}</i>" if stop_reason else ""
    await eva.edit(
        "<b>✅ اكتملت الإضافة الآمنة</b>\n"
        f"<blockquote>• تمت إضافة: <code>{s}</code>\n• تعذر / خصوصية: <code>{f}</code>{note}</blockquote>\n"
        "<blockquote>👨‍💻 @QQCQQC | 📢 @Source_R777</blockquote>",
        parse_mode="html",
    )
