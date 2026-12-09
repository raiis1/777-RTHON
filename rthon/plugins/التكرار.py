# -*- coding: utf-8 -*-
"""
777 RTHON — Pro Anti-Ban Local & Remote Repeat Engine (التكرار.py)
يدعم: .تكرار [رابط/يوزر/آيدي] <العدد> <الوقت> <النص/بالرد> + نص متغير بـ ||
+ درع منع الحظر الذكي (تأخير بشري + استراحة تلقائية + بصمة مخفية + كشف فلود)
Developer: @QQCQQC | Channel: @Source_R777
"""

from __future__ import annotations

import asyncio
import html
import random
import re
import time

from telethon.errors import (
    ChannelPrivateError,
    ChatWriteForbiddenError,
    FloodWaitError,
    PeerFloodError,
    SlowModeWaitError,
    UserBannedInChannelError,
)
from telethon.tl import functions, types
from telethon.tl.functions.messages import CheckChatInviteRequest, GetStickerSetRequest, ImportChatInviteRequest

from rthon import rthon_bot
from ..core.managers import edit_delete, edit_or_reply
from ..helpers.tools import media_type
from ..helpers.utils import _rthonutils
from ..sql_helper.globals import addgvar, delgvar, gvarstatus

plugin_category = "الخدمات"
RIGHTS_BOX = "<blockquote>👨‍💻 @QQCQQC | 📢 @Source_R777</blockquote>"

# Anti-Ban Shield profiles shared across Repeat, Super & Broadcast
SAFETY_PROFILES = {
    "high": {
        "ar": "عالي (حماية قصوى 🛡️)",
        "min_delay": 3.0,
        "jitter_min": 0.18,
        "jitter_max": 0.42,
        "batch_every": 12,
        "batch_rest": (15.0, 25.0),
        "max_count": 200,
        "anti_dup": True,
    },
    "medium": {
        "ar": "متوسط (متوازن ⚡)",
        "min_delay": 2.0,
        "jitter_min": 0.12,
        "jitter_max": 0.28,
        "batch_every": 18,
        "batch_rest": (10.0, 16.0),
        "max_count": 300,
        "anti_dup": True,
    },
    "fast": {
        "ar": "سريع (حذر ⚠️)",
        "min_delay": 1.2,
        "jitter_min": 0.06,
        "jitter_max": 0.16,
        "batch_every": 25,
        "batch_rest": (6.0, 10.0),
        "max_count": 400,
        "anti_dup": False,
    },
}

_ZW_CHARS = ("\u200b", "\u200c", "\u200d", "\ufeff")

_REPEAT_REGISTRY: dict[int, dict] = {}
_REPEAT_SEQ = 0
_REPEAT_STATS = {"sent": 0, "floods": 0}


def get_safety_profile() -> tuple[str, dict]:
    lvl = (gvarstatus("SUPER_SAFETY_LEVEL") or "high").strip().lower()
    if lvl not in SAFETY_PROFILES:
        lvl = "high"
    return lvl, SAFETY_PROFILES[lvl]


def parse_duration(token: str) -> float | None:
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


def fmt_duration(sec: float) -> str:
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


def is_target_token(tok: str) -> bool:
    t = tok.strip()
    if not t:
        return False
    if t.startswith(("@", "https://t.me/", "http://t.me/", "t.me/", "https://telegram.me/", "telegram.me/")):
        return True
    if re.fullmatch(r"-100\d{6,15}", t) or re.fullmatch(r"-\d{6,15}", t):
        return True
    return False


async def resolve_target_chat(client, token: str) -> tuple[int | None, int | None, str, str | None]:
    """
    Resolves @username, https://t.me/group, https://t.me/group/topic_id,
    https://t.me/c/12345/topic_id, https://t.me/+inviteHash, or numeric chat ID.
    Returns: (chat_id, topic_reply_id, display_title, error_msg)
    """
    raw = token.strip()
    topic_id: int | None = None

    # 1) Private supergroup / channel link: t.me/c/<id>/<topic_or_msg>
    m_priv = re.match(r"^(?:https?://)?(?:t|telegram)\.me/c/(\d+)(?:/(\d+))?", raw, re.I)
    if m_priv:
        cid = int(f"-100{m_priv.group(1)}")
        if m_priv.group(2):
            topic_id = int(m_priv.group(2))
        try:
            ent = await client.get_entity(cid)
            title = getattr(ent, "title", None) or str(cid)
            return cid, topic_id, title, None
        except Exception as exc:
            return None, None, "", f"تأكد أنك منضم لهذه المجموعة الخاصة: `{exc}`"

    # 2) Private invite link: t.me/+HASH or t.me/joinchat/HASH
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
                title = getattr(ent, "title", None) or str(ent.id)
                cid = int(f"-100{ent.id}") if getattr(ent, "megagroup", False) or getattr(ent, "broadcast", False) else ent.id
                return cid, None, title, None
            return None, None, "", "تعذر استخراج المجموعة من رابط الدعوة."
        except Exception as exc:
            return None, None, "", f"تعذر فتح رابط الدعوة: `{exc}`"

    # 3) Public link: t.me/username or t.me/username/topic_id
    m_pub = re.match(r"^(?:https?://)?(?:t|telegram)\.me/([A-Za-z][A-Za-z0-9_]{3,})(?:/(\d+))?", raw, re.I)
    if m_pub:
        uname = m_pub.group(1)
        if m_pub.group(2):
            topic_id = int(m_pub.group(2))
        try:
            ent = await client.get_entity(uname)
            title = getattr(ent, "title", None) or getattr(ent, "first_name", None) or f"@{uname}"
            cid = await client.get_peer_id(ent)
            return cid, topic_id, title, None
        except Exception as exc:
            return None, None, "", f"تعذر العثور على `@{uname}`: `{exc}`"

    # 4) @username or numeric ID
    ref: int | str = int(raw) if re.fullmatch(r"-?\d+", raw) else raw
    try:
        ent = await client.get_entity(ref)
        title = getattr(ent, "title", None) or getattr(ent, "first_name", None) or str(raw)
        cid = await client.get_peer_id(ent)
        return cid, None, title, None
    except Exception as exc:
        return None, None, "", f"تعذر الوصول إلى `{raw}`: `{exc}`"


def prepare_antiban_text(raw_text: str, step_idx: int, anti_dup: bool) -> str:
    """Supports rotating variants via '||' + invisible zero-width anti-duplicate fingerprint."""
    variants = [v.strip() for v in raw_text.split("||") if v.strip()]
    chosen = variants[step_idx % len(variants)] if variants else raw_text
    if anti_dup:
        salt = "".join(random.choices(_ZW_CHARS, k=2))
        return f"{chosen}{salt}"
    return chosen


def human_sleep_duration(base_delay: float, profile: dict) -> float:
    jitter = random.uniform(profile["jitter_min"], profile["jitter_max"])
    return max(profile["min_delay"], base_delay * (1.0 + jitter))


def get_active_repeat_tasks() -> list[dict]:
    return [it for it in _REPEAT_REGISTRY.values() if not it["task"].done()]


def stop_all_repeat_tasks() -> int:
    delgvar("spamwork")
    stopped = 0
    for item in list(_REPEAT_REGISTRY.values()):
        t = item["task"]
        if not t.done():
            t.cancel()
            stopped += 1
    _REPEAT_REGISTRY.clear()
    return stopped


async def spam_function(event, sandy, args_list, sleeptimem, sleeptimet, DelaySpam=False):
    _, prof = get_safety_profile()
    counter = min(prof["max_count"], int(args_list[0]))
    base_t = max(prof["min_delay"], float(sleeptimet))
    base_m = max(prof["min_delay"], float(sleeptimem))

    if len(args_list) >= 2 and str(args_list[1]).strip():
        spam_message = str(args_list[1])
        for i in range(counter):
            if gvarstatus("spamwork") is None:
                return
            try:
                txt = prepare_antiban_text(spam_message, i, prof["anti_dup"])
                if event.reply_to_msg_id and sandy:
                    await sandy.reply(txt)
                else:
                    await event.client.send_message(event.chat_id, txt)
                _REPEAT_STATS["sent"] += 1
            except PeerFloodError:
                await _alert_peerflood(event.client, "تكرار ميديا/نص")
                break
            except (FloodWaitError, SlowModeWaitError) as fw:
                _REPEAT_STATS["floods"] += 1
                await asyncio.sleep(fw.seconds + random.uniform(3.0, 6.0))
            except asyncio.CancelledError:
                return
            await asyncio.sleep(human_sleep_duration(base_t, prof))
    elif event.reply_to_msg_id and sandy and sandy.media:
        for i in range(counter):
            if gvarstatus("spamwork") is None:
                return
            try:
                cap = prepare_antiban_text(sandy.text or "", i, prof["anti_dup"]) if sandy.text else ""
                sent = await event.client.send_file(event.chat_id, sandy.media, caption=cap)
                await _rthonutils.unsavegif(event, sent)
                _REPEAT_STATS["sent"] += 1
            except PeerFloodError:
                await _alert_peerflood(event.client, "تكرار ميديا")
                break
            except (FloodWaitError, SlowModeWaitError) as fw:
                _REPEAT_STATS["floods"] += 1
                await asyncio.sleep(fw.seconds + random.uniform(3.0, 6.0))
            except asyncio.CancelledError:
                return
            await asyncio.sleep(human_sleep_duration(base_m, prof))
    elif event.reply_to_msg_id and sandy and sandy.text:
        for i in range(counter):
            if gvarstatus("spamwork") is None:
                return
            try:
                txt = prepare_antiban_text(sandy.text, i, prof["anti_dup"])
                await event.client.send_message(event.chat_id, txt)
                _REPEAT_STATS["sent"] += 1
            except PeerFloodError:
                await _alert_peerflood(event.client, "تكرار بالرد")
                break
            except (FloodWaitError, SlowModeWaitError) as fw:
                _REPEAT_STATS["floods"] += 1
                await asyncio.sleep(fw.seconds + random.uniform(3.0, 6.0))
            except asyncio.CancelledError:
                return
            await asyncio.sleep(human_sleep_duration(base_t, prof))


async def _alert_peerflood(client, src_label: str) -> None:
    stop_all_repeat_tasks()
    try:
        await client.send_message(
            "me",
            f"🛡️ <b>تنبيه درع منع الحظر — 777 RTHON</b>\n"
            f"<blockquote>• رصد السورس تحذير <code>PeerFlood</code> من تليغرام أثناء ({html.escape(src_label)}).\n"
            f"• تم إيقاف جميع مهام التكرار فوراً لحماية حسابك من الحظر! ✓\n"
            f"• يُنصح بالانتظار قليلاً وتفعيل <code>.امان السوبر عالي</code>.</blockquote>",
            parse_mode="html",
        )
    except Exception:
        pass


@rthon_bot.rthon_cmd(
    pattern=r"(?:تكرار الرساله|تكرار الرسالة|تكرار|سبام)(?:\s+([\s\S]*))?$",
    command=("تكرار", plugin_category),
    info={
        "header": "تكرار ذكي مضاد للحظر (بنفس المحادثة أو بأي كروب عبر الرابط/اليوزر/الآيدي)",
        "الاستخدام": [
            "{tr}تكرار <العدد> <الوقت> <النص>",
            "{tr}تكرار <رابط الكروب/@يوزر/آيدي> <العدد> <الوقت> <النص>",
            "{tr}تكرار <رابط الكروب> <العدد> <الوقت> (بالرد على رسالة/ميديا)",
        ],
    },
)
async def repeat_cmd(event):
    global _REPEAT_SEQ
    raw = (event.pattern_match.group(1) or "").strip()
    if raw.startswith(("ميديا", "ملصق")):
        return
    reply = await event.get_reply_message()
    lvl_key, prof = get_safety_profile()

    if not raw:
        return await edit_or_reply(
            event,
            "<b>🔁 محرك التكرار الذكي المضاد للحظر — 777 RTHON</b>\n"
            "<blockquote expandable>"
            "<b>📌 بنفس المحادثة:</b>\n"
            "• <code>.تكرار 10 15s السلام عليكم</code> (كل 15 ثانية)\n"
            "• <code>.تكرار 20 2m تذكير مهم</code> (كل دقيقتين)\n"
            "• بالرد على صورة/رسالة: <code>.تكرار 5 30s</code>\n\n"
            "<b>🌐 الإرسال لأي كروب أو قناة أو توبيك من مكانك:</b>\n"
            "• <code>.تكرار https://t.me/group 10 1m نصك هنا</code>\n"
            "• <code>.تكرار @group 15 30s اعلان 1 || اعلان 2</code>\n"
            "• <code>.تكرار -1001234567890 10 2m</code> (بالرد على ميديا)\n\n"
            "<b>🛡️ ميزات الحماية المفعّلة:</b>\n"
            f"• مستوى الأمان الحالي: <b>{prof['ar']}</b> (تغيير: <code>.امان السوبر عالي</code>)\n"
            "• تدوير نصوص متعددة تلقائياً عبر الفاصل <code>||</code>\n"
            "• تأخير بشري عشوائي + استراحة تلقائية + حماية فورية من الحظر\n"
            "• الإدارة: <code>.مهام التكرار</code> | <code>.ايقاف تكرار [رقم/الكل]</code>"
            "</blockquote>\n" + RIGHTS_BOX,
            parse_mode="html",
        )

    tokens = raw.split()
    target_cid = event.chat_id
    topic_id: int | None = None
    target_title = "الدردشة الحالية"
    remote_mode = False

    if tokens and is_target_token(tokens[0]):
        remote_mode = True
        target_tok = tokens[0]
        rest = raw[len(target_tok):].strip()
        cid, tid, ttl, err = await resolve_target_chat(event.client, target_tok)
        if err or cid is None:
            return await edit_delete(event, f"❌ {err}")
        target_cid, topic_id, target_title = cid, tid, ttl
    else:
        rest = raw

    parts = rest.split(maxsplit=2)
    if len(parts) < 2:
        return await edit_delete(
            event,
            "❌ صيغة ناقصة.\n• مثال محلي: `.تكرار 10 15s مرحبا`\n• مثال لكروب: `.تكرار https://t.me/group 10 2m مرحبا`",
        )

    first_tok, second_tok = parts[0], parts[1]
    text_msg = parts[2].strip() if len(parts) >= 3 else ""

    if first_tok.isdigit() and parse_duration(second_tok) is not None:
        count = max(1, min(prof["max_count"], int(first_tok)))
        base_delay = parse_duration(second_tok)
    elif parse_duration(first_tok) is not None and second_tok.isdigit():
        base_delay = parse_duration(first_tok)
        count = max(1, min(prof["max_count"], int(second_tok)))
    else:
        return await edit_delete(
            event,
            "❌ تأكد من كتابة العدد والوقت (مثل `10 30s` أو `10 2m` أو `10 2د`).",
        )

    if base_delay is None or base_delay < prof["min_delay"]:
        base_delay = prof["min_delay"]

    if not text_msg and not reply:
        return await edit_delete(event, "❌ اكتب النص بعد العدد والوقت أو رد على رسالة/ميديا لتكرارها.")

    _REPEAT_SEQ += 1
    task_id = _REPEAT_SEQ
    addgvar("spamwork", "true")

    meta = {
        "id": task_id,
        "chat_id": target_cid,
        "topic_id": topic_id,
        "title": target_title,
        "count": count,
        "sent": 0,
        "delay": base_delay,
        "delay_lbl": fmt_duration(base_delay),
        "preview": (text_msg or (reply.text if reply and reply.text else "ميديا"))[:32],
        "started": time.time(),
        "status": "يعمل ✓",
    }

    async def _worker():
        sent_since_rest = 0
        for step in range(count):
            if gvarstatus("spamwork") is None:
                meta["status"] = "متوقف"
                break
            _, cur_prof = get_safety_profile()
            try:
                send_kwargs = {"reply_to": topic_id} if topic_id else {}
                if text_msg:
                    payload = prepare_antiban_text(text_msg, step, cur_prof["anti_dup"])
                    await event.client.send_message(target_cid, payload, **send_kwargs)
                elif reply and reply.media:
                    cap = prepare_antiban_text(reply.text or "", step, cur_prof["anti_dup"]) if reply.text else ""
                    sent = await event.client.send_file(target_cid, reply.media, caption=cap, **send_kwargs)
                    await _rthonutils.unsavegif(event, sent)
                elif reply and reply.text:
                    payload = prepare_antiban_text(reply.text, step, cur_prof["anti_dup"])
                    await event.client.send_message(target_cid, payload, **send_kwargs)
                meta["sent"] += 1
                _REPEAT_STATS["sent"] += 1
                sent_since_rest += 1
                meta["status"] = "يعمل ✓"
            except PeerFloodError:
                meta["status"] = "توقف (حماية PeerFlood)"
                await _alert_peerflood(event.client, f"تكرار #{task_id} في {target_title}")
                break
            except (FloodWaitError, SlowModeWaitError) as fw:
                _REPEAT_STATS["floods"] += 1
                wait_s = fw.seconds + random.uniform(3.0, 6.0)
                meta["status"] = f"انتظار آمن {int(wait_s)}ث"
                await asyncio.sleep(wait_s)
                continue
            except (ChatWriteForbiddenError, ChannelPrivateError, UserBannedInChannelError):
                meta["status"] = "ممنوع الكتابة بالكروب"
                break
            except asyncio.CancelledError:
                meta["status"] = "ملغى"
                break
            except Exception as exc:
                meta["status"] = f"خطأ مؤقت: {str(exc)[:30]}"
                await asyncio.sleep(5.0)
                continue

            if step + 1 < count:
                if sent_since_rest >= cur_prof["batch_every"]:
                    sent_since_rest = 0
                    rest_s = random.uniform(*cur_prof["batch_rest"])
                    meta["status"] = f"استراحة حماية {int(rest_s)}ث"
                    await asyncio.sleep(rest_s)
                else:
                    await asyncio.sleep(human_sleep_duration(base_delay, cur_prof))
        if meta["sent"] >= count:
            meta["status"] = "مكتمل ✅"

    task = asyncio.create_task(_worker())
    meta["task"] = task
    _REPEAT_REGISTRY[task_id] = meta

    if remote_mode:
        topic_line = f"\n• التوبيك (Topic): <code>#{topic_id}</code>" if topic_id else ""
        await edit_or_reply(
            event,
            f"<b>🚀 تم تشغيل التكرار الذكي عن بُعد (مهمة <code>#{task_id}</code>)</b>\n"
            f"<blockquote>• الوجهة: <b>{html.escape(target_title)}</b> (<code>{target_cid}</code>){topic_line}\n"
            f"• العدد: <code>{count}</code> | الفاصل: <code>{meta['delay_lbl']}</code> (+تأخير بشري)\n"
            f"• درع الأمان: <b>{prof['ar']}</b>\n"
            f"• للإيقاف: <code>.ايقاف تكرار {task_id}</code> أو <code>.مهام التكرار</code></blockquote>\n" + RIGHTS_BOX,
            parse_mode="html",
        )
    else:
        try:
            await event.delete()
        except Exception:
            pass


@rthon_bot.rthon_cmd(
    pattern=r"مهام التكرار$",
    command=("مهام التكرار", plugin_category),
    info={"header": "عرض جميع مهام التكرار النشطة مع أرقامها ونسبة الإنجاز"},
)
async def list_repeat_tasks_cmd(event):
    active = get_active_repeat_tasks()
    _, prof = get_safety_profile()
    if not active:
        return await edit_or_reply(
            event,
            f"ℹ️ <b>لا توجد مهام تكرار نشطة حالياً.</b>\n<blockquote>• درع الأمان: <b>{prof['ar']}</b> | إجمالي المُرسل: <code>{_REPEAT_STATS['sent']}</code></blockquote>",
            parse_mode="html",
        )
    lines = [
        f"• <code>#{it['id']}</code> | <b>{html.escape(it['title'][:22])}</b> | <code>{it['sent']}/{it['count']}</code> | كل <code>{it['delay_lbl']}</code> | {it['status']}"
        for it in active
    ]
    await edit_or_reply(
        event,
        f"<b>🔁 مهام التكرار النشطة ({len(active)})</b>\n"
        f"<blockquote expandable>" + "\n".join(lines) + f"\n\n🛡️ الأمان: <b>{prof['ar']}</b>\n• إيقاف مهمة: <code>.ايقاف تكرار [رقم]</code> | الكل: <code>.ايقاف تكرار الكل</code></blockquote>\n" + RIGHTS_BOX,
        parse_mode="html",
    )


@rthon_bot.rthon_cmd(
    pattern=r"(?:ايقاف|إيقاف|انهاء|إنهاء|الغاء|إلغاء)\s+(?:تكرار|التكرار|سبام|السبام)(?:\s+(\S+))?$",
    command=("ايقاف تكرار", plugin_category),
    info={"header": "إيقاف التكرار بالدردشة الحالية أو برقم المهمة أو الكل", "usage": "{tr}ايقاف تكرار [رقم | الكل]"},
)
async def stop_repeat_cmd(event):
    arg = (event.pattern_match.group(1) or "").strip()
    stopped = 0
    if arg in ("الكل", "all"):
        stopped = stop_all_repeat_tasks()
    elif arg.lstrip("#").isdigit():
        tid = int(arg.lstrip("#"))
        item = _REPEAT_REGISTRY.pop(tid, None)
        if item and not item["task"].done():
            item["task"].cancel()
            stopped = 1
    else:
        for tid, item in list(_REPEAT_REGISTRY.items()):
            if item["chat_id"] == event.chat_id:
                if not item["task"].done():
                    item["task"].cancel()
                    stopped += 1
                _REPEAT_REGISTRY.pop(tid, None)
        if not get_active_repeat_tasks():
            delgvar("spamwork")

    await edit_or_reply(
        event,
        f"<b>⏹️ تم إيقاف التكرار بنجاح</b>\n"
        f"<blockquote>• المهام التي تم إيقافها: <code>{stopped}</code></blockquote>",
        parse_mode="html",
    )


@rthon_bot.rthon_cmd(
    pattern=r"تكرار ميديا ([\s\S]*)",
    command=("تكرار ميديا", plugin_category),
    info={"header": "تكرار ميديا أو رسالة بالرد بعدد محدد مع حماية ضد الحظر", "usage": "{tr}تكرار ميديا <العدد> [نص]"},
)
async def media_spammer(event):
    global _REPEAT_SEQ
    sandy = await event.get_reply_message()
    raw_args = (event.pattern_match.group(1) or "").strip().split(" ", 1)
    try:
        counter = int(raw_args[0])
    except Exception:
        return await edit_delete(event, "❌ اكتب العدد بشكل صحيح. مثال: `.تكرار ميديا 5` بالرد.")
    _, prof = get_safety_profile()
    counter = min(60, counter)
    sleeptimet = max(prof["min_delay"], 2.0)
    sleeptimem = max(prof["min_delay"], 2.5)
    await event.delete()
    addgvar("spamwork", "true")
    _REPEAT_SEQ += 1
    tid = _REPEAT_SEQ
    task = asyncio.create_task(spam_function(event, sandy, raw_args, sleeptimem, sleeptimet))
    _REPEAT_REGISTRY[tid] = {
        "id": tid, "chat_id": event.chat_id, "topic_id": None, "title": "ميديا محلية",
        "count": counter, "sent": 0, "delay": sleeptimem, "delay_lbl": fmt_duration(sleeptimem),
        "preview": "تكرار ميديا", "started": time.time(), "status": "يعمل ✓", "task": task,
    }


@rthon_bot.rthon_cmd(
    pattern=r"تكرار ملصق$",
    command=("تكرار ملصق", plugin_category),
    info={"header": "إرسال جميع ملصقات الحزمة بالرد على ملصق (آمن ضد الفلود)", "usage": "{tr}تكرار ملصق"},
)
async def stickerpack_spam(event):
    reply = await event.get_reply_message()
    if not reply or media_type(reply) != "Sticker":
        return await edit_delete(event, "`رد على أي ملصق لإرسال حزمة الملصقات كاملة.`")
    try:
        stickerset_attr = reply.document.attributes[1]
        rthon_event = await edit_or_reply(event, "`جاري جلب حزمة الملصقات...`")
    except Exception:
        return await edit_delete(event, "`الرسالة المرد عليها ليست ملصقاً صالحاً.`", 5)
    try:
        get_stickerset = await event.client(
            GetStickerSetRequest(
                types.InputStickerSetID(
                    id=stickerset_attr.stickerset.id,
                    access_hash=stickerset_attr.stickerset.access_hash,
                ),
                hash=0,
            )
        )
        reqd_sticker_set = await event.client(
            functions.messages.GetStickerSetRequest(
                stickerset=types.InputStickerSetShortName(short_name=get_stickerset.set.short_name),
                hash=0,
            )
        )
    except Exception:
        return await edit_delete(rthon_event, "`تعذر جلب حزمة هذا الملصق.`")

    _, prof = get_safety_profile()
    addgvar("spamwork", "true")
    for m in reqd_sticker_set.documents:
        if gvarstatus("spamwork") is None:
            return
        try:
            await event.client.send_file(event.chat_id, m)
        except (FloodWaitError, SlowModeWaitError) as fw:
            await asyncio.sleep(fw.seconds + 3)
        except PeerFloodError:
            break
        await asyncio.sleep(max(1.5, prof["min_delay"] * 0.6))
    await rthon_event.delete()


@rthon_bot.rthon_cmd(
    pattern=r"cspam ([\s\S]*)",
    command=("cspam", plugin_category),
    info={"header": "تكرار النص حرفاً بحرف", "usage": "{tr}cspam <text>"},
)
async def cspam_cmd(event):
    message = (event.pattern_match.group(1) or "").replace(" ", "")[:40]
    await event.delete()
    addgvar("spamwork", "true")
    for letter in message:
        if gvarstatus("spamwork") is None:
            return
        await event.respond(letter)
        await asyncio.sleep(random.uniform(1.2, 1.9))


@rthon_bot.rthon_cmd(
    pattern=r"wspam ([\s\S]*)",
    command=("wspam", plugin_category),
    info={"header": "تكرار النص كلمة بكلمة", "usage": "{tr}wspam <text>"},
)
async def wspam_cmd(event):
    words = (event.pattern_match.group(1) or "").split()[:40]
    await event.delete()
    addgvar("spamwork", "true")
    for word in words:
        if gvarstatus("spamwork") is None:
            return
        await event.respond(word)
        await asyncio.sleep(random.uniform(1.2, 1.9))
