# -*- coding: utf-8 -*-
"""
777 RTHON — Super Automation, Remote Scheduling & Anti-Ban Campaigns Engine (super_777.py v12)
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
    m = re.match(
        r"^(\d+(?:\.\d+)?)\s*(seconds?|secs?|s|minutes?|mins?|m|hours?|hrs?|h|days?|d|ثواني|ثانية|ثانيه|ث|دقائق|دقيقة|دقيقه|د|ساعات|ساعة|ساعه|س|أيام|ايام|يوم|ي)?$",
        t,
    )
    if not m:
        return None
    val = float(m.group(1))
    unit = m.group(2) or ""
    if unit in ("", "s", "sec", "secs", "second", "seconds", "ث", "ثانية", "ثانيه", "ثواني"):
        return val
    if unit in ("m", "min", "mins", "minute", "minutes", "د", "دقيقة", "دقيقه", "دقائق"):
        return val * 60.0
    if unit in ("h", "hr", "hrs", "hour", "hours", "س", "ساعة", "ساعه", "ساعات"):
        return val * 3600.0
    if unit in ("d", "day", "days", "ي", "يوم", "ايام", "أيام"):
        return val * 86400.0
    return None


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
    await edit_or_reply(event, txt + "\n" + RIGHTS_BOX, parse_mode="html")


# ==================== [ 2. قائمة .اوامر السوبر ] ====================
@rthon_bot.rthon_cmd(
    pattern=r"(?:اوامر السوبر|أوامر السوبر|السوبر)$",
    command=("اوامر السوبر", plugin_category),
    info={"header": "عرض قائمة أوامر السوبر المطوّرة المضادة للحظر", "usage": "{tr}اوامر السوبر"},
)
async def cmd_super_menu(event):
    _, prof = _get_safety()
    txt = (
        f"<b>⚡ حزمة السوبر الاحترافية المضادة للحظر — {BRAND}</b>\n"
        + _qbox([
            f"🛡️ <b>درع منع الحظر الحالي:</b> {prof['ar']}",
            "• <code>.امان السوبر عالي</code> | <code>متوسط</code> | <code>سريع</code>",
            "• <code>.لوحة السوبر</code> — مراقبة جميع المهام النشطة مباشرة",
            "• <code>.ايقاف مهمة [رقم]</code> | <code>.ايقاف السوبر الكل</code>",
            "",
            "<b>🔁 التكرار الذكي (محلي أو لأي رابط كروب/قناة/توبيك):</b>",
            "• <code>.تكرار [رابط اختياري] &lt;عدد&gt; &lt;وقت&gt; &lt;نص/بالرد&gt;</code>",
            "• مثال: <code>.تكرار https://t.me/grp 10 2m نص1 || نص2</code>",
            "• <code>.مهام التكرار</code> | <code>.ايقاف تكرار [رقم/الكل]</code>",
            "",
            "<b>⏰ الجدولة المتقدمة والساعة المحددة:</b>",
            "• <code>.رساله مجدوله [رابط اختياري] &lt;عدد&gt; &lt;وقت&gt; &lt;نص/بالرد&gt;</code>",
            "• <code>.جدولة ساعة [رابط اختياري] 21:30 &lt;نص/بالرد&gt;</code>",
            "• <code>.المجدولة</code> | <code>.ايقاف المجدولة</code>",
            "",
            "<b>📣 النشر الدوري والنظيف والمتعدد والقوائم:</b>",
            "• <code>.نشر مؤقت [رابط اختياري] &lt;وقت&gt; &lt;نص/بالرد&gt;</code>",
            "• <code>.نشر نظيف [رابط اختياري] &lt;وقت&gt; &lt;نص/بالرد&gt;</code> (يحذف السابق تلقائياً)",
            "• <code>.نشر متعدد &lt;وقت&gt; رابط1,رابط2 | &lt;نص/بالرد&gt;</code>",
            "• <code>.حفظ قائمة نشر &lt;اسم&gt; رابط1 رابط2</code> | <code>.قوائم النشر</code>",
            "• <code>.نشر قائمة &lt;اسم&gt; &lt;وقت&gt; &lt;نص/بالرد&gt;</code> | <code>.مسح قائمة نشر &lt;اسم&gt;</code>",
            "• <code>.ايقاف النشر المؤقت</code> | <code>.ايقاف النشر المتعدد</code>",
            "",
            "<b>📢 الإذاعة والتوجيه الآمن:</b>",
            "• <code>.توجيه للكروبات</code> | <code>.توجيه للخاص</code> | <code>.اذاعة للكل</code> | <code>.ايقاف الاذاعة</code>",
            "",
            "<b>🚀 أدوات سوبر مساعدة:</b>",
            "• <code>.رسالة مؤقتة &lt;وقت&gt; &lt;نص&gt;</code> | <code>.تعديل مؤقت &lt;وقت&gt; &lt;نص جديد&gt;</code>",
            "• <code>.فحص السوبر</code> | <code>.فحص الاخطاء</code> | <code>.معلومات الشات</code>",
            "• <code>.منشن الكل</code> | <code>.ايقاف المنشن</code> | <code>.رابط الرسالة</code>",
            "• <code>.اختصار</code> | <code>.تحليل النص</code> | <code>.عد تنازلي</code>",
        ], expandable=True)
        + f"\n{RIGHTS_BOX}"
    )
    await edit_or_reply(event, txt, parse_mode="html")


# ==================== [ 3. درع الأمان ولوحة التحكم والإيقاف الشامل ] ====================
@rthon_bot.rthon_cmd(
    pattern=r"(?:امان السوبر|أمان السوبر)(?:\s+(\S+))?$",
    command=("امان السوبر", plugin_category),
    info={"header": "ضبط مستوى درع منع الحظر لأوامر السوبر والتكرار والإذاعة"},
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
            "<b>🛡️ إعدادات درع منع الحظر (Anti-Ban Shield)</b>\n"
            + _qbox([
                f"• الوضع الحالي: <b>{cur['ar']}</b>",
                "• <code>.امان السوبر عالي</code> — تأخير بشري + استراحة كل 12 رسالة + بصمة مخفية (الأكثر أماناً)",
                "• <code>.امان السوبر متوسط</code> — متوازن بين السرعة والأمان (استراحة كل 18 رسالة)",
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
            f"• أقل فاصل زمني: <code>{prof['min_delay']}ث</code>",
            f"• التأخير البشري العشوائي: <code>+{int(prof['jitter_min']*100)}% ← +{int(prof['jitter_max']*100)}%</code>",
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
        f"📊 <b>إحصائيات الجلسة:</b> أُرسل <code>{_SUPER_STATS['sent'] + rep_sent}</code> رسالة | فلود مُعالج: <code>{_SUPER_STATS['floods']}</code>",
        "",
    ]
    if super_active:
        lines.append(f"<b>⏰ مهام السوبر والجدولة والنشر ({len(super_active)}):</b>")
        for it in super_active:
            lines.append(
                f"• <code>#{it['id']}</code> [{it['kind']}] <b>{html.escape(it['title'][:20])}</b> | أُرسل: <code>{it['sent']}</code> | {it['status']}"
            )
    else:
        lines.append("• مهام الجدولة والنشر: <code>لا يوجد</code>")

    if rep_active:
        lines.append(f"\n<b>🔁 مهام التكرار ({len(rep_active)}):</b>")
        for it in rep_active:
            lines.append(
                f"• <code>#{it['id']}</code> <b>{html.escape(it['title'][:20])}</b> | <code>{it['sent']}/{it['count']}</code> | {it['status']}"
            )
    else:
        lines.append("• مهام التكرار: <code>لا يوجد</code>")

    lines.append("\n• إيقاف مهمة محددة: <code>.ايقاف مهمة [رقم]</code> | طوارئ: <code>.ايقاف السوبر الكل</code>")
    await edit_or_reply(event, f"<b>🎛️ لوحة تحكم السوبر — {BRAND}</b>\n" + _qbox(lines, expandable=True) + "\n" + RIGHTS_BOX, parse_mode="html")


@rthon_bot.rthon_cmd(
    pattern=r"(?:ايقاف|إيقاف|الغاء|إلغاء)\s+مهمة\s+#?(\d+)$",
    command=("ايقاف مهمة", plugin_category),
    info={"header": "إيقاف مهمة مجدولة أو نشر دوري أو متعدد محددة برقمها"},
)
async def cmd_stop_single_task(event):
    tid = int(event.pattern_match.group(1))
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
            f"• مهام السوبر والجدولة والنشر الملغاة: <code>{c_super}</code>",
            f"• مهام التكرار الملغاة: <code>{c_rep}</code>",
            f"• مهام المنشن الملغاة: <code>{c_ment}</code>",
            "• الإذاعة الجارية: <code>تم إيقافها ✓</code>",
        ]),
        parse_mode="html",
    )


# ==================== [ 4. الرسالة المجدولة (محلي + عن بُعد بالرابط) ] ====================
@rthon_bot.rthon_cmd(
    pattern=r"(?:رساله مجدوله|رسالة مجدولة|مجدوله|مجدولة)(?:\s+([\s\S]+))?$",
    command=("رساله مجدوله", plugin_category),
    info={
        "header": "جدولة رسالة بالعدد والوقت (محلياً أو لأي رابط كروب/قناة/توبيك)",
        "الاستخدام": "{tr}رساله مجدوله [رابط اختياري] <العدد> <الوقت> <النص/بالرد>",
    },
)
async def cmd_scheduled_msg(event):
    arg = (event.pattern_match.group(1) or "").strip()
    reply = await event.get_reply_message()
    if not arg:
        return await edit_or_reply(
            event,
            "<b>⏰ محرك الرسائل المجدولة المطوّر — 777 RTHON</b>\n"
            + _qbox([
                "• بنفس المحادثة: <code>.رساله مجدوله 5 2m السلام عليكم</code>",
                "• لأي كروب بالرابط: <code>.رساله مجدوله https://t.me/grp 10 5m اعلان 1 || اعلان 2</code>",
                "• بالرد على صورة/رسالة: <code>.رساله مجدوله @group 4 10m</code>",
                "• وحدات الوقت: <code>s/ث</code> ثوانٍ | <code>m/د</code> دقائق | <code>h/س</code> ساعات | <code>d/ي</code> أيام",
                "• ساعة محددة باليوم: <code>.جدولة ساعة 21:30 نص الرسالة</code>",
                "• عرض النشطة: <code>.المجدولة</code> | إلغاء الكل: <code>.ايقاف المجدولة</code>",
            ]),
            parse_mode="html",
        )

    tokens = arg.split()
    target_cid = event.chat_id
    topic_id: int | None = None
    target_title = "الدردشة الحالية"

    if tokens and _is_target_token(tokens[0]):
        tok = tokens[0]
        rest = arg[len(tok):].strip()
        cid, tid, ttl, err = await _resolve_target(event.client, tok)
        if err or cid is None:
            return await edit_delete(event, f"❌ {err}")
        target_cid, topic_id, target_title = cid, tid, ttl
    else:
        rest = arg

    parts = rest.split(maxsplit=2)
    if len(parts) < 2 or not parts[0].isdigit():
        return await edit_delete(event, "❌ صيغة غير صحيحة. مثال: `.رساله مجدوله 5 2m مرحبا` أو `.رساله مجدوله @group 5 2m مرحبا`")

    count = max(1, min(200, int(parts[0])))
    interval = _parse_duration(parts[1])
    _, prof = _get_safety()
    if interval is None or interval < prof["min_delay"]:
        return await edit_delete(event, f"❌ أقل وقت آمن للجدولة حسب وضع الأمان هو `{prof['min_delay']}ث` (مثال: `30s` أو `5m`).")

    msg_text = parts[2].strip() if len(parts) >= 3 else ""
    if not msg_text and not reply:
        return await edit_delete(event, "❌ اكتب نص الرسالة أو رد على رسالة/ميديا لجدولتها.")

    holder: dict = {}

    async def _worker():
        sent_since_rest = 0
        for step in range(count):
            _, cur_prof = _get_safety()
            try:
                await asyncio.sleep(_jitter(interval, cur_prof))
                await _send_payload(event.client, target_cid, msg_text, reply, step, cur_prof["anti_dup"], topic_id)
                _SUPER_STATS["sent"] += 1
                sent_since_rest += 1
                if holder.get("rec"):
                    holder["rec"]["sent"] += 1
                    holder["rec"]["status"] = f"يعمل ({holder['rec']['sent']}/{count})"
                if sent_since_rest >= cur_prof["batch_every"] and step + 1 < count:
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
            f"• الوجهة: <b>{html.escape(target_title)}</b> (<code>{target_cid}</code>)",
            f"• العدد: <code>{count}</code> | الفاصل: <code>{_fmt_duration(interval)}</code> (+تأخير بشري)",
            f"• درع الأمان: <b>{prof['ar']}</b>",
            f"• للإلغاء: <code>.ايقاف مهمة {tid}</code> أو <code>.ايقاف المجدولة</code>",
        ]),
        parse_mode="html",
    )


# ==================== [ 5. جدولة بساعة محددة (.جدولة ساعة) ] ====================
@rthon_bot.rthon_cmd(
    pattern=r"(?:جدولة ساعة|جدوله ساعه)(?:\s+([\s\S]+))?$",
    command=("جدولة ساعة", plugin_category),
    info={"header": "إرسال رسالة في ساعة محددة بالضبط (بتوقيت بغداد/منطقتك) محلياً أو لأي رابط"},
)
async def cmd_schedule_clock(event):
    arg = (event.pattern_match.group(1) or "").strip()
    reply = await event.get_reply_message()
    if not arg:
        return await edit_or_reply(
            event,
            "<b>🕒 جدولة رسالة بساعة محددة بالضبط</b>\n"
            + _qbox([
                "• بنفس المحادثة: <code>.جدولة ساعة 21:30 تبدأ الجلسة الآن</code>",
                "• بصيغة ص/م: <code>.جدولة ساعة 9:30م تصبحون على خير</code>",
                "• لأي كروب/قناة بالرابط: <code>.جدولة ساعة https://t.me/grp 08:00 صباح الخير</code>",
                "• أو بالرد على صورة/رسالة مع الساعة فقط.",
            ]),
            parse_mode="html",
        )

    tokens = arg.split()
    target_cid = event.chat_id
    topic_id: int | None = None
    target_title = "الدردشة الحالية"

    if tokens and _is_target_token(tokens[0]):
        tok = tokens[0]
        rest = arg[len(tok):].strip()
        cid, tid, ttl, err = await _resolve_target(event.client, tok)
        if err or cid is None:
            return await edit_delete(event, f"❌ {err}")
        target_cid, topic_id, target_title = cid, tid, ttl
    else:
        rest = arg

    parts = rest.split(maxsplit=1)
    if not parts:
        return await edit_delete(event, "❌ اكتب الساعة المطلوبة مثل `21:30` أو `9:30م`.")
    tm_tok = parts[0].strip()
    msg_text = parts[1].strip() if len(parts) > 1 else ""
    if not msg_text and not reply:
        return await edit_delete(event, "❌ اكتب نص الرسالة أو رد على رسالة لجدولتها.")

    m = re.fullmatch(r"(\d{1,2}):(\d{2})\s*(ص|م|am|pm)?", tm_tok, re.I)
    if not m:
        return await edit_delete(event, "❌ صيغة الساعة غير صحيحة. اكتبها هكذا: `21:30` أو `09:15` أو `9:30م`.")
    hr, mn = int(m.group(1)), int(m.group(2))
    ampm = (m.group(3) or "").lower()
    if ampm in ("م", "pm") and hr < 12:
        hr += 12
    elif ampm in ("ص", "am") and hr == 12:
        hr = 0
    if not (0 <= hr <= 23 and 0 <= mn <= 59):
        return await edit_delete(event, "❌ الساعة أو الدقيقة خارج النطاق الصحيح.")

    now = _now_local()
    run_at = now.replace(hour=hr, minute=mn, second=0, microsecond=0)
    if run_at <= now:
        run_at += timedelta(days=1)
    wait_sec = (run_at - now).total_seconds()

    holder: dict = {}

    async def _worker():
        try:
            await asyncio.sleep(wait_sec)
            await _send_payload(event.client, target_cid, msg_text, reply, 0, False, topic_id)
            _SUPER_STATS["sent"] += 1
            if holder.get("rec"):
                holder["rec"]["sent"] = 1
                holder["rec"]["status"] = "تم الإرسال ✅"
        except asyncio.CancelledError:
            pass
        except Exception as exc:
            if holder.get("rec"):
                holder["rec"]["status"] = f"خطأ: {str(exc)[:25]}"

    task = asyncio.create_task(_worker())
    tid = _register_task(
        "ساعة محددة",
        target_title,
        target_cid,
        {"count": 1, "interval_lbl": run_at.strftime("%H:%M"), "preview": (msg_text or "ميديا")[:30]},
        task,
    )
    holder["rec"] = _SUPER_TASKS[tid]

    await edit_or_reply(
        event,
        f"<b>🕒 تم جدولة الرسالة بساعة محددة (مهمة <code>#{tid}</code>)</b>\n"
        + _qbox([
            f"• الوجهة: <b>{html.escape(target_title)}</b>",
            f"• موعد الإرسال: <code>{run_at.strftime('%Y-%m-%d %I:%M %p')}</code>",
            f"• الوقت المتبقي: <code>{_fmt_duration(wait_sec)}</code>",
            f"• للإلغاء: <code>.ايقاف مهمة {tid}</code>",
        ]),
        parse_mode="html",
    )


@rthon_bot.rthon_cmd(
    pattern=r"المجدولة$",
    command=("المجدولة", plugin_category),
    info={"header": "عرض الرسائل المجدولة النشطة حالياً", "usage": "{tr}المجدولة"},
)
async def cmd_list_scheduled(event):
    active = [r for r in _SUPER_TASKS.values() if not r["task"].done() and r["kind"] in ("مجدولة", "ساعة محددة")]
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
    info={"header": "إلغاء جميع الرسائل المجدولة النشطة", "usage": "{tr}ايقاف المجدولة"},
)
async def cmd_stop_scheduled(event):
    stopped = 0
    for tid, item in list(_SUPER_TASKS.items()):
        if item["kind"] in ("مجدولة", "ساعة محددة"):
            if not item["task"].done():
                item["task"].cancel()
                stopped += 1
            _SUPER_TASKS.pop(tid, None)
    await edit_or_reply(
        event,
        "<b>⏹️ تم إلغاء الرسائل المجدولة</b>\n" + _qbox([f"• عدد المهام الملغاة: <code>{stopped}</code>"]),
        parse_mode="html",
    )


# ==================== [ 6. النشر المؤقت + النشر النظيف (حذف السابق تلقائياً) ] ====================
async def _start_periodic(event, clean_mode: bool):
    arg = (event.pattern_match.group(1) or "").strip()
    reply = await event.get_reply_message()
    _, prof = _get_safety()
    cmd_lbl = ".نشر نظيف" if clean_mode else ".نشر مؤقت"

    if not arg:
        return await edit_or_reply(
            event,
            f"<b>📣 طريقة استخدام {cmd_lbl}</b>\n"
            + _qbox([
                f"• بنفس المحادثة: <code>{cmd_lbl} 5m إعلانك هنا</code>",
                f"• لأي كروب/قناة بالرابط: <code>{cmd_lbl} https://t.me/grp 10m نص1 || نص2</code>",
                f"• بالرد على صورة/رسالة: <code>{cmd_lbl} @group 15m</code>",
                "• ميزة النشر النظيف: يحذف منشوره السابق تلقائياً قبل نشر الجديد حتى يبقى إعلانك بالأسفل بدون إزعاج!",
                "• للإيقاف: <code>.ايقاف النشر المؤقت</code> أو <code>.ايقاف مهمة [رقم]</code>",
            ]),
            parse_mode="html",
        )

    tokens = arg.split()
    target_cid = event.chat_id
    topic_id: int | None = None
    target_title = "الدردشة الحالية"

    if tokens and _is_target_token(tokens[0]):
        tok = tokens[0]
        rest = arg[len(tok):].strip()
        cid, tid, ttl, err = await _resolve_target(event.client, tok)
        if err or cid is None:
            return await edit_delete(event, f"❌ {err}")
        target_cid, topic_id, target_title = cid, tid, ttl
    else:
        rest = arg

    parts = rest.split(maxsplit=1)
    interval = _parse_duration(parts[0])
    if interval is None or interval < prof["min_periodic"]:
        return await edit_delete(
            event,
            f"❌ لحماية حسابك من الحظر، أقل فاصل للنشر الدوري بوضع الأمان الحالي هو `{int(prof['min_periodic'])}s` (مثال: `2m` أو `5m`).",
        )
    post_text = parts[1].strip() if len(parts) > 1 else ""
    if not post_text and not reply:
        return await edit_delete(event, "❌ اكتب النص أو رد على رسالة للنشر.")

    # Cancel any previous periodic task on the same target chat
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
            f"• الوجهة: <b>{html.escape(target_title)}</b> (<code>{target_cid}</code>)",
            f"• الفاصل الزمني: <code>{_fmt_duration(interval)}</code> (+تأخير بشري آمن)",
            f"• حذف السابق تلقائياً: {'مفعّل ✅' if clean_mode else 'لا'}",
            f"• للإيقاف: <code>.ايقاف مهمة {tid}</code> أو <code>.ايقاف النشر المؤقت</code>",
        ]),
        parse_mode="html",
    )


@rthon_bot.rthon_cmd(
    pattern=r"نشر مؤقت(?:\s+([\s\S]+))?$",
    command=("نشر مؤقت", plugin_category),
    info={"header": "نشر دوري آمن محلياً أو لأي رابط كروب/قناة/توبيك"},
)
async def cmd_timed_post(event):
    await _start_periodic(event, clean_mode=False)


@rthon_bot.rthon_cmd(
    pattern=r"نشر نظيف(?:\s+([\s\S]+))?$",
    command=("نشر نظيف", plugin_category),
    info={"header": "نشر دوري ذكي يحذف رسالته السابقة قبل إرسال الجديدة حتى لا يزعج الكروب"},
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
        return await edit_or_reply(event, f"<b>⏹️ تم إيقاف النشر الدوري في هذه الدردشة (<code>{stopped}</code>).</b>", parse_mode="html")
    await edit_or_reply(event, "ℹ️ <b>لا يوجد نشر مؤقت شغال هنا. لإيقاف مهمة عن بُعد استخدم:</b> <code>.لوحة السوبر</code>", parse_mode="html")


# ==================== [ 7. النشر المتعدد وقوائم الكروبات المحفوظة ] ====================
async def _launch_multi_campaign(event, target_tokens: list[str], interval: float, post_text: str, reply_msg, campaign_name: str):
    _, prof = _get_safety()
    st = await edit_or_reply(event, f"🔎 <b>جاري التحقق من {len(target_tokens)} وجهة وتجهيز الحملة الآمنة...</b>", parse_mode="html")

    resolved: list[tuple[int, int | None, str]] = []
    failed: list[str] = []
    for tok in target_tokens[:30]:
        cid, tid, ttl, err = await _resolve_target(event.client, tok)
        if cid is not None:
            resolved.append((cid, tid, ttl))
        else:
            failed.append(tok)

    if not resolved:
        return await edit_delete(st, "❌ لم يتم العثور على أي كروب أو قناة صالحة من القائمة المحددة.")

    holder: dict = {}

    async def _campaign_loop():
        round_no = 0
        while True:
            _, cur_prof = _get_safety()
            for cid, tid, ttl in resolved:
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
                # Smart human delay between each group to avoid spam detection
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

    fail_txt = f"\n• تعذر الوصول إلى: <code>{len(failed)}</code>" if failed else ""
    await st.edit(
        f"<b>🚀 تم إطلاق حملة النشر المتعدد الآمنة (مهمة <code>#{tid}</code>)</b>\n"
        + _qbox([
            f"• الكروبات النشطة: <code>{len(resolved)}</code>{fail_txt}",
            f"• فاصل كل جولة: <code>{_fmt_duration(interval)}</code> (+فاصل بشري بين كل كروب وآخر)",
            f"• درع منع الحظر: <b>{prof['ar']}</b>",
            f"• للإيقاف: <code>.ايقاف مهمة {tid}</code> أو <code>.ايقاف النشر المتعدد</code>",
        ]),
        parse_mode="html",
    )


@rthon_bot.rthon_cmd(
    pattern=r"نشر متعدد(?:\s+([\s\S]+))?$",
    command=("نشر متعدد", plugin_category),
    info={"header": "نشر آمن متكرر لعدة كروبات وقنوات دفعة واحدة بالروابط"},
)
async def cmd_multi_post(event):
    arg = (event.pattern_match.group(1) or "").strip()
    reply = await event.get_reply_message()
    _, prof = _get_safety()
    if not arg:
        return await edit_or_reply(
            event,
            "<b>🌐 النشر المتعدد الآمن لعدة كروبات دفعة واحدة</b>\n"
            + _qbox([
                "• بنص مباشر:\n<code>.نشر متعدد 10m https://t.me/g1,https://t.me/g2 | إعلانك هنا</code>",
                "• مع نصوص متغيرة ضد التكرار:\n<code>.نشر متعدد 15m @g1,@g2,@g3 | عرض 1 || عرض 2</code>",
                "• بالرد على صورة/رسالة:\n<code>.نشر متعدد 10m @g1,@g2</code>",
                "• لإيقاف الحملات: <code>.ايقاف النشر المتعدد</code>",
            ]),
            parse_mode="html",
        )

    left, post_text = (arg.split("|", 1)[0].strip(), arg.split("|", 1)[1].strip()) if "|" in arg else (arg, "")
    parts = left.split(maxsplit=1)
    if len(parts) < 2:
        return await edit_delete(event, "❌ الصيغة: `.نشر متعدد 10m @g1,@g2 | نص الرسالة`")
    interval = _parse_duration(parts[0])
    if interval is None or interval < prof["min_periodic"]:
        return await edit_delete(event, f"❌ أقل فاصل للنشر المتعدد هو `{int(prof['min_periodic'])}s`.")
    if not post_text and not reply:
        return await edit_delete(event, "❌ اكتب النص بعد علامة `|` أو رد على رسالة/ميديا.")

    targets = [x.strip() for x in re.split(r"[,،\s]+", parts[1]) if x.strip()]
    await _launch_multi_campaign(event, targets, interval, post_text, reply, "حملة متعددة")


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
    await edit_or_reply(event, f"<b>⏹️ تم إيقاف حملات النشر المتعدد (<code>{stopped}</code>).</b>", parse_mode="html")


@rthon_bot.rthon_cmd(
    pattern=r"حفظ قائمة نشر(?:\s+([\s\S]+))?$",
    command=("حفظ قائمة نشر", plugin_category),
    info={"header": "حفظ قائمة روابط كروبات أو قنوات باسم مختصر للنشر السريع لاحقاً"},
)
async def cmd_save_post_list(event):
    arg = (event.pattern_match.group(1) or "").strip()
    parts = arg.split(maxsplit=1)
    if len(parts) < 2:
        return await edit_or_reply(
            event,
            "<b>📋 حفظ قائمة نشر سريعة</b>\n"
            + _qbox([
                "• مثال: <code>.حفظ قائمة نشر اعلانات https://t.me/g1 @g2 -1001234567890</code>",
                "• عرض القوائم: <code>.قوائم النشر</code>",
                "• التشغيل بضغطة واحدة: <code>.نشر قائمة اعلانات 10m نص إعلانك</code>",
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
        + _qbox([f"• للتشغيل: <code>.نشر قائمة {html.escape(name)} 10m إعلانك هنا</code>"]),
        parse_mode="html",
    )


@rthon_bot.rthon_cmd(
    pattern=r"قوائم النشر$",
    command=("قوائم النشر", plugin_category),
    info={"header": "عرض جميع قوائم الكروبات والقنوات المحفوظة للنشر"},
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
    info={"header": "إطلاق حملة نشر آمنة على قائمة كروبات محفوظة مسبقاً"},
)
async def cmd_run_post_list(event):
    arg = (event.pattern_match.group(1) or "").strip()
    reply = await event.get_reply_message()
    parts = arg.split(maxsplit=2)
    if len(parts) < 2:
        return await edit_delete(event, "❌ الصيغة: `.نشر قائمة [اسم القائمة] [الوقت] [النص أو بالرد]`\nمثال: `.نشر قائمة اعلانات 10m مرحبا`")
    name, dur_tok = parts[0].strip(), parts[1].strip()
    post_text = parts[2].strip() if len(parts) >= 3 else ""
    data = _load_lists()
    if name not in data:
        return await edit_delete(event, f"❌ القائمة `{name}` غير موجودة. أرسل `.قوائم النشر` لعرض القوائم.")
    _, prof = _get_safety()
    interval = _parse_duration(dur_tok)
    if interval is None or interval < prof["min_periodic"]:
        return await edit_delete(event, f"❌ أقل فاصل هو `{int(prof['min_periodic'])}s`.")
    if not post_text and not reply:
        return await edit_delete(event, "❌ اكتب نص الرسالة أو رد على رسالة/ميديا.")
    await _launch_multi_campaign(event, data[name], interval, post_text, reply, f"قائمة {name}")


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
    pattern=r"(?:رسالة مؤقتة|رساله مؤقته)\s+(\S+)(?:\s+([\s\S]+))?$",
    command=("رسالة مؤقتة", plugin_category),
    info={"header": "إرسال رسالة تُحذف تلقائياً بعد وقت محدد", "usage": "{tr}رسالة مؤقتة 10s مرحبا"},
)
async def cmd_self_destruct(event):
    dur_tok = event.pattern_match.group(1)
    text = (event.pattern_match.group(2) or "").strip()
    if not text and event.is_reply:
        rep = await event.get_reply_message()
        text = (rep.text or "").strip() if rep else ""
    if not text:
        return await edit_delete(event, "❌ اكتب النص بعد الوقت. مثال: `.رسالة مؤقتة 15s سري`")
    sec = _parse_duration(dur_tok)
    if sec is None or sec < 1 or sec > 86400:
        return await edit_delete(event, "❌ حدد وقتاً بين `1s` و `24h`.")
    msg = await edit_or_reply(event, f"💣 {html.escape(text)}\n<i>(تُحذف تلقائياً بعد {html.escape(dur_tok)})</i>", parse_mode="html")

    async def _del():
        await asyncio.sleep(sec)
        try:
            await msg.delete()
        except Exception:
            pass

    asyncio.create_task(_del())


@rthon_bot.rthon_cmd(
    pattern=r"تعديل مؤقت\s+(\S+)\s+([\s\S]+)$",
    command=("تعديل مؤقت", plugin_category),
    info={"header": "تعديل رسالتك المردود عليها تلقائياً بعد وقت محدد"},
)
async def cmd_timed_edit(event):
    if not event.is_reply:
        return await edit_delete(event, "❌ ردّ على إحدى رسائلك لتعديلها تلقائياً بعد وقت محدد.")
    rep = await event.get_reply_message()
    dur_tok = event.pattern_match.group(1)
    new_text = event.pattern_match.group(2).strip()
    sec = _parse_duration(dur_tok)
    if sec is None or sec < 2 or sec > 86400:
        return await edit_delete(event, "❌ حدد وقتاً بين `2s` و `24h`.")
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
    info={"header": "فحص أداء السورس والمهام النشطة والرام والمعالج ودرع الأمان", "usage": "{tr}فحص السوبر"},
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


# ==================== [ 10. معلومات الشات ورابط الرسالة ] ====================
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


# ==================== [ 11. منشن الكل الذكي وإيقافه ] ====================
@rthon_bot.rthon_cmd(
    pattern=r"منشن الكل(?:\s+([\s\S]+))?$",
    command=("منشن الكل", plugin_category),
    info={"header": "منشن ذكي آمن لأعضاء المجموعة (5 في كل رسالة)", "usage": "{tr}منشن الكل [رسالة]"},
)
async def cmd_mention_all(event):
    if event.is_private:
        return await edit_delete(event, "❌ هذا الأمر يعمل داخل المجموعات فقط.")
    note = (event.pattern_match.group(1) or "نداء للجميع ⚡").strip()
    cid = event.chat_id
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
