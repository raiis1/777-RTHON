"""
777 RTHON — Automatic Self-Destruct Photo & Video Saver to Saved Messages
Developer: @QQCQQC | Channel: @Source_R777
"""

from __future__ import annotations

import os
from datetime import datetime

import pytz
from telethon import events
from telethon.errors import FloodWaitError

from rthon import rthon_bot
from ..core.managers import edit_or_reply
from ..sql_helper.globals import addgvar, delgvar, gvarstatus

plugin_category = "الادوات"
IRAQ_TZ = pytz.timezone("Asia/Baghdad")
_VAR_AUTO_SD = "RTHON_AUTO_SELF_DESTRUCT_SAVE"
_SEEN_MSG_IDS: set[tuple[int, int]] = set()


def _is_enabled() -> bool:
    return str(gvarstatus(_VAR_AUTO_SD) or "").strip().lower() in ("1", "true", "on", "yes")


def _is_self_destruct_media(msg) -> bool:
    """Detect timed / self-destruct photos or videos in Telegram."""
    if not msg or not getattr(msg, "media", None):
        return False
    ttl = getattr(msg, "ttl_seconds", None)
    if ttl and int(ttl) > 0:
        return True
    media = msg.media
    media_ttl = getattr(media, "ttl_seconds", None)
    if media_ttl and int(media_ttl) > 0:
        return True
    return False


@rthon_bot.rthon_cmd(
    pattern="تفعيل الذاتيه$",
    command=("تفعيل الذاتيه", plugin_category),
    info={
        "header": "تفعيل الحفظ التلقائي للصور والفيديوهات الذاتية في الرسائل المحفوظة.",
        "usage": "{tr}تفعيل الذاتيه",
    },
)
async def enable_auto_self_destruct(event):
    addgvar(_VAR_AUTO_SD, "on")
    await edit_or_reply(
        event,
        "<blockquote>✅ <b>تم تفعيل حفظ الذاتية التلقائي بنجاح</b>\n"
        "• الوجهة: <code>الرسائل المحفوظة (Saved Messages)</code>\n"
        "• الأنواع: <code>صور وفيديوهات ذاتية تلقائياً</code>\n"
        "👨‍💻 المطور: @QQCQQC | 📢 @Source_R777</blockquote>",
        parse_mode="html",
    )


@rthon_bot.rthon_cmd(
    pattern="تعطيل الذاتيه$",
    command=("تعطيل الذاتيه", plugin_category),
    info={
        "header": "تعطيل الحفظ التلقائي للصور والفيديوهات الذاتية.",
        "usage": "{tr}تعطيل الذاتيه",
    },
)
async def disable_auto_self_destruct(event):
    delgvar(_VAR_AUTO_SD)
    await edit_or_reply(
        event,
        "<blockquote>❌ <b>تم تعطيل حفظ الذاتية التلقائي</b>\n"
        "👨‍💻 المطور: @QQCQQC | 📢 @Source_R777</blockquote>",
        parse_mode="html",
    )


@rthon_bot.rthon_cmd(
    pattern="حالة الذاتيه$",
    command=("حالة الذاتيه", plugin_category),
    info={
        "header": "عرض حالة الحفظ التلقائي للصور والفيديوهات الذاتية.",
        "usage": "{tr}حالة الذاتيه",
    },
)
async def status_auto_self_destruct(event):
    state = "مفعّل ✅" if _is_enabled() else "معطّل ❌"
    await edit_or_reply(
        event,
        f"<blockquote>🛡️ <b>حالة حفظ الذاتية التلقائي:</b> <code>{state}</code>\n"
        f"👨‍💻 المطور: @QQCQQC | 📢 @Source_R777</blockquote>",
        parse_mode="html",
    )


@rthon_bot.on(events.NewMessage(incoming=True))
async def auto_save_self_destruct_listener(event):
    if not _is_enabled():
        return
    msg = event.message
    if not _is_self_destruct_media(msg):
        return
    msg_uid = (event.chat_id, msg.id)
    if msg_uid in _SEEN_MSG_IDS:
        return
    _SEEN_MSG_IDS.add(msg_uid)
    if len(_SEEN_MSG_IDS) > 2000:
        _SEEN_MSG_IDS.clear()

    tmp_path = None
    try:
        os.makedirs("data/temp", exist_ok=True)
        tmp_path = await msg.download_media(file="data/temp/auto_sd_")
        if not tmp_path or not os.path.exists(tmp_path):
            return
        now_str = datetime.now(IRAQ_TZ).strftime("%Y-%m-%d %I:%M %p")
        sender = await event.get_sender()
        sender_name = getattr(sender, "first_name", None) or "مستخدم"
        sender_id = getattr(sender, "id", "غير معروف")
        caption = (
            f"<blockquote>📸 <b>حفظ ذاتية تلقائي — 777 RTHON</b>\n"
            f"• المرسل: <code>{sender_name}</code> (<code>{sender_id}</code>)\n"
            f"• الوقت: <code>{now_str}</code>\n"
            f"👨‍💻 المطور: @QQCQQC | 📢 @Source_R777</blockquote>"
        )
        await rthon_bot.send_file("me", tmp_path, caption=caption, parse_mode="html")
    except FloodWaitError as fwe:
        await asyncio.sleep(fwe.seconds + 1)
    except Exception:
        pass
    finally:
        if tmp_path and os.path.exists(tmp_path):
            try:
                os.remove(tmp_path)
            except OSError:
                pass
