# -*- coding: utf-8 -*-
"""
777 RTHON — Smart Expansion & Interactive Pack (حزمة_التطوير_777.py)
يضيف:
1) أمر الآيدي التفاعلي للآخرين عند الرد عليك بـ "ايدي/آيدي" (مع خيار تفعيله للكروب كامل)
2) الردود التلقائية الذكية بالكلمات المفتاحية
3) كاشف حذف الرسائل وكاشف التعديل في الخاص والمجموعات
4) نشاط الكروب (أكثر 10 أعضاء تفاعلاً) + بحث رسائل + فحص البوتات + نسخ المحادثة + صانع تصويت
5) أوامر ممتعة وخدمية: كتابة متحركة، تأثير قلوب، ساعة حية، قرعة، سؤال جماعي، ترجم عربي/انكليزي، توقيت دولي، حساب نسبة
Developer: @QQCQQC (5773122107) | Channel: @TRalls
"""

from __future__ import annotations

import asyncio
import collections
import html
import io
import json
import random
import re
import time
import urllib.parse
from datetime import datetime, timedelta, timezone

import aiohttp
from telethon import events
from telethon.errors import MessageNotModifiedError
from telethon.tl.functions.users import GetFullUserRequest
from telethon.tl.types import InputMediaPoll, Poll, PollAnswer, TextWithEntities, User

from rthon import rthon_bot
from rthon.core.logger import logging

from ..core.managers import edit_delete, edit_or_reply
from ..sql_helper.globals import addgvar, delgvar, gvarstatus
from . import BOTLOG, BOTLOG_CHATID

plugin_category = "التطوير الذكي"
LOGS = logging.getLogger(__name__)

# كاش خفيف بالذاكرة لكاشف الحذف والتعديل (آخر 350 رسالة فقط لحفظ الرام)
_MSG_CACHE: collections.OrderedDict[tuple[int, int], dict] = collections.OrderedDict()
_MAX_CACHE = 350


def _qbox(lines: list[str], expandable: bool = False) -> str:
    tag = "<blockquote expandable>" if expandable else "<blockquote>"
    return f"{tag}" + "\n".join(lines) + "</blockquote>"


def _baghdad_now() -> datetime:
    return datetime.now(timezone(timedelta(hours=3)))


def _is_flag_on(key: str, default: bool = False) -> bool:
    v = gvarstatus(key)
    if v is None:
        return default
    return str(v).strip().lower() in ("1", "true", "on", "yes")


def _load_json_gvar(key: str) -> dict:
    raw = gvarstatus(key)
    if not raw:
        return {}
    try:
        data = json.loads(raw)
        return data if isinstance(data, dict) else {}
    except Exception:
        return {}


def _save_json_gvar(key: str, data: dict) -> None:
    addgvar(key, json.dumps(data, ensure_ascii=False))


# ==================== [ 1. أمر الآيدي التفاعلي للآخرين بالرد عليك ] ====================
async def _build_public_id_card(client, user: User) -> str:
    name = " ".join(filter(None, [user.first_name or "", user.last_name or ""])).strip() or "مستخدم"
    uname = f"@{user.username}" if getattr(user, "username", None) else "لا يوجد"
    dc = getattr(getattr(user, "photo", None), "dc_id", "غير معروف")
    prem = "مشترك ⭐" if getattr(user, "premium", False) else "عادي"
    bio = "لا توجد نبذة"
    photo_count = 0
    try:
        full = (await client(GetFullUserRequest(user.id))).full_user
        if getattr(full, "about", None):
            bio = full.about[:90]
    except Exception:
        pass
    try:
        photos = await client.get_profile_photos(user.id, limit=1)
        photo_count = photos.total
    except Exception:
        pass

    return (
        "<b>🪪 بطاقة الآيدي — 777 RTHON</b>\n"
        + _qbox([
            f"• الاسم: <b>{html.escape(name)}</b>",
            f"• الآيدي: <code>{user.id}</code>",
            f"• اليوزر: <code>{html.escape(uname)}</code>",
            f"• النبذة: <i>{html.escape(bio)}</i>",
            f"• عدد الصور: <code>{photo_count}</code> | الداتا سنتر: <code>DC{dc}</code>",
            f"• نوع الحساب: <b>{prem}</b>",
        ])
    )


@rthon_bot.on(events.NewMessage(incoming=True))
async def interactive_id_and_autoreply_watcher(event):
    # تخزين الرسالة بكاش الحذف والتعديل
    try:
        if _is_flag_on("ANTI_DELETE_ON", False) or _is_flag_on("ANTI_EDIT_ON", False):
            txt_c = (event.raw_text or "").strip()
            if txt_c:
                sender = await event.get_sender()
                sname = " ".join(filter(None, [getattr(sender, "first_name", ""), getattr(sender, "last_name", "")])).strip() or "مستخدم"
                key = (int(event.chat_id or 0), int(event.id))
                _MSG_CACHE[key] = {
                    "sender_id": getattr(sender, "id", 0),
                    "sender_name": sname,
                    "text": txt_c[:800],
                    "is_private": event.is_private,
                    "time": _baghdad_now().strftime("%I:%M %p"),
                }
                while len(_MSG_CACHE) > _MAX_CACHE:
                    _MSG_CACHE.popitem(last=False)
    except Exception:
        pass

    txt = (event.raw_text or "").strip()
    if not txt:
        return

    # 1) تفاعل آيدي للآخرين عند الرد عليك بكلمة (ايدي / آيدي / أيدي / ايديي) أو بالكروب إن كان مفعلاً
    if txt in ("ايدي", "آيدي", "أيدي", "ايديي", "معلوماتي", "id", "ID"):
        trigger = False
        if _is_flag_on("REPLY_ID_PUBLIC", True) and event.is_reply:
            try:
                rep = await event.get_reply_message()
                me_id = getattr(event.client, "uid", None)
                if me_id is None:
                    me_obj = await event.client.get_me()
                    me_id = me_obj.id
                if rep and rep.sender_id == me_id:
                    trigger = True
            except Exception:
                pass
        if not trigger and not event.is_private:
            group_ids = _load_json_gvar("GROUP_ID_CHATS")
            if str(event.chat_id) in group_ids:
                trigger = True

        if trigger:
            try:
                sender = await event.get_sender()
                if isinstance(sender, User) and not getattr(sender, "bot", False):
                    card = await _build_public_id_card(event.client, sender)
                    await event.reply(card, parse_mode="html")
            except Exception as exc:
                LOGS.warning("Public ID reply failed: %s", exc)
            return

    # 2) الردود التلقائية الذكية بالكلمات المفتاحية
    try:
        replies_map = _load_json_gvar("SMART_AUTOREPLIES")
        chat_replies = replies_map.get(str(event.chat_id), {})
        if txt in chat_replies:
            await event.reply(chat_replies[txt])
    except Exception:
        pass


@rthon_bot.rthon_cmd(pattern=r"(تفعيل|تعطيل)\s+ايدي الرد$", command=("تفعيل ايدي الرد", plugin_category))
async def toggle_reply_id_cmd(event):
    act = event.pattern_match.group(1)
    if act == "تفعيل":
        addgvar("REPLY_ID_PUBLIC", "true")
        await edit_or_reply(
            event,
            "<b>✅ تم تفعيل آيدي الرد التفاعلي</b>\n"
            + _qbox(["أي شخص يسوي رد على رسالتك ويكتب <code>ايدي</code> أو <code>آيدي</code> تطلع له بطاقة الآيدي الخاصة بيه فوراً 🪪"]),
            parse_mode="html",
        )
    else:
        addgvar("REPLY_ID_PUBLIC", "false")
        await edit_or_reply(event, "<b>⏹️ تم تعطيل آيدي الرد التفاعلي.</b>", parse_mode="html")


@rthon_bot.rthon_cmd(pattern=r"(تفعيل|تعطيل)\s+ايدي الكروب$", command=("تفعيل ايدي الكروب", plugin_category))
async def toggle_group_id_cmd(event):
    if event.is_private:
        return await edit_delete(event, "❌ هذا الأمر يعمل داخل المجموعات فقط.")
    act = event.pattern_match.group(1)
    chats = _load_json_gvar("GROUP_ID_CHATS")
    if act == "تفعيل":
        chats[str(event.chat_id)] = True
        _save_json_gvar("GROUP_ID_CHATS", chats)
        await edit_or_reply(
            event,
            "<b>✅ تم تفعيل الآيدي للجميع في هذه المجموعة</b>\n"
            + _qbox(["أي عضو يكتب <code>ايدي</code> أو <code>آيدي</code> بالكروب ستصله بطاقة الآيدي الخاصة بيه فوراً."]),
            parse_mode="html",
        )
    else:
        chats.pop(str(event.chat_id), None)
        _save_json_gvar("GROUP_ID_CHATS", chats)
        await edit_or_reply(event, "<b>⏹️ تم تعطيل الآيدي العام في هذه المجموعة.</b>", parse_mode="html")


# ==================== [ 2. كاشف حذف وتعديل الرسائل ] ====================
@rthon_bot.on(events.MessageDeleted)
async def on_deleted_spy(event):
    if not _is_flag_on("ANTI_DELETE_ON", False):
        return
    cid = int(event.chat_id or 0)
    target_dest = BOTLOG_CHATID if (BOTLOG and BOTLOG_CHATID) else "me"
    for mid in event.deleted_ids:
        item = _MSG_CACHE.pop((cid, int(mid)), None)
        if not item:
            continue
        scope = "الخاص" if item["is_private"] else f"مجموعة ({cid})"
        try:
            await rthon_bot.send_message(
                target_dest,
                "<b>🕵️ كاشف المحذوفات — رسالة تم حذفها</b>\n"
                + _qbox([
                    f"• المرسل: <a href='tg://user?id={item['sender_id']}'>{html.escape(item['sender_name'])}</a> (<code>{item['sender_id']}</code>)",
                    f"• المكان: <b>{scope}</b> | الوقت: <code>{item['time']}</code>",
                    f"• النص المحذوف:\n<code>{html.escape(item['text'])}</code>",
                ], expandable=True),
                parse_mode="html",
            )
        except Exception:
            pass


@rthon_bot.on(events.MessageEdited(incoming=True))
async def on_edited_spy(event):
    if not _is_flag_on("ANTI_EDIT_ON", False) or not event.is_private:
        return
    key = (int(event.chat_id or 0), int(event.id))
    old = _MSG_CACHE.get(key)
    new_txt = (event.raw_text or "").strip()
    if not old or not new_txt or old["text"] == new_txt:
        return
    old_txt = old["text"]
    old["text"] = new_txt[:800]
    target_dest = BOTLOG_CHATID if (BOTLOG and BOTLOG_CHATID) else "me"
    try:
        await rthon_bot.send_message(
            target_dest,
            "<b>✏️ كاشف التعديل — رسالة تم تعديلها بالخاص</b>\n"
            + _qbox([
                f"• المرسل: <a href='tg://user?id={old['sender_id']}'>{html.escape(old['sender_name'])}</a>",
                f"• قبل التعديل: <code>{html.escape(old_txt[:350])}</code>",
                f"• بعد التعديل: <code>{html.escape(new_txt[:350])}</code>",
            ], expandable=True),
            parse_mode="html",
        )
    except Exception:
        pass


@rthon_bot.rthon_cmd(pattern=r"(تفعيل|تعطيل)\s+كاشف الحذف$", command=("تفعيل كاشف الحذف", plugin_category))
async def toggle_antidelete_cmd(event):
    act = event.pattern_match.group(1)
    addgvar("ANTI_DELETE_ON", "true" if act == "تفعيل" else "false")
    if act == "تفعيل":
        await edit_or_reply(event, "<b>🕵️ تم تفعيل كاشف المحذوفات بنجاح — أي رسالة تُحذف ستصلك نسخة منها بالمحفوظات.</b>", parse_mode="html")
    else:
        await edit_or_reply(event, "<b>⏹️ تم تعطيل كاشف المحذوفات.</b>", parse_mode="html")


@rthon_bot.rthon_cmd(pattern=r"(تفعيل|تعطيل)\s+كاشف التعديل$", command=("تفعيل كاشف التعديل", plugin_category))
async def toggle_antiedit_cmd(event):
    act = event.pattern_match.group(1)
    addgvar("ANTI_EDIT_ON", "true" if act == "تفعيل" else "false")
    if act == "تفعيل":
        await edit_or_reply(event, "<b>✏️ تم تفعيل كاشف التعديل في الخاص بنجاح.</b>", parse_mode="html")
    else:
        await edit_or_reply(event, "<b>⏹️ تم تعطيل كاشف التعديل.</b>", parse_mode="html")


# ==================== [ 3. الردود التلقائية الذكية ] ====================
@rthon_bot.rthon_cmd(pattern=r"اضف رد تلقائي\s+([\s\S]+)$", command=("اضف رد تلقائي", plugin_category))
async def add_smart_reply_cmd(event):
    raw = event.pattern_match.group(1).strip()
    if "|" not in raw:
        return await edit_delete(event, "❌ الصيغة الصحيحة: `.اضف رد تلقائي السلام عليكم | وعليكم السلام يا غالي`")
    kw, ans = [x.strip() for x in raw.split("|", 1)]
    if not kw or not ans:
        return await edit_delete(event, "❌ تأكد من كتابة الكلمة والرد بينهما علامة `|`.")
    data = _load_json_gvar("SMART_AUTOREPLIES")
    cid = str(event.chat_id)
    data.setdefault(cid, {})[kw] = ans
    _save_json_gvar("SMART_AUTOREPLIES", data)
    await edit_or_reply(
        event,
        "<b>✅ تم حفظ الرد التلقائي في هذه الدردشة</b>\n"
        + _qbox([f"• الكلمة: <code>{html.escape(kw)}</code>", f"• الرد: <code>{html.escape(ans)}</code>"]),
        parse_mode="html",
    )


@rthon_bot.rthon_cmd(pattern=r"حذف رد تلقائي\s+([\s\S]+)$", command=("حذف رد تلقائي", plugin_category))
async def del_smart_reply_cmd(event):
    kw = event.pattern_match.group(1).strip()
    data = _load_json_gvar("SMART_AUTOREPLIES")
    cid = str(event.chat_id)
    if cid in data and kw in data[cid]:
        del data[cid][kw]
        _save_json_gvar("SMART_AUTOREPLIES", data)
        return await edit_or_reply(event, f"<b>🗑️ تم حذف الرد التلقائي للكلمة:</b> <code>{html.escape(kw)}</code>", parse_mode="html")
    await edit_delete(event, f"❌ لا يوجد رد تلقائي مسجل للكلمة `{kw}` هنا.")


@rthon_bot.rthon_cmd(pattern=r"الردود التلقائية$", command=("الردود التلقائية", plugin_category))
async def list_smart_replies_cmd(event):
    data = _load_json_gvar("SMART_AUTOREPLIES").get(str(event.chat_id), {})
    if not data:
        return await edit_or_reply(event, "ℹ️ <b>لا توجد ردود تلقائية مضافة في هذه الدردشة.</b>", parse_mode="html")
    lines = [f"• <code>{html.escape(k)}</code> ➪ {html.escape(v[:60])}" for k, v in data.items()]
    await edit_or_reply(event, f"<b>💬 الردود التلقائية هنا ({len(data)})</b>\n" + _qbox(lines, expandable=True), parse_mode="html")


# ==================== [ 4. أوامر متقدمة للمجموعات ] ====================
@rthon_bot.rthon_cmd(pattern=r"نشاط الكروب$", command=("نشاط الكروب", plugin_category))
async def group_activity_cmd(event):
    if event.is_private:
        return await edit_delete(event, "❌ هذا الأمر يعمل داخل المجموعات فقط.")
    wait = await edit_or_reply(event, "📊 <b>جاري تحليل نشاط آخر 250 رسالة في المجموعة...</b>", parse_mode="html")
    counts: dict[int, int] = {}
    names: dict[int, str] = {}
    async for m in event.client.iter_messages(event.chat_id, limit=250):
        if not m.sender_id:
            continue
        counts[m.sender_id] = counts.get(m.sender_id, 0) + 1
        if m.sender_id not in names:
            s = await m.get_sender()
            names[m.sender_id] = (getattr(s, "first_name", None) or "عضو")[:20]

    top = sorted(counts.items(), key=lambda x: x[1], reverse=True)[:10]
    if not top:
        return await wait.edit("ℹ️ لا توجد رسائل كافية للتحليل.")
    medals = ["🥇", "🥈", "🥉"] + ["🔹"] * 7
    lines = [
        f"{medals[i]} <a href='tg://user?id={uid}'>{html.escape(names.get(uid, 'عضو'))}</a> — <code>{cnt}</code> رسالة"
        for i, (uid, cnt) in enumerate(top)
    ]
    await wait.edit("<b>🔥 أكثر 10 أعضاء تفاعلاً في المجموعة</b>\n" + _qbox(lines, expandable=True), parse_mode="html")


@rthon_bot.rthon_cmd(pattern=r"بحث رسائل\s+([\s\S]+)$", command=("بحث رسائل", plugin_category))
async def search_msgs_cmd(event):
    q = event.pattern_match.group(1).strip()
    wait = await edit_or_reply(event, f"🔎 <b>جاري البحث عن:</b> <code>{html.escape(q)}</code> ...", parse_mode="html")
    chat = await event.get_chat()
    uname = getattr(chat, "username", None)
    cid_clean = str(event.chat_id).replace("-100", "").lstrip("-")
    lines = []
    async for m in event.client.iter_messages(event.chat_id, search=q, limit=10):
        snippet = html.escape((m.raw_text or "").replace("\n", " ")[:45])
        if uname:
            link = f"https://t.me/{uname}/{m.id}"
            lines.append(f'• <a href="{link}">رسالة #{m.id}</a>: {snippet}')
        elif not event.is_private:
            link = f"https://t.me/c/{cid_clean}/{m.id}"
            lines.append(f'• <a href="{link}">رسالة #{m.id}</a>: {snippet}')
        else:
            lines.append(f"• <code>#{m.id}</code>: {snippet}")
    if not lines:
        return await wait.edit(f"❌ <b>لم يتم العثور على رسائل تحتوي:</b> <code>{html.escape(q)}</code>", parse_mode="html")
    await wait.edit(f"<b>🔎 نتائج البحث عن «{html.escape(q)}»</b>\n" + _qbox(lines, expandable=True), parse_mode="html")


@rthon_bot.rthon_cmd(pattern=r"فحص البوتات$", command=("فحص البوتات", plugin_category))
async def list_bots_cmd(event):
    if event.is_private:
        return await edit_delete(event, "❌ هذا الأمر يعمل داخل المجموعات فقط.")
    bots = []
    async for u in event.client.iter_participants(event.chat_id):
        if getattr(u, "bot", False):
            uname = f"@{u.username}" if u.username else "بدون يوزر"
            bots.append(f"• 🤖 <b>{html.escape((u.first_name or 'Bot')[:22])}</b> | <code>{html.escape(uname)}</code> (<code>{u.id}</code>)")
    if not bots:
        return await edit_or_reply(event, "✅ <b>لا توجد بوتات في هذه المجموعة.</b>", parse_mode="html")
    await edit_or_reply(event, f"<b>🤖 البوتات الموجودة بالمجموعة ({len(bots)})</b>\n" + _qbox(bots, expandable=True), parse_mode="html")


@rthon_bot.rthon_cmd(pattern=r"نسخ المحادثة(?:\s+(\d+))?$", command=("نسخ المحادثة", plugin_category))
async def export_chat_cmd(event):
    cnt = max(5, min(200, int(event.pattern_match.group(1) or "50")))
    wait = await edit_or_reply(event, f"📥 <b>جاري أرشفة آخر {cnt} رسالة إلى ملف نصي...</b>", parse_mode="html")
    rows = []
    async for m in event.client.iter_messages(event.chat_id, limit=cnt):
        if not m.raw_text:
            continue
        s = await m.get_sender()
        sname = getattr(s, "first_name", None) or getattr(s, "title", None) or str(m.sender_id)
        dt = m.date.strftime("%Y-%m-%d %H:%M") if m.date else ""
        rows.append(f"[{dt}] {sname}: {m.raw_text}")
    rows.reverse()
    bio = io.BytesIO("\n".join(rows).encode("utf-8"))
    bio.name = f"chat_archive_{abs(event.chat_id)}.txt"
    await event.client.send_file("me", bio, caption=f"📁 أرشيف آخر {len(rows)} رسالة من الدردشة `{event.chat_id}`")
    await wait.edit(f"✅ <b>تم إرسال أرشيف آخر <code>{len(rows)}</code> رسالة إلى الرسائل المحفوظة.</b>", parse_mode="html")


@rthon_bot.rthon_cmd(pattern=r"صانع تصويت\s+([\s\S]+)$", command=("صانع تصويت", plugin_category))
async def make_poll_cmd(event):
    parts = [p.strip() for p in event.pattern_match.group(1).split("|") if p.strip()]
    if len(parts) < 3 or len(parts) > 11:
        return await edit_delete(event, "❌ الصيغة: `.صانع تصويت السؤال | خيار1 | خيار2 | خيار3` (من 2 إلى 10 خيارات)")
    question = parts[0][:255]
    options = parts[1:11]
    answers = []
    for i, opt in enumerate(options):
        try:
            ans = PollAnswer(text=TextWithEntities(text=opt[:100], entities=[]), option=bytes([i]))
        except Exception:
            ans = PollAnswer(text=opt[:100], option=bytes([i]))
        answers.append(ans)
    try:
        poll_obj = Poll(id=random.randint(100000, 999999999), question=TextWithEntities(text=question, entities=[]), answers=answers)
    except Exception:
        poll_obj = Poll(id=random.randint(100000, 999999999), question=question, answers=answers)
    await event.client.send_file(event.chat_id, InputMediaPoll(poll=poll_obj))
    try:
        await event.delete()
    except Exception:
        pass


# ==================== [ 5. أوامر ممتعة وإبداعية وخدمية يومية ] ====================
@rthon_bot.rthon_cmd(pattern=r"كتابة\s+([\s\S]+)$", command=("كتابة", plugin_category))
async def typewriter_cmd(event):
    txt = event.pattern_match.group(1).strip()[:120]
    cur = ""
    msg = event
    for idx, ch in enumerate(txt):
        cur += ch
        if ch == " " and idx < len(txt) - 1:
            continue
        try:
            msg = await msg.edit(cur + "▌")
        except MessageNotModifiedError:
            pass
        await asyncio.sleep(0.12)
    try:
        await msg.edit(cur)
    except Exception:
        pass


@rthon_bot.rthon_cmd(pattern=r"تأثير قلوب(?:\s+([\s\S]+))?$", command=("تأثير قلوب", plugin_category))
async def hearts_anim_cmd(event):
    final = (event.pattern_match.group(1) or "أحبكم يا غوالي ❤️").strip()
    frames = ["🤍", "🤍❤️", "🤍❤️🧡", "🤍❤️🧡💛", "🤍❤️🧡💛💚", "🤍❤️🧡💛💚💙", "🤍❤️🧡💛💚💙💜", f"💖 {final} 💖"]
    msg = event
    for fr in frames:
        try:
            msg = await msg.edit(fr)
        except Exception:
            pass
        await asyncio.sleep(0.35)


@rthon_bot.rthon_cmd(pattern=r"ساعة حية$", command=("ساعة حية", plugin_category))
async def live_clock_cmd(event):
    msg = await edit_or_reply(event, "⏰ <b>جاري تشغيل الساعة الحية (لمدة 30 ثانية)...</b>", parse_mode="html")
    for _ in range(15):
        now = _baghdad_now()
        try:
            await msg.edit(
                f"<b>🕰️ توقيت بغداد المباشر</b>\n"
                + _qbox([f"• <code>{now.strftime('%I:%M:%S %p')}</code>", f"• <code>{now.strftime('%Y / %m / %d')}</code>"]),
                parse_mode="html",
            )
        except MessageNotModifiedError:
            pass
        await asyncio.sleep(2)


@rthon_bot.rthon_cmd(pattern=r"قرعة(?:\s+([\s\S]+))?$", command=("قرعة", plugin_category))
async def raffle_cmd(event):
    arg = (event.pattern_match.group(1) or "").strip()
    if not arg or arg == "الكروب":
        if event.is_private:
            return await edit_delete(event, "❌ اكتب الأسماء مثل: `.قرعة علي | أحمد | حسن` أو استخدم `.قرعة الكروب` داخل مجموعة.")
        members = []
        async for u in event.client.iter_participants(event.chat_id, limit=150):
            if not getattr(u, "bot", False) and not getattr(u, "deleted", False):
                members.append(u)
        if not members:
            return await edit_delete(event, "❌ لم أجد أعضاء للسحب.")
        winner = random.choice(members)
        return await edit_or_reply(
            event,
            "<b>🎉 نتيجة القرعة العشوائية للكروب</b>\n"
            + _qbox([f"• 🏆 الفائز هو: <a href='tg://user?id={winner.id}'>{html.escape(winner.first_name or 'عضو')}</a>", f"• الآيدي: <code>{winner.id}</code>"]),
            parse_mode="html",
        )
    opts = [x.strip() for x in arg.split("|") if x.strip()]
    if len(opts) < 2:
        return await edit_delete(event, "❌ اكتب اسمين على الأقل وبينهم `|` مثل: `.قرعة علي | محمد | زيد`")
    win = random.choice(opts)
    await edit_or_reply(event, f"<b>🎉 نتيجة القرعة:</b>\n" + _qbox([f"• 🏆 الفائز: <b>{html.escape(win)}</b>"]), parse_mode="html")


_IRAQI_QUESTIONS = [
    "لو رجع بيك الزمن 5 سنين، شنو أول قرار تغيره بحياتك؟ 🤔",
    "شاي مهيل لو كهوة مرة؟ ويا وقت تحب تشربهم؟ ☕",
    "شنو أكثر أكلة عراقية ما تمل منها أبداً؟ 🍽️",
    "لو حصلت تذكرة سفر مجانية هسة، يا دولة تختار؟ ✈️",
    "شنو الموقف اللي كل ما تتذكره تضحك لحالك؟ 😂",
    "تفضل الصيف لو الشتاء؟ وليش؟ ❄️☀️",
    "أكثر نصيحة سمعتها بحياتك وبقت ببالك لليوم؟ 💡",
    "لو تقدر تتعلم مهارة وحدة بيوم واحد، شنو تختار؟ 🚀",
]


@rthon_bot.rthon_cmd(pattern=r"سؤال جماعي$", command=("سؤال جماعي", plugin_category))
async def group_question_cmd(event):
    q = random.choice(_IRAQI_QUESTIONS)
    await edit_or_reply(event, f"<b>💬 فعالية الكروب — سؤال للجميع</b>\n" + _qbox([f"• {q}", "• جاوبوا بالتعليقات 👇"]), parse_mode="html")


async def _google_translate(text: str, target_lang: str) -> str:
    url = (
        "https://translate.googleapis.com/translate_a/single?client=gtx&sl=auto"
        f"&tl={target_lang}&dt=t&q={urllib.parse.quote(text)}"
    )
    async with aiohttp.ClientSession() as session:
        async with session.get(url, timeout=aiohttp.ClientTimeout(total=12)) as resp:
            data = await resp.json(content_type=None)
    return "".join(chunk[0] for chunk in data[0] if chunk and chunk[0])


@rthon_bot.rthon_cmd(pattern=r"ترجم (عربي|انكليزي|انجليزي)(?:\s+([\s\S]+))?$", command=("ترجم عربي", plugin_category))
async def quick_translate_cmd(event):
    lang_ar = event.pattern_match.group(1)
    target = "ar" if lang_ar == "عربي" else "en"
    txt = (event.pattern_match.group(2) or "").strip()
    if not txt and event.is_reply:
        rep = await event.get_reply_message()
        txt = (rep.text or "").strip() if rep else ""
    if not txt:
        return await edit_delete(event, "❌ اكتب النص بعد الأمر أو رد على رسالة لترجمتها.")
    try:
        res = await _google_translate(txt, target)
        lbl = "العربية 🇮🇶" if target == "ar" else "الإنجليزية 🇬🇧"
        await edit_or_reply(
            event,
            f"<b>🌐 الترجمة الفورية إلى {lbl}</b>\n" + _qbox([html.escape(res)], expandable=True),
            parse_mode="html",
        )
    except Exception as exc:
        await edit_delete(event, f"❌ تعذر الاتصال بخدمة الترجمة: `{exc}`")


@rthon_bot.rthon_cmd(pattern=r"توقيت دولي$", command=("توقيت دولي", plugin_category))
async def world_clock_cmd(event):
    utc_now = datetime.now(timezone.utc)
    cities = [
        ("🇮🇶 بغداد", 3),
        ("🇸🇦 الرياض", 3),
        ("🇦🇪 دبي", 4),
        ("🇪🇬 القاهرة", 2),
        ("🇹🇷 إسطنبول", 3),
        ("🇬🇧 لندن", 0),
        ("🇺🇸 نيويورك", -5),
    ]
    lines = [f"• <b>{name}:</b> <code>{(utc_now + timedelta(hours=off)).strftime('%I:%M %p')}</code>" for name, off in cities]
    await edit_or_reply(event, "<b>🌍 التوقيت الدولي المباشر</b>\n" + _qbox(lines), parse_mode="html")


@rthon_bot.rthon_cmd(pattern=r"حساب نسبة\s+([0-9.]+)\s+([0-9.]+)$", command=("حساب نسبة", plugin_category))
async def calc_percent_cmd(event):
    part = float(event.pattern_match.group(1))
    total = float(event.pattern_match.group(2))
    if total == 0:
        return await edit_delete(event, "❌ لا يمكن القسمة على صفر.")
    pct = (part / total) * 100
    await edit_or_reply(
        event,
        "<b>📐 حساب النسبة المئوية</b>\n" + _qbox([f"• <code>{part:g}</code> من <code>{total:g}</code> = <b><code>{pct:.2f}%</code></b>"]),
        parse_mode="html",
    )


@rthon_bot.rthon_cmd(pattern=r"(?:اوامر التطوير|أوامر التطوير)$", command=("اوامر التطوير", plugin_category))
async def dev_pack_help_cmd(event):
    await edit_or_reply(
        event,
        "<b>👑 حزمة التطوير الذكي — 777 RTHON</b>\n"
        + _qbox([
            "<b>🪪 الآيدي التفاعلي للآخرين:</b>",
            "• <code>.تفعيل ايدي الرد</code> | <code>.تعطيل ايدي الرد</code> (أي شخص يرد عليك بـ ايدي يطلع آيديه)",
            "• <code>.تفعيل ايدي الكروب</code> | <code>.تعطيل ايدي الكروب</code> (يطلع الآيدي لأي عضو بالكروب)",
            "",
            "<b>🕵️ الكاشف والردود التلقائية:</b>",
            "• <code>.تفعيل كاشف الحذف</code> | <code>.تعطيل كاشف الحذف</code>",
            "• <code>.تفعيل كاشف التعديل</code> | <code>.تعطيل كاشف التعديل</code>",
            "• <code>.اضف رد تلقائي كلمة | رد</code> | <code>.حذف رد تلقائي كلمة</code> | <code>.الردود التلقائية</code>",
            "",
            "<b>👥 أدوات المجموعات المتقدمة:</b>",
            "• <code>.تاك الكل</code> | <code>.تاك عراقي</code> | <code>.تاك للمشرفين</code> | <code>.ايقاف التاك</code>",
            "• <code>.تفعيل الترحيب</code> | <code>.تعطيل الترحيب</code> | <code>.اضف ترحيب</code> | <code>.عرض الترحيب</code>",
            "• <code>.نشاط الكروب</code> — أكثر 10 أعضاء تفاعلاً",
            "• <code>.بحث رسائل &lt;كلمة&gt;</code> | <code>.فحص البوتات</code> | <code>.نسخ المحادثة 50</code>",
            "• <code>.صانع تصويت السؤال | خيار1 | خيار2</code>",
            "",
            "<b>✨ أوامر ممتعة وخدمية:</b>",
            "• <code>.كتابة &lt;نص&gt;</code> | <code>.تأثير قلوب &lt;نص&gt;</code> | <code>.ساعة حية</code>",
            "• <code>.قرعة الكروب</code> أو <code>.قرعة اسم1 | اسم2</code> | <code>.سؤال جماعي</code>",
            "• <code>.ترجم عربي</code> | <code>.ترجم انكليزي</code> | <code>.توقيت دولي</code> | <code>.حساب نسبة 25 200</code>",
        ], expandable=True),
        parse_mode="html",
    )
