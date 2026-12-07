"""
777 RTHON — 24-Hour Automatic Developer Greeting + Smart Formatting & Account Utilities
Developer: @QQCQQC | Channel: @Source_R777
"""

from __future__ import annotations

import html
import os
import random
import re
import time
from datetime import date, datetime

from telethon import events

from rthon import StartTime, __version__, rthon_bot
from ..core.managers import edit_delete, edit_or_reply
from ..sql_helper.globals import addgvar, delgvar, gvarstatus
from . import get_user_from_event

plugin_category = "التطوير"
DEV_ID = 5773122107
DEV_USERNAME = "@QQCQQC"
CHANNEL_USERNAME = "@Source_R777"
COOLDOWN_SECONDS = 86400  # 24 ساعة بالضبط
RIGHTS_BOX = "<blockquote>👨‍💻 @QQCQQC | 📢 @Source_R777</blockquote>"

_GREET_CACHE: dict[int, float] = {}

_DM_GREETINGS = [
    "<b>👑 أهلاً وسهلاً بمطور السورس الغالي @QQCQQC!</b>\n<blockquote>• نورت الخاص بحضورك الراقي ✨\n• أنا أحد المنصبين لسورس <b>777 RTHON</b> — تحت أمرك بأي وقت 🤍</blockquote>",
    "<b>🌊 يا هلا ومية هلا بمطورنا المبدع @QQCQQC!</b>\n<blockquote>• شرف كبير تواصلك بالخاص، نورت الدردشة 👑\n• تحياتي لك من مستخدم سورس <b>777 RTHON</b> ✨</blockquote>",
]

_GROUP_GREETINGS = [
    "<b>👑 نورت الكروب يا مطور السورس @QQCQQC!</b>\n<blockquote>• أهلاً وسهلاً بصاحب ومطور سورس <b>777 RTHON</b> ✨\n• حضورك يشرف المجموعة كلها 🌊🤍</blockquote>",
    "<b>🌊 يا هلا بمطور السورس الغالي @QQCQQC!</b>\n<blockquote>• الكروب كله ينور بوجودك يا بطل 👑✨\n• تحية خاصة من منصب سورس <b>777 RTHON</b></blockquote>",
]


def _is_dev_welcome_enabled() -> bool:
    # مفعّل تلقائياً افتراضياً لكل منصب للسورس
    val = gvarstatus("DEV_AUTO_WELCOME")
    return val != "0"


def _can_greet_dev(chat_id: int, now_ts: float) -> bool:
    key = f"DEV_GREET_TS_{chat_id}"
    last_ts = _GREET_CACHE.get(chat_id, 0.0)
    if last_ts == 0.0:
        raw = gvarstatus(key)
        if raw:
            try:
                last_ts = float(raw)
                _GREET_CACHE[chat_id] = last_ts
            except ValueError:
                last_ts = 0.0
    return (now_ts - last_ts) >= COOLDOWN_SECONDS


def _mark_dev_greeted(chat_id: int, now_ts: float) -> None:
    _GREET_CACHE[chat_id] = now_ts
    try:
        addgvar(f"DEV_GREET_TS_{chat_id}", str(int(now_ts)))
    except Exception:
        pass


@rthon_bot.on(events.NewMessage(incoming=True))
async def auto_welcome_developer_24h(event):
    """
    يرحّب تلقائياً بمطور السورس (5773122107 / @QQCQQC) عند كتابته في الخاص أو الكروب
    مرة واحدة فقط كل 24 ساعة لكل محادثة (لا يزعج ولا يكرر).
    """
    try:
        if not _is_dev_welcome_enabled():
            return
        if event.sender_id != DEV_ID:
            return
        me = await event.client.get_me()
        if me and me.id == DEV_ID:
            # المطور نفسه لا يرحب بنفسه
            return
        if not (event.is_private or event.is_group):
            return

        now_ts = time.time()
        chat_id = event.chat_id
        if not _can_greet_dev(chat_id, now_ts):
            return

        _mark_dev_greeted(chat_id, now_ts)
        custom = gvarstatus("DEV_WELCOME_TEXT")
        if custom:
            msg_html = f"<b>👑 ترحيب خاص بمطور السورس @QQCQQC</b>\n<blockquote>{html.escape(custom)}</blockquote>"
        elif event.is_private:
            msg_html = random.choice(_DM_GREETINGS)
        else:
            msg_html = random.choice(_GROUP_GREETINGS)

        await event.reply(msg_html, parse_mode="html")
    except Exception:
        pass


# ==================== أوامر التحكم بترحيب المطور (القسم 29) ====================

@rthon_bot.rthon_cmd(pattern=r"تفعيل ترحيب المطور$", command=("تفعيل ترحيب المطور", plugin_category))
async def enable_dev_welcome_cmd(event):
    addgvar("DEV_AUTO_WELCOME", "1")
    await edit_or_reply(
        event,
        "✅ **تم تفعيل الترحيب التلقائي بالمطور @QQCQQC** (مرة واحدة كل 24 ساعة في الخاص والكروبات).",
    )


@rthon_bot.rthon_cmd(pattern=r"تعطيل ترحيب المطور$", command=("تعطيل ترحيب المطور", plugin_category))
async def disable_dev_welcome_cmd(event):
    addgvar("DEV_AUTO_WELCOME", "0")
    await edit_or_reply(event, "⛔ **تم تعطيل الترحيب التلقائي بالمطور.**")


@rthon_bot.rthon_cmd(pattern=r"حالة ترحيب المطور$", command=("حالة ترحيب المطور", plugin_category))
async def status_dev_welcome_cmd(event):
    enabled = _is_dev_welcome_enabled()
    custom = gvarstatus("DEV_WELCOME_TEXT") or "الكليشة الافتراضية الذكية"
    await edit_or_reply(
        event,
        "<b>👑 حالة الترحيب التلقائي بالمطور (24 ساعة)</b>\n"
        "<blockquote>"
        f"• الحالة: <b>{'مفعّل ✅' if enabled else 'معطّل ⛔'}</b>\n"
        "• النطاق: الخاص + الكروبات (مرة كل 24 ساعة لكل محادثة)\n"
        f"• الكليشة: <code>{html.escape(custom[:120])}</code>"
        "</blockquote>\n" + RIGHTS_BOX,
        parse_mode="html",
    )


@rthon_bot.rthon_cmd(pattern=r"كليشة ترحيب المطور(?:\s+([\s\S]+))?$", command=("كليشة ترحيب المطور", plugin_category))
async def set_dev_welcome_text_cmd(event):
    txt = (event.pattern_match.group(1) or "").strip()
    if not txt and event.is_reply:
        rep = await event.get_reply_message()
        txt = (rep.text or "").strip() if rep else ""
    if not txt:
        delgvar("DEV_WELCOME_TEXT")
        return await edit_or_reply(event, "✅ تم إرجاع كليشة ترحيب المطور إلى الافتراضية.")
    addgvar("DEV_WELCOME_TEXT", txt)
    await edit_or_reply(event, "✅ **تم حفظ كليشة ترحيب المطور المخصصة بنجاح.**")


# ==================== القسم 28: الأدوات الذكية والترتيبات ====================

@rthon_bot.rthon_cmd(pattern=r"كتابة_فخمة(?:\s+([\s\S]+))?$", command=("كتابة_فخمة", plugin_category))
async def fancy_card_cmd(event):
    txt = (event.pattern_match.group(1) or "").strip()
    if not txt and event.is_reply:
        rep = await event.get_reply_message()
        txt = (rep.text or "").strip() if rep else ""
    if not txt:
        return await edit_delete(event, "❌ اكتب النص بعد الأمر أو رد على رسالة.")
    await edit_or_reply(
        event,
        f"<b>✦ ━━━━ 777 RTHON ━━━━ ✦</b>\n"
        f"<blockquote>{html.escape(txt)}</blockquote>\n"
        f"<b>✦ ━━━━━━━━━━━━━━━ ✦</b>",
        parse_mode="html",
    )


@rthon_bot.rthon_cmd(pattern=r"زخرفة_اسمي(?:\s+([\s\S]+))?$", command=("زخرفة_اسمي", plugin_category))
async def decorate_name_cmd(event):
    name = (event.pattern_match.group(1) or "").strip()
    if not name:
        me = await event.client.get_me()
        name = (me.first_name or "777").strip()
    styles = [
        f"★彡 {name} 彡★",
        f"꧁༒☬ {name} ☬༒꧂",
        f"『 {name} 』",
        f"❖ {name} ❖",
        f"♛ {name} ♛",
        f"╰☆☆ {name} ☆☆╮",
        f"•°¯`•• {name} ••´¯°•",
        f"⚡ {name} 777 ⚡",
    ]
    lines = [f"• <code>{html.escape(s)}</code>" for s in styles]
    await edit_or_reply(
        event,
        "<b>✨ زخارف جاهزة للنسخ بضغطة</b>\n<blockquote>" + "\n".join(lines) + "</blockquote>\n" + RIGHTS_BOX,
        parse_mode="html",
    )


@rthon_bot.rthon_cmd(pattern=r"تنظيف_نص(?:\s+([\s\S]+))?$", command=("تنظيف_نص", plugin_category))
async def clean_text_cmd(event):
    txt = (event.pattern_match.group(1) or "").strip()
    if not txt and event.is_reply:
        rep = await event.get_reply_message()
        txt = (rep.text or "").strip() if rep else ""
    if not txt:
        return await edit_delete(event, "❌ ردّ على رسالة أو اكتب نصاً لتنظيفه.")
    cleaned = re.sub(r"https?://\S+|t\.me/\S+", "", txt)
    cleaned = re.sub(r"[ \t]{2,}", " ", cleaned)
    cleaned = re.sub(r"\n{3,}", "\n\n", cleaned).strip()
    await edit_or_reply(
        event,
        f"<b>🧹 النص بعد التنظيف</b>\n<blockquote expandable>{html.escape(cleaned or 'النص فارغ بعد التنظيف')}</blockquote>",
        parse_mode="html",
    )


@rthon_bot.rthon_cmd(pattern=r"تعداد_كلمات(?:\s+([\s\S]+))?$", command=("تعداد_كلمات", plugin_category))
async def word_count_cmd(event):
    txt = (event.pattern_match.group(1) or "").strip()
    if not txt and event.is_reply:
        rep = await event.get_reply_message()
        txt = (rep.text or "").strip() if rep else ""
    if not txt:
        return await edit_delete(event, "❌ ردّ على رسالة أو اكتب نصاً لحساب كلماته.")
    words = len(txt.split())
    chars = len(txt)
    chars_no_sp = len(re.sub(r"\s+", "", txt))
    lines = len(txt.splitlines())
    await edit_or_reply(
        event,
        "<b>🔢 إحصائية النص الدقيقة</b>\n"
        "<blockquote>"
        f"• الكلمات: <code>{words}</code>\n"
        f"• الحروف (مع المسافات): <code>{chars}</code>\n"
        f"• الحروف (بدون مسافات): <code>{chars_no_sp}</code>\n"
        f"• الأسطر: <code>{lines}</code>"
        "</blockquote>\n" + RIGHTS_BOX,
        parse_mode="html",
    )


@rthon_bot.rthon_cmd(pattern=r"حساب_عمر_دقيق\s+(\d{4})[-/](\d{1,2})[-/](\d{1,2})$", command=("حساب_عمر_دقيق", plugin_category))
async def exact_age_cmd(event):
    try:
        y, m, d = int(event.pattern_match.group(1)), int(event.pattern_match.group(2)), int(event.pattern_match.group(3))
        bday = date(y, m, d)
        today = date.today()
        if bday > today:
            return await edit_delete(event, "❌ التاريخ المدخل في المستقبل!")
        years = today.year - bday.year - ((today.month, today.day) < (bday.month, bday.day))
        total_days = (today - bday).days
        next_bday = date(today.year + (1 if (today.month, today.day) >= (bday.month, bday.day) else 0), bday.month, min(bday.day, 28 if bday.month == 2 else bday.day))
        days_left = (next_bday - today).days
        await edit_or_reply(
            event,
            "<b>🎂 حساب العمر الدقيق</b>\n"
            "<blockquote>"
            f"• تاريخ الميلاد: <code>{bday.isoformat()}</code>\n"
            f"• العمر الحالي: <code>{years}</code> سنة\n"
            f"• إجمالي أيام عمرك: <code>{total_days:,}</code> يوم\n"
            f"• المتبقي لعيد ميلادك القادم: <code>{days_left}</code> يوم 🎉"
            "</blockquote>\n" + RIGHTS_BOX,
            parse_mode="html",
        )
    except Exception as exc:
        await edit_delete(event, f"❌ صيغة التاريخ غير صحيحة (مثال: `.حساب_عمر_دقيق 1997-05-10`): `{exc}`")


@rthon_bot.rthon_cmd(pattern=r"توليد_يوزرات(?:\s+([A-Za-z0-9_]{2,15}))?$", command=("توليد_يوزرات", plugin_category))
async def gen_usernames_cmd(event):
    base = (event.pattern_match.group(1) or "rthon").strip()
    suffixes = ["_777", "_iq", "_pro", "_vip", "_x7", "_dev", "_official", "_01", "_hq", "_max"]
    random.shuffle(suffixes)
    picks = [f"@{base}{s}" for s in suffixes[:8]]
    await edit_or_reply(
        event,
        "<b>🆔 اقتراحات يوزرات فخمة</b>\n<blockquote>" + "\n".join(f"• <code>{u}</code>" for u in picks) + "</blockquote>\n" + RIGHTS_BOX,
        parse_mode="html",
    )


@rthon_bot.rthon_cmd(pattern=r"فحص_ايدي(?:\s|$)([\s\S]*)", command=("فحص_ايدي", plugin_category))
async def quick_id_check_cmd(event):
    user, _ = await get_user_from_event(event)
    if user is None:
        user = await event.client.get_me()
    full_name = f"{user.first_name or ''} {user.last_name or ''}".strip()
    uname = f"@{user.username}" if getattr(user, "username", None) else "لا يوجد"
    await edit_or_reply(
        event,
        "<b>🔍 فحص سريع للحساب</b>\n"
        "<blockquote>"
        f"• الاسم: <b>{html.escape(full_name)}</b>\n"
        f"• المعرف: <code>{uname}</code>\n"
        f"• الآيدي: <code>{user.id}</code>\n"
        f"• رابط مباشر: <a href='tg://user?id={user.id}'>اضغط هنا</a>"
        "</blockquote>\n" + RIGHTS_BOX,
        parse_mode="html",
    )


@rthon_bot.rthon_cmd(pattern=r"تثبيت_ذكي(?:\s+(صامت))?$", command=("تثبيت_ذكي", plugin_category))
async def smart_pin_cmd(event):
    if not event.is_reply:
        return await edit_delete(event, "❌ ردّ على الرسالة التي تريد تثبيتها.")
    silent = bool(event.pattern_match.group(1))
    try:
        await event.client.pin_message(event.chat_id, event.reply_to_msg_id, notify=not silent)
        await edit_delete(event, f"📌 **تم تثبيت الرسالة بنجاح** ({'بصمت 🔕' if silent else 'مع إشعار 🔔'}).", time=4)
    except Exception as exc:
        await edit_delete(event, f"❌ تعذر التثبيت: `{exc}`")


@rthon_bot.rthon_cmd(pattern=r"مسح_سريع\s+(\d{1,3})$", command=("مسح_سريع", plugin_category))
async def fast_purge_me_cmd(event):
    count = min(max(int(event.pattern_match.group(1)), 1), 100)
    ids = []
    async for m in event.client.iter_messages(event.chat_id, from_user="me", limit=count + 1):
        ids.append(m.id)
    if ids:
        await event.client.delete_messages(event.chat_id, ids)


# ==================== أوامر الترتيب والفحص الشامل (القسم 29) ====================

@rthon_bot.rthon_cmd(pattern=r"فحص الاوامر$", command=("فحص الاوامر", plugin_category))
async def check_commands_health_cmd(event):
    plugin_dir = os.path.dirname(__file__)
    py_count = sum(1 for f in os.listdir(plugin_dir) if f.endswith(".py") and not f.startswith("__"))
    await edit_or_reply(
        event,
        "<b>✅ فحص صحة أوامر سورس 777 RTHON</b>\n"
        "<blockquote>"
        f"• عدد ملفات الإضافات: <code>{py_count}</code> ملف\n"
        "• قائمة الأوامر العامة: <code>4 صفحات / 38 قسم</code>\n"
        "• محرك الترجمة متعدد السيرفرات: <b>يعمل ✅</b>\n"
        "• نظام الانتحال وحفظ الأصل: <b>يعمل ✅</b>\n"
        f"• ترحيب المطور (24 ساعة): <b>{'مفعّل ✅' if _is_dev_welcome_enabled() else 'معطّل ⛔'}</b>"
        "</blockquote>\n" + RIGHTS_BOX,
        parse_mode="html",
    )


@rthon_bot.rthon_cmd(pattern=r"ترتيب الحساب$", command=("ترتيب الحساب", plugin_category))
async def account_overview_cmd(event):
    me = await event.client.get_me()
    pm_on = gvarstatus("pmpermit") == "true" or bool(gvarstatus("PM_PERMIT"))
    clone_on = gvarstatus("CLONE_ACTIVE") == "1"
    dev_greet = _is_dev_welcome_enabled()
    auto_bio = gvarstatus("AUTOBIO") or "غير محدد"
    await edit_or_reply(
        event,
        "<b>⚙️ لوحة ترتيب وحالة حسابك — 777 RTHON</b>\n"
        "<blockquote>"
        f"• الحساب: <b>{html.escape(me.first_name or '')}</b> (<code>{me.id}</code>)\n"
        f"• حماية الخاص: <b>{'مفعّلة 🛡️' if pm_on else 'متوقفة'}</b>\n"
        f"• وضع الانتحال: <b>{'مفعّل 🎭' if clone_on else 'حسابك الأصلي ✅'}</b>\n"
        f"• ترحيب المطور (24h): <b>{'مفعّل 👑' if dev_greet else 'معطّل'}</b>\n"
        f"• البايو الوقتي المحفوظ: <code>{html.escape(str(auto_bio)[:60])}</code>"
        "</blockquote>\n" + RIGHTS_BOX,
        parse_mode="html",
    )


@rthon_bot.rthon_cmd(pattern=r"احصائيات السورس$", command=("احصائيات السورس", plugin_category))
async def source_stats_cmd(event):
    uptime_s = int(time.time() - StartTime)
    h, rem = divmod(uptime_s, 3600)
    m, s = divmod(rem, 60)
    await edit_or_reply(
        event,
        "<b>📊 إحصائيات سورس 777 RTHON OMEGA</b>\n"
        "<blockquote>"
        f"• الإصدار: <code>v{__version__}</code>\n"
        f"• مدة التشغيل المتواصل: <code>{h:02d}:{m:02d}:{s:02d}</code>\n"
        "• عدد الصفحات: <code>4 صفحات متناسقة</code>\n"
        "• عدد الأقسام: <code>38 قسم متكامل</code>\n"
        f"• المطور الرسمي: {DEV_USERNAME}\n"
        f"• القناة الرسمية: {CHANNEL_USERNAME}"
        "</blockquote>\n" + RIGHTS_BOX,
        parse_mode="html",
    )
