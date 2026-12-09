"""
777 RTHON — Live Text Animations, Matrix, Fireworks & Fancy Typography
Developer: @QQCQQC | Channel: @Source_R777
"""

from __future__ import annotations

import asyncio
import html
import random

from rthon import rthon_bot
from ..core.managers import edit_delete, edit_or_reply

plugin_category = "مؤثرات_النصوص"
RIGHTS_BOX = "<blockquote>👨‍💻 @QQCQQC | 📢 @Source_R777</blockquote>"

UPSIDE_MAP = str.maketrans(
    "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789?!.",
    "ɐqɔpǝɟƃɥᴉɾʞlɯuodbɹsʇuʌʍxʎz∀qƆpƎℲפHIſʞ˥WNOԀQɹS┴∩ΛMX⅄Z0ƖᄅƐㄣϛ9ㄥ86¿¡˙",
)


async def _anim(event, frames: list[str], delay: float = 0.7):
    msg = await edit_or_reply(event, frames[0], parse_mode="html")
    for fr in frames[1:]:
        await asyncio.sleep(delay)
        try:
            await msg.edit(fr, parse_mode="html")
        except Exception:
            break


@rthon_bot.rthon_cmd(pattern=r"تأثير ماتريكس$", command=("تأثير ماتريكس", plugin_category), info={"header": "أنيميشن شاشة الماتريكس الخضراء"})
async def fx_matrix(e):
    frames = [
        "<pre>01001010 11010010 00101101\n10110010 01010110 11001001</pre>",
        "<pre>11010101 00110100 10101011\n00101110 11100010 01011100\n>> CONNECTING 777 RTHON...</pre>",
        "<pre>01011101 10010110 11010010\n>> ACCESS GRANTED ✓\n>> WELCOME TO THE MATRIX 🟢</pre>",
    ]
    await _anim(e, frames, 0.8)


@rthon_bot.rthon_cmd(pattern=r"تأثير برق$", command=("تأثير برق", plugin_category), info={"header": "أنيميشن عاصفة برق ورعد"})
async def fx_storm(e):
    await _anim(e, ["☁️☁️☁️☁️☁️", "⛈️⚡☁️⛈️☁️\n   ⚡", "⛈️⚡⚡⛈️⚡\n 💥 بوووم رعد!", "🌈☀️ صفى الجو بعد العاصفة!"], 0.7)


@rthon_bot.rthon_cmd(pattern=r"مسح الذاكرة$", command=("مسح الذاكرة", plugin_category), info={"header": "مقلب مسح ذاكرة الكروب بالأنيميشن"})
async def fx_wipe(e):
    await _anim(e, [
        "🧠 <b>جاري الاتصال بدماغ الشخص...</b>",
        "🧹 <b>جاري مسح الذاكرة... [███░░░░░░░] 30%</b>",
        "🧹 <b>جاري مسح الذكريات... [███████░░░] 70%</b>",
        "✨ <b>تم الفورمات 100%! هسه أنت منو وإحنا وين؟ 😂</b>",
    ], 0.85)


@rthon_bot.rthon_cmd(pattern=r"اختراق قلب$", command=("اختراق قلب", plugin_category), info={"header": "أنيميشن اختراق القلب بالحب"})
async def fx_hackheart(e):
    await _anim(e, [
        "💻 <b>جاري البحث عن ثغرة في القلب...</b>",
        "🔓 <b>تم تجاوز الجدار الناري 35% ❤️</b>",
        "💘 <b>تم تثبيت الحب بنجاح 100% — لا يمكن إلغاء التثبيت!</b>",
    ], 0.85)


@rthon_bot.rthon_cmd(pattern=r"تأثير تحميل(?:\s+([\s\S]+))?$", command=("تأثير تحميل", plugin_category), info={"header": "شريط تحميل متحرك من 0% إلى 100% لأي كلمة"})
async def fx_load(e):
    lbl = html.escape((e.pattern_match.group(1) or "الهيبة").strip()[:30])
    frames = [f"⏳ <b>جاري تحميل {lbl}...</b>\n<code>[{'█'*i}{'░'*(10-i)}] {i*10}%</code>" for i in (2, 5, 8, 10)]
    frames[-1] += "\n✅ <b>اكتمل التحميل بنجاح!</b>"
    await _anim(e, frames, 0.7)


@rthon_bot.rthon_cmd(pattern=r"اشارة مرور$", command=("اشارة مرور", plugin_category), info={"header": "أنيميشن إشارة المرور الحمراء والصفراء والخضراء"})
async def fx_traffic(e):
    await _anim(e, ["🔴 توقف!", "🟡 استعد...", "🟢 انطلق! 🏎️💨"], 0.85)


@rthon_bot.rthon_cmd(pattern=r"تأثير قطار$", command=("تأثير قطار", plugin_category), info={"header": "أنيميشن قطار سريع يعبر الشاشة"})
async def fx_train(e):
    await _anim(e, ["🚂🚃🚃🚃⠀⠀⠀⠀⠀⠀", "⠀⠀🚂🚃🚃🚃⠀⠀⠀⠀", "⠀⠀⠀⠀🚂🚃🚃🚃⠀⠀", "⠀⠀⠀⠀⠀⠀🚂🚃🚃🚃💨"], 0.65)


@rthon_bot.rthon_cmd(pattern=r"موجة بحر$", command=("موجة بحر", plugin_category), info={"header": "أنيميشن أمواج البحر الهادئة"})
async def fx_wave(e):
    await _anim(e, ["🌊⠀⠀⠀⠀⛵⠀⠀⠀⠀🌊", "⠀⠀🌊⠀⠀⛵⠀⠀🌊⠀⠀", "⠀⠀⠀⠀🌊⛵🌊⠀⠀⠀⠀", "🌊🌊🌊 777 RTHON 🌊🌊🌊"], 0.7)


@rthon_bot.rthon_cmd(pattern=r"تأثير مطر$", command=("تأثير مطر", plugin_category), info={"header": "أنيميشن المطر والغيوم"})
async def fx_rain(e):
    await _anim(e, ["☁️☁️☁️☁️\n💧⠀💧⠀", "🌧️🌧️🌧️🌧️\n💧💧💧💧", "🌧️🌧️🌧️🌧️\n☔️ أجواء شتوية رايقة ☕"], 0.75)


@rthon_bot.rthon_cmd(pattern=r"تأثير نجوم$", command=("تأثير نجوم", plugin_category), info={"header": "أنيميشن سماء مرصّعة بالنجوم والشهب"})
async def fx_stars(e):
    await _anim(e, ["🌑⠀✨⠀⠀⭐", "🌠⠀⠀✨⠀🌟⠀✨", "✨🌟⭐ ليلة مرصّعة بالنجوم ⭐🌟✨"], 0.75)


@rthon_bot.rthon_cmd(pattern=r"عد انفجار$", command=("عد انفجار", plugin_category), info={"header": "عد تنازلي 3-2-1 مع انفجار"})
async def fx_boom(e):
    await _anim(e, ["💣 <b>3...</b>", "💣 <b>2...</b>", "💣 <b>1...</b>", "💥🔥 <b>بوووووم!! انحرق الجو 😂🔥</b>"], 0.75)


@rthon_bot.rthon_cmd(pattern=r"نص مقلوب(?:\s+([\s\S]+))?$", command=("نص مقلوب", plugin_category), info={"header": "قلب النص الإنجليزي رأساً على عقب"})
async def fx_upside(e):
    t = (e.pattern_match.group(1) or "").strip()
    if not t and e.is_reply:
        rep = await e.get_reply_message(); t = (rep.raw_text or "").strip() if rep else ""
    if not t: return await edit_delete(e, "❌ اكتب نصاً لقلبه.")
    res = t.translate(UPSIDE_MAP)[::-1]
    await edit_or_reply(e, f"<code>{html.escape(res)}</code>", parse_mode="html")


@rthon_bot.rthon_cmd(pattern=r"نص متباعد(?:\s+([\s\S]+))?$", command=("نص متباعد", plugin_category), info={"header": "تباعد أحرف النص بأسلوب جمالي"})
async def fx_space(e):
    t = (e.pattern_match.group(1) or "").strip()
    if not t and e.is_reply:
        rep = await e.get_reply_message(); t = (rep.raw_text or "").strip() if rep else ""
    if not t: return await edit_delete(e, "❌ اكتب نصاً.")
    res = " ".join(list(t))
    await edit_or_reply(e, f"<code>{html.escape(res)}</code>", parse_mode="html")


@rthon_bot.rthon_cmd(pattern=r"صندوق فخم(?:\s+([\s\S]+))?$", command=("صندوق فخم", plugin_category), info={"header": "وضع النص داخل إطار مزخرف ملكي"})
async def fx_box(e):
    t = (e.pattern_match.group(1) or "").strip()
    if not t and e.is_reply:
        rep = await e.get_reply_message(); t = (rep.raw_text or "").strip() if rep else ""
    if not t: return await edit_delete(e, "❌ اكتب نصاً.")
    out = f"╔══════════════════╗\n   ✨ {html.escape(t)} ✨\n╚══════════════════╝"
    await edit_or_reply(e, f"<b>{out}</b>", parse_mode="html")


@rthon_bot.rthon_cmd(pattern=r"زخرفة احترافية(?:\s+([\s\S]+))?$", command=("زخرفة احترافية", plugin_category), info={"header": "توليد 12 زخرفة فخمة جاهزة للنسخ لأي اسم"})
async def fx_fancy12(e):
    t = (e.pattern_match.group(1) or "").strip()
    if not t: return await edit_delete(e, "❌ اكتب اسمك بعد الأمر: `.زخرفة احترافية علي`")
    s = html.escape(t)
    styles = [
        f"『 {s} 』", f"★彡 {s} 彡★", f"꧁༒ {s} ༒꧂", f"♛ {s} ♛",
        f"❖ {s} ❖", f"✦ {s} ✦", f"《 {s} 》", f"⚡ {s} ⚡",
        f"༺ {s} ༻", f"☬ {s} ☬", f"◈ {s} ◈", f"⦅ {s} ⦆",
    ]
    body = "\n".join(f"• <code>{x}</code>" for x in styles)
    await edit_or_reply(e, f"<b>✨ 12 زخرفة احترافية (اضغط للنسخ)</b>\n<blockquote>{body}</blockquote>\n" + RIGHTS_BOX, parse_mode="html")


@rthon_bot.rthon_cmd(pattern=r"سبويلر ذكي(?:\s+([\s\S]+))?$", command=("سبويلر ذكي", plugin_category), info={"header": "إرسال النص مخفياً بتأثير التشويش (Spoiler)"})
async def fx_spoiler(e):
    t = (e.pattern_match.group(1) or "").strip()
    if not t and e.is_reply:
        rep = await e.get_reply_message(); t = (rep.raw_text or "").strip() if rep else ""
    if not t: return await edit_delete(e, "❌ اكتب النص الذي تريد إخفاءه.")
    await edit_or_reply(e, f"<tg-spoiler>{html.escape(t)}</tg-spoiler>", parse_mode="html")
