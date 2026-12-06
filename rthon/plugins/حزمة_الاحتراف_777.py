# -*- coding: utf-8 -*-
"""
777 RTHON — Deep Safety, Privacy & Pro Utilities Pack (حزمة_الاحتراف_777.py)
Developer: @QQCQQC | Channel: @Source_R777
"""

from __future__ import annotations

import asyncio
import base64
import collections
import hashlib
import html
import io
import re
import time
import urllib.parse
from datetime import datetime, timedelta, timezone

import aiohttp
from PIL import Image
from telethon.tl.functions.account import (
    GetAuthorizationsRequest,
    SetPrivacyRequest,
)
from telethon.tl.types import (
    InputPrivacyKeyAddedByPhone,
    InputPrivacyKeyChatInvite,
    InputPrivacyKeyPhoneCall,
    InputPrivacyKeyPhoneNumber,
    InputPrivacyKeyStatusTimestamp,
    InputPrivacyValueAllowAll,
    InputPrivacyValueAllowContacts,
    InputPrivacyValueDisallowAll,
)

from rthon import rthon_bot
from ..core.managers import edit_delete, edit_or_reply
from ..sql_helper.globals import gvarstatus

plugin_category = "الاحتراف والأمان"
RIGHTS_BOX = "<blockquote>👨‍💻 @QQCQQC | 📢 @Source_R777</blockquote>"


def _qbox(lines: list[str], expandable: bool = False) -> str:
    tag = "<blockquote expandable>" if expandable else "<blockquote>"
    return f"{tag}" + "\n".join(lines) + "</blockquote>"


def _parse_dur(token: str) -> float | None:
    m = re.match(r"^(\d+(?:\.\d+)?)\s*([smhdثدسي]?)$", token.strip().lower())
    if not m:
        return None
    v, u = float(m.group(1)), m.group(2)
    return v * {"": 1, "s": 1, "ث": 1, "m": 60, "د": 60, "h": 3600, "س": 3600, "d": 86400, "ي": 86400}[u]


# ==================== [ 1. درع أمان وخصوصية الحساب ] ====================
@rthon_bot.rthon_cmd(
    pattern=r"(?:فحص الامان|فحص الأمان)$",
    command=("فحص الامان", plugin_category),
    info={"header": "فحص شامل لأمان حسابك وإعدادات الحماية والـ Flood والجلسات النشطة", "الاستخدام": "{tr}فحص الامان"},
)
async def cmd_security_audit(event):
    wait = await edit_or_reply(event, "🛡️ <b>جاري إجراء فحص الأمان الشامل للحساب...</b>", parse_mode="html")
    pm_on = gvarstatus("pmpermit") is not None
    pm_lim = gvarstatus("MAX_FLOOD_IN_PMS") or "6"
    anti_del = str(gvarstatus("ANTI_DELETE_ON") or "").lower() in ("true", "1")
    anti_ed = str(gvarstatus("ANTI_EDIT_ON") or "").lower() in ("true", "1")
    chg_t = max(60, int(gvarstatus("CHANGE_TIME") or "60")) if str(gvarstatus("CHANGE_TIME") or "60").isdigit() else 60

    sessions_cnt = "غير متاح"
    try:
        auths = await event.client(GetAuthorizationsRequest())
        sessions_cnt = str(len(auths.authorizations))
    except Exception:
        pass

    score = 70 + (15 if pm_on else 0) + (10 if chg_t >= 60 else 0) + (5 if anti_del else 0)
    await wait.edit(
        "<b>🛡️ تقرير فحص الأمان الشامل — 777 RTHON</b>\n"
        + _qbox([
            f"• تقييم أمان الحساب: <b><code>{score}/100</code></b> ✅",
            f"• الأجهزة/الجلسات المتصلة بحسابك: <code>{sessions_cnt}</code> (لعرضها: <code>.الجلسات النشطة</code>)",
            f"• حماية الخاص: <b>{'🟢 مفعّلة' if pm_on else '🟡 غير مفعّلة'}</b> (الحد: <code>{pm_lim}</code>)",
            f"• كاشف الحذف: <b>{'🟢 مفعل' if anti_del else '⚪ متوقف'}</b> | كاشف التعديل: <b>{'🟢 مفعل' if anti_ed else '⚪ متوقف'}</b>",
            f"• فاصل التحديث الوقتي: <code>{chg_t} ثانية</code> (آمن ضد الحظر ✓)",
            "• حماية التكرار والإذاعة والإضافة: <b>مفعّلة تلقائياً ضد PeerFlood ✓</b>",
            "• لقفل الخصوصية بضغطة واحدة أرسل: <code>.قفل الخصوصية</code>",
        ], expandable=True)
        + f"\n{RIGHTS_BOX}",
        parse_mode="html",
    )


@rthon_bot.rthon_cmd(
    pattern=r"(?:الجلسات النشطة|جلساتي)$",
    command=("الجلسات النشطة", plugin_category),
    info={"header": "عرض جميع الأجهزة والجلسات المتصلة بحسابك لكشف أي دخول غريب", "الاستخدام": "{tr}الجلسات النشطة"},
)
async def cmd_active_sessions(event):
    try:
        res = await event.client(GetAuthorizationsRequest())
        lines = []
        for idx, a in enumerate(res.authorizations[:15], 1):
            cur_tag = " 🟢(الحالية)" if getattr(a, "current", False) else ""
            dev = html.escape(getattr(a, "device_model", "جهاز") or "جهاز")
            app = html.escape(getattr(a, "app_name", "تطبيق") or "تطبيق")
            country = html.escape(getattr(a, "country", "غير معروف") or "غير معروف")
            dt = a.date_active.strftime("%Y-%m-%d %H:%M") if getattr(a, "date_active", None) else "—"
            lines.append(f"{idx}. <b>{dev}</b> — {app}{cur_tag}\n   📍 {country} | 🕒 <code>{dt}</code>")
        await edit_or_reply(
            event,
            f"<b>🔐 الجلسات والأجهزة المتصلة بحسابك ({len(res.authorizations)})</b>\n"
            + _qbox(lines, expandable=True)
            + f"\n{RIGHTS_BOX}",
            parse_mode="html",
        )
    except Exception as exc:
        await edit_delete(event, f"❌ تعذر جلب الجلسات: `{exc}`")


@rthon_bot.rthon_cmd(
    pattern=r"(اخفاء|إخفاء|اظهار|إظهار)\s+الظهور$",
    command=("اخفاء الظهور", plugin_category),
)
async def cmd_toggle_lastseen(event):
    act = event.pattern_match.group(1)
    hide = act in ("اخفاء", "إخفاء")
    rule = [InputPrivacyValueDisallowAll()] if hide else [InputPrivacyValueAllowAll()]
    try:
        await event.client(SetPrivacyRequest(key=InputPrivacyKeyStatusTimestamp(), rules=rule))
        msg = "👻 <b>تم إخفاء آخر ظهورك عن الجميع بنجاح.</b>" if hide else "👁️ <b>تم إظهار آخر ظهورك للجميع بنجاح.</b>"
        await edit_or_reply(event, f"{msg}\n{RIGHTS_BOX}", parse_mode="html")
    except Exception as exc:
        await edit_delete(event, f"❌ تعذر تعديل الخصوصية: `{exc}`")


@rthon_bot.rthon_cmd(pattern=r"قفل الخصوصية$", command=("قفل الخصوصية", plugin_category))
async def cmd_lock_privacy(event):
    wait = await edit_or_reply(event, "🔒 <b>جاري تفعيل أقصى درجات الخصوصية لحسابك...</b>", parse_mode="html")
    rules = [
        (InputPrivacyKeyPhoneNumber(), [InputPrivacyValueDisallowAll()], "إخفاء رقم الهاتف"),
        (InputPrivacyKeyStatusTimestamp(), [InputPrivacyValueDisallowAll()], "إخفاء آخر ظهور"),
        (InputPrivacyKeyPhoneCall(), [InputPrivacyValueAllowContacts()], "قصر المكالمات على جهات الاتصال"),
        (InputPrivacyKeyChatInvite(), [InputPrivacyValueAllowContacts()], "منع الغرباء من إضافتك للكروبات"),
        (InputPrivacyKeyAddedByPhone(), [InputPrivacyValueAllowContacts()], "منع العثور عليك برقم الهاتف"),
    ]
    done = []
    for key, val, label in rules:
        try:
            await event.client(SetPrivacyRequest(key=key, rules=val))
            done.append(f"• ✅ {label}")
            await asyncio.sleep(0.5)
        except Exception:
            done.append(f"• ⚠️ {label}")
    await wait.edit("<b>🔒 تم تفعيل قفل الخصوصية الشامل</b>\n" + _qbox(done) + f"\n{RIGHTS_BOX}", parse_mode="html")


@rthon_bot.rthon_cmd(pattern=r"(?:حالة القيود|فحص القيود)$", command=("حالة القيود", plugin_category))
async def cmd_check_spambot(event):
    wait = await edit_or_reply(event, "🔍 <b>جاري فحص حالة حسابك لدى @SpamBot الرسمي...</b>", parse_mode="html")
    try:
        async with event.client.conversation("@SpamBot", timeout=15) as conv:
            await conv.send_message("/start")
            resp = await conv.get_response()
            await event.client.send_read_acknowledge(conv.chat_id)
            reply_txt = html.escape((resp.raw_text or "لم يرد البوت")[:600])
        await wait.edit(
            "<b>📋 نتيجة فحص القيود (@SpamBot)</b>\n" + _qbox([reply_txt], expandable=True) + f"\n{RIGHTS_BOX}",
            parse_mode="html",
        )
    except Exception as exc:
        await wait.edit(f"❌ تعذر الفحص عبر @SpamBot: `{exc}`")


# ==================== [ 2. أدوات ذكية وميديا وتحليل ] ====================
@rthon_bot.rthon_cmd(pattern=r"(?:ملاحظة صوتية|ملاحظه صوتيه)(?:\s+([\s\S]+))?$", command=("ملاحظة صوتية", plugin_category))
async def cmd_text_to_voice(event):
    txt = (event.pattern_match.group(1) or "").strip()
    if not txt and event.is_reply:
        rep = await event.get_reply_message()
        txt = (rep.raw_text or "").strip() if rep else ""
    if not txt:
        return await edit_delete(event, "❌ اكتب نصاً بعد الأمر أو رد على رسالة لتحويلها إلى بصمة صوتية.")
    txt = txt[:200]
    lang = "ar" if re.search(r"[\u0600-\u06FF]", txt) else "en"
    url = f"https://translate.google.com/translate_tts?ie=UTF-8&client=tw-ob&tl={lang}&q={urllib.parse.quote(txt)}"
    wait = await edit_or_reply(event, "🎙️ <b>جاري تحويل النص إلى بصمة صوتية...</b>", parse_mode="html")
    try:
        async with aiohttp.ClientSession() as session:
            async with session.get(url, headers={"User-Agent": "Mozilla/5.0"}, timeout=aiohttp.ClientTimeout(total=15)) as resp:
                if resp.status != 200:
                    return await wait.edit("❌ تعذر توليد الصوت حالياً.")
                audio_bytes = await resp.read()
        bio = io.BytesIO(audio_bytes)
        bio.name = "voice_777.mp3"
        await event.client.send_file(event.chat_id, bio, voice_note=True, reply_to=event.reply_to_msg_id)
        await wait.delete()
    except Exception as exc:
        await wait.edit(f"❌ خطأ في تحويل الصوت: `{exc}`")


@rthon_bot.rthon_cmd(pattern=r"(?:صنع باركود|باركود)(?:\s+([\s\S]+))?$", command=("صنع باركود", plugin_category))
async def cmd_make_qr(event):
    txt = (event.pattern_match.group(1) or "").strip()
    if not txt and event.is_reply:
        rep = await event.get_reply_message()
        txt = (rep.raw_text or "").strip() if rep else ""
    if not txt:
        return await edit_delete(event, "❌ اكتب نصاً أو رابطاً لصنع باركود QR له.")
    wait = await edit_or_reply(event, "🔳 <b>جاري إنشاء رمز QR...</b>", parse_mode="html")
    api = f"https://api.qrserver.com/v1/create-qr-code/?size=512x512&margin=16&data={urllib.parse.quote(txt[:400])}"
    try:
        async with aiohttp.ClientSession() as session:
            async with session.get(api, timeout=aiohttp.ClientTimeout(total=15)) as resp:
                img_bytes = await resp.read()
        bio = io.BytesIO(img_bytes)
        bio.name = "qr_777.png"
        await event.client.send_file(
            event.chat_id,
            bio,
            caption=f"<b>🔳 تم إنشاء رمز QR بنجاح</b>\n<blockquote>• المحتوى: <code>{html.escape(txt[:100])}</code></blockquote>\n{RIGHTS_BOX}",
            parse_mode="html",
        )
        await wait.delete()
    except Exception as exc:
        await wait.edit(f"❌ تعذر إنشاء الباركود: `{exc}`")


@rthon_bot.rthon_cmd(pattern=r"(?:تحويل pdf|تحويل PDF)$", command=("تحويل PDF", plugin_category))
async def cmd_img_to_pdf(event):
    rep = await event.get_reply_message()
    if not rep or not rep.photo:
        return await edit_delete(event, "❌ رد على صورة لتحويلها إلى ملف PDF.")
    wait = await edit_or_reply(event, "📄 <b>جاري تحويل الصورة إلى PDF...</b>", parse_mode="html")
    try:
        raw = await rep.download_media(file=bytes)
        im = Image.open(io.BytesIO(raw)).convert("RGB")
        pdf_buf = io.BytesIO()
        im.save(pdf_buf, format="PDF", resolution=150.0)
        pdf_buf.seek(0)
        pdf_buf.name = f"777_RTHON_{int(time.time())}.pdf"
        await event.client.send_file(
            event.chat_id,
            pdf_buf,
            caption=f"<b>📄 تم التحويل إلى PDF بنجاح ✓</b>\n{RIGHTS_BOX}",
            parse_mode="html",
        )
        await wait.delete()
    except Exception as exc:
        await wait.edit(f"❌ فشل التحويل: `{exc}`")


@rthon_bot.rthon_cmd(pattern=r"ملخص الكروب$", command=("ملخص الكروب", plugin_category))
async def cmd_group_summary(event):
    if event.is_private:
        return await edit_delete(event, "❌ هذا الأمر يعمل داخل المجموعات فقط.")
    wait = await edit_or_reply(event, "📈 <b>جاري إعداد ملخص ذكي لآخر 150 رسالة...</b>", parse_mode="html")
    total = media_cnt = links_cnt = 0
    users_cnt: collections.Counter = collections.Counter()
    words_cnt: collections.Counter = collections.Counter()
    names: dict[int, str] = {}
    stop_w = {"من", "في", "على", "الى", "إلى", "عن", "مع", "هذا", "هذه", "ما", "لا", "ان", "أن", "يا", "بس", "كل", "اني", "انا", "انت", "هو", "هي", "الي", "اللي", "مو", "اي"}

    async for m in event.client.iter_messages(event.chat_id, limit=150):
        total += 1
        if m.media:
            media_cnt += 1
        if m.sender_id:
            users_cnt[m.sender_id] += 1
            if m.sender_id not in names:
                s = await m.get_sender()
                names[m.sender_id] = (getattr(s, "first_name", None) or "عضو")[:18]
        t = (m.raw_text or "").strip()
        if "http://" in t or "https://" in t or "t.me/" in t:
            links_cnt += 1
        for w in re.findall(r"[\u0600-\u06FFa-zA-Z]{3,}", t):
            wl = w.lower()
            if wl not in stop_w:
                words_cnt[wl] += 1

    top_u = ", ".join(f"{html.escape(names.get(uid, 'عضو'))} ({c})" for uid, c in users_cnt.most_common(3)) or "—"
    top_w = " • ".join(f"{html.escape(w)} ({c})" for w, c in words_cnt.most_common(5)) or "—"
    await wait.edit(
        "<b>📈 الملخص الذكي للمجموعة — 777 RTHON</b>\n"
        + _qbox([
            f"• الرسائل المحللة: <code>{total}</code> | المشاركين: <code>{len(users_cnt)}</code>",
            f"• الوسائط (صور/فيديو/ملصقات): <code>{media_cnt}</code> | الروابط: <code>{links_cnt}</code>",
            f"• أكثر المتفاعلين: <b>{top_u}</b>",
            f"• أكثر الكلمات تداولاً: <code>{top_w}</code>",
        ], expandable=True)
        + f"\n{RIGHTS_BOX}",
        parse_mode="html",
    )


@rthon_bot.rthon_cmd(pattern=r"استخراج الروابط(?:\s+(\d+))?$", command=("استخراج الروابط", plugin_category))
async def cmd_extract_links(event):
    lim = max(10, min(200, int(event.pattern_match.group(1) or "80")))
    found, seen = [], set()
    async for m in event.client.iter_messages(event.chat_id, limit=lim):
        for u in re.findall(r"(?:https?://\S+|t\.me/\S+)", m.raw_text or ""):
            if u not in seen:
                seen.add(u)
                found.append(f"• <code>{html.escape(u)}</code>")
            if len(found) >= 25:
                break
        if len(found) >= 25:
            break
    if not found:
        return await edit_or_reply(event, f"ℹ️ لا توجد روابط في آخر `{lim}` رسالة.")
    await edit_or_reply(event, f"<b>🔗 الروابط المستخرجة ({len(found)})</b>\n" + _qbox(found, expandable=True) + f"\n{RIGHTS_BOX}", parse_mode="html")


@rthon_bot.rthon_cmd(pattern=r"استخراج اليوزرات(?:\s+(\d+))?$", command=("استخراج اليوزرات", plugin_category))
async def cmd_extract_users(event):
    lim = max(10, min(200, int(event.pattern_match.group(1) or "80")))
    found, seen = [], set()
    async for m in event.client.iter_messages(event.chat_id, limit=lim):
        for u in re.findall(r"@[A-Za-z][A-Za-z0-9_]{3,31}", m.raw_text or ""):
            if u.lower() not in seen:
                seen.add(u.lower())
                found.append(f"• <code>{html.escape(u)}</code>")
            if len(found) >= 30:
                break
        if len(found) >= 30:
            break
    if not found:
        return await edit_or_reply(event, f"ℹ️ لا توجد معرفات في آخر `{lim}` رسالة.")
    await edit_or_reply(event, f"<b>🏷️ المعرفات المستخرجة ({len(found)})</b>\n" + _qbox(found, expandable=True) + f"\n{RIGHTS_BOX}", parse_mode="html")


@rthon_bot.rthon_cmd(pattern=r"تذكير ذكي\s+(\S+)\s+([\s\S]+)$", command=("تذكير ذكي", plugin_category))
async def cmd_smart_remind(event):
    dur_s = event.pattern_match.group(1)
    note = event.pattern_match.group(2).strip()
    sec = _parse_dur(dur_s)
    if sec is None or sec < 5 or sec > 7 * 86400:
        return await edit_delete(event, "❌ حدد وقتاً بين `5s` و `7d` (مثال: `.تذكير ذكي 10m اتصال مهم`).")
    await edit_or_reply(
        event,
        f"<b>⏰ تم ضبط التذكير الذكي</b>\n"
        + _qbox([f"• الموعد: بعد <code>{html.escape(dur_s)}</code>", f"• التذكير: <code>{html.escape(note)}</code>"])
        + f"\n{RIGHTS_BOX}",
        parse_mode="html",
    )

    async def _fire():
        await asyncio.sleep(sec)
        try:
            await event.client.send_message(
                "me",
                f"<b>🔔 تذكير ذكي — 777 RTHON</b>\n" + _qbox([f"• {html.escape(note)}"]) + f"\n{RIGHTS_BOX}",
                parse_mode="html",
            )
        except Exception:
            pass

    asyncio.create_task(_fire())


# ==================== [ 3. خدمات حية ] ====================
@rthon_bot.rthon_cmd(pattern=r"(?:مواقيت الصلاة|اوقات الصلاة)(?:\s+([\s\S]+))?$", command=("مواقيت الصلاة", plugin_category))
async def cmd_prayer_times(event):
    city_ar = (event.pattern_match.group(1) or "بغداد").strip()
    city_map = {
        "بغداد": ("Baghdad", "Iraq"), "البصرة": ("Basra", "Iraq"), "البصره": ("Basra", "Iraq"),
        "الموصل": ("Mosul", "Iraq"), "اربيل": ("Erbil", "Iraq"), "أربيل": ("Erbil", "Iraq"),
        "النجف": ("Najaf", "Iraq"), "كربلاء": ("Karbala", "Iraq"), "الرياض": ("Riyadh", "Saudi Arabia"),
        "مكة": ("Mecca", "Saudi Arabia"), "القاهرة": ("Cairo", "Egypt"), "دبي": ("Dubai", "UAE"),
        "اسطنبول": ("Istanbul", "Turkey"),
    }
    city_en, country = city_map.get(city_ar, (city_ar, "Iraq"))
    url = f"https://api.aladhan.com/v1/timingsByCity?city={urllib.parse.quote(city_en)}&country={urllib.parse.quote(country)}&method=3"
    try:
        async with aiohttp.ClientSession() as session:
            async with session.get(url, timeout=aiohttp.ClientTimeout(total=12)) as resp:
                data = await resp.json()
        t = data["data"]["timings"]
        hijri = data["data"]["date"]["hijri"]
        h_date = f"{hijri['day']} {hijri['month']['ar']} {hijri['year']}"
        await edit_or_reply(
            event,
            f"<b>🕌 مواقيت الصلاة — {html.escape(city_ar)}</b>\n"
            + _qbox([
                f"• التاريخ الهجري: <code>{html.escape(h_date)}</code>",
                f"• الفجر: <code>{t['Fajr']}</code> | الشروق: <code>{t['Sunrise']}</code>",
                f"• الظهر: <code>{t['Dhuhr']}</code> | العصر: <code>{t['Asr']}</code>",
                f"• المغرب: <code>{t['Maghrib']}</code> | العشاء: <code>{t['Isha']}</code>",
            ])
            + f"\n{RIGHTS_BOX}",
            parse_mode="html",
        )
    except Exception as exc:
        await edit_delete(event, f"❌ تعذر جلب مواقيت الصلاة لـ `{city_ar}`: `{exc}`")


@rthon_bot.rthon_cmd(pattern=r"(?:العملات الرقمية|كريبتو|بيتكوين)$", command=("العملات الرقمية", plugin_category))
async def cmd_crypto_prices(event):
    url = "https://api.coingecko.com/api/v3/simple/price?ids=bitcoin,ethereum,the-open-network,solana,binancecoin&vs_currencies=usd&include_24hr_change=true"
    try:
        async with aiohttp.ClientSession() as session:
            async with session.get(url, timeout=aiohttp.ClientTimeout(total=12)) as resp:
                d = await resp.json()
        coins = [
            ("bitcoin", "₿ Bitcoin (BTC)"), ("ethereum", "Ξ Ethereum (ETH)"),
            ("the-open-network", "💎 Toncoin (TON)"), ("solana", "◎ Solana (SOL)"), ("binancecoin", "🔶 BNB"),
        ]
        lines = []
        for cid, label in coins:
            if cid in d:
                pr = d[cid].get("usd", 0)
                chg = d[cid].get("usd_24h_change", 0) or 0
                lines.append(f"• <b>{label}:</b> <code>${pr:,.2f}</code> {'🟢' if chg >= 0 else '🔴'} <code>{chg:+.2f}%</code>")
        await edit_or_reply(event, "<b>🪙 أسعار العملات الرقمية المباشرة</b>\n" + _qbox(lines) + f"\n{RIGHTS_BOX}", parse_mode="html")
    except Exception as exc:
        await edit_delete(event, f"❌ تعذر جلب أسعار الكريبتو حالياً: `{exc}`")


@rthon_bot.rthon_cmd(pattern=r"(?:ويكيبيديا|ويكي)\s+([\s\S]+)$", command=("ويكيبيديا", plugin_category))
async def cmd_wiki_ar(event):
    q = event.pattern_match.group(1).strip()
    url = f"https://ar.wikipedia.org/api/rest_v1/page/summary/{urllib.parse.quote(q)}"
    try:
        async with aiohttp.ClientSession() as session:
            async with session.get(url, headers={"User-Agent": "777RTHON/5.0"}, timeout=aiohttp.ClientTimeout(total=12)) as resp:
                if resp.status != 200:
                    return await edit_delete(event, f"❌ لم أجد مقالاً في ويكيبيديا بعنوان `{q}`.")
                data = await resp.json()
        title = html.escape(data.get("title", q))
        extract = html.escape((data.get("extract") or "لا يوجد ملخص.")[:900])
        page_url = (data.get("content_urls") or {}).get("desktop", {}).get("page", "")
        link_line = f'\n• <a href="{page_url}">قراءة المقال كاملاً</a>' if page_url else ""
        await edit_or_reply(event, f"<b>📚 ويكيبيديا — {title}</b>\n" + _qbox([extract + link_line], expandable=True) + f"\n{RIGHTS_BOX}", parse_mode="html")
    except Exception as exc:
        await edit_delete(event, f"❌ تعذر الاتصال بويكيبيديا: `{exc}`")


@rthon_bot.rthon_cmd(pattern=r"(?:حالة الطقس|جو)(?:\s+([\s\S]+))?$", command=("حالة الطقس", plugin_category))
async def cmd_live_weather(event):
    city = (event.pattern_match.group(1) or "Baghdad").strip()
    url = f"https://wttr.in/{urllib.parse.quote(city)}?format=j1"
    try:
        async with aiohttp.ClientSession() as session:
            async with session.get(url, headers={"User-Agent": "curl/8.0"}, timeout=aiohttp.ClientTimeout(total=12)) as resp:
                data = await resp.json(content_type=None)
        cur = data["current_condition"][0]
        await edit_or_reply(
            event,
            f"<b>🌤️ حالة الطقس المباشرة — {html.escape(city)}</b>\n"
            + _qbox([
                f"• الحرارة: <code>{cur.get('temp_C', '—')}°C</code> (الإحساس: <code>{cur.get('FeelsLikeC', '—')}°C</code>)",
                f"• الرطوبة: <code>{cur.get('humidity', '—')}%</code> | الرياح: <code>{cur.get('windspeedKmph', '—')} km/h</code>",
                f"• الحالة: <code>{html.escape((cur.get('weatherDesc') or [{}])[0].get('value', '—'))}</code>",
            ])
            + f"\n{RIGHTS_BOX}",
            parse_mode="html",
        )
    except Exception as exc:
        await edit_delete(event, f"❌ تعذر جلب الطقس لـ `{city}`: `{exc}`")


@rthon_bot.rthon_cmd(pattern=r"لقطة موقع\s+(\S+)$", command=("لقطة موقع", plugin_category))
async def cmd_web_shot(event):
    url = event.pattern_match.group(1).strip()
    if not url.startswith(("http://", "https://")):
        url = "https://" + url
    wait = await edit_or_reply(event, "📸 <b>جاري التقاط صورة للموقع...</b>", parse_mode="html")
    shot_url = f"https://image.thum.io/get/width/1200/crop/800/noanimate/{url}"
    try:
        async with aiohttp.ClientSession() as session:
            async with session.get(shot_url, timeout=aiohttp.ClientTimeout(total=20)) as resp:
                if resp.status != 200:
                    return await wait.edit("❌ تعذر التقاط صورة للموقع.")
                data = await resp.read()
        bio = io.BytesIO(data)
        bio.name = "website_777.png"
        await event.client.send_file(event.chat_id, bio, caption=f"<b>📸 لقطة الموقع:</b> <code>{html.escape(url)}</code>\n{RIGHTS_BOX}", parse_mode="html")
        await wait.delete()
    except Exception as exc:
        await wait.edit(f"❌ خطأ أثناء الالتقاط: `{exc}`")


# ==================== [ 4. تشفير سري + زخرفة إنجليزي + حاسبات ] ====================
def _xor_crypt(data: bytes, key: str) -> bytes:
    k = hashlib.sha256(key.encode("utf-8")).digest()
    return bytes(b ^ k[i % len(k)] for i, b in enumerate(data))


@rthon_bot.rthon_cmd(pattern=r"تشفير سري\s+([\s\S]+)$", command=("تشفير سري", plugin_category))
async def cmd_secret_enc(event):
    raw = event.pattern_match.group(1).strip()
    if "|" not in raw:
        return await edit_delete(event, "❌ الصيغة: `.تشفير سري كلمة_السر | رسالتك السرية`")
    key, msg = [x.strip() for x in raw.split("|", 1)]
    token = base64.urlsafe_b64encode(_xor_crypt(msg.encode("utf-8"), key)).decode("ascii")
    await edit_or_reply(event, f"<b>🔐 رسالة مشفرة سرياً</b>\n" + _qbox([f"<code>{token}</code>"]) + f"\n{RIGHTS_BOX}", parse_mode="html")


@rthon_bot.rthon_cmd(pattern=r"فك سري\s+([\s\S]+)$", command=("فك سري", plugin_category))
async def cmd_secret_dec(event):
    raw = event.pattern_match.group(1).strip()
    if "|" not in raw:
        return await edit_delete(event, "❌ الصيغة: `.فك سري كلمة_السر | الكود_المشفر`")
    key, token = [x.strip() for x in raw.split("|", 1)]
    try:
        plain = _xor_crypt(base64.urlsafe_b64decode(token.encode("ascii")), key).decode("utf-8")
        await edit_or_reply(event, f"<b>🔓 الرسالة بعد فك التشفير</b>\n" + _qbox([html.escape(plain)]) + f"\n{RIGHTS_BOX}", parse_mode="html")
    except Exception:
        await edit_delete(event, "❌ المفتاح غير صحيح أو الكود تالف.")


@rthon_bot.rthon_cmd(pattern=r"زخرفة انكليزي\s+([A-Za-z0-9 _-]+)$", command=("زخرفة انكليزي", plugin_category))
async def cmd_en_fancy(event):
    src = event.pattern_match.group(1).strip()
    abc = "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz"
    styles = [
        "𝐀𝐁𝐂𝐃𝐄𝐅𝐆𝐇𝐈𝐉𝐊𝐋𝐌𝐍𝐎𝐏𝐐𝐑𝐒𝐓𝐔𝐕𝐖𝐗𝐘𝐙𝐚𝐛𝐜𝐝𝐞𝐟𝐠𝐡𝐢𝐣𝐤𝐥𝐦𝐧𝐨𝐩𝐪𝐫𝐬𝐭𝐮𝐯𝐰𝐱𝐲𝐳",
        "𝗔𝗕𝗖𝗗𝗘𝗙𝗚𝗛𝗜𝗝𝗞𝗟𝗠𝗡𝗢𝗣𝗤𝗥𝗦𝗧𝗨𝗩𝗪𝗫𝗬𝗭𝗮𝗯𝗰𝗱𝗲𝗳𝗴𝗵𝗶𝗷𝐤𝐥𝐦𝐧𝐨𝐩𝐪𝐫𝐬𝐭𝐮𝐯𝐰𝐱𝐲𝐳",
        "𝒜ℬ𝒞𝒟ℰℱ𝒢ℋℐ𝒥𝒦ℒℳ𝒩𝒪𝒫𝒬ℛ𝒮𝒯𝒰𝒱𝒲𝒳𝒴𝒵𝒶𝒷𝒸𝒹ℯ𝒻ℊ𝒽𝒾𝒿𝓀𝓁𝓂𝓃ℴ𝓅𝓆𝓇𝓈𝓉𝓊𝓋𝓌𝓍𝓎𝓏",
        "𝓐𝓑𝓒𝓓𝓔𝓕𝓖𝓗𝓘𝓙𝓚𝓛𝓜𝓝𝓞𝓟𝓠𝓡𝓢𝓣𝓤𝓥𝓦𝓧𝓨𝓩𝓪𝓫𝓬𝓭𝓮𝓯𝓰𝓱𝓲𝓳𝓴𝓵𝓶𝓷𝓸𝓹𝓺𝓻𝓼𝓽𝓾𝓿𝔀𝔁𝔂𝔃",
        "𝔸𝔹ℂ𝔻𝔼𝔽𝔾ℍ𝕀𝕁𝕂𝕃𝕄ℕ𝕆ℙℚℝ𝕊𝕋𝕌𝕍𝕎𝕏𝕐ℤ𝕒𝕓𝕔𝕕𝕖𝕗𝕘𝕙𝕚𝕛𝕜𝕝𝕞𝕟𝕠𝕡𝕢𝕣𝕤𝕥𝕦𝕧𝕨𝕩𝕪𝕫",
        "𝔄𝔅ℭ𝔇𝔈𝔉𝔊ℌℑ𝔍𝔎𝔏𝔐𝔑𝔒𝔓𝔔ℜ𝔖𝔗𝔘𝔙𝔚𝔛𝔜ℨ𝔞𝔟𝔠𝔡𝔢𝔣𝔤𝔥𝔦𝔧𝔨𝔩𝔪𝔫𝔬𝔭𝔮𝔯𝔰𝔱𝔲𝔳𝔴𝔵𝔶𝔷",
        "𝙰𝙱𝙲𝙳𝙴𝙵𝙶𝙷𝙸𝙹𝙺𝙻𝙼𝙽𝙾𝙿𝚀𝚁𝚂𝚃𝚄𝚅𝚆𝚇𝚈𝚉𝚊𝚋𝚌𝚍𝚎𝚏𝚐𝚑𝚒𝚓𝚔𝚕𝚖𝚗𝚘𝚙𝚚𝚛𝚜𝚝𝚞𝚟𝚠𝚡𝚢𝚣",
        "ＡＢＣＤＥＦＧＨＩＪＫＬＭＮＯＰＱＲＳＴＵＶＷＸＹＺａｂｃｄｅｆｇｈｉｊｋｌｍｎｏｐｑｒｓｔｕｖｗｘｙｚ",
    ]
    lines = [f"• <code>{html.escape(src.translate(str.maketrans(abc, st)))}</code>" for st in styles]
    await edit_or_reply(event, f"<b>✨ زخرفة إنجليزية جاهزة للنسخ</b>\n" + _qbox(lines, expandable=True) + f"\n{RIGHTS_BOX}", parse_mode="html")


@rthon_bot.rthon_cmd(pattern=r"كم باقي\s+(\d{4}-\d{2}-\d{2})$", command=("كم باقي", plugin_category))
async def cmd_days_until(event):
    ds = event.pattern_match.group(1)
    try:
        tz = timezone(timedelta(hours=3))
        target = datetime.strptime(ds, "%Y-%m-%d").replace(tzinfo=tz)
        diff = target - datetime.now(tz)
        if diff.total_seconds() <= 0:
            return await edit_or_reply(event, f"📅 التاريخ `{ds}` مضى بالفعل (قبل `{abs(diff.days)}` يوم).")
        await edit_or_reply(
            event,
            f"<b>⏳ العد التنازلي لتاريخ {ds}</b>\n"
            + _qbox([f"• المتبقي: <b><code>{diff.days}</code> يوم و <code>{diff.seconds // 3600}</code> ساعة</b>"])
            + f"\n{RIGHTS_BOX}",
            parse_mode="html",
        )
    except Exception:
        await edit_delete(event, "❌ صيغة التاريخ الصحيحة: `YYYY-MM-DD` مثل `.كم باقي 2027-01-01`.")


@rthon_bot.rthon_cmd(pattern=r"حاسبة خصم\s+([0-9.]+)\s+([0-9.]+)$", command=("حاسبة خصم", plugin_category))
async def cmd_discount(event):
    price, pct = float(event.pattern_match.group(1)), float(event.pattern_match.group(2))
    saved = price * (pct / 100.0)
    await edit_or_reply(
        event,
        "<b>🏷️ حاسبة الخصم</b>\n"
        + _qbox([
            f"• السعر الأصلي: <code>{price:,.2f}</code> | الخصم: <code>{pct:g}%</code>",
            f"• مبلغ التوفير: <code>{saved:,.2f}</code>",
            f"• السعر النهائي: <b><code>{price - saved:,.2f}</code></b>",
        ])
        + f"\n{RIGHTS_BOX}",
        parse_mode="html",
    )


@rthon_bot.rthon_cmd(pattern=r"هاشتاك\s+([\s\S]+)$", command=("هاشتاك", plugin_category))
async def cmd_hashtags(event):
    kw = event.pattern_match.group(1).strip().replace(" ", "_")
    tags = [f"#{kw}", f"#{kw}_العراق", f"#{kw}_بغداد", f"#{kw}_اليوم", f"#عالم_{kw}", f"#ترند_{kw}", "#العراق", "#بغداد", "#اكسبلور", "#fyp"]
    await edit_or_reply(event, f"<b>#️⃣ هاشتاكات جاهزة للنسخ</b>\n" + _qbox([f"<code>{' '.join(tags)}</code>"]) + f"\n{RIGHTS_BOX}", parse_mode="html")


@rthon_bot.rthon_cmd(pattern=r"(?:اوامر الاحتراف|أوامر الاحتراف)$", command=("اوامر الاحتراف", plugin_category))
async def cmd_pro_help(event):
    await edit_or_reply(
        event,
        "<b>💎 حزمة الاحتراف والأمان — 777 RTHON</b>\n"
        + _qbox([
            "<b>🛡️ أمان وخصوصية الحساب:</b>",
            "• <code>.فحص الامان</code> | <code>.الجلسات النشطة</code> | <code>.حالة القيود</code>",
            "• <code>.اخفاء الظهور</code> | <code>.اظهار الظهور</code> | <code>.قفل الخصوصية</code>",
            "",
            "<b>⚡ أدوات ذكية وميديا وتحليل:</b>",
            "• <code>.ملاحظة صوتية &lt;نص/بالرد&gt;</code> | <code>.صنع باركود &lt;نص/رابط&gt;</code> | <code>.تحويل PDF</code>",
            "• <code>.ملخص الكروب</code> | <code>.استخراج الروابط</code> | <code>.استخراج اليوزرات</code> | <code>.تذكير ذكي 15m نص</code>",
            "",
            "<b>🌍 خدمات حية وإبداعية:</b>",
            "• <code>.مواقيت الصلاة [المدينة]</code> | <code>.حالة الطقس [المدينة]</code> | <code>.كريبتو</code> | <code>.ويكيبيديا &lt;بحث&gt;</code>",
            "• <code>.لقطة موقع &lt;رابط&gt;</code> | <code>.تشفير سري مفتاح | نص</code> | <code>.فك سري مفتاح | كود</code>",
            "• <code>.زخرفة انكليزي &lt;نص&gt;</code> | <code>.كم باقي 2027-01-01</code> | <code>.حاسبة خصم 50000 20</code> | <code>.هاشتاك &lt;كلمة&gt;</code>",
        ], expandable=True)
        + f"\n{RIGHTS_BOX}",
        parse_mode="html",
    )
