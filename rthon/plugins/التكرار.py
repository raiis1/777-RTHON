# -*- coding: utf-8 -*-
"""
777 RTHON — Enhanced Repeat & Stop Repeat Plugin (التكرار.py)
يدعم .تكرار بالعدد والوقت + .ايقاف تكرار + .تكرار ميديا + .تكرار ملصق + cspam/wspam
"""

from __future__ import annotations

import asyncio
import html
import re

from telethon.errors import FloodWaitError, PeerFloodError
from telethon.tl import functions, types
from telethon.tl.functions.messages import GetStickerSetRequest
from telethon.utils import get_display_name

from rthon import rthon_bot
from ..core.managers import edit_delete, edit_or_reply
from ..helpers.tools import media_type
from ..helpers.utils import _rthonutils
from ..sql_helper.globals import addgvar, delgvar, gvarstatus
from . import BOTLOG, BOTLOG_CHATID

plugin_category = "الخدمات"

_REPEAT_TASKS: dict[int, list[asyncio.Task]] = {}


def _parse_duration(token: str) -> float | None:
    t = token.strip().lower()
    m = re.match(r"^(\d+(?:\.\d+)?)\s*([smhdثدسي]?)$", t)
    if not m:
        return None
    val = float(m.group(1))
    unit = m.group(2)
    if unit in ("", "s", "ث"):
        return val
    if unit in ("m", "د"):
        return val * 60
    if unit in ("h", "س"):
        return val * 3600
    if unit in ("d", "ي"):
        return val * 86400
    return None


def _active_repeat_count() -> int:
    return sum(1 for lst in _REPEAT_TASKS.values() for t in lst if not t.done())


async def spam_function(event, sandy, args_list, sleeptimem, sleeptimet, DelaySpam=False):
    counter = int(args_list[0])
    if len(args_list) >= 2 and str(args_list[1]).strip():
        spam_message = str(args_list[1])
        for _ in range(counter):
            if gvarstatus("spamwork") is None:
                return
            try:
                if event.reply_to_msg_id and sandy:
                    await sandy.reply(spam_message)
                else:
                    await event.client.send_message(event.chat_id, spam_message)
            except PeerFloodError:
                break
            except FloodWaitError as fw:
                await asyncio.sleep(fw.seconds + 5)
            except asyncio.CancelledError:
                return
            await asyncio.sleep(sleeptimet)
    elif event.reply_to_msg_id and sandy and sandy.media:
        for _ in range(counter):
            if gvarstatus("spamwork") is None:
                return
            try:
                sent = await event.client.send_file(event.chat_id, sandy.media, caption=sandy.text or "")
                await _rthonutils.unsavegif(event, sent)
            except PeerFloodError:
                break
            except FloodWaitError as fw:
                await asyncio.sleep(fw.seconds + 5)
            except asyncio.CancelledError:
                return
            await asyncio.sleep(sleeptimem)
    elif event.reply_to_msg_id and sandy and sandy.text:
        for _ in range(counter):
            if gvarstatus("spamwork") is None:
                return
            try:
                await event.client.send_message(event.chat_id, sandy.text)
            except PeerFloodError:
                break
            except FloodWaitError as fw:
                await asyncio.sleep(fw.seconds + 5)
            except asyncio.CancelledError:
                return
            await asyncio.sleep(sleeptimet)


@rthon_bot.rthon_cmd(
    pattern=r"(?:تكرار الرساله|تكرار الرسالة|تكرار|سبام)(?:\s+([\s\S]*))?$",
    command=("تكرار", plugin_category),
    info={
        "header": "تكرار الرسالة بالعدد والوقت (مع دعم الإيقاف الفوري)",
        "الاستخدام": [
            "{tr}تكرار <العدد> <الوقت> <النص>",
            "{tr}تكرار <العدد> <الوقت> (بالرد على رسالة)",
            "{tr}ايقاف تكرار",
        ],
        "مثال": ["{tr}تكرار 10 2 السلام عليكم", "{tr}تكرار 5 1m تذكير"],
    },
)
async def repeat_cmd(event):
    raw = (event.pattern_match.group(1) or "").strip()
    if raw.startswith(("ميديا", "ملصق")):
        return
    reply = await event.get_reply_message()
    if not raw:
        return await edit_or_reply(
            event,
            "<b>🔁 طريقة استخدام أمر التكرار بالعدد والوقت</b>\n"
            "<blockquote>• بنص مباشر: <code>.تكرار 10 2 السلام عليكم</code>\n"
            "• بالرد على رسالة أو ميديا: <code>.تكرار 10 2</code>\n"
            "• الرقم الأول = العدد، الرقم الثاني = الوقت (ثوانٍ أو 1m دقائق)\n"
            "• للإيقاف الفوري: <code>.ايقاف تكرار</code> أو <code>.ايقاف تكرار الكل</code></blockquote>",
            parse_mode="html",
        )

    parts = raw.split(maxsplit=2)
    if len(parts) < 2:
        return await edit_delete(
            event,
            "❌ صيغة غير مكتملة. مثال: `.تكرار 5 2 مرحبا`",
        )

    # يدعم الصيغة المطلوبة: <العدد> <الوقت> [النص]
    # وإذا كتب المستخدم كسر عشري أولاً مثل .تكرار 0.5 10 هلا يتعرف عليه تلقائياً
    first_tok, second_tok = parts[0], parts[1]
    text_msg = parts[2].strip() if len(parts) >= 3 else ""

    if first_tok.isdigit() and _parse_duration(second_tok) is not None:
        count = max(1, min(100, int(first_tok)))
        delay = _parse_duration(second_tok)
    elif _parse_duration(first_tok) is not None and second_tok.isdigit():
        delay = _parse_duration(first_tok)
        count = max(1, min(100, int(second_tok)))
    else:
        return await edit_delete(
            event,
            "❌ تأكد من كتابة العدد والوقت بشكل صحيح. مثال: `.تكرار 10 2 السلام عليكم`",
        )

    if delay is None or delay < 1.0:
        return await edit_delete(event, "❌ لحماية حسابك من القيود، أقل فاصل زمني مسموح هو `1` ثانية والحد الأقصى `100` رسالة.")

    if not text_msg and not reply:
        return await edit_delete(event, "❌ اكتب النص بعد العدد والوقت أو رد على رسالة لتكرارها.")

    chat_id = event.chat_id
    try:
        await event.delete()
    except Exception:
        pass

    addgvar("spamwork", "true")

    async def _worker():
        for _ in range(count):
            if gvarstatus("spamwork") is None:
                break
            try:
                if text_msg:
                    await event.client.send_message(chat_id, text_msg)
                elif reply and reply.media:
                    sent = await event.client.send_file(chat_id, reply.media, caption=reply.text or "")
                    await _rthonutils.unsavegif(event, sent)
                elif reply and reply.text:
                    await event.client.send_message(chat_id, reply.text)
            except PeerFloodError:
                break
            except FloodWaitError as fw:
                await asyncio.sleep(fw.seconds + 5)
            except asyncio.CancelledError:
                break
            except Exception:
                break
            await asyncio.sleep(delay)

    task = asyncio.create_task(_worker())
    _REPEAT_TASKS.setdefault(chat_id, []).append(task)


@rthon_bot.rthon_cmd(
    pattern=r"(?:ايقاف|إيقاف|انهاء|إنهاء|الغاء|إلغاء)\s+(?:تكرار|التكرار|سبام|السبام)(?:\s+(الكل))?$",
    command=("ايقاف تكرار", plugin_category),
    info={"header": "إيقاف التكرار فوراً في الدردشة الحالية أو في كل الدردشات", "usage": "{tr}ايقاف تكرار"},
)
async def stop_repeat_cmd(event):
    stop_all = bool(event.pattern_match.group(1))
    stopped = 0
    if stop_all:
        delgvar("spamwork")
        for tasks in list(_REPEAT_TASKS.values()):
            for t in tasks:
                if not t.done():
                    t.cancel()
                    stopped += 1
        _REPEAT_TASKS.clear()
    else:
        tasks = _REPEAT_TASKS.pop(event.chat_id, [])
        for t in tasks:
            if not t.done():
                t.cancel()
                stopped += 1
        if _active_repeat_count() == 0:
            delgvar("spamwork")

    await edit_or_reply(
        event,
        f"<b>⏹️ تم إيقاف التكرار بنجاح</b>\n"
        f"<blockquote>• المهام التي تم إيقافها: <code>{stopped}</code></blockquote>",
        parse_mode="html",
    )


@rthon_bot.rthon_cmd(
    pattern=r"تكرار ميديا ([\s\S]*)",
    command=("تكرار ميديا", plugin_category),
    info={"header": "تكرار ميديا أو رسالة بالرد بعدد محدد", "usage": "{tr}تكرار ميديا <العدد> [نص]"},
)
async def media_spammer(event):
    sandy = await event.get_reply_message()
    raw_args = (event.pattern_match.group(1) or "").strip().split(" ", 1)
    try:
        counter = int(raw_args[0])
    except Exception:
        return await edit_delete(event, "❌ اكتب العدد بشكل صحيح. مثال: `.تكرار ميديا 5` بالرد.")
    counter = min(60, counter)
    sleeptimet = 1.5 if counter > 25 else 1.0
    sleeptimem = 2.0 if counter > 25 else 1.2
    await event.delete()
    addgvar("spamwork", "true")
    task = asyncio.create_task(spam_function(event, sandy, raw_args, sleeptimem, sleeptimet))
    _REPEAT_TASKS.setdefault(event.chat_id, []).append(task)


@rthon_bot.rthon_cmd(
    pattern=r"تكرار ملصق$",
    command=("تكرار ملصق", plugin_category),
    info={"header": "إرسال جميع ملصقات الحزمة بالرد على ملصق", "usage": "{tr}تكرار ملصق"},
)
async def stickerpack_spam(event):
    reply = await event.get_reply_message()
    if not reply or media_type(reply) != "Sticker":
        return await edit_delete(event, "`رد على أي ملصق لإرسال حزمة الملصقات كاملة.`")
    try:
        stickerset_attr = reply.document.attributes[1]
        rthon_event = await edit_or_reply(event, "`جاري جلب حزمة الملصقات...`")
    except Exception:
        return await edit_delete(event, "`الرسالة المرد عليها ليست ملصقاً صالحاً.`", 5)
    try:
        get_stickerset = await event.client(
            GetStickerSetRequest(
                types.InputStickerSetID(
                    id=stickerset_attr.stickerset.id,
                    access_hash=stickerset_attr.stickerset.access_hash,
                ),
                hash=0,
            )
        )
        reqd_sticker_set = await event.client(
            functions.messages.GetStickerSetRequest(
                stickerset=types.InputStickerSetShortName(short_name=get_stickerset.set.short_name),
                hash=0,
            )
        )
    except Exception:
        return await edit_delete(rthon_event, "`تعذر جلب حزمة هذا الملصق.`")

    addgvar("spamwork", "true")
    for m in reqd_sticker_set.documents:
        if gvarstatus("spamwork") is None:
            return
        await event.client.send_file(event.chat_id, m)
        await asyncio.sleep(0.7)
    await rthon_event.delete()


@rthon_bot.rthon_cmd(
    pattern=r"cspam ([\s\S]*)",
    command=("cspam", plugin_category),
    info={"header": "تكرار النص حرفاً بحرف", "usage": "{tr}cspam <text>"},
)
async def cspam_cmd(event):
    message = (event.pattern_match.group(1) or "").replace(" ", "")
    await event.delete()
    addgvar("spamwork", "true")
    for letter in message:
        if gvarstatus("spamwork") is None:
            return
        await event.respond(letter)
        await asyncio.sleep(0.8)


@rthon_bot.rthon_cmd(
    pattern=r"wspam ([\s\S]*)",
    command=("wspam", plugin_category),
    info={"header": "تكرار النص كلمة بكلمة", "usage": "{tr}wspam <text>"},
)
async def wspam_cmd(event):
    words = (event.pattern_match.group(1) or "").split()
    await event.delete()
    addgvar("spamwork", "true")
    for word in words:
        if gvarstatus("spamwork") is None:
            return
        await event.respond(word)
        await asyncio.sleep(0.8)
