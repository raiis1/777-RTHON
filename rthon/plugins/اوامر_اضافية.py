"""
777 RTHON — Extra Smart Commands (Live Currency, Gold, Personal Notes, Encoding, Decisions)
Developer: @QQCQQC | Channel: @Source_R777
"""

from __future__ import annotations

import base64
import json
import random

import aiohttp

from rthon import rthon_bot
from ..core.managers import edit_or_reply
from ..sql_helper.globals import addgvar, gvarstatus

plugin_category = "الادوات"
_NOTES_KEY = "RTHON_USER_NOTES_JSON"


def _load_notes() -> dict[str, str]:
    raw = gvarstatus(_NOTES_KEY)
    if not raw:
        return {}
    try:
        return json.loads(raw)
    except Exception:
        return {}


def _save_notes(notes: dict[str, str]) -> None:
    addgvar(_NOTES_KEY, json.dumps(notes, ensure_ascii=False))


@rthon_bot.rthon_cmd(pattern="عملة ([0-9.]+) ([A-Za-z]{3}) ([A-Za-z]{3})$", command=("عملة", plugin_category))
async def currency_convert_cmd(event):
    amount = float(event.pattern_match.group(1))
    src = event.pattern_match.group(2).upper()
    dst = event.pattern_match.group(3).upper()
    url = f"https://open.er-api.com/v6/latest/{src}"
    try:
        async with aiohttp.ClientSession() as session:
            async with session.get(url, timeout=aiohttp.ClientTimeout(total=10)) as resp:
                data = await resp.json()
        rates = data.get("rates", {})
        if dst not in rates:
            return await edit_or_reply(event, f"❌ رمز العملة `{dst}` غير مدعوم.")
        converted = amount * float(rates[dst])
        await edit_or_reply(
            event,
            f"<blockquote>💱 <b>تحويل العملات — 777 RTHON</b>\n"
            f"• المبلغ: <code>{amount:,.2f} {src}</code>\n"
            f"• النتيجة: <code>{converted:,.2f} {dst}</code>\n"
            f"• السعر: <code>1 {src} = {rates[dst]:,.4f} {dst}</code></blockquote>",
            parse_mode="html",
        )
    except Exception as exc:
        await edit_or_reply(event, f"❌ تعذر جلب سعر الصرف: `{exc}`")


@rthon_bot.rthon_cmd(pattern="ذهب$", command=("ذهب", plugin_category))
async def gold_price_cmd(event):
    url = "https://api.gold-api.com/price/XAU"
    url_ag = "https://api.gold-api.com/price/XAG"
    try:
        async with aiohttp.ClientSession() as session:
            async with session.get(url, timeout=aiohttp.ClientTimeout(total=10)) as r1:
                g = await r1.json()
            async with session.get(url_ag, timeout=aiohttp.ClientTimeout(total=10)) as r2:
                s = await r2.json()
        gold = g.get("price", "غير متاح")
        silver = s.get("price", "غير متاح")
        await edit_or_reply(
            event,
            f"<blockquote>🥇 <b>أسعار المعادن المباشرة</b>\n"
            f"• الذهب (XAU/USD): <code>${gold}</code>\n"
            f"• الفضة (XAG/USD): <code>${silver}</code>\n"
            f"</blockquote>\n<blockquote>👨‍💻 @QQCQQC | 📢 @Source_R777</blockquote>",
            parse_mode="html",
        )
    except Exception as exc:
        await edit_or_reply(event, f"❌ تعذر جلب سعر الذهب حالياً: `{exc}`")


@rthon_bot.rthon_cmd(pattern="ملاحظة (\\S+) ([\\s\\S]+)", command=("ملاحظة", plugin_category))
async def add_note_cmd(event):
    key = event.pattern_match.group(1).strip()
    val = event.pattern_match.group(2).strip()
    notes = _load_notes()
    notes[key] = val
    _save_notes(notes)
    await edit_or_reply(event, f"✅ تم حفظ الملاحظة `#{key}` بنجاح.")


@rthon_bot.rthon_cmd(pattern="ملاحظاتي$", command=("ملاحظاتي", plugin_category))
async def list_notes_cmd(event):
    notes = _load_notes()
    if not notes:
        return await edit_or_reply(event, "📝 لا توجد ملاحظات محفوظة بعد. استخدم `.ملاحظة اسم النص`.")
    lines = [f"• <b>{k}</b>: {v}" for k, v in notes.items()]
    await edit_or_reply(
        event,
        "<blockquote>📝 <b>ملاحظاتك المحفوظة:</b>\n" + "\n".join(lines) + "</blockquote>",
        parse_mode="html",
    )


@rthon_bot.rthon_cmd(pattern="حذف_ملاحظة (\\S+)$", command=("حذف_ملاحظة", plugin_category))
async def del_note_cmd(event):
    key = event.pattern_match.group(1).strip()
    notes = _load_notes()
    if key not in notes:
        return await edit_or_reply(event, f"❌ لا توجد ملاحظة باسم `{key}`.")
    del notes[key]
    _save_notes(notes)
    await edit_or_reply(event, f"🗑️ تم حذف الملاحظة `#{key}`.")


@rthon_bot.rthon_cmd(pattern="تشفير_نص ([\\s\\S]+)", command=("تشفير_نص", plugin_category))
async def encode_b64_cmd(event):
    raw = event.pattern_match.group(1).strip().encode("utf-8")
    enc = base64.urlsafe_b64encode(raw).decode("ascii")
    await edit_or_reply(event, f"🔒 **النص المشفر:**\n`{enc}`")


@rthon_bot.rthon_cmd(pattern="فك_تشفير (\\S+)$", command=("فك_تشفير", plugin_category))
async def decode_b64_cmd(event):
    enc = event.pattern_match.group(1).strip().encode("ascii")
    try:
        dec = base64.urlsafe_b64decode(enc).decode("utf-8")
        await edit_or_reply(event, f"🔓 **النص الأصلي:**\n`{dec}`")
    except Exception:
        await edit_or_reply(event, "❌ نص التشفير غير صالح.")


@rthon_bot.rthon_cmd(pattern="اختيار ([\\s\\S]+)", command=("اختيار", plugin_category))
async def choose_cmd(event):
    raw = event.pattern_match.group(1)
    opts = [x.strip() for x in raw.split("|") if x.strip()]
    if len(opts) < 2:
        return await edit_or_reply(event, "❌ اكتب خيارين على الأقل وبينهم `|` مثل: `.اختيار بيتزا | بركر`")
    await edit_or_reply(event, f"🎯 **اختياري لك:** `{random.choice(opts)}`")


@rthon_bot.rthon_cmd(pattern="تقييم ([\\s\\S]+)", command=("تقييم", plugin_category))
async def rate_cmd(event):
    thing = event.pattern_match.group(1).strip()
    score = random.randint(1, 10)
    stars = "⭐" * score
    await edit_or_reply(event, f"📊 **تقييم `{thing}`:**\n{stars} **`{score}/10`**")


@rthon_bot.rthon_cmd(pattern="اقتباس ([\\s\\S]+)", command=("اقتباس", plugin_category))
async def quote_box_cmd(event):
    txt = event.pattern_match.group(1).strip()
    await edit_or_reply(event, f"<blockquote expandable>{txt}</blockquote>", parse_mode="html")
