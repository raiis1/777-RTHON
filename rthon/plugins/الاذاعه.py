# -*- coding: utf-8 -*-
"""
777 RTHON — Anti-Ban Smart Broadcast & Forwarding Plugin (الاذاعه.py v12)
يدعم: .الاذاعه / .للمجموعات / .للخاص / .خاص / .توجيه للكروبات / .توجيه للخاص / .اذاعة للكل / .ايقاف الاذاعة
مع تأخير بشري عشوائي + استراحة دفعات + نصوص متغيرة بـ || + إيقاف فوري عند PeerFlood
"""

from __future__ import annotations

import asyncio
import random

from telethon.errors import FloodWaitError, PeerFloodError, SlowModeWaitError

from rthon import rthon_bot
from ..core.managers import edit_or_reply
from ..sql_helper.globals import gvarstatus

plugin_category = "البوت"

RTHON_BLACKLIST = {
    -1001236815136,
    -1001614012587,
}

RTHON_PM_BLACKLIST = {
    777000,
}

_ZW = ("\u200b", "\u200c", "\u200d")
_BROADCAST_STOP = False
_BROADCAST_RUNNING = False

RTHON_PRO_cmd = (
    "<b>📢 أوامر الإذاعة والتوجيه الآمن — 777 RTHON</b>\n"
    "<blockquote expandable>"
    "• <code>.توجيه للكروبات</code> — توجيه الرسالة المرد عليها (أو نص) لكل الكروبات\n"
    "• <code>.توجيه للخاص</code> — توجيه الرسالة المرد عليها (أو نص) لكل محادثات الخاص\n"
    "• <code>.اذاعة للكل</code> — إرسال أو توجيه للخاص والكروبات معاً\n"
    "• <code>.للمجموعات</code> — إذاعة رسالة لكل المجموعات (يدعم <code>||</code> لتنويع النص)\n"
    "• <code>.للخاص</code> — إذاعة رسالة لكل الخاص بحماية ضد الحظر\n"
    "• <code>.ايقاف الاذاعة</code> — إيقاف الإذاعة أو التوجيه فوراً\n"
    "• <code>.خاص @يوزر النص</code> — إرسال رسالة مباشرة لشخص بدون فتح محادثته\n"
    "</blockquote>\n"
    "👨‍💻 @QQCQQC | 📢 @Source_R777"
)


def stop_active_broadcast() -> bool:
    global _BROADCAST_STOP
    was = _BROADCAST_RUNNING
    _BROADCAST_STOP = True
    return was


def _pick_delay(is_pm: bool) -> tuple[float, int, tuple[float, float]]:
    lvl = (gvarstatus("SUPER_SAFETY_LEVEL") or "high").strip().lower()
    if lvl == "fast":
        return (random.uniform(1.8, 3.0) if is_pm else random.uniform(1.2, 2.0)), 25, (6.0, 10.0)
    if lvl == "medium":
        return (random.uniform(2.8, 4.5) if is_pm else random.uniform(1.8, 3.0)), 18, (10.0, 16.0)
    return (random.uniform(4.0, 6.5) if is_pm else random.uniform(2.5, 4.2)), 12, (16.0, 24.0)


def _spin_text(text: str, idx: int) -> str:
    variants = [v.strip() for v in text.split("||") if v.strip()]
    chosen = variants[idx % len(variants)] if variants else text
    return chosen + "".join(random.choices(_ZW, k=2))


async def _run_broadcast(event, target: str, text_arg: str, forward_mode: bool):
    global _BROADCAST_STOP, _BROADCAST_RUNNING
    reply = await event.get_reply_message()
    if not text_arg and not reply:
        return await edit_or_reply(
            event,
            "<b>⚠️ يرجى الرد على رسالة أو كتابة نص بعد الأمر.</b>",
            parse_mode="html",
        )
    if _BROADCAST_RUNNING:
        return await edit_or_reply(event, "⚠️ <b>توجد إذاعة جارية حالياً.</b> أوقفها أولاً بـ <code>.ايقاف الاذاعة</code>.", parse_mode="html")

    labels = {
        "groups": "الكروبات والمجموعات",
        "private": "محادثات الخاص",
        "all": "الكروبات والخاص",
    }
    mode_lbl = "التوجيه" if (forward_mode and reply and not text_arg) else "الإذاعة"
    status = await edit_or_reply(
        event,
        f"📢 <b>جاري {mode_lbl} الآمن إلى {labels[target]}...</b>\n"
        f"<blockquote>🛡️ درع منع الحظر مفعّل · للإيقاف بأي لحظة: <code>.ايقاف الاذاعة</code></blockquote>",
        parse_mode="html",
    )

    _BROADCAST_STOP = False
    _BROADCAST_RUNNING = True
    done = 0
    er = 0
    stopped_reason = ""

    try:
        async for dialog in event.client.iter_dialogs():
            if _BROADCAST_STOP:
                stopped_reason = "تم الإيقاف يدوياً ⏹️"
                break

            is_grp = dialog.is_group
            is_pm = (
                dialog.is_user
                and not getattr(dialog.entity, "bot", False)
                and not getattr(dialog.entity, "deleted", False)
                and not getattr(dialog.entity, "is_self", False)
            )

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
                    await event.client.send_message(dialog.id, _spin_text(text_arg, done))
                else:
                    await event.client.send_message(dialog.id, reply)
                done += 1
                delay, every, rest_rng = _pick_delay(is_pm)
                if done % 10 == 0:
                    try:
                        await status.edit(
                            f"📢 <b>جاري {mode_lbl} الآمن إلى {labels[target]}...</b>\n"
                            f"<blockquote>• تم الإرسال: <code>{done}</code> | تعذر: <code>{er}</code>\n"
                            f"• للإيقاف: <code>.ايقاف الاذاعة</code></blockquote>",
                            parse_mode="html",
                        )
                    except Exception:
                        pass
                if done % every == 0:
                    await asyncio.sleep(random.uniform(*rest_rng))
                else:
                    await asyncio.sleep(delay)
            except PeerFloodError:
                er += 1
                stopped_reason = "توقف تلقائي لحماية الحساب (PeerFlood) 🛡️"
                break
            except (FloodWaitError, SlowModeWaitError) as fw:
                await asyncio.sleep(fw.seconds + random.uniform(4.0, 7.0))
                er += 1
            except Exception:
                er += 1
    finally:
        _BROADCAST_RUNNING = False
        _BROADCAST_STOP = False

    reason_line = f"\n• ملاحظة: <b>{stopped_reason}</b>" if stopped_reason else ""
    await status.edit(
        f"<b>✅ انتهت عملية {mode_lbl} إلى {labels[target]}</b>\n"
        f"<blockquote>• تم الإرسال بنجاح إلى: <code>{done}</code>\n"
        f"• فشل / مقيد: <code>{er}</code>{reason_line}</blockquote>",
        parse_mode="html",
    )


@rthon_bot.rthon_cmd(pattern=r"الاذاعه$", command=("الاذاعه", plugin_category))
async def broadcast_help(event):
    await edit_or_reply(event, RTHON_PRO_cmd, parse_mode="html")


@rthon_bot.rthon_cmd(
    pattern=r"(?:ايقاف|إيقاف)\s+(?:الاذاعة|الاذاعه|الإذاعة|التوجيه)$",
    command=("ايقاف الاذاعة", plugin_category),
    info={"header": "إيقاف الإذاعة أو التوجيه الجاري فوراً"},
)
async def stop_broadcast_cmd(event):
    was = stop_active_broadcast()
    if was:
        return await edit_or_reply(event, "<b>⏹️ جاري إيقاف الإذاعة فوراً...</b>", parse_mode="html")
    await edit_or_reply(event, "ℹ️ <b>لا توجد إذاعة نشطة حالياً.</b>", parse_mode="html")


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
    info={"header": "توجيه رسالة (بالرد أو نص) لجميع الكروبات بحماية ضد الحظر", "usage": "{tr}توجيه للكروبات"},
)
async def fwd_groups_cmd(event):
    await _run_broadcast(event, "groups", (event.pattern_match.group(1) or "").strip(), forward_mode=True)


@rthon_bot.rthon_cmd(
    pattern=r"(?:توجيه للخاص|تزجيه للخاص|توجيه خاص)(?: |$)(.*)",
    command=("توجيه للخاص", plugin_category),
    info={"header": "توجيه رسالة (بالرد أو نص) لجميع محادثات الخاص بحماية ضد الحظر", "usage": "{tr}توجيه للخاص"},
)
async def fwd_private_cmd(event):
    await _run_broadcast(event, "private", (event.pattern_match.group(1) or "").strip(), forward_mode=True)


@rthon_bot.rthon_cmd(
    pattern=r"(?:اذاعة للكل|إذاعة للكل|توجيه للكل)(?: |$)(.*)",
    command=("اذاعة للكل", plugin_category),
    info={"header": "إذاعة أو توجيه لجميع الكروبات والخاص معاً بحماية ضد الحظر", "usage": "{tr}اذاعة للكل"},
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
