# -*- coding: utf-8 -*-
"""
777 RTHON — Broadcast & Forwarding Plugin (الاذاعه.py)
يدعم: .الاذاعه / .للمجموعات / .للخاص / .خاص / .توجيه للكروبات / .توجيه للخاص / .اذاعة للكل
"""

from __future__ import annotations

import asyncio

from telethon.errors import FloodWaitError, PeerFloodError

from rthon import rthon_bot
from ..core.managers import edit_or_reply

plugin_category = "البوت"

RTHON_BLACKLIST = {
    -1001236815136,
    -1001614012587,
}

RTHON_PM_BLACKLIST = {
    777000,
}

RTHON_PRO_cmd = (
    "<b>📢 أوامر الإذاعة والتوجيه — 777 RTHON</b>\n"
    "<blockquote expandable>"
    "• <code>.توجيه للكروبات</code> — توجيه الرسالة المرد عليها (أو إرسال نص) لكل الكروبات\n"
    "• <code>.توجيه للخاص</code> — توجيه الرسالة المرد عليها (أو إرسال نص) لكل محادثات الخاص\n"
    "• <code>.اذاعة للكل</code> — إرسال أو توجيه للخاص والكروبات معاً\n"
    "• <code>.للمجموعات</code> — إذاعة رسالة لكل المجموعات\n"
    "• <code>.للخاص</code> — إذاعة رسالة لكل الخاص\n"
    "• <code>.خاص @يوزر النص</code> — إرسال رسالة مباشرة لشخص بدون فتح محادثته\n"
    "</blockquote>\n"
    "👨‍💻 @QQCQQC | 📢 @Source_R777"
)


async def _run_broadcast(event, target: str, text_arg: str, forward_mode: bool):
    reply = await event.get_reply_message()
    if not text_arg and not reply:
        return await edit_or_reply(
            event,
            "<b>⚠️ يرجى الرد على رسالة أو كتابة نص بعد الأمر.</b>",
            parse_mode="html",
        )

    labels = {
        "groups": "الكروبات والمجموعات",
        "private": "محادثات الخاص",
        "all": "الكروبات والخاص",
    }
    mode_lbl = "التوجيه" if (forward_mode and reply and not text_arg) else "الإذاعة"
    status = await edit_or_reply(
        event,
        f"📢 <b>جاري {mode_lbl} إلى {labels[target]}...</b> يرجى الانتظار.",
        parse_mode="html",
    )

    done = 0
    er = 0
    async for dialog in event.client.iter_dialogs():
        is_grp = dialog.is_group
        is_pm = dialog.is_user and not getattr(dialog.entity, "bot", False) and not getattr(dialog.entity, "deleted", False) and not getattr(dialog.entity, "is_self", False)

        if target == "groups" and (not is_grp or dialog.id in RTHON_BLACKLIST):
            continue
        if target == "private" and (not is_pm or dialog.id in RTHON_PM_BLACKLIST):
            continue
        if target == "all":
            if is_grp and dialog.id in RTHON_BLACKLIST:
                continue
            if is_pm and dialog.id in RTHON_PM_BLACKLIST:
                continue
            if not (is_grp or is_pm):
                continue

        try:
            if forward_mode and reply and not text_arg:
                await event.client.forward_messages(dialog.id, reply)
            elif text_arg:
                await event.client.send_message(dialog.id, text_arg)
            else:
                await event.client.send_message(dialog.id, reply)
            done += 1
            await asyncio.sleep(2.5 if is_pm else 1.5)
        except PeerFloodError:
            er += 1
            break
        except FloodWaitError as fw:
            await asyncio.sleep(fw.seconds + 5)
            er += 1
        except Exception:
            er += 1

    await status.edit(
        f"<b>✅ اكتملت عملية {mode_lbl} إلى {labels[target]}</b>\n"
        f"<blockquote>• تم الإرسال بنجاح إلى: <code>{done}</code>\n"
        f"• فشل / مقيد: <code>{er}</code></blockquote>",
        parse_mode="html",
    )


@rthon_bot.rthon_cmd(pattern=r"الاذاعه$", command=("الاذاعه", plugin_category))
async def broadcast_help(event):
    await edit_or_reply(event, RTHON_PRO_cmd, parse_mode="html")


@rthon_bot.rthon_cmd(
    pattern=r"للمجموعات(?: |$)(.*)",
    command=("للمجموعات", plugin_category),
)
async def gcast(event):
    await _run_broadcast(event, "groups", (event.pattern_match.group(1) or "").strip(), forward_mode=False)


@rthon_bot.rthon_cmd(
    pattern=r"للخاص(?: |$)(.*)",
    command=("للخاص", plugin_category),
)
async def gucast(event):
    await _run_broadcast(event, "private", (event.pattern_match.group(1) or "").strip(), forward_mode=False)


@rthon_bot.rthon_cmd(
    pattern=r"(?:توجيه للكروبات|توجيه للمجموعات|توجيه كروبات)(?: |$)(.*)",
    command=("توجيه للكروبات", plugin_category),
    info={"header": "توجيه رسالة (بالرد أو نص) لجميع الكروبات", "usage": "{tr}توجيه للكروبات"},
)
async def fwd_groups_cmd(event):
    await _run_broadcast(event, "groups", (event.pattern_match.group(1) or "").strip(), forward_mode=True)


@rthon_bot.rthon_cmd(
    pattern=r"(?:توجيه للخاص|تزجيه للخاص|توجيه خاص)(?: |$)(.*)",
    command=("توجيه للخاص", plugin_category),
    info={"header": "توجيه رسالة (بالرد أو نص) لجميع محادثات الخاص", "usage": "{tr}توجيه للخاص"},
)
async def fwd_private_cmd(event):
    await _run_broadcast(event, "private", (event.pattern_match.group(1) or "").strip(), forward_mode=True)


@rthon_bot.rthon_cmd(
    pattern=r"(?:اذاعة للكل|إذاعة للكل|توجيه للكل)(?: |$)(.*)",
    command=("اذاعة للكل", plugin_category),
    info={"header": "إذاعة أو توجيه لجميع الكروبات والخاص معاً", "usage": "{tr}اذاعة للكل"},
)
async def fwd_all_cmd(event):
    await _run_broadcast(event, "all", (event.pattern_match.group(1) or "").strip(), forward_mode=True)


@rthon_bot.rthon_cmd(pattern=r"خاص ?(.*)", command=("خاص", plugin_category))
async def pmto(event):
    r = (event.pattern_match.group(1) or "").strip()
    parts = r.split(" ", 1)
    if len(parts) < 2 or not parts[1].strip():
        return await edit_or_reply(event, "**✾╎الاستخدام: `.خاص @المعرف الرسالة`**")
    chat_id = int(parts[0]) if parts[0].lstrip("-").isdigit() else parts[0]
    try:
        await rthon_bot.send_message(chat_id, parts[1].strip())
        await event.edit("**✾╎تـم ارسال الرسـالة الـى الشخـص بـدون الدخـول للخـاص .. بنجـاح ✓**")
    except Exception:
        await event.edit("**✾╎اووبس .. لقـد حدث خطـأ مـا .. اعـد المحـاوله**")
