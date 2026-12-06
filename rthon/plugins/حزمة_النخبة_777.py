# -*- coding: utf-8 -*-
"""
777 RTHON — Elite Smart & Creative Utilities Pack (حزمة_النخبة_777.py)
أوامر النخبة الجديدة كلياً:
- إدارة ذكية: .حالة الدردشات | .قراءة الكل | .مهامي | .اضف مهمة | .انجاز مهمة | .حذف مهامي
- استوديو الصور والبطاقات: .بطاقة نص | .تعتيم صورة | .ابيض واسود | .عكس صورة
- فحص واستخراج: .عمر الحساب | .فحص موقع | .معلومات رابط | .استخراج ارقام
- أدوات يومية ومعالجة نصوص: .سعر الصرف | .تحويل هجري | .تحويل وحدات | .مؤشر كتلة | .حذف المكرر | .ترتيب اسطر | .تقسيم نص | .نصيحة اليوم | .حكمة اليوم | .اوامر النخبة
Developer: @QQCQQC | Channel: @Source_R777
"""

from __future__ import annotations

import asyncio
import html
import io
import json
import os
import random
import re
import time
import urllib.parse
from datetime import datetime, timedelta, timezone

import aiohttp
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageOps
from telethon.tl.types import Channel, Chat, User

from rthon import rthon_bot
from ..core.managers import edit_delete, edit_or_reply
from ..sql_helper.globals import addgvar, gvarstatus

plugin_category = "النخبة والذكاء"
RIGHTS_BOX = "<blockquote>👨‍💻 @QQCQQC | 📢 @Source_R777</blockquote>"
_TODO_KEY = "RTHON_TODO_LIST_JSON"


def _qbox(lines: list[str], expandable: bool = False) -> str:
    tag = "<blockquote expandable>" if expandable else "<blockquote>"
    return f"{tag}" + "\n".join(lines) + "</blockquote>"


def _load_todos() -> list[dict]:
    raw = gvarstatus(_TODO_KEY)
    if not raw:
        return []
    try:
        arr = json.loads(raw)
        return arr if isinstance(arr, list) else []
    except Exception:
        return []


def _save_todos(items: list[dict]) -> None:
    addgvar(_TODO_KEY, json.dumps(items, ensure_ascii=False))


def _load_card_font(size: int) -> ImageFont.ImageFont:
    candidates = [
        "/usr/share/fonts/truetype/noto/NotoKufiArabic-Bold.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
        "rthon/helpers/styles/RThon.ttf",
    ]
    for fp in candidates:
        if os.path.isfile(fp):
            try:
                return ImageFont.truetype(fp, size)
            except Exception:
                pass
    try:
        return ImageFont.load_default(size=size)
    except TypeError:
        return ImageFont.load_default()


def _render_quote_card(text: str) -> bytes:
    size = 1080
    img = Image.new("RGB", (size, size), (10, 14, 24))
    draw = ImageDraw.Draw(img)
    for y in range(size):
        r = int(10 + (y / size) * 20)
        g = int(14 + (y / size) * 26)
        b = int(28 + (y / size) * 44)
        draw.line([(0, y), (size, y)], fill=(r, g, b))
    draw.rounded_rectangle((56, 56, size - 56, size - 56), radius=42, outline=(255, 200, 75), width=5)
    draw.rounded_rectangle((74, 74, size - 74, size - 74), radius=34, outline=(0, 210, 255), width=2)

    f_title = _load_card_font(34)
    f_body = _load_card_font(48 if len(text) <= 80 else 38)
    f_foot = _load_card_font(28)

    # تقسيم النص لأسطر مرتبة
    words = text.split()
    lines = []
    cur = ""
    max_chars = 24 if len(text) <= 80 else 30
    for w in words:
        if len(cur) + len(w) + 1 <= max_chars:
            cur = (cur + " " + w).strip()
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    lines = lines[:10]

    def _draw_center(line: str, y_pos: int, fnt, col):
        try:
            bb = draw.textbbox((0, 0), line, font=fnt)
            tw = bb[2] - bb[0]
            draw.text(((size - tw) / 2, y_pos), line, font=fnt, fill=col)
        except Exception:
            draw.text((120, y_pos), line, font=fnt, fill=col)

    _draw_center("777 RTHON", 125, f_title, (255, 205, 85))
    start_y = max(230, (size - len(lines) * 74) // 2 - 20)
    for idx, ln in enumerate(lines):
        _draw_center(ln, start_y + idx * 74, f_body, (245, 250, 255))
    _draw_center("@Source_R777  •  @QQCQQC", size - 140, f_foot, (115, 225, 255))

    buf = io.BytesIO()
    img.save(buf, format="JPEG", quality=93)
    return buf.getvalue()


# ==================== [ 1. إدارة الحساب والمهام اليومية ] ====================
@rthon_bot.rthon_cmd(pattern=r"حالة الدردشات$", command=("حالة الدردشات", plugin_category))
async def cmd_dialogs_overview(event):
    wait = await edit_or_reply(event, "📊 <b>جاري جرد جميع محادثاتك...</b>", parse_mode="html")
    pm = grp = ch = bots = unread_chats = unread_msgs = archived = pinned = 0
    async for d in event.client.iter_dialogs():
        if d.archived:
            archived += 1
        if d.pinned:
            pinned += 1
        if d.unread_count > 0:
            unread_chats += 1
            unread_msgs += d.unread_count
        e = d.entity
        if isinstance(e, User):
            if getattr(e, "bot", False):
                bots += 1
            else:
                pm += 1
        elif isinstance(e, Chat):
            grp += 1
        elif isinstance(e, Channel):
            if getattr(e, "megagroup", False):
                grp += 1
            else:
                ch += 1
    await wait.edit(
        "<b>📊 الجرد الشامل لمحادثاتك — 777 RTHON</b>\n"
        + _qbox([
            f"• الخاص: <code>{pm}</code> | البوتات: <code>{bots}</code>",
            f"• المجموعات: <code>{grp}</code> | القنوات: <code>{ch}</code>",
            f"• المثبتة: <code>{pinned}</code> | المؤرشفة: <code>{archived}</code>",
            f"• المحادثات غير المقروءة: <code>{unread_chats}</code> (إجمالي <code>{unread_msgs}</code> رسالة)",
        ])
        + f"\n{RIGHTS_BOX}",
        parse_mode="html",
    )


@rthon_bot.rthon_cmd(pattern=r"قراءة الكل$", command=("قراءة الكل", plugin_category))
async def cmd_mark_all_read(event):
    wait = await edit_or_reply(event, "✅ <b>جاري تعليم المحادثات غير المقروءة كمقروءة بأمان...</b>", parse_mode="html")
    done = 0
    async for d in event.client.iter_dialogs():
        if d.unread_count > 0:
            try:
                await event.client.send_read_acknowledge(d.id)
                done += 1
                await asyncio.sleep(0.25)
            except Exception:
                pass
            if done >= 50:
                break
    await wait.edit(
        f"<b>✅ تم تعليم <code>{done}</code> محادثة كمقروءة بنجاح.</b>\n{RIGHTS_BOX}",
        parse_mode="html",
    )


@rthon_bot.rthon_cmd(pattern=r"اضف مهمة\s+([\s\S]+)$", command=("اضف مهمة", plugin_category))
async def cmd_add_todo(event):
    text = event.pattern_match.group(1).strip()[:160]
    items = _load_todos()
    items.append({"text": text, "done": False})
    _save_todos(items)
    await edit_or_reply(
        event,
        f"<b>✅ تمت إضافة المهمة #{len(items)}</b>\n" + _qbox([f"• {html.escape(text)}"]) + f"\n{RIGHTS_BOX}",
        parse_mode="html",
    )


@rthon_bot.rthon_cmd(pattern=r"مهامي$", command=("مهامي", plugin_category))
async def cmd_list_todos(event):
    items = _load_todos()
    if not items:
        return await edit_or_reply(event, f"📝 <b>قائمة مهامك فارغة.</b>\n<blockquote>أضف مهمة عبر: <code>.اضف مهمة نص المهمة</code></blockquote>\n{RIGHTS_BOX}", parse_mode="html")
    lines = [
        f"• <code>{i}.</code> {'✅' if it.get('done') else '⬜'} {html.escape(it.get('text', ''))}"
        for i, it in enumerate(items, 1)
    ]
    await edit_or_reply(
        event,
        f"<b>📝 قائمة مهامك اليومية ({len(items)})</b>\n"
        + _qbox(lines + ["", "• لإنجاز مهمة: <code>.انجاز مهمة الرقم</code> | لمسح الكل: <code>.حذف مهامي</code>"], expandable=True)
        + f"\n{RIGHTS_BOX}",
        parse_mode="html",
    )


@rthon_bot.rthon_cmd(pattern=r"(?:انجاز مهمة|إنجاز مهمة)\s+(\d+)$", command=("انجاز مهمة", plugin_category))
async def cmd_done_todo(event):
    idx = int(event.pattern_match.group(1)) - 1
    items = _load_todos()
    if idx < 0 or idx >= len(items):
        return await edit_delete(event, "❌ رقم المهمة غير موجود.")
    items[idx]["done"] = True
    _save_todos(items)
    await edit_or_reply(event, f"<b>🎉 تم إنجاز المهمة #{idx + 1}:</b> <code>{html.escape(items[idx]['text'])}</code>\n{RIGHTS_BOX}", parse_mode="html")


@rthon_bot.rthon_cmd(pattern=r"حذف مهامي$", command=("حذف مهامي", plugin_category))
async def cmd_clear_todos(event):
    _save_todos([])
    await edit_or_reply(event, f"<b>🗑️ تم مسح جميع مهامك اليومية بنجاح.</b>\n{RIGHTS_BOX}", parse_mode="html")


# ==================== [ 2. استوديو الصور والبطاقات ] ====================
@rthon_bot.rthon_cmd(pattern=r"(?:بطاقة نص|تحويل نص لصورة)(?:\s+([\s\S]+))?$", command=("بطاقة نص", plugin_category))
async def cmd_text_card(event):
    txt = (event.pattern_match.group(1) or "").strip()
    if not txt and event.is_reply:
        rep = await event.get_reply_message()
        txt = (rep.raw_text or "").strip() if rep else ""
    if not txt:
        return await edit_delete(event, "❌ اكتب النص بعد الأمر أو رد على رسالة لتصميم بطاقة فخمة لها.")
    wait = await edit_or_reply(event, "🎨 <b>جاري تصميم بطاقة النص الاحترافية...</b>", parse_mode="html")
    jpg = await asyncio.to_thread(_render_quote_card, txt[:260])
    bio = io.BytesIO(jpg)
    bio.name = "card_777.jpg"
    await event.client.send_file(event.chat_id, bio, caption=f"<b>🎨 تصميم بطاقة — 777 RTHON</b>\n{RIGHTS_BOX}", parse_mode="html")
    await wait.delete()


async def _edit_replied_photo(event, fn, title: str):
    rep = await event.get_reply_message()
    if not rep or not rep.photo:
        return await edit_delete(event, "❌ رد على صورة لتطبيق هذا التأثير عليها.")
    wait = await edit_or_reply(event, f"🎨 <b>جاري تطبيق {title}...</b>", parse_mode="html")
    raw = await rep.download_media(file=bytes)

    def _proc(b: bytes) -> bytes:
        im = Image.open(io.BytesIO(b)).convert("RGB")
        out = fn(im)
        buf = io.BytesIO()
        out.save(buf, format="JPEG", quality=93)
        return buf.getvalue()

    res = await asyncio.to_thread(_proc, raw)
    bio = io.BytesIO(res)
    bio.name = "edited_777.jpg"
    await event.client.send_file(event.chat_id, bio, caption=f"<b>✨ {title}</b>\n{RIGHTS_BOX}", parse_mode="html")
    await wait.delete()


@rthon_bot.rthon_cmd(pattern=r"تعتيم صورة$", command=("تعتيم صورة", plugin_category))
async def cmd_blur_img(event):
    await _edit_replied_photo(event, lambda im: im.filter(ImageFilter.GaussianBlur(10)), "تمويه احترافي للصورة")


@rthon_bot.rthon_cmd(pattern=r"(?:ابيض واسود|أبيض وأسود)$", command=("ابيض واسود", plugin_category))
async def cmd_bw_img(event):
    await _edit_replied_photo(event, lambda im: ImageOps.grayscale(im).convert("RGB"), "تأثير أبيض وأسود سينمائي")


@rthon_bot.rthon_cmd(pattern=r"عكس صورة$", command=("عكس صورة", plugin_category))
async def cmd_invert_img(event):
    await _edit_replied_photo(event, lambda im: ImageOps.invert(im), "عكس ألوان الصورة")


# ==================== [ 3. فحص واستخراج ذكي ] ====================
@rthon_bot.rthon_cmd(pattern=r"عمر الحساب(?:\s+(\S+))?$", command=("عمر الحساب", plugin_category))
async def cmd_account_age(event):
    arg = (event.pattern_match.group(1) or "").strip()
    rep = await event.get_reply_message()
    try:
        if arg:
            ent = await event.client.get_entity(int(arg) if arg.isdigit() else arg)
        elif rep:
            ent = await rep.get_sender()
        else:
            ent = await event.client.get_me()
        uid = int(ent.id)
        name = html.escape(getattr(ent, "first_name", "الحساب") or "الحساب")
    except Exception as exc:
        return await edit_delete(event, f"❌ تعذر التعرف على الحساب: `{exc}`")

    milestones = [
        (100_000_000, "2013 - 2014"), (250_000_000, "2015 - 2016"),
        (500_000_000, "2017"), (850_000_000, "2018 - 2019"),
        (1_300_000_000, "2020"), (2_000_000_000, "2021"),
        (5_400_000_000, "2022"), (6_500_000_000, "2023"),
        (7_500_000_000, "2024"), (8_200_000_000, "2025"),
    ]
    est = "2026"
    for bound, yr in milestones:
        if uid < bound:
            est = yr
            break
    await edit_or_reply(
        event,
        "<b>🕰️ تقدير تاريخ إنشاء حساب تليغرام</b>\n"
        + _qbox([f"• الحساب: <b>{name}</b>", f"• الآيدي: <code>{uid}</code>", f"• سنة الإنشاء التقريبية: <b><code>{est}</code></b>"])
        + f"\n{RIGHTS_BOX}",
        parse_mode="html",
    )


@rthon_bot.rthon_cmd(pattern=r"فحص موقع\s+(\S+)$", command=("فحص موقع", plugin_category))
async def cmd_check_site(event):
    url = event.pattern_match.group(1).strip()
    if not url.startswith(("http://", "https://")):
        url = "https://" + url
    t0 = time.perf_counter()
    try:
        async with aiohttp.ClientSession() as session:
            async with session.get(url, timeout=aiohttp.ClientTimeout(total=12)) as resp:
                ms = int((time.perf_counter() - t0) * 1000)
                st = resp.status
                srv = resp.headers.get("Server", "غير معروف")
        badge = "🟢 شغّال" if 200 <= st < 400 else "🔴 مشكلة"
        await edit_or_reply(
            event,
            "<b>🌐 نتيجة فحص الموقع</b>\n"
            + _qbox([
                f"• الرابط: <code>{html.escape(url)}</code>",
                f"• الحالة: <b>{badge}</b> (HTTP <code>{st}</code>)",
                f"• سرعة الاستجابة: <code>{ms} ms</code> | الخادم: <code>{html.escape(srv[:30])}</code>",
            ])
            + f"\n{RIGHTS_BOX}",
            parse_mode="html",
        )
    except Exception as exc:
        await edit_delete(event, f"❌ الموقع لا يستجيب: `{exc}`")


@rthon_bot.rthon_cmd(pattern=r"معلومات رابط\s+(\S+)$", command=("معلومات رابط", plugin_category))
async def cmd_url_meta(event):
    url = event.pattern_match.group(1).strip()
    if not url.startswith(("http://", "https://")):
        url = "https://" + url
    try:
        async with aiohttp.ClientSession() as session:
            async with session.get(url, headers={"User-Agent": "Mozilla/5.0"}, timeout=aiohttp.ClientTimeout(total=12)) as resp:
                final_url = str(resp.url)
                body = (await resp.text(errors="ignore"))[:40000]
        tm = re.search(r"<title[^>]*>(.*?)</title>", body, re.I | re.S)
        title = html.unescape(re.sub(r"\s+", " ", tm.group(1)).strip()) if tm else "بدون عنوان"
        dm = re.search(r'<meta[^>]+name=["\']description["\'][^>]+content=["\']([^"\']+)', body, re.I)
        desc = html.unescape(dm.group(1).strip())[:180] if dm else "لا يوجد وصف"
        await edit_or_reply(
            event,
            "<b>🔍 فحص ومعلومات الرابط قبل فتحه</b>\n"
            + _qbox([
                f"• العنوان: <b>{html.escape(title[:100])}</b>",
                f"• الوجهة النهائية: <code>{html.escape(final_url[:90])}</code>",
                f"• الوصف: <i>{html.escape(desc)}</i>",
            ], expandable=True)
            + f"\n{RIGHTS_BOX}",
            parse_mode="html",
        )
    except Exception as exc:
        await edit_delete(event, f"❌ تعذر فحص الرابط: `{exc}`")


@rthon_bot.rthon_cmd(pattern=r"استخراج ارقام(?:\s+(\d+))?$", command=("استخراج ارقام", plugin_category))
async def cmd_extract_phones(event):
    lim = max(10, min(200, int(event.pattern_match.group(1) or "80")))
    found, seen = [], set()
    async for m in event.client.iter_messages(event.chat_id, limit=lim):
        for ph in re.findall(r"(?:\+?\d[\d\s-]{8,14}\d)", m.raw_text or ""):
            clean = re.sub(r"[\s-]+", "", ph)
            if 9 <= len(clean) <= 15 and clean not in seen:
                seen.add(clean)
                found.append(f"• <code>{clean}</code>")
            if len(found) >= 25:
                break
        if len(found) >= 25:
            break
    if not found:
        return await edit_or_reply(event, f"ℹ️ لم يتم العثور على أرقام هواتف في آخر `{lim}` رسالة.")
    await edit_or_reply(event, f"<b>📞 الأرقام المستخرجة ({len(found)})</b>\n" + _qbox(found, expandable=True) + f"\n{RIGHTS_BOX}", parse_mode="html")


# ==================== [ 4. أدوات يومية ومعالجة نصوص وحكم ] ====================
@rthon_bot.rthon_cmd(pattern=r"سعر الصرف(?:\s+([0-9.]+))?$", command=("سعر الصرف", plugin_category))
async def cmd_iqd_fx(event):
    usd = float(event.pattern_match.group(1) or "100")
    try:
        async with aiohttp.ClientSession() as session:
            async with session.get("https://open.er-api.com/v6/latest/USD", timeout=aiohttp.ClientTimeout(total=10)) as resp:
                rates = (await resp.json()).get("rates", {})
        iqd_off = float(rates.get("IQD", 1310))
        sar = float(rates.get("SAR", 3.75))
        try_r = float(rates.get("TRY", 34.0))
        eur = float(rates.get("EUR", 0.92))
        await edit_or_reply(
            event,
            f"<b>💵 حاسبة سعر الصرف لـ <code>${usd:,.2f}</code></b>\n"
            + _qbox([
                f"• 🇮🇶 الدينار العراقي (الرسمي): <code>{usd * iqd_off:,.0f} IQD</code>",
                f"• 🇸🇦 الريال السعودي: <code>{usd * sar:,.2f} SAR</code>",
                f"• 🇹🇷 الليرة التركية: <code>{usd * try_r:,.2f} TRY</code>",
                f"• 🇪🇺 اليورو: <code>{usd * eur:,.2f} EUR</code>",
            ])
            + f"\n{RIGHTS_BOX}",
            parse_mode="html",
        )
    except Exception as exc:
        await edit_delete(event, f"❌ تعذر جلب أسعار الصرف: `{exc}`")


@rthon_bot.rthon_cmd(pattern=r"(?:تحويل هجري|تاريخ اليوم)$", command=("تحويل هجري", plugin_category))
async def cmd_hijri_today(event):
    now = datetime.now(timezone(timedelta(hours=3)))
    d_str = now.strftime("%d-%m-%Y")
    try:
        async with aiohttp.ClientSession() as session:
            async with session.get(f"https://api.aladhan.com/v1/gToH/{d_str}", timeout=aiohttp.ClientTimeout(total=10)) as resp:
                h = (await resp.json())["data"]["hijri"]
        await edit_or_reply(
            event,
            "<b>📅 التاريخ اليوم — بغداد</b>\n"
            + _qbox([
                f"• اليوم: <b>{html.escape(h['weekday']['ar'])}</b>",
                f"• الهجري: <code>{h['day']} {h['month']['ar']} {h['year']} هـ</code>",
                f"• الميلادي: <code>{now.strftime('%Y / %m / %d')} م</code>",
            ])
            + f"\n{RIGHTS_BOX}",
            parse_mode="html",
        )
    except Exception as exc:
        await edit_delete(event, f"❌ تعذر جلب التاريخ الهجري: `{exc}`")


@rthon_bot.rthon_cmd(pattern=r"تحويل وحدات\s+([0-9.]+)\s+(\S+)$", command=("تحويل وحدات", plugin_category))
async def cmd_unit_conv(event):
    val = float(event.pattern_match.group(1))
    u = event.pattern_match.group(2).strip().lower()
    table = {
        "كم": (f"{val * 0.621371:.2f} ميل", f"{val * 1000:,.0f} متر"),
        "km": (f"{val * 0.621371:.2f} mi", f"{val * 1000:,.0f} m"),
        "ميل": (f"{val * 1.60934:.2f} كم", f"{val * 1609.34:,.0f} متر"),
        "كغم": (f"{val * 2.20462:.2f} باوند", f"{val * 1000:,.0f} غرام"),
        "kg": (f"{val * 2.20462:.2f} lb", f"{val * 1000:,.0f} g"),
        "متر": (f"{val * 3.28084:.2f} قدم", f"{val * 100:,.0f} سم"),
        "مئوي": (f"{(val * 9 / 5) + 32:.1f} °F", f"{val + 273.15:.1f} K"),
        "c": (f"{(val * 9 / 5) + 32:.1f} °F", f"{val + 273.15:.1f} K"),
        "غيغا": (f"{val * 1024:,.0f} ميغابايت", f"{val / 1024:.3f} تيرابايت"),
        "gb": (f"{val * 1024:,.0f} MB", f"{val / 1024:.3f} TB"),
    }
    if u not in table:
        return await edit_delete(event, "❌ الوحدات المدعومة: `كم`، `ميل`، `كغم`، `متر`، `مئوي`، `غيغا` (مثل: `.تحويل وحدات 10 كم`).")
    r1, r2 = table[u]
    await edit_or_reply(
        event,
        f"<b>📏 تحويل الوحدات ({val:g} {html.escape(u)})</b>\n"
        + _qbox([f"• يساوي: <code>{r1}</code>", f"• أو: <code>{r2}</code>"])
        + f"\n{RIGHTS_BOX}",
        parse_mode="html",
    )


@rthon_bot.rthon_cmd(pattern=r"مؤشر كتلة\s+([0-9.]+)\s+([0-9.]+)$", command=("مؤشر كتلة", plugin_category))
async def cmd_bmi(event):
    w = float(event.pattern_match.group(1))
    h_cm = float(event.pattern_match.group(2))
    h_m = h_cm / 100.0 if h_cm > 3 else h_cm
    if h_m <= 0:
        return await edit_delete(event, "❌ أدخل الطول بشكل صحيح مثل `.مؤشر كتلة 80 175`.")
    bmi = w / (h_m * h_m)
    cat = "نحافة" if bmi < 18.5 else ("وزن مثالي ✅" if bmi < 25 else ("زيادة وزن" if bmi < 30 else "سمنة"))
    ideal_lo, ideal_hi = 18.5 * h_m * h_m, 24.9 * h_m * h_m
    await edit_or_reply(
        event,
        "<b>⚖️ حاسبة مؤشر كتلة الجسم (BMI)</b>\n"
        + _qbox([
            f"• المؤشر: <b><code>{bmi:.1f}</code></b> ({cat})",
            f"• نطاق الوزن المثالي لطولك: <code>{ideal_lo:.1f} - {ideal_hi:.1f} كغم</code>",
        ])
        + f"\n{RIGHTS_BOX}",
        parse_mode="html",
    )


@rthon_bot.rthon_cmd(pattern=r"حذف المكرر(?:\s+([\s\S]+))?$", command=("حذف المكرر", plugin_category))
async def cmd_dedup_lines(event):
    txt = (event.pattern_match.group(1) or "").strip()
    if not txt and event.is_reply:
        rep = await event.get_reply_message()
        txt = (rep.raw_text or "").strip() if rep else ""
    if not txt:
        return await edit_delete(event, "❌ رد على قائمة أسطر أو اكتبها بعد الأمر لحذف المكرر.")
    seen, out = set(), []
    for ln in txt.splitlines():
        s = ln.strip()
        if s and s not in seen:
            seen.add(s)
            out.append(s)
    await edit_or_reply(event, f"<b>🧹 بعد حذف الأسطر المكررة ({len(out)})</b>\n" + _qbox([html.escape("\n".join(out))], expandable=True) + f"\n{RIGHTS_BOX}", parse_mode="html")


@rthon_bot.rthon_cmd(pattern=r"ترتيب اسطر(?:\s+([\s\S]+))?$", command=("ترتيب اسطر", plugin_category))
async def cmd_sort_lines(event):
    txt = (event.pattern_match.group(1) or "").strip()
    if not txt and event.is_reply:
        rep = await event.get_reply_message()
        txt = (rep.raw_text or "").strip() if rep else ""
    if not txt:
        return await edit_delete(event, "❌ رد على قائمة أسطر لترتيبها أبجدياً.")
    out = sorted([ln.strip() for ln in txt.splitlines() if ln.strip()])
    await edit_or_reply(event, f"<b>🔤 بعد الترتيب الأبجدي ({len(out)})</b>\n" + _qbox([html.escape("\n".join(out))], expandable=True) + f"\n{RIGHTS_BOX}", parse_mode="html")


_ADVICES = [
    "لا تؤجل خطوة صغيرة اليوم بحجة انتظار الظروف المثالية؛ الاستمرارية تهزم الكمال دائماً.",
    "راقب وقتك مثل ما تراقب رصيدك؛ كل ساعة تروح ما ترجع، استثمرها بالشي اللي يطورك.",
    "حافظ على هدوئك وقت الضغط، القرارات السريعة بالغضب تكلفك أكثر من المشكلة نفسها.",
    "خلي خططك وأهدافك لنفسك وخلّي نتائجك هي اللي تتكلم عنك.",
    "تعلّم مهارة جديدة كل شهر حتى لو بسيطة، بعد سنة راح تلاحظ فرق ضخم بحياتك.",
    "أحط نفسك بالناس اللي يشجعونك تتقدم مو اللي يقللون من طموحك.",
]

_WISDOMS = [
    "«من صبر ظفر، ومن تأنّى أدرك ما تمنّى»",
    "«العقل زينة، والصمت في غير موضعه حكمة، والكلمة الطيبة صدقة»",
    "«لا يُقاس النجاح بالموقع الذي وصلت إليه، بل بالعقبات التي تجاوزتها»",
    "«قيمة الإنسان بما يُتقن، لا بما يدّعي»",
    "«أقوى الناس من يملك نفسه عند الغضب، ويحفظ لسانه عند الخلاف»",
    "«البدايات للجميع، لكن الثبات حتى النهاية للأقوياء فقط»",
]


@rthon_bot.rthon_cmd(pattern=r"نصيحة اليوم$", command=("نصيحة اليوم", plugin_category))
async def cmd_advice_today(event):
    await edit_or_reply(event, f"<b>💡 نصيحة اليوم</b>\n" + _qbox([f"• {random.choice(_ADVICES)}"]) + f"\n{RIGHTS_BOX}", parse_mode="html")


@rthon_bot.rthon_cmd(pattern=r"حكمة اليوم$", command=("حكمة اليوم", plugin_category))
async def cmd_wisdom_today(event):
    await edit_or_reply(event, f"<b>📜 حكمة اليوم</b>\n" + _qbox([f"• {random.choice(_WISDOMS)}"]) + f"\n{RIGHTS_BOX}", parse_mode="html")


@rthon_bot.rthon_cmd(pattern=r"(?:اوامر النخبة|أوامر النخبة)$", command=("اوامر النخبة", plugin_category))
async def cmd_elite_help(event):
    await edit_or_reply(
        event,
        "<b>🔮 حزمة النخبة والذكاء — 777 RTHON</b>\n"
        + _qbox([
            "<b>📋 إدارة الحساب والمهام اليومية:</b>",
            "• <code>.حالة الدردشات</code> — جرد شامل لكل محادثاتك | <code>.قراءة الكل</code>",
            "• <code>.اضف مهمة &lt;نص&gt;</code> | <code>.مهامي</code> | <code>.انجاز مهمة &lt;رقم&gt;</code> | <code>.حذف مهامي</code>",
            "",
            "<b>🎨 استوديو الصور والبطاقات:</b>",
            "• <code>.بطاقة نص &lt;نص/بالرد&gt;</code> — تصميم بطاقة فخمة لرسالتك كصورة",
            "• <code>.تعتيم صورة</code> | <code>.ابيض واسود</code> | <code>.عكس صورة</code> (بالرد على صورة)",
            "",
            "<b>🔍 الفحص والاستخراج الذكي:</b>",
            "• <code>.عمر الحساب</code> | <code>.فحص موقع &lt;رابط&gt;</code> | <code>.معلومات رابط &lt;رابط&gt;</code> | <code>.استخراج ارقام</code>",
            "",
            "<b>⚙️ أدوات يومية ومعالجة نصوص:</b>",
            "• <code>.سعر الصرف [مبلغ]</code> | <code>.تحويل هجري</code> | <code>.تحويل وحدات 10 كم</code> | <code>.مؤشر كتلة 80 175</code>",
            "• <code>.حذف المكرر</code> | <code>.ترتيب اسطر</code> | <code>.نصيحة اليوم</code> | <code>.حكمة اليوم</code>",
        ], expandable=True)
        + f"\n{RIGHTS_BOX}",
        parse_mode="html",
    )
