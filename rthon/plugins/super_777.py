# -*- coding: utf-8 -*-
"""
777 RTHON — Super Commands Expansion Plugin (super_777.py)
ملف الأوامر الجديدة فقط بدون أي تكرار مع الإضافات السابقة.
Developer: @QQCQQC | Channel: @Source_R777
"""

from __future__ import annotations

import asyncio
import html
import os
import platform
import re
import time
import urllib.parse
from pathlib import Path

import aiohttp
from telethon.errors import FloodWaitError, MessageNotModifiedError
from telethon.tl.types import Channel, Chat, User

try:
    import psutil
except Exception:
    psutil = None

from rthon import StartTime, __version__, rthon_bot
from ..core import CMD_INFO, PLG_INFO
from ..core.managers import edit_delete, edit_or_reply

plugin_category = "السوبر"

BRAND = "777 RTHON"
DEV_NAME = "علي المشهداني"
DEV_USER = "@QQCQQC"
CHANNEL = "@Source_R777"

_SCHEDULE_TASKS: list[dict] = []
_TIMED_POST_TASKS: dict[int, asyncio.Task] = {}
_MENTION_TASKS: dict[int, asyncio.Task] = {}


def _qbox(lines: list[str], expandable: bool = False) -> str:
    tag = "<blockquote expandable>" if expandable else "<blockquote>"
    return f"{tag}" + "\n".join(lines) + "</blockquote>"


def _fmt_uptime() -> str:
    sec = int(time.time() - StartTime)
    d, sec = divmod(sec, 86400)
    h, sec = divmod(sec, 3600)
    m, s = divmod(sec, 60)
    parts = []
    if d:
        parts.append(f"{d}ي")
    if h:
        parts.append(f"{h}س")
    if m:
        parts.append(f"{m}د")
    parts.append(f"{s}ث")
    return " ".join(parts)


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


# ==================== [ 1. أوامر .المطور و .المبرمج ] ====================
@rthon_bot.rthon_cmd(
    pattern=r"(?:المطور|المبرمج|مطور|مبرمج)$",
    command=("المطور", plugin_category),
    info={"header": "عرض بطاقة مطور ومبرمج السورس", "usage": "{tr}المطور | {tr}المبرمج"},
)
async def cmd_developer_card(event):
    txt = (
        f"<b>👑 مطور ومبرمج سورس {BRAND}</b>\n"
        + _qbox([
            f"• الاسم: <b>{DEV_NAME}</b>",
            f"• حساب المطور: {DEV_USER}",
            f"• القناة الرسمية: {CHANNEL}",
            f"• إصدار السورس: <code>v{__version__}</code>",
            f"• الإضافات المحمّلة: <code>{len(PLG_INFO)}</code> | الأوامر: <code>{len(CMD_INFO)}</code>",
            f"• مدة التشغيل: <code>{_fmt_uptime()}</code>",
            f"• بيئة التشغيل: <code>Python {platform.python_version()}</code>",
        ])
    )
    await edit_or_reply(event, txt + "\n<blockquote>👨‍💻 @QQCQQC | 📢 @Source_R777</blockquote>", parse_mode="html")


# ==================== [ 2. قائمة .اوامر السوبر ] ====================
@rthon_bot.rthon_cmd(
    pattern=r"(?:اوامر السوبر|أوامر السوبر|السوبر)$",
    command=("اوامر السوبر", plugin_category),
    info={"header": "عرض قائمة أوامر السوبر الكاملة بالاقتباس", "usage": "{tr}اوامر السوبر"},
)
async def cmd_super_menu(event):
    txt = (
        f"<b>⚡ قائمة أوامر السوبر — {BRAND}</b>\n"
        + _qbox([
            "<b>👑 المطور والمعلومات:</b>",
            "• <code>.المطور</code> | <code>.المبرمج</code> — بطاقة مطور السورس",
            "• <code>.فحص السوبر</code> — فحص البنج والرام والمعالج والمهام النشطة",
            "• <code>.فحص الاخطاء</code> — عرض آخر أخطاء سجل السورس مباشرة",
            "",
            "<b>🔁 التكرار والجدولة والنشر:</b>",
            "• <code>.تكرار &lt;العدد&gt; &lt;الوقت&gt; &lt;النص&gt;</code> (أو بالرد)",
            "• <code>.ايقاف تكرار</code> | <code>.ايقاف تكرار الكل</code>",
            "• <code>.رساله مجدوله &lt;العدد&gt; &lt;الوقت&gt; &lt;النص&gt;</code> (مثال: 3 30s أو 5 2m)",
            "• <code>.المجدولة</code> — عرض المهام المجدولة النشطة",
            "• <code>.ايقاف المجدولة</code> — إلغاء جميع الرسائل المجدولة",
            "• <code>.نشر مؤقت &lt;الوقت&gt; &lt;النص/بالرد&gt;</code> | <code>.ايقاف النشر المؤقت</code>",
            "",
            "<b>📢 التوجيه والإذاعة:</b>",
            "• <code>.توجيه للكروبات</code> (بالرد على رسالة أو نص)",
            "• <code>.توجيه للخاص</code> (بالرد على رسالة أو نص)",
            "• <code>.اذاعة للكل</code> (للكروبات والخاص معاً)",
            "",
            "<b>🚀 أوامر سوبر إضافية جديدة:</b>",
            "• <code>.رسالة مؤقتة &lt;الوقت&gt; &lt;النص&gt;</code> — رسالة تُحذف تلقائياً بعد انتهاء الوقت",
            "• <code>.معلومات الشات</code> — كشف كامل للمجموعة أو القناة أو المحادثة",
            "• <code>.منشن الكل [رسالة]</code> | <code>.ايقاف المنشن</code> — منشن ذكي لأعضاء الكروب",
            "• <code>.رابط الرسالة</code> — استخراج الرابط المباشر للرسالة المرد عليها",
            "• <code>.اختصار &lt;رابط&gt;</code> — اختصار الروابط الطويلة فوراً",
            "• <code>.تحليل النص &lt;نص&gt;</code> — إحصاء الحروف والكلمات والروابط ووقت القراءة",
            "• <code>.عد تنازلي &lt;ثواني&gt; [رسالة]</code> — عداد تنازلي متحرك مباشر",
        ], expandable=True)
        + f"\n👨‍💻 {DEV_USER}  |  📢 {CHANNEL}"
    )
    await edit_or_reply(event, txt, parse_mode="html")


# ==================== [ 3. الرسالة المجدولة بالعدد والوقت ] ====================
@rthon_bot.rthon_cmd(
    pattern=r"(?:رساله مجدوله|رسالة مجدولة|مجدوله|مجدولة)(?:\s+([\s\S]+))?$",
    command=("رساله مجدوله", plugin_category),
    info={
        "header": "جدولة رسالة بالعدد والوقت (ثوانٍ/دقائق/ساعات)",
        "الاستخدام": "{tr}رساله مجدوله <العدد> <الوقت> <النص>",
        "مثال": "{tr}رساله مجدوله 3 1m السلام عليكم",
    },
)
async def cmd_scheduled_msg(event):
    arg = (event.pattern_match.group(1) or "").strip()
    reply = await event.get_reply_message()
    if not arg:
        return await edit_or_reply(
            event,
            "<b>⏰ طريقة استخدام الرسالة المجدولة</b>\n"
            + _qbox([
                "• اكتب: <code>.رساله مجدوله 3 1m تذكير مهم</code>",
                "• أو بالرد على رسالة/ميديا: <code>.رساله مجدوله 5 30s</code>",
                "• وحدات الوقت: <code>s</code> ثوانٍ | <code>m</code> دقائق | <code>h</code> ساعات | <code>d</code> أيام",
                "• عرض النشطة: <code>.المجدولة</code> | إلغاء الكل: <code>.ايقاف المجدولة</code>",
            ]),
            parse_mode="html",
        )

    parts = arg.split(maxsplit=2)
    if len(parts) < 2 or not parts[0].isdigit():
        return await edit_delete(event, "❌ صيغة غير صحيحة. مثال: `.رساله مجدوله 3 2m مرحبا`")

    count = max(1, min(100, int(parts[0])))
    interval = _parse_duration(parts[1])
    if interval is None or interval < 2:
        return await edit_delete(event, "❌ أقل وقت للجدولة هو ثانيتان (مثال: `10s` أو `5m`).")

    msg_text = parts[2].strip() if len(parts) >= 3 else ""
    if not msg_text and not reply:
        return await edit_delete(event, "❌ اكتب نص الرسالة أو رد على رسالة لجدولتها.")

    chat_id = event.chat_id

    async def _worker():
        for _ in range(count):
            try:
                await asyncio.sleep(interval)
                if msg_text:
                    await event.client.send_message(chat_id, msg_text)
                elif reply and reply.media:
                    await event.client.send_file(chat_id, reply.media, caption=reply.text or "")
                elif reply and reply.text:
                    await event.client.send_message(chat_id, reply.text)
            except FloodWaitError as fw:
                await asyncio.sleep(fw.seconds + 3)
            except asyncio.CancelledError:
                break
            except Exception:
                break

    task = asyncio.create_task(_worker())
    _SCHEDULE_TASKS.append({
        "task": task,
        "chat_id": chat_id,
        "count": count,
        "interval_lbl": parts[1],
        "preview": (msg_text or (reply.text if reply and reply.text else "ميديا"))[:30],
    })
    await edit_or_reply(
        event,
        "<b>⏰ تم تفعيل الرسالة المجدولة بنجاح</b>\n"
        + _qbox([
            f"• العدد: <code>{count}</code> مرات",
            f"• الفاصل الزمني: <code>{html.escape(parts[1])}</code> ({int(interval)} ثانية)",
            "• للإلغاء: <code>.ايقاف المجدولة</code>",
        ]),
        parse_mode="html",
    )


@rthon_bot.rthon_cmd(
    pattern=r"المجدولة$",
    command=("المجدولة", plugin_category),
    info={"header": "عرض الرسائل المجدولة النشطة حالياً", "usage": "{tr}المجدولة"},
)
async def cmd_list_scheduled(event):
    active = [item for item in _SCHEDULE_TASKS if not item["task"].done()]
    if not active:
        return await edit_or_reply(event, "ℹ️ <b>لا توجد رسائل مجدولة نشطة حالياً.</b>", parse_mode="html")
    lines = [
        f"• <code>#{idx}</code> | العدد: <code>{it['count']}</code> | كل <code>{html.escape(it['interval_lbl'])}</code> | {html.escape(it['preview'])}"
        for idx, it in enumerate(active, 1)
    ]
    await edit_or_reply(
        event,
        f"<b>⏰ الرسائل المجدولة النشطة ({len(active)})</b>\n" + _qbox(lines, expandable=True),
        parse_mode="html",
    )


@rthon_bot.rthon_cmd(
    pattern=r"(?:ايقاف|إيقاف|الغاء|إلغاء)\s+(?:المجدولة|المجدوله|الجدولة|الجدوله)$",
    command=("ايقاف المجدولة", plugin_category),
    info={"header": "إلغاء جميع الرسائل المجدولة النشطة", "usage": "{tr}ايقاف المجدولة"},
)
async def cmd_stop_scheduled(event):
    stopped = 0
    for item in _SCHEDULE_TASKS:
        t = item["task"]
        if not t.done():
            t.cancel()
            stopped += 1
    _SCHEDULE_TASKS.clear()
    await edit_or_reply(
        event,
        "<b>⏹️ تم إلغاء الرسائل المجدولة</b>\n" + _qbox([f"• عدد المهام الملغاة: <code>{stopped}</code>"]),
        parse_mode="html",
    )


# ==================== [ 4. النشر المؤقت الدوري داخل الكروبات ] ====================
@rthon_bot.rthon_cmd(
    pattern=r"نشر مؤقت(?:\s+([\s\S]+))?$",
    command=("نشر مؤقت", plugin_category),
    info={"header": "نشر رسالة دورياً في الدردشة الحالية كل فترة محددة", "usage": "{tr}نشر مؤقت <الوقت> <النص/بالرد>"},
)
async def cmd_timed_post(event):
    arg = (event.pattern_match.group(1) or "").strip()
    reply = await event.get_reply_message()
    if not arg:
        return await edit_or_reply(
            event,
            "<b>📣 طريقة استخدام النشر المؤقت</b>\n"
            + _qbox([
                f"• مثال: <code>.نشر مؤقت 5m اشتركوا بقناتنا {CHANNEL}</code>",
                "• أو بالرد على رسالة: <code>.نشر مؤقت 10m</code>",
                "• للإيقاف: <code>.ايقاف النشر المؤقت</code>",
            ]),
            parse_mode="html",
        )
    parts = arg.split(maxsplit=1)
    interval = _parse_duration(parts[0])
    if interval is None or interval < 10:
        return await edit_delete(event, "❌ أقل فاصل للنشر المؤقت هو `10s` (عشر ثوانٍ).")
    post_text = parts[1].strip() if len(parts) > 1 else ""
    if not post_text and not reply:
        return await edit_delete(event, "❌ اكتب النص أو رد على رسالة للنشر المؤقت.")

    cid = event.chat_id
    old = _TIMED_POST_TASKS.pop(cid, None)
    if old and not old.done():
        old.cancel()

    async def _loop():
        while True:
            try:
                if post_text:
                    await event.client.send_message(cid, post_text)
                elif reply and reply.media:
                    await event.client.send_file(cid, reply.media, caption=reply.text or "")
                elif reply and reply.text:
                    await event.client.send_message(cid, reply.text)
            except FloodWaitError as fw:
                await asyncio.sleep(fw.seconds + 5)
            except asyncio.CancelledError:
                break
            except Exception:
                pass
            await asyncio.sleep(interval)

    _TIMED_POST_TASKS[cid] = asyncio.create_task(_loop())
    await edit_or_reply(
        event,
        "<b>📣 تم تفعيل النشر المؤقت في هذه الدردشة</b>\n"
        + _qbox([f"• الفاصل الزمني: <code>{html.escape(parts[0])}</code>", "• للإيقاف: <code>.ايقاف النشر المؤقت</code>"]),
        parse_mode="html",
    )


@rthon_bot.rthon_cmd(
    pattern=r"(?:ايقاف|إيقاف)\s+النشر المؤقت$",
    command=("ايقاف النشر المؤقت", plugin_category),
)
async def cmd_stop_timed_post(event):
    t = _TIMED_POST_TASKS.pop(event.chat_id, None)
    if t and not t.done():
        t.cancel()
        return await edit_or_reply(event, "<b>⏹️ تم إيقاف النشر المؤقت في هذه الدردشة.</b>", parse_mode="html")
    await edit_or_reply(event, "ℹ️ <b>لا يوجد نشر مؤقت شغال في هذه الدردشة.</b>", parse_mode="html")


# ==================== [ 5. رسالة مؤقتة ذاتية الحذف ] ====================
@rthon_bot.rthon_cmd(
    pattern=r"(?:رسالة مؤقتة|رساله مؤقته)\s+(\S+)\s+([\s\S]+)$",
    command=("رسالة مؤقتة", plugin_category),
    info={"header": "إرسال رسالة تُحذف تلقائياً بعد وقت محدد", "usage": "{tr}رسالة مؤقتة 10s مرحبا"},
)
async def cmd_self_destruct(event):
    dur_tok = event.pattern_match.group(1)
    text = event.pattern_match.group(2).strip()
    sec = _parse_duration(dur_tok)
    if sec is None or sec < 1 or sec > 86400:
        return await edit_delete(event, "❌ حدد وقتاً بين `1s` و `24h`. مثال: `.رسالة مؤقتة 15s سري`")
    msg = await edit_or_reply(event, f"💣 {text}\n<i>(تُحذف تلقائياً بعد {html.escape(dur_tok)})</i>", parse_mode="html")

    async def _del():
        await asyncio.sleep(sec)
        try:
            await msg.delete()
        except Exception:
            pass

    asyncio.create_task(_del())


# ==================== [ 6. فحص السوبر وفحص الأخطاء ] ====================
@rthon_bot.rthon_cmd(
    pattern=r"فحص السوبر$",
    command=("فحص السوبر", plugin_category),
    info={"header": "فحص أداء السورس والمهام النشطة والرام والمعالج", "usage": "{tr}فحص السوبر"},
)
async def cmd_super_ping(event):
    t0 = time.perf_counter()
    msg = await edit_or_reply(event, "⚡ <b>جاري فحص السوبر...</b>", parse_mode="html")
    ms = int((time.perf_counter() - t0) * 1000)
    ram = f"{psutil.virtual_memory().percent}%" if psutil else "غير متاح"
    cpu = f"{psutil.cpu_percent()}%" if psutil else "غير متاح"
    sched_active = sum(1 for x in _SCHEDULE_TASKS if not x["task"].done())
    ap_active = sum(1 for t in _TIMED_POST_TASKS.values() if not t.done())
    await msg.edit(
        f"<b>⚡ فحص السوبر — {BRAND}</b>\n"
        + _qbox([
            f"• سرعة الاستجابة (Ping): <code>{ms} ms</code>",
            f"• مدة التشغيل: <code>{_fmt_uptime()}</code>",
            f"• الرام: <code>{ram}</code> | المعالج: <code>{cpu}</code>",
            f"• الإضافات: <code>{len(PLG_INFO)}</code> | الأوامر: <code>{len(CMD_INFO)}</code>",
            f"• المهام المجدولة: <code>{sched_active}</code> | النشر المؤقت: <code>{ap_active}</code>",
            f"• الأمان: حماية الحساب والـ Flood مفعّلة ✓",
        ]),
        parse_mode="html",
    )


@rthon_bot.rthon_cmd(
    pattern=r"(?:فحص الاخطاء|فحص الأخطاء)$",
    command=("فحص الاخطاء", plugin_category),
    info={"header": "عرض آخر الأخطاء المسجلة في سجل السورس", "usage": "{tr}فحص الاخطاء"},
)
async def cmd_check_logs(event):
    log_path = Path("logs/rthon.log")
    if not log_path.exists():
        log_path = Path.home() / "777-RTHON" / "logs" / "rthon.log"
    if not log_path.exists():
        return await edit_or_reply(event, "ℹ️ <b>ملف السجل غير موجود حالياً.</b>", parse_mode="html")
    lines = log_path.read_text(encoding="utf-8", errors="ignore").splitlines()
    errs = [ln for ln in lines[-250:] if any(k in ln for k in ("ERROR", "WARNING", "Traceback", "ModuleNotFoundError", "Exception"))]
    if not errs:
        return await edit_or_reply(event, "✅ <b>سجل السورس نظيف تماماً — لا توجد أخطاء حديثة.</b>", parse_mode="html")
    snippet = "\n".join(html.escape(x[:130]) for x in errs[-12:])
    await edit_or_reply(
        event,
        "<b>⚠️ آخر تنبيهات وأخطاء السجل</b>\n" + _qbox([f"<code>{snippet}</code>"], expandable=True),
        parse_mode="html",
    )


# ==================== [ 7. معلومات الشات ورابط الرسالة ] ====================
@rthon_bot.rthon_cmd(
    pattern=r"معلومات الشات$",
    command=("معلومات الشات", plugin_category),
    info={"header": "عرض معلومات مفصلة عن الدردشة أو المجموعة الحالية", "usage": "{tr}معلومات الشات"},
)
async def cmd_chat_info(event):
    chat = await event.get_chat()
    title = getattr(chat, "title", None) or " ".join(
        filter(None, [getattr(chat, "first_name", ""), getattr(chat, "last_name", "")])
    ) or "محادثة"
    uname = f"@{chat.username}" if getattr(chat, "username", None) else "خاص / لا يوجد"
    ctype = (
        "سوبر كروب" if (isinstance(chat, Channel) and getattr(chat, "megagroup", False))
        else ("قناة" if isinstance(chat, Channel) else ("مجموعة" if isinstance(chat, Chat) else "محادثة خاصة"))
    )
    members = "—"
    if not isinstance(chat, User):
        try:
            participants = await event.client.get_participants(event.chat_id, limit=0)
            members = str(participants.total)
        except Exception:
            pass
    dc = getattr(getattr(chat, "photo", None), "dc_id", "غير معروف")
    await edit_or_reply(
        event,
        "<b>📌 معلومات الدردشة الحالية</b>\n"
        + _qbox([
            f"• الاسم: <b>{html.escape(title)}</b>",
            f"• الآيدي: <code>{event.chat_id}</code>",
            f"• النوع: <b>{ctype}</b>",
            f"• المعرف: <code>{html.escape(uname)}</code>",
            f"• عدد الأعضاء: <code>{members}</code>",
            f"• الداتا سنتر (DC): <code>{dc}</code>",
        ]),
        parse_mode="html",
    )


@rthon_bot.rthon_cmd(
    pattern=r"رابط الرسالة$",
    command=("رابط الرسالة", plugin_category),
    info={"header": "استخراج الرابط المباشر للرسالة المرد عليها", "usage": "{tr}رابط الرسالة (بالرد)"},
)
async def cmd_msg_link(event):
    reply = await event.get_reply_message()
    if not reply:
        return await edit_delete(event, "❌ رد على أي رسالة لاستخراج رابطها المباشر.")
    chat = await event.get_chat()
    uname = getattr(chat, "username", None)
    if uname:
        link = f"https://t.me/{uname}/{reply.id}"
    else:
        cid = str(event.chat_id).replace("-100", "").lstrip("-")
        link = f"https://t.me/c/{cid}/{reply.id}"
    await edit_or_reply(
        event,
        "<b>🔗 تفاصيل ورابط الرسالة</b>\n"
        + _qbox([
            f"• الرابط: <a href=\"{link}\">{link}</a>",
            f"• رقم الرسالة: <code>{reply.id}</code>",
            f"• آيدي المرسل: <code>{reply.sender_id}</code>",
        ]),
        parse_mode="html",
    )


# ==================== [ 8. منشن الكل الذكي وإيقافه ] ====================
@rthon_bot.rthon_cmd(
    pattern=r"منشن الكل(?:\s+([\s\S]+))?$",
    command=("منشن الكل", plugin_category),
    info={"header": "منشن ذكي لأعضاء المجموعة (5 في كل رسالة)", "usage": "{tr}منشن الكل [رسالة]"},
)
async def cmd_mention_all(event):
    if event.is_private:
        return await edit_delete(event, "❌ هذا الأمر يعمل داخل المجموعات فقط.")
    note = (event.pattern_match.group(1) or "نداء للجميع ⚡").strip()
    cid = event.chat_id
    old = _MENTION_TASKS.pop(cid, None)
    if old and not old.done():
        old.cancel()

    await edit_or_reply(event, "📢 <b>بدء منشن الأعضاء...</b> للإيقاف أرسل <code>.ايقاف المنشن</code>", parse_mode="html")

    async def _worker():
        batch: list[str] = []
        async for user in event.client.iter_participants(cid):
            if getattr(user, "bot", False) or getattr(user, "deleted", False):
                continue
            name = html.escape((user.first_name or "عضو")[:18])
            batch.append(f'<a href="tg://user?id={user.id}">{name}</a>')
            if len(batch) >= 5:
                try:
                    await event.client.send_message(
                        cid,
                        f"<b>{html.escape(note)}</b>\n" + " • ".join(batch),
                        parse_mode="html",
                    )
                except FloodWaitError as fw:
                    await asyncio.sleep(fw.seconds + 3)
                except asyncio.CancelledError:
                    return
                batch.clear()
                await asyncio.sleep(2.0)
        if batch:
            try:
                await event.client.send_message(
                    cid,
                    f"<b>{html.escape(note)}</b>\n" + " • ".join(batch),
                    parse_mode="html",
                )
            except Exception:
                pass

    _MENTION_TASKS[cid] = asyncio.create_task(_worker())


@rthon_bot.rthon_cmd(
    pattern=r"(?:ايقاف|إيقاف)\s+المنشن$",
    command=("ايقاف المنشن", plugin_category),
)
async def cmd_stop_mention(event):
    t = _MENTION_TASKS.pop(event.chat_id, None)
    if t and not t.done():
        t.cancel()
        return await edit_or_reply(event, "<b>⏹️ تم إيقاف المنشن بنجاح.</b>", parse_mode="html")
    await edit_or_reply(event, "ℹ️ <b>لا يوجد منشن شغال في هذه المجموعة.</b>", parse_mode="html")


# ==================== [ 9. اختصار الروابط + تحليل النص + عد تنازلي ] ====================
@rthon_bot.rthon_cmd(
    pattern=r"اختصار(?:\s+(\S+))?$",
    command=("اختصار", plugin_category),
    info={"header": "اختصار الروابط الطويلة فوراً", "usage": "{tr}اختصار <الرابط>"},
)
async def cmd_shorten_url(event):
    url = (event.pattern_match.group(1) or "").strip()
    if not url and event.is_reply:
        rep = await event.get_reply_message()
        m = re.search(r"https?://\S+", rep.text or "") if rep else None
        url = m.group(0) if m else ""
    if not url.startswith(("http://", "https://")):
        return await edit_delete(event, "❌ أرسل رابطاً صحيحاً يبدأ بـ `https://` أو رد على رسالة فيها رابط.")
    api = f"https://tinyurl.com/api-create.php?url={urllib.parse.quote(url, safe='')}"
    try:
        async with aiohttp.ClientSession() as session:
            async with session.get(api, timeout=aiohttp.ClientTimeout(total=12)) as resp:
                short = (await resp.text()).strip()
        if not short.startswith("http"):
            return await edit_delete(event, "❌ تعذر اختصار الرابط حالياً.")
        await edit_or_reply(
            event,
            "<b>🔗 تم اختصار الرابط بنجاح</b>\n"
            + _qbox([f"• المختصر: <code>{html.escape(short)}</code>", f"• الأصلي: <code>{html.escape(url[:60])}</code>"]),
            parse_mode="html",
        )
    except Exception as exc:
        await edit_delete(event, f"❌ خطأ أثناء الاختصار: `{exc}`")


@rthon_bot.rthon_cmd(
    pattern=r"تحليل النص(?:\s+([\s\S]+))?$",
    command=("تحليل النص", plugin_category),
    info={"header": "تحليل إحصائي للنص (حروف، كلمات، أسطر، روابط، وقت القراءة)", "usage": "{tr}تحليل النص <نص/بالرد>"},
)
async def cmd_analyze_text(event):
    txt = (event.pattern_match.group(1) or "").strip()
    if not txt and event.is_reply:
        rep = await event.get_reply_message()
        txt = (rep.text or "").strip() if rep else ""
    if not txt:
        return await edit_delete(event, "❌ اكتب نصاً بعد الأمر أو رد على رسالة لتحليلها.")
    chars = len(txt)
    chars_no_sp = len(re.sub(r"\s+", "", txt))
    words = len(txt.split())
    lines = len(txt.splitlines())
    links = len(re.findall(r"https?://\S+", txt))
    digits = len(re.findall(r"\d", txt))
    read_sec = max(1, round(words / 3.3))
    await edit_or_reply(
        event,
        "<b>📊 تحليل النص — 777 RTHON</b>\n"
        + _qbox([
            f"• عدد الكلمات: <code>{words}</code>",
            f"• الحروف (مع المسافات): <code>{chars}</code> | بدون مسافات: <code>{chars_no_sp}</code>",
            f"• الأسطر: <code>{lines}</code> | الأرقام: <code>{digits}</code>",
            f"• الروابط: <code>{links}</code>",
            f"• وقت القراءة التقريبي: <code>{read_sec} ثانية</code>",
        ]),
        parse_mode="html",
    )


@rthon_bot.rthon_cmd(
    pattern=r"عد تنازلي\s+(\d+)(?:\s+([\s\S]+))?$",
    command=("عد تنازلي", plugin_category),
    info={"header": "عداد تنازلي مباشر داخل نفس الرسالة (حتى 30 ثانية)", "usage": "{tr}عد تنازلي 5 انطلاق!"},
)
async def cmd_countdown(event):
    sec = max(1, min(30, int(event.pattern_match.group(1))))
    done_text = (event.pattern_match.group(2) or "🚀 انتهى العد التنازلي!").strip()
    msg = await edit_or_reply(event, f"⏳ <b>{sec}</b>", parse_mode="html")
    for i in range(sec - 1, 0, -1):
        await asyncio.sleep(1)
        try:
            await msg.edit(f"⏳ <b>{i}</b>", parse_mode="html")
        except MessageNotModifiedError:
            pass
    await asyncio.sleep(1)
    await msg.edit(f"<b>{html.escape(done_text)}</b>", parse_mode="html")
