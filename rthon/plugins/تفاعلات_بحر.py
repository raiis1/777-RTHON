"""
777 RTHON — Bahr Interactive Animations & Unique Utilities (Deduplicated)
Developer: @QQCQQC | Channel: @Source_R777
"""

from __future__ import annotations

import asyncio
import random

import aiohttp
from telethon.errors import FloodWaitError, MessageNotModifiedError
from telethon.tl.functions.channels import GetFullChannelRequest
from telethon.tl.functions.messages import GetFullChatRequest

from rthon import rthon_bot
from ..core.managers import edit_or_reply

plugin_category = "الترفيه"

_CLIPBOARD = {}


async def _play_anim(event, stages: list[str], final_msg: str, delay: float = 0.18) -> None:
    if not stages:
        return
    msg = await edit_or_reply(event, stages[0])
    for stage in stages[1:]:
        await asyncio.sleep(delay)
        try:
            await msg.edit(stage)
        except FloodWaitError as fwe:
            await asyncio.sleep(fwe.seconds)
            await msg.edit(stage)
        except (MessageNotModifiedError, Exception):
            pass
    try:
        await msg.edit(final_msg)
    except Exception:
        pass


# ==================== أدوات فريدة من بحر 777 ====================

@rthon_bot.rthon_cmd(pattern="تشغيل$", command=("تشغيل", plugin_category))
async def quick_alive(event):
    await edit_or_reply(
        event,
        "<blockquote>✅ <b>سورس 777 RTHON يعمل بكفاءة 100%</b>\n👨‍💻 المطور: @QQCQQC | 📢 @Source_R777</blockquote>",
        parse_mode="html",
    )


@rthon_bot.rthon_cmd(pattern="تهجي ([\\s\\S]+)", command=("تهجي", plugin_category))
async def typewriter_cmd(event):
    text = event.pattern_match.group(1).strip()[:80]
    msg = await edit_or_reply(event, "✍️")
    for i in range(1, len(text) + 1):
        await asyncio.sleep(0.08)
        try:
            await msg.edit(text[:i])
        except FloodWaitError as fwe:
            await asyncio.sleep(fwe.seconds)
        except Exception:
            pass
    await msg.edit(f"✍️ {text}")


@rthon_bot.rthon_cmd(pattern="حافظة$", command=("حافظة", plugin_category))
async def copy_clipboard_cmd(event):
    if not event.is_reply:
        return await edit_or_reply(event, "❌ ردّ على رسالة لنسخها إلى الحافظة.")
    _CLIPBOARD[event.sender_id] = await event.get_reply_message()
    await edit_or_reply(event, "✅ تم نسخ الرسالة إلى الحافظة. استخدم `.لصق` في أي محادثة.")


@rthon_bot.rthon_cmd(pattern="لصق$", command=("لصق", plugin_category))
async def paste_clipboard_cmd(event):
    saved = _CLIPBOARD.get(event.sender_id)
    if not saved:
        return await edit_or_reply(event, "❌ الحافظة فارغة. استخدم `.حافظة` بالرد على رسالة أولاً.")
    try:
        await event.client.forward_messages(event.chat_id, saved)
        await event.delete()
    except Exception as exc:
        await edit_or_reply(event, f"❌ فشل اللصق: `{exc}`")


@rthon_bot.rthon_cmd(pattern="ترجم (\\w+) ([\\s\\S]+)", command=("ترجم", plugin_category))
async def translate_cmd(event):
    lang = event.pattern_match.group(1).lower()
    text = event.pattern_match.group(2).strip()
    url = "https://translate.googleapis.com/translate_a/single"
    params = {"client": "gtx", "sl": "auto", "tl": lang, "dt": "t", "q": text}
    try:
        async with aiohttp.ClientSession() as session:
            async with session.get(url, params=params, timeout=aiohttp.ClientTimeout(total=10)) as resp:
                if resp.status != 200:
                    return await edit_or_reply(event, "❌ تعذر الاتصال بخدمة الترجمة.")
                data = await resp.json()
                translated = "".join(part[0] for part in data[0] if part and part[0])
        await edit_or_reply(
            event,
            f"<blockquote>🌐 <b>الترجمة ({lang.upper()}):</b>\n{translated}</blockquote>",
            parse_mode="html",
        )
    except Exception as exc:
        await edit_or_reply(event, f"❌ خطأ في الترجمة: `{exc}`")


@rthon_bot.rthon_cmd(pattern="مؤقت (\\d+) ([\\s\\S]+)", command=("مؤقت", plugin_category))
async def timer_cmd(event):
    seconds = int(event.pattern_match.group(1))
    text = event.pattern_match.group(2).strip()
    if seconds < 1 or seconds > 86400:
        return await edit_or_reply(event, "❌ المدة المسموحة من 1 إلى 86400 ثانية.")
    await edit_or_reply(event, f"⏰ تم ضبط المؤقت لمدة `{seconds}` ثانية.")

    async def _run_timer():
        await asyncio.sleep(seconds)
        await rthon_bot.send_message("me", f"⏰ **تنبيه المؤقت (777 RTHON):**\n\n{text}")

    asyncio.create_task(_run_timer())


@rthon_bot.rthon_cmd(pattern="قروب$", command=("قروب", plugin_category))
async def group_quick_info(event):
    if event.is_private:
        return await edit_or_reply(event, "❌ هذا الأمر يعمل في المجموعات والقنوات فقط.")
    try:
        chat = await event.get_chat()
        count = "غير متاح"
        try:
            full = await event.client(GetFullChannelRequest(chat))
            count = full.full_chat.participants_count
        except Exception:
            try:
                full = await event.client(GetFullChatRequest(chat.id))
                count = full.full_chat.participants_count
            except Exception:
                pass
        await edit_or_reply(
            event,
            f"<blockquote>👥 <b>معلومات المجموعة</b>\n"
            f"• الاسم: <code>{getattr(chat, 'title', 'غير معروف')}</code>\n"
            f"• الآيدي: <code>{event.chat_id}</code>\n"
            f"• الأعضاء: <code>{count}</code>\n"
            f"📢 @Source_R777 | 👨‍💻 @QQCQQC</blockquote>",
            parse_mode="html",
        )
    except Exception as exc:
        await edit_or_reply(event, f"❌ تعذر جلب المعلومات: `{exc}`")


@rthon_bot.rthon_cmd(pattern="رمي_نرد$", command=("رمي_نرد", plugin_category))
async def roll_dice_quick(event):
    await edit_or_reply(event, f"🎲 النتيجة: {random.choice(['⚀', '⚁', '⚂', '⚃', '⚄', '⚅'])}")


# ==================== تفاعلات ورسوم متحركة فريدة (39 أمراً) ====================

_ANIMATIONS = {
    "بوسه": (["💋", "💋💋", "💋💋💋", "💋💋💋💋", "💋💋💋💋💋"], "💋 قبلة حارة لك! 💋", 0.2),
    "عناق": (["🤗", "🤗🤗", "🤗🤗🤗", "🤗🤗🤗🤗", "🤗🤗🤗🤗🤗"], "🤗 عناق دافئ لك! 🤗", 0.2),
    "وردة": (["🌹", "🌹🌹", "🌹🌹🌹", "🌹🌹🌹🌹", "🌹🌹🌹🌹🌹"], "🌹 وردة حمراء لك! 🌹", 0.2),
    "نسافر": (["✈️"] + [" " * i + "✈️" for i in range(2, 24, 3)], "✈️ هيا نسافر معاً! ✈️", 0.15),
    "نلعب": (["🎮", "🎮🎲", "🎲🎮", "🎮🎲🎮", "🎉"], "🎮 هيا نلعب معاً! 🎮", 0.2),
    "زرافه": (["🦒"] + [" " * i + "🦒" for i in range(2, 20, 3)], "🦒 زرافة جميلة وطويلة! 🦒", 0.15),
    "هاك": (["💻", "💻⚡", "⚡💻⚡", "🔓", "✅"], "✅ تم الاختراق بنجاح! 💻", 0.2),
    "طيارة": (["✈️"] + [" " * i + "✈️" for i in range(2, 24, 3)], "✈️ تحليق ناجح!", 0.15),
    "سيارة": (["🚗"] + [" " * i + "🚗💨" for i in range(2, 24, 3)], "🚗 سيارة مسرعة!", 0.15),
    "صاروخ": (["🚀"] + [" " * i + "🚀🔥" for i in range(2, 24, 3)], "🚀 انطلاق صاروخي!", 0.15),
    "قنبلة": (["💣", "💣.", "💣..", "💣...", "💥", "💨"], "💥 بووم! انفجار ضخم!", 0.25),
    "اسد": (["🦁", "🦁🦁", "🦁👑", "👑🦁👑"], "🦁 ملك الغابة!", 0.2),
    "فراشة": (["🦋", "  🦋", "    🦋", "      🦋", "    🦋", "  🦋"], "🦋 فراشة جميلة!", 0.18),
    "طائر": (["🐦"] + [" " * i + "🐦" for i in range(2, 20, 3)], "🐦 طائر يحلق!", 0.15),
    "حصان": (["🐎"] + [" " * i + "🐎💨" for i in range(2, 20, 3)], "🐎 حصان سريع!", 0.15),
    "فيل": (["🐘", "🐘🐘", "🐘🐘🐘", "🐘🐘🐘🐘"], "🐘 فيل ضخم!", 0.2),
    "ديناصور": (["🦕", "🦕🦕", "🦕🦕🦕", "🦕🦕🦕🦕"], "🦕 ديناصور عملاق!", 0.2),
    "تنين": (["🐉", "🐉🔥", "🐉🔥🔥", "🐉🔥🔥🔥"], "🐉 تنين ينفث النار!", 0.2),
    "شلال": (["💧", "💧💧", "💧💧💧", "💧💧💧💧", "🌊"], "🌊 شلال ماء رائع!", 0.2),
    "نافورة": (["⛲", "⛲💧", "⛲💧💧", "⛲💧💧💧"], "⛲ نافورة جميلة!", 0.2),
    "نجوم": (["⭐", "⭐⭐", "⭐⭐⭐", "⭐⭐⭐⭐", "🌟"], "🌟 سماء مليئة بالنجوم!", 0.2),
    "بحر": (["🌊", "🌊🌊", "🌊🌊🌊", "🌊🌊🌊🌊"], "🌊 بحر 777 الواسع!", 0.2),
    "شمس": (["☀️", "🌞", "☀️", "🌞"], "☀️ شمس مشرقة!", 0.2),
    "برق": (["⚡", "⚡⚡", "⚡⚡⚡", "⚡⚡⚡⚡"], "⚡ صاعقة قوية!", 0.18),
    "قوس_قزح": (["🔴", "🟠", "🟡", "🟢", "🔵", "🟣", "🌈"], "🌈 قوس قزح جميل!", 0.2),
    "شمعة": (["🕯️", "🕯️.", "🕯️..", "🕯️...", "🎂"], "🕯️ شمعة أمل!", 0.25),
    "بالون": (["🎈", "🎈🎈", "🎈🎈🎈", "🎈🎈🎈🎈"], "🎈 بالونات فرح!", 0.2),
    "كعكة": (["🎂", "🎂🎂", "🎂🎂🎂", "🎂🎂🎂🎂"], "🎂 كعكة لذيذة!", 0.2),
    "هدية": (["🎁", "🎁🎁", "🎁🎁🎁", "🎁🎁🎁🎁"], "🎁 هدية قيمة!", 0.2),
    "تاج": (["👑", "👑👑", "👑👑👑", "👑👑👑👑"], "👑 تاج الملك!", 0.2),
    "علم": (["🏳️", "🏴", "🇮🇶", "🇸🇦", "🇪🇬"], "🇮🇶 راية ترفرف!", 0.2),
    "روبوت": (["🤖", "🤖🤖", "🤖🤖🤖", "🤖🤖🤖🤖"], "🤖 روبوت ذكي!", 0.2),
    "زومبي": (["🧟", "🧟🧟", "🧟🧟🧟", "🧟🧟🧟🧟"], "🧟 زومبي!", 0.2),
    "ساحر": (["🧙", "🧙🧙", "🧙🧙🧙", "🧙🧙🧙🧙"], "🧙 ساحر قدير!", 0.2),
    "جنية": (["🧚", "🧚🧚", "🧚🧚🧚", "🧚🧚🧚🧚"], "🧚 جنية ساحرة!", 0.2),
    "عملاق": (["🗿", "🗿🗿", "🗿🗿🗿", "🗿🗿🗿🗿"], "🗿 عملاق أسطوري!", 0.2),
    "قزم": (["🧝", "🧝🧝", "🧝🧝🧝", "🧝🧝🧝🧝"], "🧝 قزم جميل!", 0.2),
    "تزلج": (["🛹"] + [" " * i + "🛹" for i in range(2, 20, 3)], "🛹 تزلج رائع!", 0.15),
    "دراجة": (["🚴"] + [" " * i + "🚴" for i in range(2, 20, 3)], "🚴 دراجة هوائية!", 0.15),
}

_ANIM_PATTERN = "(" + "|".join(_ANIMATIONS.keys()) + ")$"


@rthon_bot.rthon_cmd(pattern=_ANIM_PATTERN, command=("تفاعلات_بحر", plugin_category))
async def bahr_animations_handler(event):
    key = event.pattern_match.group(1)
    stages, final_msg, delay = _ANIMATIONS[key]
    await _play_anim(event, stages, final_msg, delay=delay)
