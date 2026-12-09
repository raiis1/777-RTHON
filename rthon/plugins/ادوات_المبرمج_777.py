"""
777 RTHON — Pro Developer, Encoding, Hashing, JSON & Regex Suite
Developer: @QQCQQC | Channel: @Source_R777
"""

from __future__ import annotations

import base64
import difflib
import hashlib
import html
import json
import re
import secrets
import urllib.parse
import uuid

from rthon import rthon_bot
from ..core.managers import edit_delete, edit_or_reply

plugin_category = "ادوات_المبرمج"
RIGHTS_BOX = "<blockquote>👨‍💻 @QQCQQC | 📢 @Source_R777</blockquote>"

MORSE_MAP = {
    "A": ".-", "B": "-...", "C": "-.-.", "D": "-..", "E": ".", "F": "..-.", "G": "--.", "H": "....",
    "I": "..", "J": ".---", "K": "-.-", "L": ".-..", "M": "--", "N": "-.", "O": "---", "P": ".--.",
    "Q": "--.-", "R": ".-.", "S": "...", "T": "-", "U": "..-", "V": "...-", "W": ".--", "X": "-..-",
    "Y": "-.--", "Z": "--..", "0": "-----", "1": ".----", "2": "..---", "3": "...--", "4": "....-",
    "5": ".....", "6": "-....", "7": "--...", "8": "---..", "9": "----.", " ": "/",
}
MORSE_REV = {v: k for k, v in MORSE_MAP.items()}


async def _get_text(event) -> str:
    arg = (event.pattern_match.group(1) if event.pattern_match and event.pattern_match.lastindex else "") or ""
    if arg.strip():
        return arg.strip()
    if event.is_reply:
        rep = await event.get_reply_message()
        if rep and rep.raw_text:
            return rep.raw_text.strip()
    return ""


@rthon_bot.rthon_cmd(pattern=r"تشفير بيس64(?:\s+([\s\S]+))?$", command=("تشفير بيس64", plugin_category), info={"header": "تحويل النص إلى ترميز Base64"})
async def dev_b64e(e):
    t = await _get_text(e)
    if not t: return await edit_delete(e, "❌ اكتب نصاً أو ردّ على رسالة.")
    res = base64.b64encode(t.encode("utf-8")).decode("ascii")
    await edit_or_reply(e, f"<b>🔐 Base64 Encode</b>\n<blockquote><code>{html.escape(res)}</code></blockquote>\n" + RIGHTS_BOX, parse_mode="html")


@rthon_bot.rthon_cmd(pattern=r"فك بيس64(?:\s+([\s\S]+))?$", command=("فك بيس64", plugin_category), info={"header": "فك ترميز نص Base64"})
async def dev_b64d(e):
    t = await _get_text(e)
    if not t: return await edit_delete(e, "❌ أرسل كود Base64 أو ردّ عليه.")
    try:
        res = base64.b64decode(t.encode("ascii")).decode("utf-8", errors="replace")
    except Exception as exc:
        return await edit_delete(e, f"❌ كود Base64 غير صالح: `{exc}`")
    await edit_or_reply(e, f"<b>🔓 Base64 Decode</b>\n<blockquote><code>{html.escape(res)}</code></blockquote>\n" + RIGHTS_BOX, parse_mode="html")


@rthon_bot.rthon_cmd(pattern=r"تحويل ثنائي(?:\s+([\s\S]+))?$", command=("تحويل ثنائي", plugin_category), info={"header": "تحويل النص إلى أصفار وآحاد (Binary)"})
async def dev_bine(e):
    t = await _get_text(e)
    if not t: return await edit_delete(e, "❌ اكتب نصاً لتحويله.")
    res = " ".join(f"{b:08b}" for b in t.encode("utf-8"))[:3400]
    await edit_or_reply(e, f"<b>0️⃣1️⃣ النص بالنظام الثنائي (Binary)</b>\n<blockquote expandable><code>{res}</code></blockquote>\n" + RIGHTS_BOX, parse_mode="html")


@rthon_bot.rthon_cmd(pattern=r"فك ثنائي(?:\s+([\s\S]+))?$", command=("فك ثنائي", plugin_category), info={"header": "تحويل Binary (0/1) إلى نص مقروء"})
async def dev_bind(e):
    t = await _get_text(e)
    if not t: return await edit_delete(e, "❌ أرسل أرقاماً ثنائية.")
    try:
        bits = re.findall(r"[01]{8}", t)
        res = bytes(int(b, 2) for b in bits).decode("utf-8", errors="replace")
    except Exception as exc:
        return await edit_delete(e, f"❌ صيغة ثنائية غير صالحة: `{exc}`")
    await edit_or_reply(e, f"<b>🔓 فك النظام الثنائي</b>\n<blockquote><code>{html.escape(res)}</code></blockquote>\n" + RIGHTS_BOX, parse_mode="html")


@rthon_bot.rthon_cmd(pattern=r"تحويل هكس(?:\s+([\s\S]+))?$", command=("تحويل هكس", plugin_category), info={"header": "تحويل النص إلى ترميز Hexadecimal"})
async def dev_hexe(e):
    t = await _get_text(e)
    if not t: return await edit_delete(e, "❌ اكتب نصاً.")
    res = t.encode("utf-8").hex()
    await edit_or_reply(e, f"<b>🔷 Hex Encode</b>\n<blockquote><code>{res}</code></blockquote>\n" + RIGHTS_BOX, parse_mode="html")


@rthon_bot.rthon_cmd(pattern=r"فك هكس(?:\s+([\s\S]+))?$", command=("فك هكس", plugin_category), info={"header": "فك ترميز Hexadecimal إلى نص"})
async def dev_hexd(e):
    t = await _get_text(e)
    if not t: return await edit_delete(e, "❌ أرسل كود Hex.")
    try:
        res = bytes.fromhex(re.sub(r"\s+", "", t)).decode("utf-8", errors="replace")
    except Exception as exc:
        return await edit_delete(e, f"❌ كود Hex غير صالح: `{exc}`")
    await edit_or_reply(e, f"<b>🔓 Hex Decode</b>\n<blockquote><code>{html.escape(res)}</code></blockquote>\n" + RIGHTS_BOX, parse_mode="html")


@rthon_bot.rthon_cmd(pattern=r"كود مورس(?:\s+([\s\S]+))?$", command=("كود مورس", plugin_category), info={"header": "تحويل نص إنجليزي وأرقام إلى شفرة مورس"})
async def dev_morse_e(e):
    t = await _get_text(e)
    if not t: return await edit_delete(e, "❌ اكتب نصاً إنجليزياً.")
    res = " ".join(MORSE_MAP.get(c, c) for c in t.upper())
    await edit_or_reply(e, f"<b>📡 شفرة مورس</b>\n<blockquote><code>{html.escape(res)}</code></blockquote>\n" + RIGHTS_BOX, parse_mode="html")


@rthon_bot.rthon_cmd(pattern=r"فك مورس(?:\s+([\s\S]+))?$", command=("فك مورس", plugin_category), info={"header": "فك شفرة مورس إلى نص"})
async def dev_morse_d(e):
    t = await _get_text(e)
    if not t: return await edit_delete(e, "❌ أرسل شفرة مورس.")
    res = "".join(MORSE_REV.get(tok, tok) for tok in t.split())
    await edit_or_reply(e, f"<b>🔓 فك شفرة مورس</b>\n<blockquote><code>{html.escape(res)}</code></blockquote>\n" + RIGHTS_BOX, parse_mode="html")


@rthon_bot.rthon_cmd(pattern=r"هاش md5(?:\s+([\s\S]+))?$", command=("هاش md5", plugin_category), info={"header": "حساب بصمة MD5 لأي نص"})
async def dev_md5(e):
    t = await _get_text(e)
    if not t: return await edit_delete(e, "❌ اكتب نصاً.")
    h = hashlib.md5(t.encode("utf-8")).hexdigest()
    await edit_or_reply(e, f"<b>🔑 MD5 Hash</b>\n<blockquote><code>{h}</code></blockquote>\n" + RIGHTS_BOX, parse_mode="html")


@rthon_bot.rthon_cmd(pattern=r"هاش sha256(?:\s+([\s\S]+))?$", command=("هاش sha256", plugin_category), info={"header": "حساب بصمة SHA-256 الآمنة لأي نص"})
async def dev_sha256(e):
    t = await _get_text(e)
    if not t: return await edit_delete(e, "❌ اكتب نصاً.")
    h = hashlib.sha256(t.encode("utf-8")).hexdigest()
    await edit_or_reply(e, f"<b>🛡️ SHA-256 Hash</b>\n<blockquote><code>{h}</code></blockquote>\n" + RIGHTS_BOX, parse_mode="html")


@rthon_bot.rthon_cmd(pattern=r"تنسيق json(?:\s+([\s\S]+))?$", command=("تنسيق json", plugin_category), info={"header": "تجميل وفحص صحة كود JSON"})
async def dev_json(e):
    t = await _get_text(e)
    if not t: return await edit_delete(e, "❌ أرسل نص JSON أو ردّ عليه.")
    try:
        obj = json.loads(t)
        pretty = json.dumps(obj, ensure_ascii=False, indent=2)[:3500]
    except Exception as exc:
        return await edit_delete(e, f"❌ خطأ في بنية JSON:\n`{exc}`")
    await edit_or_reply(e, f"<b>🧩 JSON منسّق وصالح ✓</b>\n<pre>{html.escape(pretty)}</pre>\n" + RIGHTS_BOX, parse_mode="html")


@rthon_bot.rthon_cmd(pattern=r"فحص كلمة سر(?:\s+([\s\S]+))?$", command=("فحص كلمة سر", plugin_category), info={"header": "تقييم قوة كلمة المرور ومستوى الأمان"})
async def dev_pwcheck(e):
    t = await _get_text(e)
    if not t: return await edit_delete(e, "❌ اكتب كلمة مرور لفحصها.")
    score = 0
    tips = []
    if len(t) >= 12: score += 30
    elif len(t) >= 8: score += 18
    else: tips.append("اجعل طولها 12 حرفاً على الأقل")
    if re.search(r"[A-Z]", t): score += 18
    else: tips.append("أضف حروفاً كبيرة (A-Z)")
    if re.search(r"[a-z]", t): score += 17
    else: tips.append("أضف حروفاً صغيرة (a-z)")
    if re.search(r"\d", t): score += 17
    else: tips.append("أضف أرقاماً")
    if re.search(r"[^A-Za-z0-9]", t): score += 18
    else: tips.append("أضف رموزاً مثل !@#$%")
    lvl = "قوية جداً 🛡️" if score >= 85 else ("جيدة ✅" if score >= 60 else ("متوسطة ⚠️" if score >= 40 else "ضعيفة جداً ❌"))
    tip_s = "\n• نصيحة: " + "، ".join(tips) if tips else "\n• ممتازة وآمنة للاستخدام ✓"
    await edit_or_reply(e, f"<b>🔐 فحص قوة كلمة المرور</b>\n<blockquote>• القوة: <b>{lvl}</b> (<code>{score}/100</code>)\n• الطول: <code>{len(t)}</code> حرف{tip_s}</blockquote>\n" + RIGHTS_BOX, parse_mode="html")


@rthon_bot.rthon_cmd(pattern=r"توليد uuid$", command=("توليد uuid", plugin_category), info={"header": "توليد معرّف فريد عالمي UUIDv4"})
async def dev_uuid(e):
    await edit_or_reply(e, f"<b>🆔 UUID v4</b>\n<blockquote><code>{uuid.uuid4()}</code></blockquote>\n" + RIGHTS_BOX, parse_mode="html")


@rthon_bot.rthon_cmd(pattern=r"توليد بن(?:\s+(\d{1,2}))?$", command=("توليد بن", plugin_category), info={"header": "توليد رمز PIN رقمي عشوائي آمن (افتراضي 6 أرقام)"})
async def dev_pin(e):
    n = max(4, min(16, int(e.pattern_match.group(1) or 6)))
    pin = "".join(str(secrets.randbelow(10)) for _ in range(n))
    await edit_or_reply(e, f"<b>🔢 رمز PIN آمن ({n} أرقام)</b>\n<blockquote><code>{pin}</code></blockquote>\n" + RIGHTS_BOX, parse_mode="html")


@rthon_bot.rthon_cmd(pattern=r"ترميز رابط(?:\s+([\s\S]+))?$", command=("ترميز رابط", plugin_category), info={"header": "ترميز نص أو رابط بصيغة URL Encode"})
async def dev_urle(e):
    t = await _get_text(e)
    if not t: return await edit_delete(e, "❌ اكتب نصاً أو رابطاً.")
    await edit_or_reply(e, f"<b>🌐 URL Encode</b>\n<blockquote><code>{html.escape(urllib.parse.quote(t, safe=':/?&='))}</code></blockquote>\n" + RIGHTS_BOX, parse_mode="html")


@rthon_bot.rthon_cmd(pattern=r"فك رابط(?:\s+([\s\S]+))?$", command=("فك رابط", plugin_category), info={"header": "فك ترميز الروابط العربية والعالمية (URL Decode)"})
async def dev_urld(e):
    t = await _get_text(e)
    if not t: return await edit_delete(e, "❌ أرسل رابطاً مرمّزاً.")
    await edit_or_reply(e, f"<b>🔓 URL Decode</b>\n<blockquote><code>{html.escape(urllib.parse.unquote(t))}</code></blockquote>\n" + RIGHTS_BOX, parse_mode="html")


@rthon_bot.rthon_cmd(pattern=r"مقارنة نصين(?:\s+([\s\S]+))?$", command=("مقارنة نصين", plugin_category), info={"header": "حساب نسبة التطابق والفرق بين نصين (نص1 | نص2)"})
async def dev_diff(e):
    t = (e.pattern_match.group(1) or "").strip()
    if "|" not in t:
        return await edit_delete(e, "❌ استخدم الصيغة: `.مقارنة نصين النص الأول | النص الثاني`")
    a, b = [x.strip() for x in t.split("|", 1)]
    ratio = difflib.SequenceMatcher(None, a, b).ratio() * 100
    await edit_or_reply(
        e,
        f"<b>🔍 مقارنة نصين</b>\n<blockquote>• نسبة التشابه: <code>{ratio:.1f}%</code>\n• طول الأول: <code>{len(a)}</code> | طول الثاني: <code>{len(b)}</code>\n• النتيجة: {'متطابقان تماماً ✅' if a == b else 'يوجد اختلاف ⚠️'}</blockquote>\n" + RIGHTS_BOX,
        parse_mode="html",
    )


@rthon_bot.rthon_cmd(pattern=r"فحص ريجكس(?:\s+([\s\S]+))?$", command=("فحص ريجكس", plugin_category), info={"header": "اختبار تعبير Regex على نص (النمط | النص)"})
async def dev_regex(e):
    t = (e.pattern_match.group(1) or "").strip()
    if "|" not in t:
        return await edit_delete(e, "❌ الصيغة: `.فحص ريجكس \\d+ | عندي 5 تفاحات و 12 موزة`")
    pat, txt = [x.strip() for x in t.split("|", 1)]
    try:
        found = re.findall(pat, txt)[:20]
    except re.error as exc:
        return await edit_delete(e, f"❌ خطأ في تعبير Regex: `{exc}`")
    res = ", ".join(map(str, found)) if found else "لا يوجد تطابق"
    await edit_or_reply(e, f"<b>🧪 نتيجة Regex</b>\n<blockquote>• النمط: <code>{html.escape(pat)}</code>\n• عدد النتائج: <code>{len(found)}</code>\n• المطابقات: <code>{html.escape(res)}</code></blockquote>\n" + RIGHTS_BOX, parse_mode="html")
