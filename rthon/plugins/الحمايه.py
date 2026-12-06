# -*- coding: utf-8 -*-
"""
777 RTHON — Advanced PM Protection System (الحمايه.py)
نظام حماية الخاص الاحترافي: رسالة تلقائية قابلة للتخصيص من الفارات، حد تحذيرات مرن (6 / 12 / أي عدد)،
حظر تلقائي عند تجاوز الحد، كتم، حظر، سماح/قبول، رفض، وقوائم كاملة بالاقتباسات.
Developer: @QQCQQC (5773122107) | Channel: @TRalls
"""

from __future__ import annotations

import html
import os
import random
from datetime import datetime, timedelta, timezone

from telethon import functions
from telethon.utils import get_display_name

from rthon import rthon_bot
from rthon.core.logger import logging

from ..Config import Config
from ..core.managers import edit_delete, edit_or_reply
from ..helpers.utils import get_user_from_event, reply_id
from ..sql_helper import global_collectionjson as sql
from ..sql_helper import pmpermit_sql
from ..sql_helper.globals import addgvar, delgvar, gvarstatus
from ..sql_helper.mute_sql import is_muted, mute, unmute
from . import BOTLOG, BOTLOG_CHATID

plugin_category = "الحماية"
LOGS = logging.getLogger(__name__)
cmdhd = Config.COMMAND_HAND_LER or "."
DEV_ID = 5773122107


class PMPERMIT:
    def __init__(self):
        self.TEMPAPPROVED: list[int] = []


PMPERMIT_ = PMPERMIT()


def _baghdad_date() -> str:
    tz = timezone(timedelta(hours=3))
    return datetime.now(tz).strftime("%Y-%m-%d %I:%M %p")


def _qbox(lines: list[str], expandable: bool = False) -> str:
    tag = "<blockquote expandable>" if expandable else "<blockquote>"
    return f"{tag}" + "\n".join(lines) + "</blockquote>"


def _is_pm_enabled() -> bool:
    val = gvarstatus("pmpermit")
    return val is not None and str(val).strip().lower() not in ("false", "0", "off", "no")


def _get_max_warns() -> int:
    try:
        v = int(str(gvarstatus("MAX_FLOOD_IN_PMS") or "6").strip())
        return max(1, min(100, v))
    except (ValueError, TypeError):
        return 6


def _load_json_col(name: str) -> dict:
    try:
        col = sql.get_collection(name)
        return dict(col.json) if col and isinstance(col.json, dict) else {}
    except Exception:
        return {}


def _save_json_col(name: str, data: dict) -> None:
    try:
        sql.del_collection(name)
    except Exception:
        pass
    try:
        sql.add_collection(name, data, {})
    except Exception as exc:
        LOGS.warning("Failed saving %s: %s", name, exc)


def _load_pm_muted_ids() -> list[int]:
    col = _load_json_col("pm_muted_list")
    raw = col.get("ids", [])
    return [int(x) for x in raw if str(x).isdigit()]


def _save_pm_muted_ids(ids: list[int]) -> None:
    _save_json_col("pm_muted_list", {"ids": sorted(set(int(x) for x in ids))})


def _clear_user_pm_state(uid: int) -> tuple[dict, dict, int | None]:
    warns = _load_json_col("pmwarns")
    cache = _load_json_col("pmmessagecache")
    warns.pop(str(uid), None)
    old_msg_id = cache.pop(str(uid), None)
    _save_json_col("pmwarns", warns)
    _save_json_col("pmmessagecache", cache)
    return warns, cache, old_msg_id


class _SafeDict(dict):
    def __missing__(self, key):
        return "{" + key + "}"


def _render_pm_template(template: str, ctx: dict) -> str:
    try:
        return template.format_map(_SafeDict(ctx))
    except Exception:
        return template


async def do_pm_permit_action(event, chat):
    reply_to_id = await reply_id(event)
    PM_WARNS = _load_json_col("pmwarns")
    PMMESSAGE_CACHE = _load_json_col("pmmessagecache")

    me = await event.client.get_me()
    first = chat.first_name or "صديقي"
    last = chat.last_name or ""
    fullname = f"{first} {last}".strip()
    mention_html = f'<a href="tg://user?id={chat.id}">{html.escape(first)}</a>'
    username = f"@{chat.username}" if getattr(chat, "username", None) else mention_html

    my_first = (me.first_name or "المالك") if me else "المالك"
    my_last = (me.last_name or "") if me else ""
    my_fullname = f"{my_first} {my_last}".strip()
    my_mention_html = f'<a href="tg://user?id={me.id}">{html.escape(my_first)}</a>' if me else my_first
    my_username = f"@{me.username}" if (me and getattr(me, "username", None)) else my_mention_html

    max_warns = _get_max_warns()
    current = int(PM_WARNS.get(str(chat.id), 0)) + 1
    remwarns = max(0, max_warns - current)

    ctx = {
        "mention": mention_html,
        "المنشن": mention_html,
        "first": html.escape(first),
        "الاسم": html.escape(first),
        "last": html.escape(last),
        "fullname": html.escape(fullname),
        "الاسم_الكامل": html.escape(fullname),
        "username": html.escape(username),
        "اليوزر": html.escape(username),
        "userid": chat.id,
        "الايدي": chat.id,
        "my_first": html.escape(my_first),
        "my_last": html.escape(my_last),
        "my_fullname": html.escape(my_fullname),
        "my_username": html.escape(my_username),
        "my_mention": my_mention_html,
        "warns": current,
        "التحذيرات": current,
        "totalwarns": max_warns,
        "الحد": max_warns,
        "remwarns": remwarns,
        "المتبقي": remwarns,
    }

    # إذا تجاوز الحد المطلوب -> حظر تلقائي فوري
    if current > max_warns:
        old_id = PMMESSAGE_CACHE.pop(str(chat.id), None)
        if old_id:
            try:
                await event.client.delete_messages(chat.id, old_id)
            except Exception:
                pass
        PM_WARNS.pop(str(chat.id), None)
        _save_json_col("pmwarns", PM_WARNS)
        _save_json_col("pmmessagecache", PMMESSAGE_CACHE)

        custom_block = gvarstatus("pmblock")
        if custom_block:
            block_txt = _render_pm_template(custom_block, ctx)
        else:
            block_txt = (
                "<b>🚷 تم حظرك تلقائياً بواسطة نظام حماية الخاص — 777 RTHON</b>\n"
                + _qbox([
                    f"• عزيزي {mention_html}، لقد تجاوزت الحد المسموح به للرسائل (<code>{max_warns}</code> محاولات).",
                    "• تم حظرك تلقائياً لتجنب الإزعاج لحين مراجعة مالك الحساب.",
                ])
            )
        try:
            await event.client.send_message(chat.id, block_txt, parse_mode="html", reply_to=reply_to_id)
        except Exception:
            try:
                await event.reply(block_txt)
            except Exception:
                pass
        try:
            await event.client(functions.contacts.BlockRequest(chat.id))
        except Exception as exc:
            LOGS.warning("BlockRequest failed for %s: %s", chat.id, exc)

        if BOTLOG:
            try:
                await event.client.send_message(
                    BOTLOG_CHATID,
                    f"<b>🚷 #حماية_الخاص — حظر تلقائي</b>\n"
                    + _qbox([
                        f"• الشخص: {mention_html} (<code>{chat.id}</code>)",
                        f"• السبب: تجاوز حد التحذيرات (<code>{max_warns}</code> رسائل)",
                        f"• الوقت: <code>{_baghdad_date()}</code>",
                    ]),
                    parse_mode="html",
                )
            except Exception:
                pass
        return

    # بناء رسالة التحذير (مخصصة من الفارات أو الافتراضية الأنيقة)
    custom_txt = gvarstatus("pmpermit_txt")
    if custom_txt:
        rendered = _render_pm_template(custom_txt, ctx)
        has_counter = any(k in custom_txt for k in ("{warns}", "{التحذيرات}", "{totalwarns}", "{الحد}", "{remwarns}", "{المتبقي}"))
        if not has_counter:
            warn_text = (
                f"{rendered}\n\n"
                + _qbox([
                    f"⚠️ <b>التحذير:</b> <code>{current} / {max_warns}</code> (متبقي: <code>{remwarns}</code>)",
                    "• عند تجاوز الحد سيتم حظرك تلقائياً.",
                ])
            )
        else:
            warn_text = rendered
    else:
        warn_text = (
            "<b>🛡️ نظام حماية الخاص — 777 RTHON</b>\n"
            + _qbox([
                f"• هلا بيك يا {mention_html} 🌹",
                "• حالياً صاحب الحساب مشغول أو غير متواجد، اكتب موضوعك برسالة واحدة وانتظر الرد.",
                f"• ⚠️ <b>محاولاتك:</b> <code>{current} / {max_warns}</code> | متبقي: <code>{remwarns}</code>",
                "• لا تكرر الرسائل حتى لا يتم حظرك تلقائياً 🚷",
            ])
        )

    PM_WARNS[str(chat.id)] = current

    # إرسال الصورة المخصصة للحماية إن وجدت (رابط أو ملف محلي)
    pm_pic = (gvarstatus("pmpermit_pic") or "").strip()
    chosen_pic = None
    if pm_pic:
        pics = [p for p in pm_pic.split() if p.startswith(("http://", "https://")) or os.path.isfile(p)]
        if pics:
            chosen_pic = random.choice(pics)

    msg = None
    try:
        if chosen_pic:
            msg = await event.client.send_file(
                chat.id,
                chosen_pic,
                caption=warn_text,
                reply_to=reply_to_id,
                parse_mode="html",
            )
        else:
            msg = await event.client.send_message(
                chat.id,
                warn_text,
                reply_to=reply_to_id,
                parse_mode="html",
                link_preview=False,
            )
    except Exception:
        try:
            msg = await event.client.send_message(chat.id, warn_text, reply_to=reply_to_id)
        except Exception as exc:
            LOGS.warning("PM warning send failed: %s", exc)

    old_id = PMMESSAGE_CACHE.get(str(chat.id))
    if old_id:
        try:
            await event.client.delete_messages(chat.id, old_id)
        except Exception:
            pass
    if msg:
        PMMESSAGE_CACHE[str(chat.id)] = msg.id

    _save_json_col("pmwarns", PM_WARNS)
    _save_json_col("pmmessagecache", PMMESSAGE_CACHE)


# ==================== [ مراقب الرسائل الواردة والصادرة في الخاص ] ====================
@rthon_bot.rthon_cmd(incoming=True, func=lambda e: e.is_private, edited=False, forword=None)
async def on_new_private_message(event):
    # إذا كان الشخص مكتوماً في الخاص: احذف رسالته فوراً بصمت حتى لو الحماية متوقفة
    if is_muted(event.chat_id, event.chat_id):
        try:
            await event.delete()
        except Exception:
            pass
        return

    if not _is_pm_enabled():
        return

    chat = await event.get_chat()
    if not chat or getattr(chat, "bot", False) or getattr(chat, "verified", False) or chat.id == 777000:
        return
    if pmpermit_sql.is_approved(chat.id):
        return
    if chat.id in PMPERMIT_.TEMPAPPROVED:
        return

    if chat.id == DEV_ID:
        pmpermit_sql.approve(
            chat.id,
            get_display_name(chat),
            _baghdad_date(),
            getattr(chat, "username", None),
            "مطور السورس الرسمي",
        )
        _clear_user_pm_state(chat.id)
        try:
            await event.client.send_message(chat.id, "**👑 أهلاً وسهلاً بمطور السورس الرسمي — تم قبولك تلقائياً.**")
        except Exception:
            pass
        return

    await do_pm_permit_action(event, chat)


@rthon_bot.rthon_cmd(outgoing=True, func=lambda e: e.is_private, edited=False, forword=None)
async def you_dm_other(event):
    if not _is_pm_enabled():
        return
    chat = await event.get_chat()
    if not chat or getattr(chat, "bot", False) or getattr(chat, "verified", False) or getattr(chat, "is_self", False):
        return
    txt = (event.text or "").strip()
    if txt.startswith(cmdhd):
        return
    if is_muted(chat.id, chat.id):
        return
    if not pmpermit_sql.is_approved(chat.id):
        pmpermit_sql.approve(
            chat.id,
            get_display_name(chat),
            _baghdad_date(),
            getattr(chat, "username", None),
            "تم القبول تلقائياً بالرد",
        )
        _, _, old_id = _clear_user_pm_state(chat.id)
        if old_id:
            try:
                await event.client.delete_messages(chat.id, old_id)
            except Exception:
                pass


# ==================== [ أوامر تفعيل وتعطيل وضبط الحماية ] ====================
@rthon_bot.rthon_cmd(
    pattern=r"(?:(?:الحماية|الحمايه)\s+(تفعيل|تعطيل)|(تفعيل|تعطيل)\s+(?:الحماية|الحمايه|حماية الخاص|حمايه الخاص))$",
    command=("تفعيل الحماية", plugin_category),
    info={
        "header": "تفعيل أو تعطيل نظام حماية الخاص بالكامل",
        "الاستخدام": ["{tr}تفعيل الحماية", "{tr}تعطيل الحماية", "{tr}الحماية تفعيل", "{tr}الحماية تعطيل"],
    },
)
async def toggle_pmpermit(event):
    action = event.pattern_match.group(1) or event.pattern_match.group(2)
    if action == "تفعيل":
        addgvar("pmpermit", "true")
        addgvar("pmmenu", "false")
        limit = _get_max_warns()
        has_custom = "✅ مخصصة" if gvarstatus("pmpermit_txt") else "⚡ افتراضية"
        await edit_or_reply(
            event,
            "<b>🛡️ تم تفعيل حماية الخاص بنجاح</b>\n"
            + _qbox([
                f"• عدد المحاولات قبل الحظر التلقائي: <code>{limit}</code>",
                f"• رسالة الحماية: <b>{has_custom}</b>",
                "• لتغيير العدد: <code>.عدد تحذيرات الحماية 12</code>",
                "• لتخصيص الرسالة: <code>.اضف رسالة حماية النص</code>",
                "• للتعطيل: <code>.تعطيل الحماية</code>",
            ]),
            parse_mode="html",
        )
    else:
        delgvar("pmpermit")
        await edit_or_reply(
            event,
            "<b>🔓 تم تعطيل حماية الخاص بنجاح</b>\n" + _qbox(["لن يتم إرسال رسائل تحذير تلقائية للخاص الآن."]),
            parse_mode="html",
        )


@rthon_bot.rthon_cmd(
    pattern=r"(?:عدد تحذيرات الحماية|عدد تحذيرات الحمايه|عدد الحماية|عدد الحمايه|محاولات الحماية|محاولات الحمايه)(?:\s+(\d+))?$",
    command=("عدد تحذيرات الحماية", plugin_category),
    info={
        "header": "تحديد عدد محاولات الرسائل المسموحة بالخاص قبل الحظر التلقائي (مثلاً 6 أو 12 أو أي عدد)",
        "الاستخدام": "{tr}عدد تحذيرات الحماية 12",
    },
)
async def set_pm_limit_cmd(event):
    num_s = event.pattern_match.group(1)
    if not num_s and event.is_reply:
        rep = await event.get_reply_message()
        if rep and (rep.text or "").strip().isdigit():
            num_s = rep.text.strip()
    if not num_s or not num_s.isdigit():
        return await edit_or_reply(
            event,
            "<b>🔢 تحديد عدد محاولات حماية الخاص</b>\n"
            + _qbox([
                f"• العدد الحالي: <code>{_get_max_warns()}</code> محاولات",
                "• لتغييره أرسل مثلاً: <code>.عدد تحذيرات الحماية 6</code> أو <code>.عدد تحذيرات الحماية 12</code>",
                "• يمكنك اختيار أي عدد من <code>1</code> إلى <code>100</code>.",
            ]),
            parse_mode="html",
        )
    val = max(1, min(100, int(num_s)))
    addgvar("MAX_FLOOD_IN_PMS", str(val))
    await edit_or_reply(
        event,
        f"<b>✅ تم ضبط حد محاولات حماية الخاص إلى <code>{val}</code> رسائل</b>\n"
        + _qbox(["عند إرسال الشخص أكثر من هذا العدد بدون موافقتك سيتم حظره تلقائياً 🚷"]),
        parse_mode="html",
    )


@rthon_bot.rthon_cmd(
    pattern=r"(?:اضف رسالة حماية|اضف رساله حمايه|اضف رسالة الحماية|اضف رساله الحمايه)(?:\s+([\s\S]+))?$",
    command=("اضف رسالة حماية", plugin_category),
    info={
        "header": "تعيين رسالة الحماية التلقائية للخاص (مباشرة مع الأمر أو بالرد)",
        "الاستخدام": ["{tr}اضف رسالة حماية مرحباً {الاسم}، سأرد عليك قريباً", "{tr}اضف رسالة حماية (بالرد على نص)"],
    },
)
async def set_pm_msg_cmd(event):
    txt = (event.pattern_match.group(1) or "").strip()
    if not txt and event.is_reply:
        rep = await event.get_reply_message()
        txt = (rep.text or "").strip() if rep else ""
    if not txt:
        return await edit_or_reply(
            event,
            "<b>📝 طريقة تعيين رسالة حماية الخاص</b>\n"
            + _qbox([
                "• اكتب النص بعد الأمر مباشرة أو بالرد على رسالة:",
                "<code>.اضف رسالة حماية هلا بيك {الاسم}، اترك رسالتك وانتظر الرد</code>",
                "• الرموز المدعومة داخل النص: <code>{الاسم}</code> • <code>{المنشن}</code> • <code>{اليوزر}</code> • <code>{التحذيرات}</code> • <code>{الحد}</code> • <code>{المتبقي}</code>",
            ]),
            parse_mode="html",
        )
    addgvar("pmpermit_txt", txt)
    await edit_or_reply(
        event,
        "<b>✅ تم حفظ رسالة حماية الخاص بنجاح</b>\n"
        + _qbox([
            f"• الرسالة الجديدة:\n{html.escape(txt[:500])}",
            "• لحذفها والرجوع للافتراضية: <code>.حذف رسالة حماية</code>",
        ], expandable=True),
        parse_mode="html",
    )


@rthon_bot.rthon_cmd(
    pattern=r"(?:حذف رسالة حماية|حذف رساله حمايه|حذف رسالة الحماية|حذف كليشة الحماية)$",
    command=("حذف رسالة حماية", plugin_category),
)
async def del_pm_msg_cmd(event):
    delgvar("pmpermit_txt")
    await edit_or_reply(event, "<b>🗑️ تم حذف رسالة الحماية المخصصة والعودة للرسالة الافتراضية.</b>", parse_mode="html")


@rthon_bot.rthon_cmd(
    pattern=r"(?:اضف رسالة الحظر|اضف رساله الحظر)(?:\s+([\s\S]+))?$",
    command=("اضف رسالة الحظر", plugin_category),
)
async def set_pm_block_msg_cmd(event):
    txt = (event.pattern_match.group(1) or "").strip()
    if not txt and event.is_reply:
        rep = await event.get_reply_message()
        txt = (rep.text or "").strip() if rep else ""
    if not txt:
        return await edit_delete(event, "❌ اكتب رسالة الحظر التلقائي بعد الأمر أو رد على نص.")
    addgvar("pmblock", txt)
    await edit_or_reply(event, "<b>✅ تم حفظ رسالة الحظر التلقائي لحماية الخاص بنجاح.</b>", parse_mode="html")


@rthon_bot.rthon_cmd(
    pattern=r"(?:حالة الحماية|حاله الحمايه|حالة الحمايه)$",
    command=("حالة الحماية", plugin_category),
)
async def pm_status_cmd(event):
    enabled = _is_pm_enabled()
    limit = _get_max_warns()
    custom_txt = gvarstatus("pmpermit_txt")
    pm_pic = gvarstatus("pmpermit_pic")
    approved = pmpermit_sql.get_all_approved() or []
    muted_ids = _load_pm_muted_ids()
    await edit_or_reply(
        event,
        "<b>🛡️ حالة نظام حماية الخاص — 777 RTHON</b>\n"
        + _qbox([
            f"• الحالة: <b>{'🟢 مفعّلة' if enabled else '🔴 معطّلة'}</b>",
            f"• حد المحاولات قبل الحظر التلقائي: <code>{limit}</code>",
            f"• رسالة الحماية: <b>{'مخصصة ✅' if custom_txt else 'افتراضية ⚡'}</b>",
            f"• صورة الحماية: <b>{'مضافة 🖼️' if pm_pic else 'بدون صورة'}</b>",
            f"• المقبولين (المسموح لهم): <code>{len(approved)}</code>",
            f"• المكتومين في الخاص: <code>{len(muted_ids)}</code>",
            "• لعرض كل أوامر الحماية أرسل: <code>.اوامر الحماية</code>",
        ]),
        parse_mode="html",
    )


@rthon_bot.rthon_cmd(
    pattern=r"(?:اوامر الحماية|اوامر الحمايه|أوامر الحماية)$",
    command=("اوامر الحماية", plugin_category),
)
async def pm_help_cmd(event):
    await edit_or_reply(
        event,
        "<b>🛡️ قائمة أوامر حماية الخاص الكاملة — 777 RTHON</b>\n"
        + _qbox([
            "<b>⚙️ التشغيل والتخصيص:</b>",
            "• <code>.تفعيل الحماية</code> | <code>.تعطيل الحماية</code>",
            "• <code>.اضف رسالة حماية &lt;نص/بالرد&gt;</code> | <code>.حذف رسالة حماية</code>",
            "• <code>.اضف صورة الحماية</code> (بالرد على صورة)",
            "• <code>.اضف رسالة الحظر &lt;نص/بالرد&gt;</code>",
            "• <code>.عدد تحذيرات الحماية &lt;العدد&gt;</code> (مثلاً 6 أو 12 أو أي عدد)",
            "• <code>.حالة الحماية</code> — عرض الإعدادات والإحصائيات",
            "",
            "<b>👤 التحكم بالأشخاص (بالخاص مباشرة أو بالكروب بالرد/اليوزر):</b>",
            "• <code>.سماح</code> أو <code>.قبول</code> — السماح للشخص بمراسلتك",
            "• <code>.قبول مؤقت</code> — سماح مؤقت حتى إعادة التشغيل",
            "• <code>.رفض</code> | <code>.رفض الكل</code> — إلغاء السماح",
            "• <code>.كتم</code> | <code>.الغاء كتم</code> / <code>.فك كتم</code> — كتم بالخاص (يحذف رسائله تلقائياً بدون حظر)",
            "• <code>.حظر</code> / <code>.بلوك</code> | <code>.الغاء حظر</code> / <code>.الغاء بلوك</code>",
            "• <code>.المقبولين</code> | <code>.المكتومين</code>",
        ], expandable=True),
        parse_mode="html",
    )


# ==================== [ أوامر قبول / سماح / رفض / كتم / بلوك ] ====================
async def _resolve_target_user(event, secondgroup: bool = False):
    if event.is_private:
        user = await event.get_chat()
        grp_idx = 2 if secondgroup else 1
        reason = (event.pattern_match.group(grp_idx) or "").strip() if event.pattern_match.lastindex and event.pattern_match.lastindex >= grp_idx else ""
        return user, reason
    user, reason = await get_user_from_event(event, secondgroup=secondgroup)
    return user, (reason or "").strip()


@rthon_bot.rthon_cmd(
    pattern=r"(قبول|سماح)(?:\s|$)([\s\S]*)",
    command=("قبول", plugin_category),
    info={"header": "السماح لشخص بمراسلتك في الخاص (قبول/سماح)", "الاستخدام": ["{tr}قبول", "{tr}سماح"]},
)
async def approve_p_m(event):
    user, reason = await _resolve_target_user(event, secondgroup=True)
    if not user:
        return
    if getattr(user, "id", 0) == event.client.uid:
        return await edit_delete(event, "❌ لا يمكنك قبول نفسك.")
    reason = reason or "بموافقة مالك الحساب"

    _, _, old_id = _clear_user_pm_state(user.id)
    if old_id:
        try:
            await event.client.delete_messages(user.id, old_id)
        except Exception:
            pass
    if is_muted(user.id, user.id):
        unmute(user.id, user.id)
        mids = [x for x in _load_pm_muted_ids() if x != user.id]
        _save_pm_muted_ids(mids)

    pmpermit_sql.approve(
        user.id,
        get_display_name(user),
        _baghdad_date(),
        getattr(user, "username", None),
        reason,
    )
    await edit_or_reply(
        event,
        f"<b>✅ تم السماح والقبول بنجاح</b>\n"
        + _qbox([
            f"• الشخص: <a href='tg://user?id={user.id}'>{html.escape(get_display_name(user))}</a>",
            f"• الآيدي: <code>{user.id}</code>",
            f"• السبب: <code>{html.escape(reason)}</code>",
        ]),
        parse_mode="html",
    )


@rthon_bot.rthon_cmd(
    pattern=r"(?:قبول مؤقت|سماح مؤقت|t(?:emp)?a(?:pprove)?)(?:\s|$)([\s\S]*)",
    command=("قبول مؤقت", plugin_category),
)
async def temp_approve_pm(event):
    user, _ = await _resolve_target_user(event, secondgroup=False)
    if not user:
        return
    if user.id not in PMPERMIT_.TEMPAPPROVED:
        PMPERMIT_.TEMPAPPROVED.append(user.id)
    _clear_user_pm_state(user.id)
    await edit_or_reply(
        event,
        f"<b>⏳ تم قبول <a href='tg://user?id={user.id}'>{html.escape(get_display_name(user))}</a> بشكل مؤقت حتى إعادة التشغيل.</b>",
        parse_mode="html",
    )


@rthon_bot.rthon_cmd(
    pattern=r"(رف|رفض)(?:\s|$)([\s\S]*)",
    command=("رفض", plugin_category),
    info={"header": "رفض شخص وإلغاء السماح له بالخاص (أو .رفض الكل)", "الاستخدام": ["{tr}رفض", "{tr}رفض الكل"]},
)
async def disapprove_p_m(event):
    raw_arg = (event.pattern_match.group(2) or "").strip()
    if raw_arg == "الكل":
        pmpermit_sql.disapprove_all()
        PMPERMIT_.TEMPAPPROVED.clear()
        return await edit_or_reply(event, "<b>✅ تم رفض وإزالة جميع المقبولين من قائمة السماح.</b>", parse_mode="html")

    user, reason = await _resolve_target_user(event, secondgroup=True)
    if not user:
        return
    reason = reason or "تم إلغاء السماح"
    changed = False
    if pmpermit_sql.is_approved(user.id):
        pmpermit_sql.disapprove(user.id)
        changed = True
    if user.id in PMPERMIT_.TEMPAPPROVED:
        PMPERMIT_.TEMPAPPROVED.remove(user.id)
        changed = True
    _clear_user_pm_state(user.id)

    if changed:
        await edit_or_reply(
            event,
            f"<b>⚠️ تم رفض وإلغاء السماح بنجاح</b>\n"
            + _qbox([
                f"• الشخص: <a href='tg://user?id={user.id}'>{html.escape(get_display_name(user))}</a>",
                f"• السبب: <code>{html.escape(reason)}</code>",
            ]),
            parse_mode="html",
        )
    else:
        await edit_delete(event, f"ℹ️ المستخدم `{get_display_name(user)}` ليس في قائمة المقبولين أصلاً.")


@rthon_bot.rthon_cmd(
    pattern=r"(?:بلوك|حظر الخاص)(?:\s|$)([\s\S]*)",
    command=("بلوك", plugin_category),
    info={"header": "حظر الشخص في الخاص وحذف تحذيراته", "الاستخدام": "{tr}بلوك [السبب]"},
)
async def block_p_m(event):
    user, reason = await _resolve_target_user(event, secondgroup=False)
    if not user:
        return
    if user.id == event.client.uid:
        return await edit_delete(event, "❌ لا يمكنك حظر نفسك.")
    if user.id == DEV_ID:
        return await edit_delete(event, "❌ لا يمكن حظر مطور السورس.")
    reason = reason or "إزعاج"
    _, _, old_id = _clear_user_pm_state(user.id)
    if old_id:
        try:
            await event.client.delete_messages(user.id, old_id)
        except Exception:
            pass
    if pmpermit_sql.is_approved(user.id):
        pmpermit_sql.disapprove(user.id)
    if user.id in PMPERMIT_.TEMPAPPROVED:
        PMPERMIT_.TEMPAPPROVED.remove(user.id)

    await event.client(functions.contacts.BlockRequest(user.id))
    await edit_or_reply(
        event,
        f"<b>🚷 تم حظر المستخدم بنجاح</b>\n"
        + _qbox([
            f"• الشخص: <a href='tg://user?id={user.id}'>{html.escape(get_display_name(user))}</a> (<code>{user.id}</code>)",
            f"• السبب: <code>{html.escape(reason)}</code>",
        ]),
        parse_mode="html",
    )


@rthon_bot.rthon_cmd(
    pattern=r"(?:الغاء بلوك|إلغاء بلوك|فك بلوك|الغاء حظر الخاص|فك حظر الخاص)(?:\s|$)([\s\S]*)",
    command=("الغاء بلوك", plugin_category),
)
async def unblock_pm(event):
    user, _ = await _resolve_target_user(event, secondgroup=False)
    if not user:
        return
    await event.client(functions.contacts.UnblockRequest(user.id))
    await edit_or_reply(
        event,
        f"<b>✅ تم إلغاء الحظر عن <a href='tg://user?id={user.id}'>{html.escape(get_display_name(user))}</a> بنجاح.</b>",
        parse_mode="html",
    )


@rthon_bot.rthon_cmd(
    pattern=r"كتم الخاص(?:\s|$)([\s\S]*)",
    command=("كتم الخاص", plugin_category),
    info={"header": "كتم شخص في الخاص (حذف جميع رسائله تلقائياً بدون حظره)", "الاستخدام": "{tr}كتم الخاص"},
)
async def pm_mute_cmd(event):
    user, _ = await _resolve_target_user(event, secondgroup=False)
    if not user:
        return
    if user.id == event.client.uid or user.id == DEV_ID:
        return await edit_delete(event, "❌ لا يمكن كتم هذا الحساب.")
    if not is_muted(user.id, user.id):
        mute(user.id, user.id)
    mids = _load_pm_muted_ids()
    if user.id not in mids:
        mids.append(user.id)
        _save_pm_muted_ids(mids)
    await edit_or_reply(
        event,
        f"<b>🔇 تم كتم <a href='tg://user?id={user.id}'>{html.escape(get_display_name(user))}</a> في الخاص</b>\n"
        + _qbox(["سيتم حذف أي رسالة يرسلها لك تلقائياً بصمت دون حظره."]),
        parse_mode="html",
    )


@rthon_bot.rthon_cmd(
    pattern=r"(?:الغاء كتم الخاص|فك كتم الخاص)(?:\s|$)([\s\S]*)",
    command=("فك كتم الخاص", plugin_category),
)
async def pm_unmute_cmd(event):
    user, _ = await _resolve_target_user(event, secondgroup=False)
    if not user:
        return
    if is_muted(user.id, user.id):
        unmute(user.id, user.id)
    mids = [x for x in _load_pm_muted_ids() if x != user.id]
    _save_pm_muted_ids(mids)
    await edit_or_reply(
        event,
        f"<b>🔊 تم فك كتم <a href='tg://user?id={user.id}'>{html.escape(get_display_name(user))}</a> في الخاص بنجاح.</b>",
        parse_mode="html",
    )


@rthon_bot.rthon_cmd(pattern=r"(?:المقبولين|المسموحين)$", command=("المقبولين", plugin_category))
async def list_approved_pms(event):
    approved_users = pmpermit_sql.get_all_approved() or []
    if not approved_users:
        return await edit_or_reply(event, "ℹ️ <b>لا يوجد أشخاص في قائمة المقبولين بعد.</b>", parse_mode="html")
    lines = []
    for idx, u in enumerate(approved_users[:40], 1):
        uname = f"@{u.username}" if u.username else "بدون يوزر"
        lines.append(f"{idx}. <a href='tg://user?id={u.user_id}'>{html.escape(u.first_name or 'مستخدم')}</a> (<code>{u.user_id}</code>) | {html.escape(uname)}")
    await edit_or_reply(
        event,
        f"<b>✅ قائمة المقبولين في الخاص ({len(approved_users)})</b>\n" + _qbox(lines, expandable=True),
        parse_mode="html",
    )


@rthon_bot.rthon_cmd(pattern=r"المكتومين$", command=("المكتومين", plugin_category))
async def list_muted_pms(event):
    mids = _load_pm_muted_ids()
    if not mids:
        return await edit_or_reply(event, "ℹ️ <b>لا يوجد أشخاص مكتومين في الخاص حالياً.</b>", parse_mode="html")
    lines = [f"• 🔇 <a href='tg://user?id={uid}'>مستخدم</a> — <code>{uid}</code>" for uid in mids]
    await edit_or_reply(
        event,
        f"<b>🔇 قائمة المكتومين في الخاص ({len(mids)})</b>\n" + _qbox(lines, expandable=True),
        parse_mode="html",
    )
