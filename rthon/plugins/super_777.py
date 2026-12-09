# -*- coding: utf-8 -*-
"""
777 RTHON — Super Automation Engine v13 (Local-First in ANY Chat + Optional Remote Link + Anti-Ban Shield)
Developer: @QQCQQC | Channel: @Source_R777
"""

from __future__ import annotations

import asyncio
import html
import json
import os
import platform
import random
import re
import sys
import time
import urllib.parse
from datetime import datetime, timedelta, timezone
from pathlib import Path

import aiohttp
from telethon.errors import (
    ChannelPrivateError,
    ChatWriteForbiddenError,
    FloodWaitError,
    MessageNotModifiedError,
    PeerFloodError,
    SlowModeWaitError,
    UserBannedInChannelError,
)
from telethon.tl.functions.messages import CheckChatInviteRequest, ImportChatInviteRequest
from telethon.tl.types import Channel, Chat, User

try:
    import psutil
except Exception:
    psutil = None

try:
    import pytz
except Exception:
    pytz = None

from rthon import StartTime, __version__, rthon_bot
from ..Config import Config
from ..core import CMD_INFO, PLG_INFO
from ..core.managers import edit_delete, edit_or_reply
from ..sql_helper.globals import addgvar, delgvar, gvarstatus

plugin_category = "السوبر"

BRAND = "777 RTHON"
DEV_NAME = "علي المشهداني"
DEV_USER = "@QQCQQC"
CHANNEL = "@Source_R777"
RIGHTS_BOX = "<blockquote>👨‍💻 @QQCQQC | 📢 @Source_R777</blockquote>"

SAFETY_PROFILES = {
    "high": {
        "ar": "عالي (حماية قصوى 🛡️)",
        "min_delay": 3.0,
        "min_periodic": 30.0,
        "jitter_min": 0.18,
        "jitter_max": 0.42,
        "batch_every": 12,
        "batch_rest": (15.0, 25.0),
        "between_groups": (6.0, 12.0),
        "anti_dup": True,
    },
    "medium": {
        "ar": "متوسط (متوازن ⚡)",
        "min_delay": 2.0,
        "min_periodic": 20.0,
        "jitter_min": 0.12,
        "jitter_max": 0.28,
        "batch_every": 18,
        "batch_rest": (10.0, 16.0),
        "between_groups": (4.0, 8.0),
        "anti_dup": True,
    },
    "fast": {
        "ar": "سريع (حذر ⚠️)",
        "min_delay": 1.2,
        "min_periodic": 10.0,
        "jitter_min": 0.06,
        "jitter_max": 0.16,
        "batch_every": 25,
        "batch_rest": (6.0, 10.0),
        "between_groups": (2.5, 5.0),
        "anti_dup": False,
    },
}

_UNIT_MULTIPLIERS = {
    "": 1.0,
    "s": 1.0, "sec": 1.0, "secs": 1.0, "second": 1.0, "seconds": 1.0,
    "ث": 1.0, "ثانية": 1.0, "ثانيه": 1.0, "ثواني": 1.0, "ثوان": 1.0,
    "m": 60.0, "min": 60.0, "mins": 60.0, "minute": 60.0, "minutes": 60.0,
    "د": 60.0, "دقيقة": 60.0, "دقيقه": 60.0, "دقائق": 60.0, "دقايق": 60.0,
    "h": 3600.0, "hr": 3600.0, "hrs": 3600.0, "hour": 3600.0, "hours": 3600.0,
    "س": 3600.0, "ساعة": 3600.0, "ساعه": 3600.0, "ساعات": 3600.0,
    "d": 86400.0, "day": 86400.0, "days": 86400.0,
    "ي": 86400.0, "يوم": 86400.0, "ايام": 86400.0, "أيام": 86400.0,
}

_ZW_CHARS = ("\u200b", "\u200c", "\u200d", "\ufeff")

_SUPER_TASKS: dict[int, dict] = {}
_SUPER_SEQ = 0
_MENTION_TASKS: dict[int, asyncio.Task] = {}
_SUPER_STATS = {"sent": 0, "floods": 0}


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


def _get_safety() -> tuple[str, dict]:
    lvl = (gvarstatus("SUPER_SAFETY_LEVEL") or "high").strip().lower()
    if lvl not in SAFETY_PROFILES:
        lvl = "high"
    return lvl, SAFETY_PROFILES[lvl]


def _parse_duration(token: str) -> float | None:
    t = token.strip().lower()
    m = re.fullmatch(
        r"(\d+(?:\.\d+)?)\s*(seconds?|secs?|s|minutes?|mins?|m|hours?|hrs?|h|days?|d|ثواني|ثوان|ثانية|ثانيه|ث|دقائق|دقايق|دقيقة|دقيقه|د|ساعات|ساعة|ساعه|س|أيام|ايام|يوم|ي)?",
        t,
    )
    if not m:
        return None
    val = float(m.group(1))
    unit = (m.group(2) or "").lower()
    mult = _UNIT_MULTIPLIERS.get(unit)
    return val * mult if mult is not None else None


def _consume_duration(text: str) -> tuple[float | None, str]:
    """Parses both '5m'/'5د' AND '5 دقائق'/'10 ثواني'/'2 ساعات' cleanly."""
    s = text.strip()
    if not s:
        return None, ""
    parts = s.split(maxsplit=2)
    if len(parts) >= 2 and re.fullmatch(r"\d+(?:\.\d+)?", parts[0]):
        u = parts[1].strip().lower()
        if u in _UNIT_MULTIPLIERS and u != "":
            sec = float(parts[0]) * _UNIT_MULTIPLIERS[u]
            rest = parts[2].strip() if len(parts) >= 3 else ""
            return sec, rest
    sec = _parse_duration(parts[0])
    if sec is not None:
        return sec, s[len(parts[0]):].strip()
    return None, s


def _fmt_duration(sec: float) -> str:
    s = int(round(sec))
    if s >= 86400 and s % 86400 == 0:
        return f"{s // 86400} يوم"
    if s >= 3600 and s % 3600 == 0:
        return f"{s // 3600} ساعة"
    if s >= 60 and s % 60 == 0:
        return f"{s // 60} دقيقة"
    if s >= 60:
        return f"{s // 60}د {s % 60}ث"
    return f"{s}ث"


def _is_target_token(tok: str) -> bool:
    t = tok.strip()
    if not t:
        return False
    if t.startswith(("@", "https://t.me/", "http://t.me/", "t.me/", "https://telegram.me/", "telegram.me/")):
        return True
    if re.fullmatch(r"-100\d{6,15}", t) or re.fullmatch(r"-\d{6,15}", t):
        return True
    return False


def _get_event_topic_id(event) -> int | None:
    try:
        r = getattr(event.message, "reply_to", None)
        if r and getattr(r, "forum_topic", False):
            return getattr(r, "reply_to_top_id", None) or getattr(r, "reply_to_msg_id", None)
    except Exception:
        pass
    return None


async def _resolve_target(client, token: str) -> tuple[int | None, int | None, str, str | None]:
    raw = token.strip()
    topic_id: int | None = None

    m_priv = re.match(r"^(?:https?://)?(?:t|telegram)\.me/c/(\d+)(?:/(\d+))?", raw, re.I)
    if m_priv:
        cid = int(f"-100{m_priv.group(1)}")
        if m_priv.group(2):
            topic_id = int(m_priv.group(2))
        try:
            ent = await client.get_entity(cid)
            return cid, topic_id, getattr(ent, "title", None) or str(cid), None
        except Exception as exc:
            return None, None, "", f"تأكد من انضمامك للمجموعة الخاصة: `{exc}`"

    m_inv = re.match(r"^(?:https?://)?(?:t|telegram)\.me/(?:\+|joinchat/)([A-Za-z0-9_-]+)", raw, re.I)
    if m_inv:
        inv_hash = m_inv.group(1)
        try:
            chk = await client(CheckChatInviteRequest(inv_hash))
            chat_obj = getattr(chk, "chat", None)
            if chat_obj is None:
                upd = await client(ImportChatInviteRequest(inv_hash))
                chats = getattr(upd, "chats", [])
                chat_obj = chats[0] if chats else None
            if chat_obj is not None:
                ent = await client.get_entity(chat_obj)
                cid = await client.get_peer_id(ent)
                return cid, None, getattr(ent, "title", None) or str(cid), None
            return None, None, "", "تعذر قراءة رابط الدعوة."
        except Exception as exc:
            return None, None, "", f"خطأ برابط الدعوة: `{exc}`"

    m_pub = re.match(r"^(?:https?://)?(?:t|telegram)\.me/([A-Za-z][A-Za-z0-9_]{3,})(?:/(\d+))?", raw, re.I)
    if m_pub:
        uname = m_pub.group(1)
        if m_pub.group(2):
            topic_id = int(m_pub.group(2))
        try:
            ent = await client.get_entity(uname)
            cid = await client.get_peer_id(ent)
            ttl = getattr(ent, "title", None) or getattr(ent, "first_name", None) or f"@{uname}"
            return cid, topic_id, ttl, None
        except Exception as exc:
            return None, None, "", f"تعذر العثور على `@{uname}`: `{exc}`"

    ref: int | str = int(raw) if re.fullmatch(r"-?\d+", raw) else raw
    try:
        ent = await client.get_entity(ref)
        cid = await client.get_peer_id(ent)
        ttl = getattr(ent, "title", None) or getattr(ent, "first_name", None) or str(raw)
        return cid, None, ttl, None
    except Exception as exc:
        return None, None, "", f"تعذر الوصول إلى `{raw}`: `{exc}`"


async def _extract_target_and_rest(event, raw: str) -> tuple[int | None, int | None, str, str, str | None]:
    """
    If first token is a link/@username/ID -> resolves remote chat.
    Otherwise -> automatically uses CURRENT chat (and current topic if inside a forum topic!).
    """
    tokens = raw.split()
    if tokens and _is_target_token(tokens[0]):
        tok = tokens[0]
        rest = raw[len(tok):].strip()
        cid, tid, ttl, err = await _resolve_target(event.client, tok)
        return cid, tid, ttl, rest, err
    if tokens and tokens[0] in ("هنا", "هناا"):
        raw = raw[len(tokens[0]):].strip()
    return event.chat_id, _get_event_topic_id(event), "المحادثة الحالية", raw, None


def _parse_clock_time(tok: str) -> tuple[int, int] | None:
    """Supports '21:30', '9:30م', '9م', '8ص', '08:00', '9pm', '9:15am'."""
    t = tok.strip().lower()
    m = re.fullmatch(r"(\d{1,2})(?::(\d{2}))?\s*(ص|م|am|pm)?", t)
    if not m:
        return None
    hr = int(m.group(1))
    mn = int(m.group(2) or 0)
    ampm = m.group(3) or ""
    # Require either ':' or am/pm/ص/م so plain numbers aren't mistaken for clock time
    if m.group(2) is None and not ampm:
        return None
    if ampm in ("م", "pm") and hr < 12:
        hr += 12
    elif ampm in ("ص", "am") and hr == 12:
        hr = 0
    if not (0 <= hr <= 23 and 0 <= mn <= 59):
        return None
    return hr, mn


def _prep_text(raw_text: str, step_idx: int, anti_dup: bool) -> str:
    variants = [v.strip() for v in raw_text.split("||") if v.strip()]
    chosen = variants[step_idx % len(variants)] if variants else raw_text
    if anti_dup:
        return chosen + "".join(random.choices(_ZW_CHARS, k=2))
    return chosen


def _jitter(base_sec: float, prof: dict, floor: float | None = None) -> float:
    mn = floor if floor is not None else prof["min_delay"]
    return max(mn, base_sec * (1.0 + random.uniform(prof["jitter_min"], prof["jitter_max"])))


def _now_local() -> datetime:
    tz_raw = (gvarstatus("TZ") or getattr(Config, "TZ", None) or "Asia/Baghdad").strip()
    if pytz is not None:
        try:
            return datetime.now(pytz.timezone(tz_raw))
        except Exception:
            pass
    return datetime.now(timezone(timedelta(hours=3)))


def _register_task(kind: str, title: str, cid: int, extra: dict, task: asyncio.Task) -> int:
    global _SUPER_SEQ
    _SUPER_SEQ += 1
    tid = _SUPER_SEQ
    rec = {
        "id": tid,
        "kind": kind,
        "title": title,
        "chat_id": cid,
        "sent": 0,
        "paused": False,
        "status": "يعمل ✓",
        "started": time.time(),
        "task": task,
        **extra,
    }
    _SUPER_TASKS[tid] = rec
    return tid


async def _send_payload(client, cid: int, text_msg: str, reply_msg, step_idx: int, anti_dup: bool, topic_id: int | None = None):
    kw = {"reply_to": topic_id} if topic_id else {}
    if text_msg:
        return await client.send_message(cid, _prep_text(text_msg, step_idx, anti_dup), **kw)
    if reply_msg and reply_msg.media:
        cap = _prep_text(reply_msg.text or "", step_idx, anti_dup) if reply_msg.text else ""
        return await client.send_file(cid, reply_msg.media, caption=cap, **kw)
    if reply_msg and reply_msg.text:
        return await client.send_message(cid, _prep_text(reply_msg.text, step_idx, anti_dup), **kw)
    return None


async def _alert_peerflood(client, label: str) -> None:
    for rec in list(_SUPER_TASKS.values()):
        if not rec["task"].done():
            rec["task"].cancel()
    _SUPER_TASKS.clear()
    try:
        await client.send_message(
            "me",
            f"🛡️ <b>درع منع الحظر — 777 RTHON</b>\n"
            f"<blockquote>• تم رصد <code>PeerFlood</code> أثناء ({html.escape(label)}).\n"
            f"• تم إيقاف جميع مهام النشر والجدولة فوراً لحماية حسابك ✓</blockquote>",
            parse_mode="html",
        )
    except Exception:
        pass


def _load_lists() -> dict[str, list[str]]:
    raw = gvarstatus("SUPER_POST_LISTS")
    if not raw:
        return {}
    try:
        data = json.loads(raw)
        return data if isinstance(data, dict) else {}
    except Exception:
        return {}


def _save_lists(data: dict[str, list[str]]) -> None:
    addgvar("SUPER_POST_LISTS", json.dumps(data, ensure_ascii=False))


# ==================== [ 1. أوامر .المطور و .المبرمج ] ====================
@rthon_bot.rthon_cmd(
    pattern=r"(?:المطور|المبرمج|مطور|مبرمج)$",
    command=("المطور", plugin_category),
    info={"header": "عرض بطاقة مطور ومبرمج السورس"},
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
    await edit_or_reply(event, txt + "\n" + RIGHTS_BOX, parse_mode="html")


# ==================== [ 2. قائمة .اوامر السوبر + .شرح السوبر المبسط ] ====================
@rthon_bot.rthon_cmd(
    pattern=r"(?:اوامر السوبر|أوامر السوبر|السوبر)$",
    command=("اوامر السوبر", plugin_category),
    info={"header": "عرض قائمة أوامر السوبر السهلة والمضادة للحظر"},
)
async def cmd_super_menu(event):
    _, prof = _get_safety()
    txt = (
        f"<b>⚡ أوامر السوبر السهلة — {BRAND}</b>\n"
        f"<i>كل الأوامر تشتغل بأي محادثة بدون رابط — والرابط اختياري لو تريد ترسل لكروب ثاني</i>\n"
        + _qbox([
            f"🛡️ <b>درع منع الحظر:</b> {prof['ar']} | تغيير: <code>.امان السوبر عالي</code>",
            "📘 <b>دليل الأمثلة السهل:</b> <code>.شرح السوبر</code>",
            "🎛️ <b>مراقبة وإدارة المهام:</b> <code>.لوحة السوبر</code> | <code>.تعليق مهمة</code> | <code>.استئناف مهمة</code> | <code>.ايقاف مهمة</code> | <code>.ايقاف السوبر الكل</code>",
            "",
            "<b>🔁 التكرار (بأي محادثة أو برابط):</b>",
            "• <code>.تكرار 10 15ث مرحبا</code> — يكرر هنا 10 مرات كل 15 ثانية",
            "• <code>.تكرار @كروب 10 2د مرحبا</code> — يكرر بكروب ثاني (اختياري)",
            "• <code>.مهام التكرار</code> | <code>.ايقاف تكرار</code> | <code>.ايقاف تكرار الكل</code>",
            "",
            "<b>⏰ الجدولة (بأي محادثة أو برابط):</b>",
            "• <code>.مجدولة 5 2د مرحبا</code> — يرسل 5 مرات كل دقيقتين (أو <code>.مجدولة 10د مرحبا</code> لمرة واحدة)",
            "• <code>.جدولة ساعة 9:30م مرحبا</code> — يرسل بساعة محددة بالضبط",
            "• <code>.جدولة يومية 08:00 صباح الخير</code> — يرسل كل يوم بنفس الساعة تلقائياً",
            "• <code>.المجدولة</code> | <code>.ايقاف المجدولة</code>",
            "",
            "<b>📣 النشر التلقائي (هنا / نظيف / متعدد / كل كروباتي):</b>",
            "• <code>.نشر مؤقت 5د إعلانك</code> — ينشر هنا كل 5 دقائق (أو أضف رابط كروب)",
            "• <code>.نشر نظيف 10د إعلانك</code> — يحذف منشوره السابق قبل نشر الجديد بدون إزعاج",
            "• <code>.نشر كروباتي 15د إعلانك</code> — ينشر دورياً لكل كروبات حسابك بدون روابط!",
            "• <code>.نشر متعدد 10د @كروب1 @كروب2 | نص</code> — ينشر لعدة كروبات محددة",
            "• <code>.حفظ قائمة نشر</code> | <code>.قوائم النشر</code> | <code>.نشر قائمة</code> | <code>.مسح قائمة نشر</code>",
            "• <code>.ايقاف النشر المؤقت</code> | <code>.ايقاف النشر المتعدد</code>",
            "",
            "<b>📢 الإذاعة والأدوات المساعدة:</b>",
            "• <code>.توجيه للكروبات</code> | <code>.توجيه للخاص</code> | <code>.اذاعة للكل</code> | <code>.ايقاف الاذاعة</code>",
            "• <code>.رسالة مؤقتة 15ث نص</code> | <code>.تعديل مؤقت 5د نص جديد</code>",
            "• <code>.فحص السوبر</code> | <code>.معلومات الشات</code> | <code>.منشن الكل</code> | <code>.رابط الرسالة</code> | <code>.اختصار</code> | <code>.عد تنازلي</code>",
        ], expandable=True)
        + f"\n{RIGHTS_BOX}"
    )
    await edit_or_reply(event, txt, parse_mode="html")


@rthon_bot.rthon_cmd(
    pattern=r"شرح السوبر$",
    command=("شرح السوبر", plugin_category),
    info={"header": "شرح مبسّط وواضح جداً لأوامر السوبر بأمثلة جاهزة للنسخ"},
)
async def cmd_super_guide(event):
    txt = (
        "<b>📘 الدليل السهل لأوامر السوبر — 777 RTHON</b>\n"
        + _qbox([
            "<b>💡 قاعدة ذهبية سهلة:</b>",
            "كل أوامر التكرار والجدولة والنشر تشتغل <b>مباشرة بالمحادثة اللي أنت فاتحها</b> (خاص، كروب، قناة، أو توبيك) بدون أي رابط!",
            "وإذا حبيت ترسل لكروب ثاني من مكانك، بس حط الرابط أو المعرف <b>بعد الأمر مباشرة</b>.",
            "",
            "<b>⏱️ كتابة الوقت (تقدر تكتبها بأي طريقة تحبها):</b>",
            "• ثواني: <code>15</code> أو <code>15ث</code> أو <code>15s</code> أو <code>15 ثواني</code>",
            "• دقائق: <code>2د</code> أو <code>2m</code> أو <code>2 دقائق</code>",
            "• ساعات: <code>1س</code> أو <code>1h</code> أو <code>1 ساعة</code>",
            "",
            "<b>🔁 أمثلة التكرار:</b>",
            "• هنا بنفس المحادثة: <code>.تكرار 10 15ث السلام عليكم</code>",
            "• هنا بالرد على صورة/رسالة: <code>.تكرار 5 1د</code>",
            "• لكروب ثاني بالرابط: <code>.تكرار https://t.me/grp 10 2د مرحبا</code>",
            "",
            "<b>⏰ أمثلة الجدولة:</b>",
            "• رسالة واحدة بعد 10 دقائق هنا: <code>.مجدولة 10د تذكير مهم</code>",
            "• 5 رسائل كل دقيقتين هنا: <code>.مجدولة 5 2د السلام عليكم</code>",
            "• بساعة محددة هنا: <code>.جدولة ساعة 9:30م تبدأ الجلسة</code>",
            "• كل يوم بنفس الساعة: <code>.جدولة يومية 08:00 صباح الخير</code>",
            "",
            "<b>📣 أمثلة النشر الدوري والنظيف:</b>",
            "• نشر هنا كل 5 دقائق: <code>.نشر مؤقت 5د إعلانك هنا</code>",
            "• نشر نظيف هنا (يحذف السابق): <code>.نشر نظيف 10د إعلانك هنا</code>",
            "• نشر لكل كروباتك بدون روابط: <code>.نشر كروباتي 15د إعلانك هنا</code>",
            "• تنويع النص ضد الحظر: افصل العبارات بـ <code>||</code> مثل: <code>عرض 1 || عرض 2</code>",
            "",
            "<b>🛑 التحكم والإيقاف:</b>",
            "• تشوف كل الشغال بأرقامه: <code>.لوحة السوبر</code>",
            "• توقف مهمة مؤقتاً وترجعها: <code>.تعليق مهمة 1</code> ثم <code>.استئناف مهمة 1</code>",
            "• تلغي مهمة وحدة: <code>.ايقاف مهمة 1</code> | توقف كل شي فوراً: <code>.ايقاف السوبر الكل</code>",
        ], expandable=True)
        + "\n" + RIGHTS_BOX
    )
    await edit_or_reply(event, txt, parse_mode="html")


# ==================== [ 3. درع الأمان ولوحة التحكم والتعليق والاستئناف والإيقاف الشامل ] ====================
@rthon_bot.rthon_cmd(
    pattern=r"(?:امان السوبر|أمان السوبر)(?:\s+(\S+))?$",
    command=("امان السوبر", plugin_category),
    info={"header": "ضبط مستوى درع منع الحظر (عالي / متوسط / سريع)"},
)
async def cmd_super_safety(event):
    arg = (event.pattern_match.group(1) or "").strip().lower()
    mapping = {
        "عالي": "high", "قوي": "high", "high": "high",
        "متوسط": "medium", "عادي": "medium", "medium": "medium",
        "سريع": "fast", "fast": "fast",
    }
    if arg not in mapping:
        _, cur = _get_safety()
        return await edit_or_reply(
            event,
            "<b>🛡️ درع منع الحظر الذكي (Anti-Ban)</b>\n"
            + _qbox([
                f"• الوضع الحالي: <b>{cur['ar']}</b>",
                "• <code>.امان السوبر عالي</code> — أقصى حماية لحسابك (تأخير بشري + استراحة كل 12 رسالة + بصمة مخفية)",
                "• <code>.امان السوبر متوسط</code> — توازن ممتاز بين السرعة والأمان",
                "• <code>.امان السوبر سريع</code> — أسرع إرسال مع حماية فلود تلقائية",
            ]),
            parse_mode="html",
        )
    chosen = mapping[arg]
    addgvar("SUPER_SAFETY_LEVEL", chosen)
    prof = SAFETY_PROFILES[chosen]
    await edit_or_reply(
        event,
        f"<b>🛡️ تم ضبط درع منع الحظر إلى: {prof['ar']}</b>\n"
        + _qbox([
            f"• أقل فاصل للتكرار: <code>{prof['min_delay']}ث</code> | للنشر الدوري: <code>{int(prof['min_periodic'])}ث</code>",
            f"• تأخير بشري عشوائي: <code>+{int(prof['jitter_min']*100)}% ← +{int(prof['jitter_max']*100)}%</code>",
            f"• استراحة تلقائية: كل <code>{prof['batch_every']}</code> رسالة",
            f"• البصمة المخفية ضد التكرار: {'مفعّلة ✓' if prof['anti_dup'] else 'متوقفة'}",
        ]),
        parse_mode="html",
    )


@rthon_bot.rthon_cmd(
    pattern=r"لوحة السوبر$",
    command=("لوحة السوبر", plugin_category),
    info={"header": "عرض لوحة تحكم شاملة لكل مهام التكرار والجدولة والنشر النشطة"},
)
async def cmd_super_dashboard(event):
    _, prof = _get_safety()
    super_active = [r for r in _SUPER_TASKS.values() if not r["task"].done()]

    rep_mod = sys.modules.get("rthon.plugins.التكرار")
    rep_active = rep_mod.get_active_repeat_tasks() if (rep_mod and hasattr(rep_mod, "get_active_repeat_tasks")) else []
    rep_sent = getattr(rep_mod, "_REPEAT_STATS", {}).get("sent", 0) if rep_mod else 0

    lines = [
        f"🛡️ <b>درع منع الحظر:</b> {prof['ar']}",
        f"📊 <b>إجمالي المُرسل بالجلسة:</b> <code>{_SUPER_STATS['sent'] + rep_sent}</code> | فلود مُعالج: <code>{_SUPER_STATS['floods']}</code>",
        "",
    ]
    if super_active:
        lines.append(f"<b>⏰ مهام الجدولة والنشر النشطة ({len(super_active)}):</b>")
        for it in super_active:
            lines.append(
                f"• <code>#{it['id']}</code> [{it['kind']}] <b>{html.escape(it['title'][:20])}</b> | أُرسل: <code>{it['sent']}</code> | {it['status']}"
            )
    else:
        lines.append("• مهام الجدولة والنشر: <code>لا يوجد</code>")

    if rep_active:
        lines.append(f"\n<b>🔁 مهام التكرار النشطة ({len(rep_active)}):</b>")
        for it in rep_active:
            lines.append(
                f"• <code>#R{it['id']}</code> <b>{html.escape(it['title'][:20])}</b> | <code>{it['sent']}/{it['count']}</code> | {it['status']}"
            )
    else:
        lines.append("• مهام التكرار: <code>لا يوجد</code>")

    lines.append("\n• تعليق مؤقت: <code>.تعليق مهمة 1</code> | استئناف: <code>.استئناف مهمة 1</code>")
    lines.append("• إيقاف مهمة: <code>.ايقاف مهمة 1</code> | إيقاف الكل فوراً: <code>.ايقاف السوبر الكل</code>")
    await edit_or_reply(event, f"<b>🎛️ لوحة تحكم السوبر — {BRAND}</b>\n" + _qbox(lines, expandable=True) + "\n" + RIGHTS_BOX, parse_mode="html")


@rthon_bot.rthon_cmd(
    pattern=r"تعليق مهمة\s+#?([rR]?\d+)$",
    command=("تعليق مهمة", plugin_category),
    info={"header": "إيقاف مؤقت (Pause) لأي مهمة تكرار أو نشر أو جدولة بدون حذفها"},
)
async def cmd_pause_task(event):
    tok = event.pattern_match.group(1).strip()
    if tok.lower().startswith("r"):
        tid = int(tok[1:])
        rep_mod = sys.modules.get("rthon.plugins.التكرار")
        if rep_mod and hasattr(rep_mod, "pause_repeat_task") and rep_mod.pause_repeat_task(tid):
            return await edit_or_reply(event, f"⏸️ <b>تم تعليق مهمة التكرار <code>#R{tid}</code> مؤقتاً.</b> للاستئناف: <code>.استئناف مهمة R{tid}</code>", parse_mode="html")
        return await edit_delete(event, f"⚠️ مهمة التكرار `#R{tid}` غير موجودة.")
    tid = int(tok)
    rec = _SUPER_TASKS.get(tid)
    if rec and not rec["task"].done():
        rec["paused"] = True
        rec["status"] = "معلّق مؤقتاً ⏸️"
        return await edit_or_reply(event, f"⏸️ <b>تم تعليق المهمة <code>#{tid}</code> ({html.escape(rec['kind'])}) مؤقتاً.</b> للاستئناف: <code>.استئناف مهمة {tid}</code>", parse_mode="html")
    await edit_delete(event, f"⚠️ المهمة `#{tid}` غير موجودة أو منتهية.")


@rthon_bot.rthon_cmd(
    pattern=r"استئناف مهمة\s+#?([rR]?\d+)$",
    command=("استئناف مهمة", plugin_category),
    info={"header": "استئناف تشغيل مهمة تم تعليقها مؤقتاً"},
)
async def cmd_resume_task(event):
    tok = event.pattern_match.group(1).strip()
    if tok.lower().startswith("r"):
        tid = int(tok[1:])
        rep_mod = sys.modules.get("rthon.plugins.التكرار")
        if rep_mod and hasattr(rep_mod, "resume_repeat_task") and rep_mod.resume_repeat_task(tid):
            return await edit_or_reply(event, f"▶️ <b>تم استئناف مهمة التكرار <code>#R{tid}</code> بنجاح ✓</b>", parse_mode="html")
        return await edit_delete(event, f"⚠️ مهمة التكرار `#R{tid}` غير موجودة.")
    tid = int(tok)
    rec = _SUPER_TASKS.get(tid)
    if rec and not rec["task"].done():
        rec["paused"] = False
        rec["status"] = "يعمل ✓"
        return await edit_or_reply(event, f"▶️ <b>تم استئناف المهمة <code>#{tid}</code> ({html.escape(rec['kind'])}) بنجاح ✓</b>", parse_mode="html")
    await edit_delete(event, f"⚠️ المهمة `#{tid}` غير موجودة أو منتهية.")


@rthon_bot.rthon_cmd(
    pattern=r"(?:ايقاف|إيقاف|الغاء|إلغاء)\s+مهمة\s+#?([rR]?\d+)$",
    command=("ايقاف مهمة", plugin_category),
    info={"header": "إيقاف وحذف مهمة مجدولة أو نشر أو تكرار محددة برقمها"},
)
async def cmd_stop_single_task(event):
    tok = event.pattern_match.group(1).strip()
    if tok.lower().startswith("r"):
        tid = int(tok[1:])
        rep_mod = sys.modules.get("rthon.plugins.التكرار")
        if rep_mod and hasattr(rep_mod, "_REPEAT_REGISTRY"):
            item = rep_mod._REPEAT_REGISTRY.pop(tid, None)
            if item and not item["task"].done():
                item["task"].cancel()
                return await edit_or_reply(event, f"<b>⏹️ تم إيقاف مهمة التكرار <code>#R{tid}</code> بنجاح.</b>", parse_mode="html")
        return await edit_delete(event, f"⚠️ مهمة التكرار `#R{tid}` غير موجودة.")
    tid = int(tok)
    rec = _SUPER_TASKS.pop(tid, None)
    if rec and not rec["task"].done():
        rec["task"].cancel()
        return await edit_or_reply(event, f"<b>⏹️ تم إيقاف المهمة <code>#{tid}</code> ({html.escape(rec['kind'])} — {html.escape(rec['title'])}) بنجاح.</b>", parse_mode="html")
    await edit_delete(event, f"⚠️ المهمة `#{tid}` غير موجودة أو منتهية مسبقاً.")


@rthon_bot.rthon_cmd(
    pattern=r"(?:ايقاف|إيقاف)\s+السوبر\s+الكل$",
    command=("ايقاف السوبر الكل", plugin_category),
    info={"header": "زر الطوارئ لإيقاف جميع مهام التكرار والجدولة والنشر والإذاعة والمنشن فوراً"},
)
async def cmd_stop_everything(event):
    c_super = 0
    for rec in list(_SUPER_TASKS.values()):
        if not rec["task"].done():
            rec["task"].cancel()
            c_super += 1
    _SUPER_TASKS.clear()

    c_ment = 0
    for t in list(_MENTION_TASKS.values()):
        if not t.done():
            t.cancel()
            c_ment += 1
    _MENTION_TASKS.clear()

    rep_mod = sys.modules.get("rthon.plugins.التكرار")
    c_rep = rep_mod.stop_all_repeat_tasks() if (rep_mod and hasattr(rep_mod, "stop_all_repeat_tasks")) else 0

    bc_mod = sys.modules.get("rthon.plugins.الاذاعه")
    if bc_mod and hasattr(bc_mod, "stop_active_broadcast"):
        bc_mod.stop_active_broadcast()

    await edit_or_reply(
        event,
        "<b>🛑 تم تفعيل الإيقاف الشامل بنجاح</b>\n"
        + _qbox([
            f"• مهام الجدولة والنشر الملغاة: <code>{c_super}</code>",
            f"• مهام التكرار الملغاة: <code>{c_rep}</code>",
            f"• مهام المنشن الملغاة: <code>{c_ment}</code>",
            "• الإذاعة الجارية: <code>تم إيقافها ✓</code>",
        ]),
        parse_mode="html",
    )


# ==================== [ 4. الرسالة المجدولة (بأي محادثة + اختياري بالرابط + رسالة واحدة أو متعددة) ] ====================
@rthon_bot.rthon_cmd(
    pattern=r"(?:رساله مجدوله|رسالة مجدولة|مجدوله|مجدولة)(?:\s+([\s\S]+))?$",
    command=("رساله مجدوله", plugin_category),
    info={"header": "جدولة رسالة (مرة واحدة أو عدة مرات) بأي محادثة مباشرة أو عبر رابط كروب"},
)
async def cmd_scheduled_msg(event):
    arg = (event.pattern_match.group(1) or "").strip()
    reply = await event.get_reply_message()
    if not arg:
        return await edit_or_reply(
            event,
            "<b>⏰ شرح أمر الرسالة المجدولة (سهل جداً)</b>\n"
            + _qbox([
                "<b>1️⃣ هنا بالمحادثة الحالية (بدون رابط):</b>",
                "• لمرة واحدة بعد وقت: <code>.مجدولة 10د لا تنسى الاجتماع</code>",
                "• لعدة مرات: <code>.مجدولة 5 2د السلام عليكم</code> (أو <code>.مجدولة 5 2 دقائق السلام عليكم</code>)",
                "• بالرد على صورة/رسالة: <code>.مجدولة 3 5د</code>",
                "",
                "<b>2️⃣ لكروب أو قناة أخرى بالرابط (اختياري):</b>",
                "• <code>.مجدولة https://t.me/grp 5 2د إعلان 1 || إعلان 2</code>",
                "",
                "• عرض المجدولة: <code>.المجدولة</code> | إلغاء الكل: <code>.ايقاف المجدولة</code>",
            ]),
            parse_mode="html",
        )

    target_cid, topic_id, target_title, rest, err = await _extract_target_and_rest(event, arg)
    if err or target_cid is None:
        return await edit_delete(event, f"❌ {err}")

    _, prof = _get_safety()
    # Smart parser:
    # Mode 1: "<count> <duration (1 or 2 tokens)> [text]" -> e.g. "5 2د مرحبا" or "5 2 دقائق مرحبا"
    # Mode 2: "<duration (with unit)> [text]" -> single-shot (count=1), e.g. "10د تذكير" or "5 دقائق تذكير"
    first_split = rest.split(maxsplit=1)
    first_tok = first_split[0] if first_split else ""
    after_first = first_split[1].strip() if len(first_split) > 1 else ""

    count = 1
    interval: float | None = None
    msg_text = ""

    if first_tok.isdigit():
        # Check if user wrote "10 دقائق مرحبا" (single-shot 2-token duration) vs "5 2د مرحبا" (count + duration)
        second_tok = after_first.split(maxsplit=1)[0].lower() if after_first else ""
        if second_tok in _UNIT_MULTIPLIERS and second_tok != "":
            interval, msg_text = _consume_duration(rest)
            count = 1
        else:
            count = max(1, min(200, int(first_tok)))
            interval, msg_text = _consume_duration(after_first)
    else:
        interval, msg_text = _consume_duration(rest)
        count = 1

    if interval is None or interval < prof["min_delay"]:
        return await edit_delete(
            event,
            f"❌ تأكد من كتابة الوقت بشكل صحيح (أقل وقت آمن `{prof['min_delay']}ث`).\n"
            "• مثال لمرة واحدة: `.مجدولة 10د تذكير`\n"
            "• مثال لعدة مرات: `.مجدولة 5 2د مرحبا`",
        )

    if not msg_text and not reply:
        return await edit_delete(event, "❌ اكتب نص الرسالة أو ردّ على رسالة/صورة لجدولتها.")

    holder: dict = {}

    async def _worker():
        sent_since_rest = 0
        step = 0
        while step < count:
            if holder.get("rec") and holder["rec"].get("paused"):
                await asyncio.sleep(2.0)
                continue
            _, cur_prof = _get_safety()
            try:
                await asyncio.sleep(_jitter(interval, cur_prof) if count > 1 else interval)
                if holder.get("rec") and holder["rec"].get("paused"):
                    continue
                await _send_payload(event.client, target_cid, msg_text, reply, step, cur_prof["anti_dup"], topic_id)
                step += 1
                _SUPER_STATS["sent"] += 1
                sent_since_rest += 1
                if holder.get("rec"):
                    holder["rec"]["sent"] = step
                    holder["rec"]["status"] = f"يعمل ({step}/{count})"
                if sent_since_rest >= cur_prof["batch_every"] and step < count:
                    sent_since_rest = 0
                    await asyncio.sleep(random.uniform(*cur_prof["batch_rest"]))
            except PeerFloodError:
                await _alert_peerflood(event.client, f"جدولة في {target_title}")
                break
            except (FloodWaitError, SlowModeWaitError) as fw:
                _SUPER_STATS["floods"] += 1
                await asyncio.sleep(fw.seconds + random.uniform(3.0, 6.0))
            except (ChatWriteForbiddenError, ChannelPrivateError, UserBannedInChannelError):
                if holder.get("rec"):
                    holder["rec"]["status"] = "ممنوع الكتابة"
                break
            except asyncio.CancelledError:
                break
            except Exception:
                await asyncio.sleep(5.0)
        if holder.get("rec") and holder["rec"]["sent"] >= count:
            holder["rec"]["status"] = "مكتمل ✅"

    task = asyncio.create_task(_worker())
    tid = _register_task(
        "مجدولة",
        target_title,
        target_cid,
        {"count": count, "interval_lbl": _fmt_duration(interval), "preview": (msg_text or "ميديا")[:30]},
        task,
    )
    holder["rec"] = _SUPER_TASKS[tid]

    await edit_or_reply(
        event,
        f"<b>⏰ تم تفعيل الرسالة المجدولة (مهمة <code>#{tid}</code>)</b>\n"
        + _qbox([
            f"• المكان: <b>{html.escape(target_title)}</b>",
            f"• العدد: <code>{count}</code> | كل: <code>{_fmt_duration(interval)}</code>",
            f"• درع الأمان: <b>{prof['ar']}</b>",
            f"• تعليق مؤقت: <code>.تعليق مهمة {tid}</code> | إلغاء: <code>.ايقاف مهمة {tid}</code>",
        ]),
        parse_mode="html",
    )


# ==================== [ 5. جدولة بساعة محددة (.جدولة ساعة) + يومية (.جدولة يومية) ] ====================
async def _schedule_clock_impl(event, daily: bool):
    arg = (event.pattern_match.group(1) or "").strip()
    reply = await event.get_reply_message()
    cmd_lbl = ".جدولة يومية" if daily else ".جدولة ساعة"
    if not arg:
        return await edit_or_reply(
            event,
            f"<b>🕒 شرح أمر {cmd_lbl}</b>\n"
            + _qbox([
                f"<b>1️⃣ هنا بالمحادثة الحالية (بدون رابط):</b>",
                f"• <code>{cmd_lbl} 21:30 تبدأ الجلسة الآن</code>",
                f"• أو بصيغة ص/م: <code>{cmd_lbl} 9:30م تصبحون على خير</code> أو <code>{cmd_lbl} 8ص صباح الخير</code>",
                f"• بالرد على رسالة/صورة: <code>{cmd_lbl} 22:00</code>",
                "",
                "<b>2️⃣ لكروب أو قناة أخرى بالرابط (اختياري):</b>",
                f"• <code>{cmd_lbl} https://t.me/grp 08:00 أذكار الصباح</code>",
            ]),
            parse_mode="html",
        )

    target_cid, topic_id, target_title, rest, err = await _extract_target_and_rest(event, arg)
    if err or target_cid is None:
        return await edit_delete(event, f"❌ {err}")

    parts = rest.split(maxsplit=1)
    if not parts:
        return await edit_delete(event, f"❌ اكتب الساعة المطلوبة. مثال: `{cmd_lbl} 21:30 مرحبا` أو `{cmd_lbl} 9م مرحبا`")
    parsed_hm = _parse_clock_time(parts[0])
    if parsed_hm is None:
        return await edit_delete(event, "❌ صيغة الساعة غير صحيحة. اكتبها هكذا: `21:30` أو `9:30م` أو `8ص`.")
    hr, mn = parsed_hm
    msg_text = parts[1].strip() if len(parts) > 1 else ""
    if not msg_text and not reply:
        return await edit_delete(event, "❌ اكتب نص الرسالة أو ردّ على رسالة/صورة لجدولتها.")

    now = _now_local()
    next_run = now.replace(hour=hr, minute=mn, second=0, microsecond=0)
    if next_run <= now:
        next_run += timedelta(days=1)

    holder: dict = {}

    async def _worker():
        step = 0
        target_dt = next_run
        while True:
            wait_s = max(1.0, (target_dt - _now_local()).total_seconds())
            try:
                await asyncio.sleep(wait_s)
                if holder.get("rec") and holder["rec"].get("paused"):
                    if not daily:
                        break
                    target_dt += timedelta(days=1)
                    continue
                _, cur_prof = _get_safety()
                await _send_payload(event.client, target_cid, msg_text, reply, step, cur_prof["anti_dup"] if daily else False, topic_id)
                step += 1
                _SUPER_STATS["sent"] += 1
                if holder.get("rec"):
                    holder["rec"]["sent"] = step
                    holder["rec"]["status"] = "يعمل يومياً ✓" if daily else "تم الإرسال ✅"
            except asyncio.CancelledError:
                break
            except Exception as exc:
                if holder.get("rec"):
                    holder["rec"]["status"] = f"خطأ: {str(exc)[:25]}"
                if not daily:
                    break
            if not daily:
                break
            target_dt += timedelta(days=1)

    task = asyncio.create_task(_worker())
    kind_lbl = "جدولة يومية" if daily else "ساعة محددة"
    tid = _register_task(
        kind_lbl,
        target_title,
        target_cid,
        {"count": 0 if daily else 1, "interval_lbl": next_run.strftime("%I:%M %p"), "preview": (msg_text or "ميديا")[:30]},
        task,
    )
    holder["rec"] = _SUPER_TASKS[tid]

    wait_sec = (next_run - now).total_seconds()
    await edit_or_reply(
        event,
        f"<b>🕒 تم تفعيل ({kind_lbl}) — مهمة <code>#{tid}</code></b>\n"
        + _qbox([
            f"• المكان: <b>{html.escape(target_title)}</b>",
            f"• الموعد القادم: <code>{next_run.strftime('%Y-%m-%d %I:%M %p')}</code> (بعد <code>{_fmt_duration(wait_sec)}</code>)",
            f"• التكرار: {'كل يوم تلقائياً 🔁' if daily else 'مرة واحدة فقط'}",
            f"• للإلغاء: <code>.ايقاف مهمة {tid}</code>",
        ]),
        parse_mode="html",
    )


@rthon_bot.rthon_cmd(
    pattern=r"(?:جدولة ساعة|جدوله ساعه)(?:\s+([\s\S]+))?$",
    command=("جدولة ساعة", plugin_category),
    info={"header": "إرسال رسالة بساعة محددة بالضبط بأي محادثة أو عبر رابط كروب"},
)
async def cmd_schedule_clock(event):
    await _schedule_clock_impl(event, daily=False)


@rthon_bot.rthon_cmd(
    pattern=r"(?:جدولة يومية|جدوله يوميه)(?:\s+([\s\S]+))?$",
    command=("جدولة يومية", plugin_category),
    info={"header": "إرسال رسالة تلقائياً كل يوم بنفس الساعة بأي محادثة أو عبر رابط"},
)
async def cmd_schedule_daily(event):
    await _schedule_clock_impl(event, daily=True)


@rthon_bot.rthon_cmd(
    pattern=r"المجدولة$",
    command=("المجدولة", plugin_category),
    info={"header": "عرض جميع الرسائل المجدولة واليومية النشطة حالياً"},
)
async def cmd_list_scheduled(event):
    active = [r for r in _SUPER_TASKS.values() if not r["task"].done() and r["kind"] in ("مجدولة", "ساعة محددة", "جدولة يومية")]
    if not active:
        return await edit_or_reply(event, "ℹ️ <b>لا توجد رسائل مجدولة نشطة حالياً.</b>", parse_mode="html")
    lines = [
        f"• <code>#{it['id']}</code> [{it['kind']}] <b>{html.escape(it['title'][:18])}</b> | <code>{it['interval_lbl']}</code> | {it['status']} | {html.escape(it['preview'])}"
        for it in active
    ]
    await edit_or_reply(
        event,
        f"<b>⏰ الرسائل المجدولة النشطة ({len(active)})</b>\n" + _qbox(lines, expandable=True),
        parse_mode="html",
    )


@rthon_bot.rthon_cmd(
    pattern=r"(?:ايقاف|إيقاف|الغاء|إلغاء)\s+(?:المجدولة|المجدوله|الجدولة|الجدوله)$",
    command=("ايقاف المجدولة", plugin_category),
    info={"header": "إلغاء جميع الرسائل المجدولة النشطة"},
)
async def cmd_stop_scheduled(event):
    stopped = 0
    for tid, item in list(_SUPER_TASKS.items()):
        if item["kind"] in ("مجدولة", "ساعة محددة", "جدولة يومية"):
            if not item["task"].done():
                item["task"].cancel()
                stopped += 1
            _SUPER_TASKS.pop(tid, None)
    await edit_or_reply(
        event,
        "<b>⏹️ تم إلغاء الرسائل المجدولة</b>\n" + _qbox([f"• عدد المهام الملغاة: <code>{stopped}</code>"]),
        parse_mode="html",
    )


# ==================== [ 6. النشر المؤقت + النشر النظيف (بأي محادثة أو برابط) ] ====================
async def _start_periodic(event, clean_mode: bool):
    arg = (event.pattern_match.group(1) or "").strip()
    reply = await event.get_reply_message()
    _, prof = _get_safety()
    cmd_lbl = ".نشر نظيف" if clean_mode else ".نشر مؤقت"

    if not arg:
        return await edit_or_reply(
            event,
            f"<b>📣 شرح أمر {cmd_lbl} (يشتغل هنا أو بأي كروب)</b>\n"
            + _qbox([
                "<b>1️⃣ هنا بالمحادثة الحالية (بدون رابط):</b>",
                f"• <code>{cmd_lbl} 5د إعلانك هنا</code> (أو <code>{cmd_lbl} 5 دقائق إعلانك هنا</code>)",
                f"• بالرد على صورة/رسالة: <code>{cmd_lbl} 10د</code>",
                "",
                "<b>2️⃣ لكروب أو قناة أخرى بالرابط (اختياري):</b>",
                f"• <code>{cmd_lbl} https://t.me/grp 10د نص 1 || نص 2</code>",
                "",
                "• ميزة <b>النشر النظيف</b>: يحذف منشوره السابق تلقائياً قبل نشر الجديد حتى يبقى إعلانك بالأسفل بدون إزعاج!",
                "• للإيقاف: <code>.ايقاف النشر المؤقت</code> أو <code>.ايقاف مهمة [رقم]</code>",
            ]),
            parse_mode="html",
        )

    target_cid, topic_id, target_title, rest, err = await _extract_target_and_rest(event, arg)
    if err or target_cid is None:
        return await edit_delete(event, f"❌ {err}")

    interval, post_text = _consume_duration(rest)
    if interval is None or interval < prof["min_periodic"]:
        return await edit_delete(
            event,
            f"❌ لحماية حسابك من الحظر، أقل فاصل للنشر الدوري هو `{int(prof['min_periodic'])}ث`.\n"
            f"• مثال هنا: `{cmd_lbl} 5د إعلانك`\n• مثال برابط: `{cmd_lbl} @group 5د إعلانك`",
        )
    if not post_text and not reply:
        return await edit_delete(event, "❌ اكتب النص بعد الوقت أو ردّ على رسالة/صورة للنشر.")

    for old_id, rec in list(_SUPER_TASKS.items()):
        if rec["kind"] in ("نشر مؤقت", "نشر نظيف") and rec["chat_id"] == target_cid:
            if not rec["task"].done():
                rec["task"].cancel()
            _SUPER_TASKS.pop(old_id, None)

    holder: dict = {}

    async def _loop():
        step = 0
        last_sent_msg = None
        while True:
            if holder.get("rec") and holder["rec"].get("paused"):
                await asyncio.sleep(2.0)
                continue
            _, cur_prof = _get_safety()
            try:
                if clean_mode and last_sent_msg is not None:
                    try:
                        await last_sent_msg.delete()
                    except Exception:
                        pass
                last_sent_msg = await _send_payload(event.client, target_cid, post_text, reply, step, cur_prof["anti_dup"], topic_id)
                step += 1
                _SUPER_STATS["sent"] += 1
                if holder.get("rec"):
                    holder["rec"]["sent"] = step
                    holder["rec"]["status"] = "يعمل ✓"
            except PeerFloodError:
                await _alert_peerflood(event.client, f"{cmd_lbl} في {target_title}")
                break
            except (FloodWaitError, SlowModeWaitError) as fw:
                _SUPER_STATS["floods"] += 1
                await asyncio.sleep(fw.seconds + random.uniform(3.0, 6.0))
                continue
            except (ChatWriteForbiddenError, ChannelPrivateError, UserBannedInChannelError):
                if holder.get("rec"):
                    holder["rec"]["status"] = "ممنوع الكتابة"
                break
            except asyncio.CancelledError:
                break
            except Exception:
                await asyncio.sleep(8.0)
            await asyncio.sleep(_jitter(interval, cur_prof, floor=cur_prof["min_periodic"]))

    task = asyncio.create_task(_loop())
    kind_lbl = "نشر نظيف" if clean_mode else "نشر مؤقت"
    tid = _register_task(
        kind_lbl,
        target_title,
        target_cid,
        {"interval_lbl": _fmt_duration(interval), "preview": (post_text or "ميديا")[:30]},
        task,
    )
    holder["rec"] = _SUPER_TASKS[tid]

    await edit_or_reply(
        event,
        f"<b>📣 تم تفعيل ({kind_lbl}) بنجاح — مهمة <code>#{tid}</code></b>\n"
        + _qbox([
            f"• المكان: <b>{html.escape(target_title)}</b>",
            f"• كل: <code>{_fmt_duration(interval)}</code> (+تأخير بشري آمن)",
            f"• حذف السابق تلقائياً: {'مفعّل ✅' if clean_mode else 'لا'}",
            f"• تعليق مؤقت: <code>.تعليق مهمة {tid}</code> | إيقاف: <code>.ايقاف مهمة {tid}</code>",
        ]),
        parse_mode="html",
    )


@rthon_bot.rthon_cmd(
    pattern=r"نشر مؤقت(?:\s+([\s\S]+))?$",
    command=("نشر مؤقت", plugin_category),
    info={"header": "نشر دوري آمن بنفس المحادثة أو لأي رابط كروب/قناة"},
)
async def cmd_timed_post(event):
    await _start_periodic(event, clean_mode=False)


@rthon_bot.rthon_cmd(
    pattern=r"نشر نظيف(?:\s+([\s\S]+))?$",
    command=("نشر نظيف", plugin_category),
    info={"header": "نشر دوري يحذف منشوره السابق تلقائياً قبل إرسال الجديد (هنا أو برابط)"},
)
async def cmd_clean_post(event):
    await _start_periodic(event, clean_mode=True)


@rthon_bot.rthon_cmd(
    pattern=r"(?:ايقاف|إيقاف)\s+النشر المؤقت$",
    command=("ايقاف النشر المؤقت", plugin_category),
)
async def cmd_stop_timed_post(event):
    stopped = 0
    for tid, rec in list(_SUPER_TASKS.items()):
        if rec["kind"] in ("نشر مؤقت", "نشر نظيف") and rec["chat_id"] == event.chat_id:
            if not rec["task"].done():
                rec["task"].cancel()
                stopped += 1
            _SUPER_TASKS.pop(tid, None)
    if stopped:
        return await edit_or_reply(event, f"<b>⏹️ تم إيقاف النشر الدوري هنا (<code>{stopped}</code>).</b>", parse_mode="html")
    await edit_or_reply(event, "ℹ️ <b>لا يوجد نشر مؤقت هنا. لإيقاف مهمة بمكان آخر راجع:</b> <code>.لوحة السوبر</code>", parse_mode="html")


# ==================== [ 7. نشر لكل كروباتي (.نشر كروباتي) + النشر المتعدد + القوائم ] ====================
async def _launch_multi_campaign(event, resolved: list[tuple[int, int | None, str]], interval: float, post_text: str, reply_msg, campaign_name: str, status_msg, fail_cnt: int = 0):
    _, prof = _get_safety()
    holder: dict = {}

    async def _campaign_loop():
        round_no = 0
        while True:
            if holder.get("rec") and holder["rec"].get("paused"):
                await asyncio.sleep(2.0)
                continue
            _, cur_prof = _get_safety()
            for cid, tid, ttl in resolved:
                if holder.get("rec") and holder["rec"].get("paused"):
                    break
                try:
                    await _send_payload(event.client, cid, post_text, reply_msg, round_no, cur_prof["anti_dup"], tid)
                    _SUPER_STATS["sent"] += 1
                    if holder.get("rec"):
                        holder["rec"]["sent"] += 1
                except PeerFloodError:
                    await _alert_peerflood(event.client, f"حملة {campaign_name}")
                    return
                except (FloodWaitError, SlowModeWaitError) as fw:
                    _SUPER_STATS["floods"] += 1
                    await asyncio.sleep(fw.seconds + random.uniform(4.0, 7.0))
                except (ChatWriteForbiddenError, ChannelPrivateError, UserBannedInChannelError):
                    pass
                except asyncio.CancelledError:
                    return
                except Exception:
                    pass
                await asyncio.sleep(random.uniform(*cur_prof["between_groups"]))
            round_no += 1
            if holder.get("rec"):
                holder["rec"]["status"] = f"جولة #{round_no} مكتملة ✓"
            await asyncio.sleep(_jitter(interval, cur_prof, floor=cur_prof["min_periodic"]))

    task = asyncio.create_task(_campaign_loop())
    tid = _register_task(
        "نشر متعدد",
        f"{campaign_name} ({len(resolved)} كروب)",
        event.chat_id,
        {"interval_lbl": _fmt_duration(interval), "preview": (post_text or "ميديا")[:30]},
        task,
    )
    holder["rec"] = _SUPER_TASKS[tid]

    fail_txt = f"\n• تعذر الوصول إلى: <code>{fail_cnt}</code>" if fail_cnt else ""
    await status_msg.edit(
        f"<b>🚀 تم إطلاق الحملة الآمنة ({html.escape(campaign_name)}) — مهمة <code>#{tid}</code></b>\n"
        + _qbox([
            f"• الكروبات النشطة: <code>{len(resolved)}</code>{fail_txt}",
            f"• فاصل كل جولة: <code>{_fmt_duration(interval)}</code> (+فاصل بشري بين كل كروب)",
            f"• درع منع الحظر: <b>{prof['ar']}</b>",
            f"• تعليق مؤقت: <code>.تعليق مهمة {tid}</code> | إيقاف: <code>.ايقاف مهمة {tid}</code>",
        ]),
        parse_mode="html",
    )


@rthon_bot.rthon_cmd(
    pattern=r"نشر كروباتي(?:\s+([\s\S]+))?$",
    command=("نشر كروباتي", plugin_category),
    info={"header": "نشر دوري آمن لكل الكروبات بحسابك تلقائياً بدون كتابة أي رابط"},
)
async def cmd_post_my_groups(event):
    arg = (event.pattern_match.group(1) or "").strip()
    reply = await event.get_reply_message()
    _, prof = _get_safety()
    if not arg:
        return await edit_or_reply(
            event,
            "<b>📢 شرح أمر نشر كروباتي (بدون روابط!)</b>\n"
            + _qbox([
                "ينشر إعلانك دورياً لكل الكروبات اللي بحسابك بفاصل بشري آمن ضد الحظر:",
                "• بنص مباشر: <code>.نشر كروباتي 15د إعلانك هنا</code>",
                "• مع تنويع النص: <code>.نشر كروباتي 20 دقائق عرض 1 || عرض 2</code>",
                "• بالرد على صورة/رسالة: <code>.نشر كروباتي 15د</code>",
                "• للإيقاف: <code>.ايقاف النشر المتعدد</code>",
            ]),
            parse_mode="html",
        )
    interval, post_text = _consume_duration(arg)
    if interval is None or interval < max(60.0, prof["min_periodic"]):
        return await edit_delete(event, "❌ لحماية حسابك، أقل فاصل لنشر جميع كروباتك هو `1د` (دقيقة واحدة) والأفضل `10د` فأكثر.")
    if not post_text and not reply:
        return await edit_delete(event, "❌ اكتب النص بعد الوقت أو ردّ على رسالة/صورة.")

    st = await edit_or_reply(event, "🔎 <b>جاري جمع كروبات حسابك وتجهيز الحملة الآمنة...</b>", parse_mode="html")
    blacklist = {-1001236815136, -1001614012587}
    resolved = []
    async for d in event.client.iter_dialogs():
        if d.is_group and d.id not in blacklist:
            resolved.append((d.id, None, d.name or str(d.id)))
            if len(resolved) >= 40:
                break
    if not resolved:
        return await edit_delete(st, "❌ لم يتم العثور على كروبات في حسابك.")
    await _launch_multi_campaign(event, resolved, interval, post_text, reply, "كل كروباتي", st)


@rthon_bot.rthon_cmd(
    pattern=r"نشر متعدد(?:\s+([\s\S]+))?$",
    command=("نشر متعدد", plugin_category),
    info={"header": "نشر آمن متكرر لعدة كروبات محددة بالروابط دفعة واحدة"},
)
async def cmd_multi_post(event):
    arg = (event.pattern_match.group(1) or "").strip()
    reply = await event.get_reply_message()
    _, prof = _get_safety()
    if not arg:
        return await edit_or_reply(
            event,
            "<b>🌐 شرح النشر المتعدد لعدة كروبات</b>\n"
            + _qbox([
                "• بنص مباشر:\n<code>.نشر متعدد 10د @كروب1 @كروب2 | إعلانك هنا</code>",
                "• مع تنويع النص:\n<code>.نشر متعدد 15د https://t.me/g1 @g2 | عرض 1 || عرض 2</code>",
                "• بالرد على صورة/رسالة:\n<code>.نشر متعدد 10د @كروب1 @كروب2</code>",
                "• لإيقاف الحملات: <code>.ايقاف النشر المتعدد</code>",
            ]),
            parse_mode="html",
        )

    left, post_text = (arg.split("|", 1)[0].strip(), arg.split("|", 1)[1].strip()) if "|" in arg else (arg, "")
    interval, targets_raw = _consume_duration(left)
    if interval is None or interval < prof["min_periodic"]:
        return await edit_delete(event, f"❌ اكتب الوقت أولاً (أقل فاصل `{int(prof['min_periodic'])}ث`). مثال: `.نشر متعدد 10د @g1 @g2 | نص`")
    if not post_text and not reply:
        return await edit_delete(event, "❌ اكتب النص بعد علامة `|` أو ردّ على رسالة/ميديا.")

    targets = [x.strip() for x in re.split(r"[,،\s]+", targets_raw) if x.strip()]
    if not targets:
        return await edit_delete(event, "❌ اكتب رابط أو معرّف كروب واحد على الأقل.")

    st = await edit_or_reply(event, f"🔎 <b>جاري التحقق من {len(targets)} وجهة...</b>", parse_mode="html")
    resolved, fail_cnt = [], 0
    for tok in targets[:30]:
        cid, tid, ttl, err = await _resolve_target(event.client, tok)
        if cid is not None:
            resolved.append((cid, tid, ttl))
        else:
            fail_cnt += 1
    if not resolved:
        return await edit_delete(st, "❌ لم يتم العثور على أي كروب صالح من القائمة.")
    await _launch_multi_campaign(event, resolved, interval, post_text, reply, "نشر متعدد", st, fail_cnt)


@rthon_bot.rthon_cmd(
    pattern=r"(?:ايقاف|إيقاف)\s+النشر المتعدد$",
    command=("ايقاف النشر المتعدد", plugin_category),
)
async def cmd_stop_multi(event):
    stopped = 0
    for tid, rec in list(_SUPER_TASKS.items()):
        if rec["kind"] == "نشر متعدد":
            if not rec["task"].done():
                rec["task"].cancel()
                stopped += 1
            _SUPER_TASKS.pop(tid, None)
    await edit_or_reply(event, f"<b>⏹️ تم إيقاف حملات النشر المتعدد وكروباتي (<code>{stopped}</code>).</b>", parse_mode="html")


@rthon_bot.rthon_cmd(
    pattern=r"حفظ قائمة نشر(?:\s+([\s\S]+))?$",
    command=("حفظ قائمة نشر", plugin_category),
    info={"header": "حفظ مجموعة روابط كروبات باسم مختصر لتشغيلها بأمر واحد لاحقاً"},
)
async def cmd_save_post_list(event):
    arg = (event.pattern_match.group(1) or "").strip()
    parts = arg.split(maxsplit=1)
    if len(parts) < 2:
        return await edit_or_reply(
            event,
            "<b>📋 شرح حفظ قائمة نشر سريعة</b>\n"
            + _qbox([
                "• احفظ كروباتك مرة واحدة:\n<code>.حفظ قائمة نشر اعلانات @كروب1 @كروب2 https://t.me/g3</code>",
                "• عرض القوائم: <code>.قوائم النشر</code>",
                "• تشغيل القائمة بأمر واحد:\n<code>.نشر قائمة اعلانات 10د نص إعلانك</code>",
            ]),
            parse_mode="html",
        )
    name = parts[0].strip()[:24]
    targets = [x.strip() for x in re.split(r"[,،\s\n]+", parts[1]) if x.strip()]
    if not targets:
        return await edit_delete(event, "❌ أضف رابطاً أو معرّفاً واحداً على الأقل.")
    data = _load_lists()
    data[name] = targets[:30]
    _save_lists(data)
    await edit_or_reply(
        event,
        f"<b>✅ تم حفظ قائمة النشر <code>{html.escape(name)}</code> ({len(data[name])} وجهة)</b>\n"
        + _qbox([f"• للتشغيل: <code>.نشر قائمة {html.escape(name)} 10د إعلانك هنا</code>"]),
        parse_mode="html",
    )


@rthon_bot.rthon_cmd(
    pattern=r"قوائم النشر$",
    command=("قوائم النشر", plugin_category),
    info={"header": "عرض جميع قوائم الكروبات والقنوات المحفوظة"},
)
async def cmd_show_post_lists(event):
    data = _load_lists()
    if not data:
        return await edit_or_reply(event, "📋 لا توجد قوائم نشر محفوظة بعد. احفظ واحدة بـ: `.حفظ قائمة نشر اعلانات @g1 @g2`")
    lines = [f"• <code>{html.escape(k)}</code> ({len(v)} وجهة): <code>{' , '.join(v[:4])}{'...' if len(v)>4 else ''}</code>" for k, v in data.items()]
    await edit_or_reply(event, "<b>📋 قوائم النشر المحفوظة</b>\n" + _qbox(lines, expandable=True) + "\n" + RIGHTS_BOX, parse_mode="html")


@rthon_bot.rthon_cmd(
    pattern=r"نشر قائمة(?:\s+([\s\S]+))?$",
    command=("نشر قائمة", plugin_category),
    info={"header": "تشغيل حملة نشر آمنة على قائمة كروبات محفوظة مسبقاً"},
)
async def cmd_run_post_list(event):
    arg = (event.pattern_match.group(1) or "").strip()
    reply = await event.get_reply_message()
    parts = arg.split(maxsplit=1)
    if len(parts) < 2:
        return await edit_delete(event, "❌ الصيغة: `.نشر قائمة [اسم القائمة] [الوقت] [النص أو بالرد]`\nمثال: `.نشر قائمة اعلانات 10د مرحبا`")
    name, rest = parts[0].strip(), parts[1].strip()
    data = _load_lists()
    if name not in data:
        return await edit_delete(event, f"❌ القائمة `{name}` غير موجودة. أرسل `.قوائم النشر` لعرض القوائم.")
    _, prof = _get_safety()
    interval, post_text = _consume_duration(rest)
    if interval is None or interval < prof["min_periodic"]:
        return await edit_delete(event, f"❌ أقل فاصل هو `{int(prof['min_periodic'])}ث`.")
    if not post_text and not reply:
        return await edit_delete(event, "❌ اكتب نص الرسالة أو ردّ على رسالة/ميديا.")

    st = await edit_or_reply(event, f"🔎 <b>جاري تجهيز قائمة ({html.escape(name)})...</b>", parse_mode="html")
    resolved, fail_cnt = [], 0
    for tok in data[name][:30]:
        cid, tid, ttl, err = await _resolve_target(event.client, tok)
        if cid is not None:
            resolved.append((cid, tid, ttl))
        else:
            fail_cnt += 1
    if not resolved:
        return await edit_delete(st, "❌ تعذر الوصول لأي كروب في القائمة.")
    await _launch_multi_campaign(event, resolved, interval, post_text, reply, f"قائمة {name}", st, fail_cnt)


@rthon_bot.rthon_cmd(
    pattern=r"مسح قائمة نشر(?:\s+(\S+))?$",
    command=("مسح قائمة نشر", plugin_category),
    info={"header": "حذف قائمة نشر محفوظة بالاسم"},
)
async def cmd_del_post_list(event):
    name = (event.pattern_match.group(1) or "").strip()
    data = _load_lists()
    if not name or name not in data:
        return await edit_delete(event, "❌ اكتب اسم قائمة محفوظة بشكل صحيح. راجع `.قوائم النشر`.")
    del data[name]
    _save_lists(data)
    await edit_or_reply(event, f"✅ **تم حذف قائمة النشر:** `{name}`")


# ==================== [ 8. رسالة مؤقتة + تعديل مؤقت ] ====================
@rthon_bot.rthon_cmd(
    pattern=r"(?:رسالة مؤقتة|رساله مؤقته)(?:\s+([\s\S]+))?$",
    command=("رسالة مؤقتة", plugin_category),
    info={"header": "إرسال رسالة تُحذف تلقائياً بعد وقت محدد بأي محادثة"},
)
async def cmd_self_destruct(event):
    arg = (event.pattern_match.group(1) or "").strip()
    if not arg:
        return await edit_or_reply(event, "💣 **الاستخدام:** `.رسالة مؤقتة 15ث نصك السري` أو `.رسالة مؤقتة 2د مرحبا`")
    sec, text = _consume_duration(arg)
    if not text and event.is_reply:
        rep = await event.get_reply_message()
        text = (rep.text or "").strip() if rep else ""
    if sec is None or sec < 1 or sec > 86400 or not text:
        return await edit_delete(event, "❌ الصيغة: `.رسالة مؤقتة 15ث مرحبا` (الوقت بين 1ث و 24 ساعة).")
    msg = await edit_or_reply(event, f"💣 {html.escape(text)}\n<i>(تُحذف تلقائياً بعد {_fmt_duration(sec)})</i>", parse_mode="html")

    async def _del():
        await asyncio.sleep(sec)
        try:
            await msg.delete()
        except Exception:
            pass

    asyncio.create_task(_del())


@rthon_bot.rthon_cmd(
    pattern=r"تعديل مؤقت(?:\s+([\s\S]+))?$",
    command=("تعديل مؤقت", plugin_category),
    info={"header": "تعديل رسالتك المردود عليها تلقائياً بعد وقت محدد"},
)
async def cmd_timed_edit(event):
    arg = (event.pattern_match.group(1) or "").strip()
    if not event.is_reply or not arg:
        return await edit_delete(event, "❌ ردّ على إحدى رسائلك واكتب: `.تعديل مؤقت 2د النص الجديد`")
    rep = await event.get_reply_message()
    sec, new_text = _consume_duration(arg)
    if sec is None or sec < 2 or sec > 86400 or not new_text:
        return await edit_delete(event, "❌ الصيغة: `.تعديل مؤقت 30ث النص الجديد`")
    await edit_delete(event, f"⏱️ **سيتم تعديل الرسالة تلقائياً بعد `{_fmt_duration(sec)}` ✓**", 4)

    async def _ed():
        await asyncio.sleep(sec)
        try:
            await rep.edit(new_text)
        except Exception:
            pass

    asyncio.create_task(_ed())


# ==================== [ 9. فحص السوبر وفحص الأخطاء ] ====================
@rthon_bot.rthon_cmd(
    pattern=r"فحص السوبر$",
    command=("فحص السوبر", plugin_category),
    info={"header": "فحص أداء السورس والمهام النشطة والرام والمعالج ودرع الأمان"},
)
async def cmd_super_ping(event):
    t0 = time.perf_counter()
    msg = await edit_or_reply(event, "⚡ <b>جاري فحص السوبر...</b>", parse_mode="html")
    ms = int((time.perf_counter() - t0) * 1000)
    ram = f"{psutil.virtual_memory().percent}%" if psutil else "غير متاح"
    cpu = f"{psutil.cpu_percent()}%" if psutil else "غير متاح"
    _, prof = _get_safety()
    super_active = sum(1 for r in _SUPER_TASKS.values() if not r["task"].done())
    rep_mod = sys.modules.get("rthon.plugins.التكرار")
    rep_active = len(rep_mod.get_active_repeat_tasks()) if (rep_mod and hasattr(rep_mod, "get_active_repeat_tasks")) else 0
    await msg.edit(
        f"<b>⚡ فحص السوبر — {BRAND}</b>\n"
        + _qbox([
            f"• سرعة الاستجابة (Ping): <code>{ms} ms</code>",
            f"• مدة التشغيل: <code>{_fmt_uptime()}</code>",
            f"• الرام: <code>{ram}</code> | المعالج: <code>{cpu}</code>",
            f"• الإضافات: <code>{len(PLG_INFO)}</code> | الأوامر: <code>{len(CMD_INFO)}</code>",
            f"• مهام الجدولة والنشر: <code>{super_active}</code> | مهام التكرار: <code>{rep_active}</code>",
            f"• درع منع الحظر: <b>{prof['ar']}</b> ✓",
        ]),
        parse_mode="html",
    )


@rthon_bot.rthon_cmd(
    pattern=r"(?:فحص الاخطاء|فحص الأخطاء)$",
    command=("فحص الاخطاء", plugin_category),
    info={"header": "عرض آخر الأخطاء المسجلة في سجل السورس"},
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


# ==================== [ 10. معلومات الشات ورابط الرسالة ] ====================
@rthon_bot.rthon_cmd(
    pattern=r"معلومات الشات$",
    command=("معلومات الشات", plugin_category),
    info={"header": "عرض معلومات مفصلة عن الدردشة أو المجموعة الحالية"},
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
    info={"header": "استخراج الرابط المباشر للرسالة المرد عليها"},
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


# ==================== [ 11. منشن الكل الذكي وإيقافه ] ====================
@rthon_bot.rthon_cmd(
    pattern=r"منشن الكل(?:\s+([\s\S]+))?$",
    command=("منشن الكل", plugin_category),
    info={"header": "منشن ذكي آمن لأعضاء المجموعة (5 في كل رسالة)"},
)
async def cmd_mention_all(event):
    if event.is_private:
        return await edit_delete(event, "❌ هذا الأمر يعمل داخل المجموعات فقط.")
    note = (event.pattern_match.group(1) or "نداء للجميع ⚡").strip()
    cid = event.chat_id
    topic_id = _get_event_topic_id(event)
    old = _MENTION_TASKS.pop(cid, None)
    if old and not old.done():
        old.cancel()

    await edit_or_reply(event, "📢 <b>بدء منشن الأعضاء بشكل آمن...</b> للإيقاف: <code>.ايقاف المنشن</code>", parse_mode="html")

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
                        reply_to=topic_id,
                    )
                except (FloodWaitError, SlowModeWaitError) as fw:
                    await asyncio.sleep(fw.seconds + 4)
                except PeerFloodError:
                    return
                except asyncio.CancelledError:
                    return
                batch.clear()
                await asyncio.sleep(random.uniform(2.5, 4.0))
        if batch:
            try:
                await event.client.send_message(
                    cid,
                    f"<b>{html.escape(note)}</b>\n" + " • ".join(batch),
                    parse_mode="html",
                    reply_to=topic_id,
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


# ==================== [ 12. اختصار الروابط + تحليل النص + عد تنازلي ] ====================
@rthon_bot.rthon_cmd(
    pattern=r"اختصار(?:\s+(\S+))?$",
    command=("اختصار", plugin_category),
    info={"header": "اختصار الروابط الطويلة فوراً"},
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
    info={"header": "تحليل إحصائي للنص (حروف، كلمات، أسطر، روابط، وقت القراءة)"},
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
    info={"header": "عداد تنازلي مباشر داخل نفس الرسالة (حتى 30 ثانية)"},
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
