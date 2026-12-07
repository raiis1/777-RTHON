"""
777 RTHON — Exclusive 2026 Telegram Power Tools & Trading/Business/Security Suite
Features:
  - Restricted Content Saver (.حفظ مقيد)
  - Telegram Stories Downloader (.حفظ ستوري)
  - Live Auto-Translator for Incoming & Outgoing Messages (.مترجم حي / .مترجم رسائلي)
  - Auto-Reactions per User/Chat (.تفاعل تلقائي)
  - Real-Time Online/Offline Spy Radar (.رادار اونلاين)
  - Ephemeral Self-Destructing Messages (.رسائل متلاشية)
  - Native Telegram Voice-to-Text Transcription (.تفريغ صوت)
  - Common Groups Finder (.كروبات مشتركة)
  - Smart Focus / DND Mode (.وضع التركيز)
  - Live Markets Board: Gold XAUUSD + Silver + BTC/ETH/TON + DXY (.لوحة الاسواق)
  - Gold/Forex Lot & Risk Calculator (.حاسبة اللوت) & Ad Campaign ROI Calculator (.حاسبة اعلانات)
  - Local Dark-Gold Visual Quote Card Maker with Pillow (.صنع اقتباس)
  - Group Forensics & Ghost Detector (.كشف شبح)
  - Interactive Checklist Board (.قائمة مهام / .تشييك)
  - Encrypted Password-Protected Secret Vault (.خزنة سرية / .فتح خزنة)
  - Link Safety & Redirect Inspector (.كشف رابط)
Developer: @QQCQQC | Channel: @Source_R777
"""

from __future__ import annotations

import asyncio
import base64
import hashlib
import html
import json
import os
import re
import textwrap
import time
import urllib.parse
from collections import Counter
from datetime import datetime, timezone, timedelta

import aiohttp
from cryptography.fernet import Fernet
from PIL import Image, ImageDraw, ImageFont
from telethon import events, functions, types

from rthon import rthon_bot
from ..Config import Config
from ..core.managers import edit_delete, edit_or_reply
from ..sql_helper.globals import addgvar, delgvar, gvarstatus
from . import get_user_from_event

plugin_category = "الحصرية"
RIGHTS_BOX = "<blockquote>👨‍💻 @QQCQQC | 📢 @Source_R777</blockquote>"
BAGHDAD_TZ = timezone(timedelta(hours=3))

# Runtime state maps (fast in-memory + persistent DB where helpful)
_LIVE_TRANS_IN: dict[int, str] = {}     # chat_id -> target_lang
_LIVE_TRANS_OUT: dict[int, str] = {}    # chat_id -> target_lang
_AUTO_REACT: dict[tuple[int, int], str] = {}  # (chat_id, user_id_or_0) -> emoji
_ONLINE_RADAR: dict[int, tuple[str, str]] = {}  # user_id -> (display_name, last_state)
_EPHEMERAL_CHATS: dict[int, int] = {}   # chat_id -> seconds
_FOCUS_REPLIED: dict[int, float] = {}   # sender_id -> last_reply_ts

_LANG_CODES = {
    "عربي": "ar", "ar": "ar",
    "انكليزي": "en", "انجليزي": "en", "en": "en",
    "تركي": "tr", "tr": "tr",
    "فرنسي": "fr", "fr": "fr",
    "الماني": "de", "de": "de",
    "فارسي": "fa", "fa": "fa",
    "روسي": "ru", "ru": "ru",
    "اسباني": "es", "es": "es",
}


async def _fast_translate(text: str, tl: str) -> str:
    headers = {"User-Agent": "Mozilla/5.0"}
    q = urllib.parse.quote(text[:2000])
    timeout = aiohttp.ClientTimeout(total=10)
    async with aiohttp.ClientSession(headers=headers) as session:
        try:
            url = f"https://translate.googleapis.com/translate_a/single?client=gtx&sl=auto&tl={tl}&dt=t&q={q}"
            async with session.get(url, timeout=timeout) as resp:
                if resp.status == 200:
                    data = await resp.json(content_type=None)
                    out = "".join(str(c[0]) for c in data[0] if c and c[0])
                    if out.strip():
                        return out.strip()
        except Exception:
            pass
        try:
            src = "ar" if sum(1 for ch in text if "\u0600" <= ch <= "\u06ff") > max(1, len(text) // 5) else "en"
            if src == tl:
                src = "en" if tl == "ar" else "ar"
            url = f"https://api.mymemory.translated.net/get?q={urllib.parse.quote(text[:450])}&langpair={src}|{tl}"
            async with session.get(url, timeout=timeout) as resp:
                if resp.status == 200:
                    data = await resp.json(content_type=None)
                    out = (data.get("responseData") or {}).get("translatedText") or ""
                    if out.strip():
                        return out.strip()
        except Exception:
            pass
    return ""


# ==============================================================================
# القسم 32: أدوات تليغرام الخارقة (2026) ⚡
# ==============================================================================

@rthon_bot.rthon_cmd(pattern=r"حفظ مقيد\s+(\S+)$", command=("حفظ مقيد", plugin_category))
async def save_restricted_cmd(event):
    link = event.pattern_match.group(1).strip()
    m_priv = re.search(r"t\.me/c/(\d+)/(\d+)", link)
    m_pub = re.search(r"t\.me/([A-Za-z0-9_]+)/(\d+)", link)
    if not m_priv and not m_pub:
        return await edit_delete(event, "❌ أرسل رابط رسالة صحيح من تليغرام مثل:\n`.حفظ مقيد https://t.me/channel/123`")

    status = await edit_or_reply(event, "🔓 **جاري سحب المحتوى المقيد وإرساله...**")
    try:
        if m_priv:
            chat_id = int(f"-100{m_priv.group(1)}")
            msg_id = int(m_priv.group(2))
            entity = await event.client.get_entity(chat_id)
        else:
            entity = await event.client.get_entity(m_pub.group(1))
            msg_id = int(m_pub.group(2))

        msg = await event.client.get_messages(entity, ids=msg_id)
        if not msg:
            return await edit_delete(status, "❌ لم يتم العثور على الرسالة (تأكد أنك مشترك بالقناة/الكروب).")

        caption = msg.text or msg.message or ""
        if msg.media:
            os.makedirs(Config.TEMP_DIR, exist_ok=True)
            fpath = await event.client.download_media(msg, file=Config.TEMP_DIR)
            if fpath and os.path.isfile(fpath):
                try:
                    await event.client.send_file(event.chat_id, fpath, caption=caption[:1024] or None)
                    await edit_delete(status, "✅ **تم حفظ وإرسال المحتوى المقيد بنجاح!**", time=4)
                finally:
                    try:
                        os.remove(fpath)
                    except OSError:
                        pass
            else:
                await edit_delete(status, "❌ تعذر تحميل الوسائط من هذه الرسالة.")
        elif caption:
            await edit_or_reply(
                status,
                f"<b>🔓 محتوى الرسالة المقيدة</b>\n<blockquote expandable>{html.escape(caption)}</blockquote>\n" + RIGHTS_BOX,
                parse_mode="html",
            )
        else:
            await edit_delete(status, "❌ الرسالة فارغة.")
    except Exception as exc:
        await edit_delete(status, f"❌ تعذر سحب المحتوى: `{exc}`", time=7)


@rthon_bot.rthon_cmd(pattern=r"(?:حفظ ستوري|سرقة ستوري)(?:\s|$)([\s\S]*)", command=("حفظ ستوري", plugin_category))
async def save_stories_cmd(event):
    user, _ = await get_user_from_event(event)
    if user is None:
        return await edit_delete(event, "❌ ردّ على الشخص أو اكتب معرفه بعد الأمر: `.حفظ ستوري @username`")
    status = await edit_or_reply(event, "📸 **جاري البحث عن ستوريات الحساب...**")
    try:
        peer = await event.client.get_input_entity(user.id)
        if not hasattr(functions, "stories") or not hasattr(functions.stories, "GetPeerStoriesRequest"):
            return await edit_delete(status, "⚠️ نسخة Telethon الحالية لا تدعم استعلام الستوريات، يرجى تحديث Telethon.")
        res = await event.client(functions.stories.GetPeerStoriesRequest(peer=peer))
        stories = getattr(getattr(res, "stories", None), "stories", None) or []
        if not stories:
            return await edit_delete(status, "ℹ️ لا توجد ستوريات نشطة حالياً لهذا الحساب.")

        os.makedirs(Config.TEMP_DIR, exist_ok=True)
        sent_cnt = 0
        for st in stories[:5]:
            media = getattr(st, "media", None)
            if not media:
                continue
            fpath = await event.client.download_media(media, file=Config.TEMP_DIR)
            if fpath and os.path.isfile(fpath):
                try:
                    cap = getattr(st, "caption", None) or f"📸 ستوري من {user.first_name or user.id}"
                    await event.client.send_file(event.chat_id, fpath, caption=cap[:1024])
                    sent_cnt += 1
                finally:
                    try:
                        os.remove(fpath)
                    except OSError:
                        pass
        if sent_cnt:
            await edit_delete(status, f"✅ **تم تحميل وإرسال `{sent_cnt}` ستوري بنجاح!**", time=5)
        else:
            await edit_delete(status, "❌ لم أتمكن من تحميل وسائط الستوري.")
    except Exception as exc:
        await edit_delete(status, f"❌ تعذر سحب الستوريات: `{exc}`", time=7)


@rthon_bot.rthon_cmd(pattern=r"مترجم حي(?:\s+(\S+))?$", command=("مترجم حي", plugin_category))
async def enable_live_translate_in(event):
    raw = (event.pattern_match.group(1) or "عربي").strip().lower()
    tl = _LANG_CODES.get(raw, raw if re.fullmatch(r"[a-z]{2}", raw) else "ar")
    _LIVE_TRANS_IN[event.chat_id] = tl
    await edit_or_reply(
        event,
        f"🌐 **تم تفعيل المترجم الحي التلقائي في هذه المحادثة!**\n• سيتم ترجمة كل رسالة واردة بلغة أخرى إلى `{tl.upper()}` تلقائياً.\n• للإيقاف اكتب: `.ايقاف مترجم حي`",
    )


@rthon_bot.rthon_cmd(pattern=r"مترجم رسائلي(?:\s+(\S+))?$", command=("مترجم رسائلي", plugin_category))
async def enable_live_translate_out(event):
    raw = (event.pattern_match.group(1) or "en").strip().lower()
    tl = _LANG_CODES.get(raw, raw if re.fullmatch(r"[a-z]{2}", raw) else "en")
    _LIVE_TRANS_OUT[event.chat_id] = tl
    await edit_or_reply(
        event,
        f"✍️🌐 **تم تفعيل مترجم رسائلك الحي في هذه المحادثة!**\n• أي رسالة تكتبها هنا ستُترجم تلقائياً إلى `{tl.upper()}`.\n• للإيقاف اكتب: `.ايقاف مترجم حي`",
    )


@rthon_bot.rthon_cmd(pattern=r"(?:ايقاف|إيقاف) مترجم حي$", command=("ايقاف مترجم حي", plugin_category))
async def disable_live_translate(event):
    _LIVE_TRANS_IN.pop(event.chat_id, None)
    _LIVE_TRANS_OUT.pop(event.chat_id, None)
    await edit_or_reply(event, "⛔ **تم إيقاف المترجم الحي في هذه المحادثة.**")


@rthon_bot.on(events.NewMessage(incoming=True))
async def _live_translate_incoming_watcher(event):
    tl = _LIVE_TRANS_IN.get(event.chat_id)
    if not tl:
        return
    txt = (event.raw_text or "").strip()
    if not txt or len(txt) < 3 or txt.startswith("."):
        return
    # Skip if already predominantly target language (simple heuristic for ar/en)
    is_ar = sum(1 for c in txt if "\u0600" <= c <= "\u06ff") > max(1, len(txt) // 3)
    if tl == "ar" and is_ar:
        return
    if tl == "en" and not is_ar and all(ord(c) < 128 for c in txt[:30] if c.isalpha()):
        return
    try:
        res = await _fast_translate(txt, tl)
        if res and res.lower() != txt.lower():
            await event.reply(f"🌐 <blockquote>{html.escape(res)}</blockquote>", parse_mode="html")
    except Exception:
        pass


@rthon_bot.on(events.NewMessage(outgoing=True))
async def _live_translate_and_ephemeral_watcher(event):
    # 1) Live outgoing translator
    tl = _LIVE_TRANS_OUT.get(event.chat_id)
    txt = (event.raw_text or "").strip()
    if tl and txt and not txt.startswith("."):
        try:
            res = await _fast_translate(txt, tl)
            if res and res.lower() != txt.lower():
                await event.edit(res)
        except Exception:
            pass

    # 2) Ephemeral self-destructing outgoing messages
    sec = _EPHEMERAL_CHATS.get(event.chat_id)
    if sec and not txt.startswith(".رسائل متلاشية") and not txt.startswith(".ايقاف متلاشية"):
        async def _del_later(msg_obj, wait_s):
            await asyncio.sleep(wait_s)
            try:
                await msg_obj.delete()
            except Exception:
                pass
        asyncio.create_task(_del_later(event.message, sec))


@rthon_bot.rthon_cmd(pattern=r"تفاعل تلقائي(?:\s+(\S+))?$", command=("تفاعل تلقائي", plugin_category))
async def enable_auto_react(event):
    emo = (event.pattern_match.group(1) or "❤️").strip()
    uid = 0
    scope_txt = "جميع رسائل هذه المحادثة"
    if event.is_reply:
        rep = await event.get_reply_message()
        if rep and rep.sender_id:
            uid = rep.sender_id
            scope_txt = f"رسائل المستخدم `{uid}` فقط"
    _AUTO_REACT[(event.chat_id, uid)] = emo
    await edit_or_reply(event, f"{emo} **تم تفعيل التفاعل التلقائي على {scope_txt}!**\n• للإيقاف: `.ايقاف تفاعل`")


@rthon_bot.rthon_cmd(pattern=r"(?:ايقاف|إيقاف) تفاعل$", command=("ايقاف تفاعل", plugin_category))
async def disable_auto_react(event):
    removed = 0
    for k in list(_AUTO_REACT.keys()):
        if k[0] == event.chat_id:
            _AUTO_REACT.pop(k, None)
            removed += 1
    await edit_or_reply(event, f"⛔ **تم إيقاف التفاعل التلقائي في هذه المحادثة** (تمت إزالة `{removed}` قاعدة).")


@rthon_bot.on(events.NewMessage(incoming=True))
async def _auto_react_watcher(event):
    emo = _AUTO_REACT.get((event.chat_id, event.sender_id)) or _AUTO_REACT.get((event.chat_id, 0))
    if not emo:
        return
    try:
        await event.client(
            functions.messages.SendReactionRequest(
                peer=event.chat_id,
                msg_id=event.id,
                reaction=[types.ReactionEmoji(emoticon=emo)],
            )
        )
    except Exception:
        pass


@rthon_bot.rthon_cmd(pattern=r"رادار اونلاين(?:\s|$)([\s\S]*)", command=("رادار اونلاين", plugin_category))
async def enable_online_radar(event):
    user, _ = await get_user_from_event(event)
    if user is None:
        return await edit_delete(event, "❌ ردّ على الشخص أو اكتب معرفه: `.رادار اونلاين @username`")
    name = (user.first_name or user.username or str(user.id)).strip()
    _ONLINE_RADAR[user.id] = (name, "unknown")
    await edit_or_reply(
        event,
        f"📡 **تم تشغيل رادار الأونلاين على `{name}` (`{user.id}`)**\n• سيصلك تنبيه فوري بالرسائل المحفوظة لحظة دخوله أو خروجه من تليغرام!\n• للإيقاف: `.ايقاف رادار`",
    )


@rthon_bot.rthon_cmd(pattern=r"(?:ايقاف|إيقاف) رادار$", command=("ايقاف رادار", plugin_category))
async def disable_online_radar(event):
    _ONLINE_RADAR.clear()
    await edit_or_reply(event, "⛔ **تم إيقاف رادار الأونلاين لجميع الحسابات المراقبة.**")


@rthon_bot.on(events.UserUpdate)
async def _online_radar_watcher(event):
    if event.user_id not in _ONLINE_RADAR:
        return
    name, prev_state = _ONLINE_RADAR[event.user_id]
    now_str = datetime.now(BAGHDAD_TZ).strftime("%I:%M:%S %p")
    if event.online and prev_state != "online":
        _ONLINE_RADAR[event.user_id] = (name, "online")
        try:
            await rthon_bot.send_message(
                "me",
                f"🟢 **رادار الأونلاين:** `{name}` أصبح **متصل الآن (Online)**!\n⏰ توقيت بغداد: `{now_str}`",
            )
        except Exception:
            pass
    elif event.last_seen and prev_state != "offline":
        _ONLINE_RADAR[event.user_id] = (name, "offline")
        try:
            await rthon_bot.send_message(
                "me",
                f"⚪ **رادار الأونلاين:** `{name}` أصبح **غير متصل (Offline)**.\n⏰ توقيت بغداد: `{now_str}`",
            )
        except Exception:
            pass


@rthon_bot.rthon_cmd(pattern=r"رسائل متلاشية\s+(\d{1,4})$", command=("رسائل متلاشية", plugin_category))
async def enable_ephemeral_cmd(event):
    sec = min(max(int(event.pattern_match.group(1)), 5), 3600)
    _EPHEMERAL_CHATS[event.chat_id] = sec
    await edit_or_reply(
        event,
        f"💨 **تم تفعيل الرسائل المتلاشية هنا!**\n• كل رسالة ترسلها ستنحذف تلقائياً بعد `{sec}` ثانية.\n• للإيقاف: `.ايقاف متلاشية`",
    )


@rthon_bot.rthon_cmd(pattern=r"(?:ايقاف|إيقاف) متلاشية$", command=("ايقاف متلاشية", plugin_category))
async def disable_ephemeral_cmd(event):
    _EPHEMERAL_CHATS.pop(event.chat_id, None)
    await edit_or_reply(event, "⛔ **تم إيقاف الرسائل المتلاشية في هذه المحادثة.**")


@rthon_bot.rthon_cmd(pattern=r"تفريغ صوت$", command=("تفريغ صوت", plugin_category))
async def transcribe_voice_cmd(event):
    if not event.is_reply:
        return await edit_delete(event, "❌ ردّ على بصمة صوتية أو فيديو دائري لتحويله إلى نص.")
    rep = await event.get_reply_message()
    if not (rep and (rep.voice or rep.video_note or rep.audio)):
        return await edit_delete(event, "❌ الرسالة المردود عليها ليست رسالة صوتية.")
    status = await edit_or_reply(event, "🎙️ **جاري تفريغ الصوت إلى نص عبر تليغرام...**")
    try:
        res = await event.client(
            functions.messages.TranscribeAudioRequest(peer=event.chat_id, msg_id=rep.id)
        )
        txt = getattr(res, "text", "") or ""
        if not txt and getattr(res, "pending", False):
            await asyncio.sleep(3)
            res = await event.client(
                functions.messages.TranscribeAudioRequest(peer=event.chat_id, msg_id=rep.id)
            )
            txt = getattr(res, "text", "") or ""
        if txt:
            await edit_or_reply(
                status,
                f"<b>🎙️ تفريغ الرسالة الصوتية</b>\n<blockquote expandable>{html.escape(txt)}</blockquote>\n" + RIGHTS_BOX,
                parse_mode="html",
            )
        else:
            await edit_delete(status, "⚠️ لم يرجع نص (قد يتطلب حساب تليغرام بريميوم أو المحاولة بعد ثوانٍ).")
    except Exception as exc:
        await edit_delete(status, f"❌ تعذر التفريغ الصوتي: `{exc}`", time=7)


@rthon_bot.rthon_cmd(pattern=r"كروبات مشتركة(?:\s|$)([\s\S]*)", command=("كروبات مشتركة", plugin_category))
async def common_groups_cmd(event):
    user, _ = await get_user_from_event(event)
    if user is None:
        return await edit_delete(event, "❌ ردّ على الشخص أو اكتب معرفه.")
    status = await edit_or_reply(event, "🔍 **جاري البحث عن الكروبات المشتركة...**")
    try:
        res = await event.client(
            functions.messages.GetCommonChatsRequest(user_id=user.id, max_id=0, limit=50)
        )
        chats = getattr(res, "chats", None) or []
        if not chats:
            return await edit_delete(status, f"ℹ️ لا توجد كروبات مشتركة بينك وبين `{user.first_name or user.id}`.")
        lines = []
        for idx, ch in enumerate(chats[:25], 1):
            t = html.escape(getattr(ch, "title", "مجموعة"))
            u = getattr(ch, "username", None)
            lines.append(f"{idx}. <b>{t}</b>" + (f" (@{u})" if u else f" (<code>{ch.id}</code>)"))
        await edit_or_reply(
            status,
            f"<b>👥 الكروبات المشتركة ({len(chats)})</b>\n<blockquote expandable>" + "\n".join(lines) + "</blockquote>\n" + RIGHTS_BOX,
            parse_mode="html",
        )
    except Exception as exc:
        await edit_delete(status, f"❌ تعذر جلب الكروبات المشتركة: `{exc}`")


@rthon_bot.rthon_cmd(pattern=r"وضع التركيز(?:\s+([\s\S]+))?$", command=("وضع التركيز", plugin_category))
async def enable_focus_cmd(event):
    reason = (event.pattern_match.group(1) or "مشغول بالعمل والتركيز حالياً، سأرد عليك فور تفرغي.").strip()
    addgvar("FOCUS_MODE_REASON", reason)
    _FOCUS_REPLIED.clear()
    await edit_or_reply(
        event,
        f"🔕 **تم تفعيل وضع التركيز وعدم الإزعاج!**\n• الرد التلقائي: `{reason}`\n• للإيقاف: `.ايقاف التركيز`",
    )


@rthon_bot.rthon_cmd(pattern=r"(?:ايقاف|إيقاف) التركيز$", command=("ايقاف التركيز", plugin_category))
async def disable_focus_cmd(event):
    delgvar("FOCUS_MODE_REASON")
    _FOCUS_REPLIED.clear()
    await edit_or_reply(event, "✅ **تم إيقاف وضع التركيز وعودة الحساب للوضع الطبيعي.**")


@rthon_bot.on(events.NewMessage(incoming=True, func=lambda e: e.is_private))
async def _focus_mode_watcher(event):
    reason = gvarstatus("FOCUS_MODE_REASON")
    if not reason:
        return
    try:
        sender = await event.get_sender()
        if not sender or getattr(sender, "bot", False) or sender.id == event.client.uid:
            return
        now_t = time.time()
        if now_t - _FOCUS_REPLIED.get(sender.id, 0) < 3600:
            return
        _FOCUS_REPLIED[sender.id] = now_t
        await event.reply(
            f"<b>🔕 وضع التركيز مفعّل — 777 RTHON</b>\n"
            f"<blockquote>• {html.escape(reason)}\n• تم حفظ رسالتك وسأرد عليك بأقرب وقت ✨</blockquote>",
            parse_mode="html",
        )
    except Exception:
        pass


# ==============================================================================
# القسم 33: أدوات المال والبيزنس والذكاء 💼📊
# ==============================================================================

@rthon_bot.rthon_cmd(pattern=r"لوحة الاسواق$", command=("لوحة الاسواق", plugin_category))
async def markets_dashboard_cmd(event):
    status = await edit_or_reply(event, "📊 **جاري سحب أسعار الأسواق العالمية الحية...**")
    headers = {"User-Agent": "Mozilla/5.0"}
    timeout = aiohttp.ClientTimeout(total=8)
    gold = silver = btc = eth = ton = dxy = "غير متاح"

    async with aiohttp.ClientSession(headers=headers) as session:
        async def _get_json(url):
            try:
                async with session.get(url, timeout=timeout) as r:
                    if r.status == 200:
                        return await r.json(content_type=None)
            except Exception:
                return None
            return None

        g_res, s_res, b_res, e_res, t_res, d_res = await asyncio.gather(
            _get_json("https://api.gold-api.com/price/XAU"),
            _get_json("https://api.gold-api.com/price/XAG"),
            _get_json("https://api.binance.com/api/v3/ticker/price?symbol=BTCUSDT"),
            _get_json("https://api.binance.com/api/v3/ticker/price?symbol=ETHUSDT"),
            _get_json("https://api.binance.com/api/v3/ticker/price?symbol=TONUSDT"),
            _get_json("https://query1.finance.yahoo.com/v8/finance/chart/DX-Y.NYB?interval=15m&range=1d"),
        )
        if g_res and g_res.get("price"):
            gold = f"${float(g_res['price']):,.2f}"
        if s_res and s_res.get("price"):
            silver = f"${float(s_res['price']):,.2f}"
        if b_res and b_res.get("price"):
            btc = f"${float(b_res['price']):,.0f}"
        if e_res and e_res.get("price"):
            eth = f"${float(e_res['price']):,.2f}"
        if t_res and t_res.get("price"):
            ton = f"${float(t_res['price']):,.2f}"
        if d_res:
            try:
                p = d_res["chart"]["result"][0]["meta"]["regularMarketPrice"]
                dxy = f"{float(p):.2f}"
            except Exception:
                pass

    now_s = datetime.now(BAGHDAD_TZ).strftime("%I:%M %p")
    await edit_or_reply(
        status,
        "<b>📊 لوحة الأسواق العالمية المباشرة</b>\n"
        "<blockquote>"
        f"• 🥇 الذهب الفوري (XAUUSD): <code>{gold}</code>\n"
        f"• 🥈 الفضة الفورية (XAGUSD): <code>{silver}</code>\n"
        f"• 💵 مؤشر الدولار (DXY): <code>{dxy}</code>\n"
        f"• ₿ بيتكوين (BTC): <code>{btc}</code>\n"
        f"• ⟠ إيثيريوم (ETH): <code>{eth}</code>\n"
        f"• 💎 تون كوين (TON): <code>{ton}</code>\n"
        f"• ⏰ توقيت بغداد: <code>{now_s}</code>"
        "</blockquote>\n" + RIGHTS_BOX,
        parse_mode="html",
    )


@rthon_bot.rthon_cmd(
    pattern=r"حاسبة اللوت\s+([0-9.]+)\s+([0-9.]+)\s+([0-9.]+)$",
    command=("حاسبة اللوت", plugin_category),
)
async def lot_calculator_cmd(event):
    balance = float(event.pattern_match.group(1))
    risk_pct = float(event.pattern_match.group(2))
    sl_pips = float(event.pattern_match.group(3))
    if balance <= 0 or risk_pct <= 0 or sl_pips <= 0:
        return await edit_delete(event, "❌ أدخل أرقاماً موجبة. مثال: `.حاسبة اللوت 1000 2 50` (رصيد 1000$، مخاطرة 2%، ستوب 50 نقطة / 5$ ذهب).")
    risk_usd = balance * (risk_pct / 100.0)
    # Standard XAUUSD / Major FX: 1 pip (0.10 on gold) = $10 per 1.00 lot
    lot_size = max(0.01, round(risk_usd / (sl_pips * 10.0), 2))
    tp1_usd = risk_usd * 1.0
    tp2_usd = risk_usd * 2.0
    tp3_usd = risk_usd * 3.0
    await edit_or_reply(
        event,
        "<b>📐 حاسبة إدارة المخاطر واللوت (XAUUSD / FX)</b>\n"
        "<blockquote>"
        f"• الرصيد: <code>${balance:,.2f}</code> | المخاطرة: <code>{risk_pct}%</code> (<code>${risk_usd:,.2f}</code>)\n"
        f"• وقف الخسارة: <code>{sl_pips:g}</code> نقطة (<code>${sl_pips/10:.1f}</code> على الذهب)\n"
        f"• ✅ <b>حجم اللوت المثالي:</b> <code>{lot_size:.2f} Lot</code>\n"
        f"• 🎯 ربح 1:1 = <code>+${tp1_usd:,.2f}</code> | 1:2 = <code>+${tp2_usd:,.2f}</code> | 1:3 = <code>+${tp3_usd:,.2f}</code>"
        "</blockquote>\n" + RIGHTS_BOX,
        parse_mode="html",
    )


@rthon_bot.rthon_cmd(
    pattern=r"حاسبة اعلانات\s+([0-9.]+)\s+([0-9.]+)\s+([0-9.]+)\s+([0-9.]+)$",
    command=("حاسبة اعلانات", plugin_category),
)
async def ad_roi_calc_cmd(event):
    spend = float(event.pattern_match.group(1))
    clicks = float(event.pattern_match.group(2))
    sales = float(event.pattern_match.group(3))
    profit_per_sale = float(event.pattern_match.group(4))
    cpc = spend / max(clicks, 1.0)
    cpa = spend / max(sales, 1.0)
    gross_profit = sales * profit_per_sale
    net_profit = gross_profit - spend
    roi = (net_profit / max(spend, 0.01)) * 100.0
    conv = (sales / max(clicks, 1.0)) * 100.0
    await edit_or_reply(
        event,
        "<b>📢 حاسبة أرباح الحملات الإعلانية (ROI)</b>\n"
        "<blockquote>"
        f"• المصروف الإعلاني: <code>${spend:,.2f}</code>\n"
        f"• تكلفة النقرة (CPC): <code>${cpc:.3f}</code> | تكلفة البيعة (CPA): <code>${cpa:.2f}</code>\n"
        f"• نسبة التحويل: <code>{conv:.1f}%</code>\n"
        f"• إجمالي العائد: <code>${gross_profit:,.2f}</code>\n"
        f"• صافي الربح: <code>${net_profit:+,.2f}</code> (ROI: <code>{roi:+.1f}%</code>)"
        "</blockquote>\n" + RIGHTS_BOX,
        parse_mode="html",
    )


def _render_quote_image(author: str, text: str, out_path: str) -> str:
    w, h = 1080, 620
    img = Image.new("RGB", (w, h), (15, 18, 28))
    draw = ImageDraw.Draw(img)
    # Gold border & subtle frame
    draw.rectangle([28, 28, w - 28, h - 28], outline=(212, 175, 55), width=4)
    draw.rectangle([42, 42, w - 42, h - 42], outline=(60, 70, 95), width=2)

    font_path = None
    for cand in (
        "TRallstests/media/zarz.ttf",
        "TRalls/media/zarz.ttf",
        "rthon/helpers/styles/ProductSans-BoldItalic.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
    ):
        if os.path.isfile(cand):
            font_path = cand
            break

    try:
        f_title = ImageFont.truetype(font_path, 34) if font_path else ImageFont.load_default()
        f_body = ImageFont.truetype(font_path, 36) if font_path else ImageFont.load_default()
        f_foot = ImageFont.truetype(font_path, 24) if font_path else ImageFont.load_default()
    except Exception:
        f_title = f_body = f_foot = ImageFont.load_default()

    draw.text((80, 75), f"« {author[:36]} »", fill=(235, 195, 75), font=f_title)
    draw.line([(80, 130), (w - 80, 130)], fill=(212, 175, 55), width=2)

    wrapped = textwrap.wrap(text.strip()[:260], width=36)
    y = 170
    for line in wrapped[:8]:
        draw.text((80, y), line, fill=(242, 244, 248), font=f_body)
        y += 48

    draw.text((80, h - 85), "777 RTHON  |  @Source_R777  |  @QQCQQC", fill=(160, 175, 200), font=f_foot)
    img.save(out_path, "PNG")
    return out_path


@rthon_bot.rthon_cmd(pattern=r"صنع اقتباس(?:\s+([\s\S]+))?$", command=("صنع اقتباس", plugin_category))
async def make_quote_card_cmd(event):
    txt = (event.pattern_match.group(1) or "").strip()
    author = "777 RTHON"
    if event.is_reply:
        rep = await event.get_reply_message()
        if rep:
            if not txt:
                txt = (rep.text or rep.raw_text or "").strip()
            snd = await rep.get_sender()
            if snd:
                author = (getattr(snd, "first_name", None) or getattr(snd, "username", None) or "Member").strip()
    if not txt:
        return await edit_delete(event, "❌ ردّ على رسالة أو اكتب نصاً بعد الأمر لصنع بطاقة اقتباس فخمة.")
    status = await edit_or_reply(event, "🎨 **جاري تصميم بطاقة الاقتباس الذهبية...**")
    os.makedirs(Config.TEMP_DIR, exist_ok=True)
    out_p = os.path.join(Config.TEMP_DIR, f"quote_{event.id}.png")
    try:
        await asyncio.to_thread(_render_quote_image, author, txt, out_p)
        await event.client.send_file(event.chat_id, out_p, caption="🎨 **بطاقة اقتباس — 777 RTHON**")
        await status.delete()
    except Exception as exc:
        await edit_delete(status, f"❌ تعذر تصميم البطاقة: `{exc}`")
    finally:
        if os.path.isfile(out_p):
            try:
                os.remove(out_p)
            except OSError:
                pass


@rthon_bot.rthon_cmd(pattern=r"كشف شبح$", command=("كشف شبح", plugin_category))
async def group_forensics_cmd(event):
    if event.is_private:
        return await edit_delete(event, "❌ هذا الأمر يعمل داخل المجموعات فقط.")
    status = await edit_or_reply(event, "👻 **جاري فحص آخر 200 رسالة وتحليل نشاط وأشباح الكروب...**")
    msg_counts: Counter = Counter()
    media_counts: Counter = Counter()
    names: dict[int, str] = {}
    total_scanned = 0
    try:
        async for m in event.client.iter_messages(event.chat_id, limit=200):
            total_scanned += 1
            if not m.sender_id:
                continue
            msg_counts[m.sender_id] += 1
            if m.media:
                media_counts[m.sender_id] += 1
            if m.sender_id not in names:
                snd = await m.get_sender()
                names[m.sender_id] = (getattr(snd, "first_name", None) or str(m.sender_id))[:22]

        total_members = 0
        try:
            parts = await event.client.get_participants(event.chat_id, limit=0)
            total_members = parts.total
        except Exception:
            total_members = len(msg_counts)

        active_u = len(msg_counts)
        ghosts = max(0, total_members - active_u)
        ghost_pct = (ghosts / max(total_members, 1)) * 100.0
        top5 = "\n".join(
            f"  {i}. <b>{html.escape(names.get(uid, str(uid)))}</b> — <code>{cnt}</code> رسالة (ميديا: {media_counts[uid]})"
            for i, (uid, cnt) in enumerate(msg_counts.most_common(5), 1)
        )
        await edit_or_reply(
            status,
            "<b>👻 تقرير كشف الأشباح وتحليل الكروب</b>\n"
            "<blockquote>"
            f"• الرسائل المفحوصة: <code>{total_scanned}</code>\n"
            f"• إجمالي الأعضاء: <code>{total_members}</code> | المتفاعلين: <code>{active_u}</code>\n"
            f"• نسبة الأشباح الصامتين: <code>{ghost_pct:.1f}%</code> ({ghosts} عضو)\n"
            f"• <b>أكثر 5 أعضاء تفاعلاً:</b>\n{top5 or '  لا يوجد'}"
            "</blockquote>\n" + RIGHTS_BOX,
            parse_mode="html",
        )
    except Exception as exc:
        await edit_delete(status, f"❌ تعذر تحليل الكروب: `{exc}`")


def _load_checklist() -> list[dict]:
    raw = gvarstatus("RTHON_CHECKLIST_V6")
    if not raw:
        return []
    try:
        return json.loads(raw)
    except Exception:
        return []


def _save_checklist(items: list[dict]) -> None:
    addgvar("RTHON_CHECKLIST_V6", json.dumps(items, ensure_ascii=False))


@rthon_bot.rthon_cmd(pattern=r"قائمة مهام(?:\s+([\s\S]+))?$", command=("قائمة مهام", plugin_category))
async def checklist_add_cmd(event):
    txt = (event.pattern_match.group(1) or "").strip()
    items = _load_checklist()
    if txt:
        items.append({"t": txt[:140], "done": False})
        _save_checklist(items)
    if not items:
        return await edit_or_reply(event, "📋 قائمتك فارغة. أضف مهمة بالأمر:\n`.قائمة مهام مراجعة خطة العمل`")
    lines = [f"{'✅' if it['done'] else '⬜'} <code>{i}.</code> {html.escape(it['t'])}" for i, it in enumerate(items, 1)]
    await edit_or_reply(
        event,
        "<b>📋 قائمة المهام التفاعلية (Checklist)</b>\n<blockquote>"
        + "\n".join(lines)
        + "\n\n<i>للتعليم كمكتمل: .تشييك [رقم] | للمسح: .مسح قائمتي</i></blockquote>\n"
        + RIGHTS_BOX,
        parse_mode="html",
    )


@rthon_bot.rthon_cmd(pattern=r"تشييك\s+(\d+)$", command=("تشييك", plugin_category))
async def checklist_toggle_cmd(event):
    idx = int(event.pattern_match.group(1)) - 1
    items = _load_checklist()
    if idx < 0 or idx >= len(items):
        return await edit_delete(event, "❌ رقم المهمة غير موجود.")
    items[idx]["done"] = not items[idx]["done"]
    _save_checklist(items)
    lines = [f"{'✅' if it['done'] else '⬜'} <code>{i}.</code> {html.escape(it['t'])}" for i, it in enumerate(items, 1)]
    await edit_or_reply(
        event,
        "<b>📋 تم تحديث قائمة المهام</b>\n<blockquote>" + "\n".join(lines) + "</blockquote>\n" + RIGHTS_BOX,
        parse_mode="html",
    )


@rthon_bot.rthon_cmd(pattern=r"مسح قائمتي$", command=("مسح قائمتي", plugin_category))
async def checklist_clear_cmd(event):
    delgvar("RTHON_CHECKLIST_V6")
    await edit_or_reply(event, "🗑️ **تم مسح قائمة المهام بالكامل.**")


def _fernet_from_pass(password: str) -> Fernet:
    digest = hashlib.sha256(password.encode("utf-8")).digest()
    return Fernet(base64.urlsafe_b64encode(digest))


@rthon_bot.rthon_cmd(pattern=r"خزنة سرية\s+([^|]+)\|([^|]+)\|([\s\S]+)$", command=("خزنة سرية", plugin_category))
async def vault_save_cmd(event):
    name = event.pattern_match.group(1).strip()[:30]
    pw = event.pattern_match.group(2).strip()
    secret = event.pattern_match.group(3).strip()
    token = _fernet_from_pass(pw).encrypt(secret.encode("utf-8")).decode("utf-8")
    vault = json.loads(gvarstatus("RTHON_SECRET_VAULT") or "{}")
    vault[name] = token
    addgvar("RTHON_SECRET_VAULT", json.dumps(vault, ensure_ascii=False))
    await edit_delete(event, f"🔐 **تم تشفير وحفظ العنصر `{name}` في خزنتك السرية بأمان AES!**", time=5)


@rthon_bot.rthon_cmd(pattern=r"فتح خزنة\s+([^|]+)\|([\s\S]+)$", command=("فتح خزنة", plugin_category))
async def vault_open_cmd(event):
    name = event.pattern_match.group(1).strip()
    pw = event.pattern_match.group(2).strip()
    vault = json.loads(gvarstatus("RTHON_SECRET_VAULT") or "{}")
    if name not in vault:
        return await edit_delete(event, f"❌ لا يوجد عنصر باسم `{name}` في الخزنة.")
    try:
        plain = _fernet_from_pass(pw).decrypt(vault[name].encode("utf-8")).decode("utf-8")
        await edit_or_reply(
            event,
            f"<b>🔓 محتوى الخزنة: <code>{html.escape(name)}</code></b>\n<blockquote expandable>{html.escape(plain)}</blockquote>",
            parse_mode="html",
        )
    except Exception:
        await edit_delete(event, "❌ كلمة المرور خاطئة! فشل فك التشفير.")


@rthon_bot.rthon_cmd(pattern=r"خزنتي$", command=("خزنتي", plugin_category))
async def vault_list_cmd(event):
    vault = json.loads(gvarstatus("RTHON_SECRET_VAULT") or "{}")
    if not vault:
        return await edit_or_reply(event, "🔐 خزنتك السرية فارغة.\nللحفظ: `.خزنة سرية الاسم | الباسورد | النص السري`")
    lines = [f"• 🔑 <code>{html.escape(k)}</code>" for k in vault.keys()]
    await edit_or_reply(
        event,
        "<b>🔐 عناصر خزنتك السرية المشفرة</b>\n<blockquote>" + "\n".join(lines) + "\n\nلفتح عنصر: <code>.فتح خزنة الاسم | الباسورد</code></blockquote>\n" + RIGHTS_BOX,
        parse_mode="html",
    )


@rthon_bot.rthon_cmd(pattern=r"كشف رابط\s+(\S+)$", command=("كشف رابط", plugin_category))
async def inspect_link_cmd(event):
    url = event.pattern_match.group(1).strip()
    if not url.startswith(("http://", "https://")):
        url = "https://" + url
    status = await edit_or_reply(event, "🛡️ **جاري فحص الرابط وتتبع التحويلات...**")
    suspicious_kw = ("login", "verify", "free-nitro", "gift", "claim", "airdrop", "wallet-connect", "bit.ly", "tinyurl")
    risk_flags = [k for k in suspicious_kw if k in url.lower()]
    try:
        async with aiohttp.ClientSession(headers={"User-Agent": "Mozilla/5.0"}) as session:
            async with session.get(url, allow_redirects=True, timeout=aiohttp.ClientTimeout(total=10)) as resp:
                final_url = str(resp.url)
                code = resp.status
                ctype = resp.headers.get("Content-Type", "غير معروف").split(";")[0]
                ssl_ok = final_url.startswith("https://")
        verdict = "⚠️ رابط يحتوي إشارات تحذيرية — كن حذراً!" if (risk_flags or not ssl_ok) else "✅ الرابط يبدو آمناً ويستخدم HTTPS"
        await edit_or_reply(
            status,
            "<b>🛡️ تقرير فحص أمان الرابط</b>\n"
            "<blockquote>"
            f"• الرابط النهائي: <code>{html.escape(final_url[:140])}</code>\n"
            f"• كود الاستجابة: <code>{code}</code> | النوع: <code>{html.escape(ctype)}</code>\n"
            f"• تشفير HTTPS: <b>{'نعم 🔒' if ssl_ok else 'لا ⚠️'}</b>\n"
            f"• التقييم: <b>{verdict}</b>"
            "</blockquote>\n" + RIGHTS_BOX,
            parse_mode="html",
        )
    except Exception as exc:
        await edit_delete(status, f"❌ تعذر الوصول للرابط (قد يكون معطلاً أو محظوراً): `{exc}`")
