# -*- coding: utf-8 -*-
"""
777 RTHON — Smart Group Welcome System (الترحيب.py)
يدعم: .تفعيل الترحيب / .تعطيل الترحيب / .اضف ترحيب / .ترحيب / .عرض الترحيب / .حذف الترحيب
"""

from __future__ import annotations

import html

from telethon import events
from telethon.utils import get_display_name

from rthon import rthon_bot
from rthon.core.logger import logging

from ..core.managers import edit_delete, edit_or_reply
from ..sql_helper.globals import addgvar, delgvar, gvarstatus
from ..sql_helper.welcome_sql import (
    add_welcome_setting,
    get_current_welcome_settings,
    rm_welcome_setting,
    update_previous_welcome,
)
from . import BOTLOG_CHATID

plugin_category = "الخدمات"
LOGS = logging.getLogger(__name__)

DEFAULT_WELCOME_MSG = (
    "<b>🌹 يا هلا ومرحباً بيك يا {المنشن}</b>\n"
    "<blockquote>"
    "• نورت مجموعة: <b>{الكروب}</b> ✨\n"
    "• المعرف: <code>{اليوزر}</code> | الآيدي: <code>{الايدي}</code>\n"
    "• رقمك بين الأعضاء: <code>{العدد}</code>\n"
    "• نتمنى لك أوقاتاً سعيدة وممتعة ويانا 🤍"
    "</blockquote>"
)


class _SafeFmt(dict):
    def __missing__(self, key):
        return "{" + key + "}"


@rthon_bot.on(events.ChatAction)
async def on_member_join_welcome(event):
    if not (event.user_joined or event.user_added):
        return
    cws = get_current_welcome_settings(event.chat_id)
    if not cws:
        return
    a_user = await event.get_user()
    if not a_user or getattr(a_user, "bot", False):
        return

    if gvarstatus("clean_welcome") is None and cws.previous_welcome:
        try:
            await event.client.delete_messages(event.chat_id, int(cws.previous_welcome))
        except Exception:
            pass

    chat = await event.get_chat()
    me = await event.client.get_me()
    title = get_display_name(chat) or "المجموعة"
    count = "—"
    try:
        parts = await event.client.get_participants(chat, limit=0)
        count = parts.total
    except Exception:
        pass

    first = a_user.first_name or "عضو جديد"
    last = a_user.last_name or ""
    fullname = f"{first} {last}".strip()
    mention_html = f'<a href="tg://user?id={a_user.id}">{html.escape(first)}</a>'
    username = f"@{a_user.username}" if getattr(a_user, "username", None) else "بدون يوزر"

    my_first = (me.first_name or "") if me else ""
    my_last = (me.last_name or "") if me else ""
    my_fullname = f"{my_first} {my_last}".strip()
    my_mention = f'<a href="tg://user?id={me.id}">{html.escape(my_first)}</a>' if me else ""
    my_username = f"@{me.username}" if (me and getattr(me, "username", None)) else my_mention

    file_media = None
    template = DEFAULT_WELCOME_MSG
    link_preview = False
    if cws.f_mesg_id and BOTLOG_CHATID:
        try:
            msg_o = await event.client.get_messages(entity=BOTLOG_CHATID, ids=int(cws.f_mesg_id))
            if msg_o:
                file_media = msg_o.media
                template = msg_o.message or DEFAULT_WELCOME_MSG
                link_preview = True
        except Exception:
            pass
    elif cws.reply:
        template = cws.reply

    ctx = {
        "mention": mention_html,
        "المنشن": mention_html,
        "title": html.escape(title),
        "الكروب": html.escape(title),
        "count": count,
        "العدد": count,
        "first": html.escape(first),
        "الاسم": html.escape(first),
        "last": html.escape(last),
        "fullname": html.escape(fullname),
        "userid": a_user.id,
        "الايدي": a_user.id,
        "username": html.escape(username),
        "اليوزر": html.escape(username),
        "my_first": html.escape(my_first),
        "my_fullname": html.escape(my_fullname),
        "my_last": html.escape(my_last),
        "my_username": html.escape(my_username),
        "my_mention": my_mention,
    }
    text = template.format_map(_SafeFmt(ctx))
    try:
        sent = await event.reply(text, file=file_media, parse_mode="html", link_preview=link_preview)
        update_previous_welcome(event.chat_id, sent.id)
    except Exception as exc:
        LOGS.warning("Welcome send failed: %s", exc)


@rthon_bot.rthon_cmd(
    pattern=r"تفعيل الترحيب$",
    command=("تفعيل الترحيب", plugin_category),
    info={"header": "تفعيل الترحيب التلقائي للأعضاء الجدد في المجموعة فوراً", "الاستخدام": "{tr}تفعيل الترحيب"},
)
async def enable_welcome_cmd(event):
    if event.is_private:
        return await edit_delete(event, "❌ أمر الترحيب يعمل داخل المجموعات فقط.")
    cws = get_current_welcome_settings(event.chat_id)
    if cws:
        return await edit_or_reply(event, "✅ <b>الترحيب مفعّل بالفعل في هذه المجموعة.</b>", parse_mode="html")
    add_welcome_setting(event.chat_id, 0, DEFAULT_WELCOME_MSG, None)
    await edit_or_reply(
        event,
        "<b>✅ تم تفعيل الترحيب التلقائي في هذه المجموعة بنجاح</b>\n"
        "<blockquote>• كل عضو جديد ينضم للمجموعة سيتم الترحيب به تلقائياً 🌹\n"
        "• لتخصيص نص الترحيب: <code>.اضف ترحيب هلا بيك {المنشن} نورت {الكروب}</code>\n"
        "• لتعطيله: <code>.تعطيل الترحيب</code></blockquote>",
        parse_mode="html",
    )


@rthon_bot.rthon_cmd(
    pattern=r"(?:تعطيل الترحيب|حذف الترحيب)$",
    command=("تعطيل الترحيب", plugin_category),
    info={"header": "تعطيل وحذف الترحيب في المجموعة الحالية", "الاستخدام": "{tr}تعطيل الترحيب"},
)
async def disable_welcome_cmd(event):
    if rm_welcome_setting(event.chat_id):
        await edit_or_reply(event, "<b>⏹️ تم تعطيل وحذف الترحيب في هذه المجموعة بنجاح.</b>", parse_mode="html")
    else:
        await edit_or_reply(event, "ℹ️ <b>لا يوجد ترحيب مفعّل في هذه المجموعة حالياً.</b>", parse_mode="html")


@rthon_bot.rthon_cmd(
    pattern=r"(?:اضف ترحيب|ترحيب)(?:\s|$)([\s\S]*)",
    command=("ترحيب", plugin_category),
    info={
        "header": "حفظ رسالة ترحيب مخصصة للأعضاء الجدد (نص أو ميديا بالرد)",
        "الاستخدام": ["{tr}اضف ترحيب يا هلا {المنشن} نورت {الكروب}", "{tr}ترحيب (بالرد على رسالة/صورة)"],
    },
)
async def save_welcome_cmd(event):
    if event.is_private:
        return await edit_delete(event, "❌ أمر الترحيب يعمل داخل المجموعات فقط.")
    string = (event.pattern_match.group(1) or "").strip()
    msg = await event.get_reply_message()
    msg_id = None

    if msg and msg.media and not string:
        if BOTLOG_CHATID and BOTLOG_CHATID != "me":
            try:
                msg_o = await event.client.forward_messages(
                    entity=BOTLOG_CHATID, messages=msg, from_peer=event.chat_id, silent=True
                )
                msg_id = msg_o.id
            except Exception:
                return await edit_or_reply(event, "❌ تعذر حفظ ميديا الترحيب في مجموعة السجل.")
        else:
            string = msg.text or DEFAULT_WELCOME_MSG
    elif msg and not string:
        string = (msg.text or "").strip()

    if not string and not msg_id:
        string = DEFAULT_WELCOME_MSG

    add_welcome_setting(event.chat_id, 0, string, msg_id)
    await edit_or_reply(
        event,
        "<b>✅ تم حفظ وتفعيل رسالة الترحيب في هذه المجموعة بنجاح</b>\n"
        "<blockquote>• الرموز المدعومة: <code>{المنشن}</code> • <code>{الاسم}</code> • <code>{اليوزر}</code> • <code>{الايدي}</code> • <code>{الكروب}</code> • <code>{العدد}</code>\n"
        "• لعرض الترحيب الحالي: <code>.عرض الترحيب</code></blockquote>",
        parse_mode="html",
    )


@rthon_bot.rthon_cmd(
    pattern=r"(?:عرض الترحيب|الترحيبات)$",
    command=("عرض الترحيب", plugin_category),
)
async def show_welcome_cmd(event):
    cws = get_current_welcome_settings(event.chat_id)
    if not cws:
        return await edit_or_reply(event, "ℹ️ <b>لا يوجد ترحيب مفعّل في هذه المجموعة. أرسل <code>.تفعيل الترحيب</code>.</b>", parse_mode="html")
    if cws.f_mesg_id and BOTLOG_CHATID:
        try:
            msg_o = await event.client.get_messages(entity=BOTLOG_CHATID, ids=int(cws.f_mesg_id))
            await edit_or_reply(event, "<b>📋 رسالة الترحيب الحالية في المجموعة:</b>", parse_mode="html")
            return await event.reply(msg_o.message or "", file=msg_o.media)
        except Exception:
            pass
    await edit_or_reply(
        event,
        f"<b>📋 رسالة الترحيب الحالية في المجموعة:</b>\n<blockquote expandable>{html.escape(cws.reply or DEFAULT_WELCOME_MSG)}</blockquote>",
        parse_mode="html",
    )


@rthon_bot.rthon_cmd(pattern=r"(?:cleanwelcome\s+(on|off)|تنظيف الترحيب\s+(تفعيل|تعطيل))$", command=("cleanwelcome", plugin_category))
async def clean_welcome_toggle(event):
    choice = event.pattern_match.group(1) or event.pattern_match.group(2)
    if choice in ("on", "تفعيل"):
        delgvar("clean_welcome")
        await edit_delete(event, "✅ تم تفعيل حذف رسالة الترحيب القديمة عند انضمام عضو جديد.")
    else:
        addgvar("clean_welcome", "false")
        await edit_delete(event, "⏹️ تم تعطيل حذف رسائل الترحيب السابقة.")
