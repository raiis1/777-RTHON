"""
777 RTHON — Local HD Visual Cards, Memes & Sticker Generator (Zero External API)
Developer: @QQCQQC | Channel: @Source_R777
"""

from __future__ import annotations

import asyncio
import html
import io
import os
import random
import re
import textwrap
from datetime import datetime

from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageOps, features

from rthon import rthon_bot
from ..core.managers import edit_delete, edit_or_reply

plugin_category = "صانع_البطاقات"
RIGHTS_BOX = "<blockquote>👨‍💻 @QQCQQC | 📢 @Source_R777</blockquote>"

_AR_FORMS = {
    "\u0621": ("\ufe80", None, None, None), "\u0622": ("\ufe81", "\ufe82", None, None),
    "\u0623": ("\ufe83", "\ufe84", None, None), "\u0624": ("\ufe85", "\ufe86", None, None),
    "\u0625": ("\ufe87", "\ufe88", None, None), "\u0626": ("\ufe89", "\ufe8a", "\ufe8b", "\ufe8c"),
    "\u0627": ("\ufe8d", "\ufe8e", None, None), "\u0628": ("\ufe8f", "\ufe90", "\ufe91", "\ufe92"),
    "\u0629": ("\ufe93", "\ufe94", None, None), "\u062a": ("\ufe95", "\ufe96", "\ufe97", "\ufe98"),
    "\u062b": ("\ufe99", "\ufe9a", "\ufe9b", "\ufe9c"), "\u062c": ("\ufe9d", "\ufe9e", "\ufe9f", "\ufea0"),
    "\u062d": ("\ufea1", "\ufea2", "\ufea3", "\ufea4"), "\u062e": ("\ufea5", "\ufea6", "\ufea7", "\ufea8"),
    "\u062f": ("\ufea9", "\ufeaa", None, None), "\u0630": ("\ufeab", "\ufeac", None, None),
    "\u0631": ("\ufead", "\ufeae", None, None), "\u0632": ("\ufeaf", "\ufeb0", None, None),
    "\u0633": ("\ufeb1", "\ufeb2", "\ufeb3", "\ufeb4"), "\u0634": ("\ufeb5", "\ufeb6", "\ufeb7", "\ufeb8"),
    "\u0635": ("\ufeb9", "\ufeba", "\ufebb", "\ufebc"), "\u0636": ("\ufebd", "\ufebe", "\ufebf", "\ufec0"),
    "\u0637": ("\ufec1", "\ufec2", "\ufec3", "\ufec4"), "\u0638": ("\ufec5", "\ufec6", "\ufec7", "\ufec8"),
    "\u0639": ("\ufec9", "\ufeca", "\ufecb", "\ufecc"), "\u063a": ("\ufecd", "\ufece", "\ufecf", "\ufed0"),
    "\u0640": ("\u0640", "\u0640", "\u0640", "\u0640"), "\u0641": ("\ufed1", "\ufed2", "\ufed3", "\ufed4"),
    "\u0642": ("\ufed5", "\ufed6", "\ufed7", "\ufed8"), "\u0643": ("\ufed9", "\ufeda", "\ufedb", "\ufedc"),
    "\u0644": ("\ufedd", "\ufede", "\ufedf", "\ufee0"), "\u0645": ("\ufee1", "\ufee2", "\ufee3", "\ufee4"),
    "\u0646": ("\ufee5", "\ufee6", "\ufee7", "\ufee8"), "\u0647": ("\ufee9", "\ufeea", "\ufeeb", "\ufeec"),
    "\u0648": ("\ufeed", "\ufeee", None, None), "\u0649": ("\ufeef", "\ufef0", None, None),
    "\u064a": ("\ufef1", "\ufef2", "\ufef3", "\ufef4"), "\u06cc": ("\ufbfc", "\ufbfd", "\ufbfe", "\ufbff"),
    "\u06a9": ("\ufb8e", "\ufb8f", "\ufb90", "\ufb91"), "\u0686": ("\ufb7a", "\ufb7b", "\ufb7c", "\ufb7d"),
    "\u067e": ("\ufb56", "\ufb57", "\ufb58", "\ufb59"), "\u06af": ("\ufb92", "\ufb93", "\ufb94", "\ufb95"),
}


def _has_ar(text: str) -> bool:
    return any("\u0600" <= c <= "\u06ff" for c in text)


def _rtl(text: str) -> str:
    if not _has_ar(text) or features.check("raqm"):
        return text
    chars = list(text)
    out = []
    n = len(chars)
    for i, ch in enumerate(chars):
        f = _AR_FORMS.get(ch)
        if not f:
            out.append(ch)
            continue
        p = i > 0 and chars[i - 1] in _AR_FORMS and _AR_FORMS[chars[i - 1]][2] is not None
        nx = i + 1 < n and chars[i + 1] in _AR_FORMS and _AR_FORMS[chars[i + 1]][1] is not None
        if p and nx and f[3]:
            out.append(f[3])
        elif p and f[1]:
            out.append(f[1])
        elif nx and f[2]:
            out.append(f[2])
        else:
            out.append(f[0])
    toks = re.findall(r"[A-Za-z0-9:._+@#-]+|[^A-Za-z0-9:._+@#-]+", "".join(out))
    return "".join(t if re.fullmatch(r"[A-Za-z0-9:._+@#-]+", t) else t[::-1] for t in reversed(toks))


def _font(size: int, arabic: bool = False) -> ImageFont.ImageFont:
    cands = [
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
        "TRallstests/media/zarz.ttf",
        "TRalls/media/zarz.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
        "rthon/helpers/styles/RThon.ttf",
    ]
    if arabic and features.check("raqm"):
        cands = ["TRallstests/media/zarz.ttf", "TRalls/media/zarz.ttf", *cands]
    for fp in cands:
        if os.path.isfile(fp):
            try:
                return ImageFont.truetype(fp, size)
            except Exception:
                pass
    try:
        return ImageFont.load_default(size=size)
    except TypeError:
        return ImageFont.load_default()


async def _fetch_target_avatar(event) -> tuple[bytes | None, str]:
    user = None
    if event.is_reply:
        rep = await event.get_reply_message()
        if rep:
            if rep.photo:
                data = await event.client.download_media(rep, file=bytes)
                sender = await rep.get_sender()
                nm = (getattr(sender, "first_name", None) or "صديقي") if sender else "صديقي"
                return data, nm
            user = await rep.get_sender()
    if user is None:
        user = await event.client.get_me()
    nm = (getattr(user, "first_name", None) or getattr(user, "username", None) or "777 RTHON").strip()
    try:
        raw = await event.client.download_profile_photo(user, file=bytes)
    except Exception:
        raw = None
    return raw, nm


def _prep_avatar(raw: bytes | None, size: int) -> Image.Image:
    if raw:
        try:
            im = Image.open(io.BytesIO(raw)).convert("RGB")
            s = min(im.width, im.height)
            return im.crop(((im.width - s) // 2, (im.height - s) // 2, (im.width + s) // 2, (im.height + s) // 2)).resize((size, size), Image.Resampling.LANCZOS)
        except Exception:
            pass
    fb = Image.new("RGB", (size, size), (28, 36, 56))
    d = ImageDraw.Draw(fb)
    d.text((size // 2 - 48, size // 2 - 36), "777", font=_font(64), fill=(255, 212, 92))
    return fb


def _center(draw, w: int, txt: str, y: int, fnt, fill, shadow=True):
    is_ar = _has_ar(txt)
    disp = _rtl(txt) if is_ar else txt
    bb = draw.textbbox((0, 0), disp, font=fnt)
    tw, th = bb[2] - bb[0], bb[3] - bb[1]
    x = (w - tw) / 2 - bb[0]
    yy = y - th / 2 - bb[1]
    if shadow:
        draw.text((x + 2, yy + 2), disp, font=fnt, fill=(0, 0, 0))
    draw.text((x, yy), disp, font=fnt, fill=fill)


def _render_card(kind: str, avatar_raw: bytes | None, name: str, extra: str = "") -> tuple[bytes, str]:
    if kind == "wanted":
        w, h = 680, 860
        im = Image.new("RGB", (w, h), (222, 198, 152))
        d = ImageDraw.Draw(im)
        d.rectangle((22, 22, w - 22, h - 22), outline=(72, 46, 22), width=8)
        d.rectangle((36, 36, w - 36, h - 36), outline=(112, 74, 34), width=3)
        _center(d, w, "WANTED — مطلوب للعدالة", 92, _font(44, True), (92, 28, 18), shadow=False)
        av = ImageOps.grayscale(_prep_avatar(avatar_raw, 420)).convert("RGB")
        im.paste(av, ((w - 420) // 2, 155))
        d.rectangle(((w - 420) // 2, 155, (w + 420) // 2, 575), outline=(72, 46, 22), width=6)
        _center(d, w, name[:22], 635, _font(44, True), (52, 26, 12), shadow=False)
        reward = extra.strip() or f"${random.randint(50, 999)},000,000"
        _center(d, w, f"المكافأة: {reward}", 715, _font(36, True), (138, 24, 18), shadow=False)
        _center(d, w, "حيّاً أو ميتاً • محكمة 777 RTHON", 790, _font(26, True), (82, 54, 28), shadow=False)
        buf = io.BytesIO(); im.save(buf, format="JPEG", quality=92)
        return buf.getvalue(), "wanted_777.jpg"

    if kind == "rip":
        w, h = 640, 780
        im = Image.new("RGB", (w, h), (24, 26, 32))
        d = ImageDraw.Draw(im)
        d.rounded_rectangle((60, 40, w - 60, h - 40), radius=120, fill=(76, 80, 90), outline=(140, 146, 160), width=6)
        _center(d, w, "R.I.P — المرحوم بالميمز", 130, _font(40, True), (245, 245, 250))
        av = ImageOps.grayscale(_prep_avatar(avatar_raw, 300)).convert("RGB")
        im.paste(av, ((w - 300) // 2, 195))
        _center(d, w, name[:22], 555, _font(42, True), (255, 220, 120))
        reason = extra.strip()[:30] or "مات من كثر السهر والنت الضعيف"
        _center(d, w, reason, 635, _font(28, True), (225, 230, 240))
        buf = io.BytesIO(); im.save(buf, format="JPEG", quality=92)
        return buf.getvalue(), "rip_777.jpg"

    if kind == "vip":
        w, h = 840, 500
        im = Image.new("RGB", (w, h), (12, 12, 16))
        d = ImageDraw.Draw(im)
        for y in range(h):
            r = int(12 + 24 * (y / h))
            d.line([(0, y), (w, y)], fill=(r, int(r * 0.85), int(r * 0.45)))
        d.rounded_rectangle((20, 20, w - 20, h - 20), radius=34, outline=(235, 190, 74), width=6)
        d.rounded_rectangle((34, 34, w - 34, h - 34), radius=26, outline=(165, 130, 48), width=2)
        av = _prep_avatar(avatar_raw, 230)
        mask = Image.new("L", (230, 230), 0); ImageDraw.Draw(mask).ellipse((0, 0, 229, 229), fill=255)
        im.paste(av, (560, 135), mask)
        d.ellipse((556, 131, 794, 369), outline=(245, 206, 92), width=6)
        d.text((62, 65), "VIP GOLD MEMBER", font=_font(38), fill=(248, 210, 96))
        disp_n = _rtl(name[:20]) if _has_ar(name) else name[:20]
        d.text((62, 155), disp_n, font=_font(48, True), fill=(255, 255, 255))
        title_s = extra.strip()[:28] or "عضو نخبة 777 RTHON الرسمي"
        d.text((62, 245), _rtl(title_s) if _has_ar(title_s) else title_s, font=_font(30, True), fill=(225, 205, 155))
        d.text((62, 340), f"CARD NO: 7777 - {random.randint(1000,9999)} - {random.randint(1000,9999)}", font=_font(26), fill=(245, 206, 92))
        d.text((62, 405), "@Source_R777  •  @QQCQQC", font=_font(24), fill=(180, 175, 160))
        buf = io.BytesIO(); im.save(buf, format="JPEG", quality=93)
        return buf.getvalue(), "vip_card_777.jpg"

    if kind == "news":
        w, h = 900, 620
        bg = _prep_avatar(avatar_raw, 900).crop((0, 140, 900, 760))
        im = bg.copy()
        d = ImageDraw.Draw(im)
        d.rectangle((0, 420, w, h), fill=(16, 20, 32))
        d.rectangle((0, 412, w, 424), fill=(235, 36, 36))
        d.rounded_rectangle((30, 345, 320, 410), radius=10, fill=(220, 24, 24))
        _center(d, 350, "خبر عاجل • LIVE", 378, _font(32, True), (255, 255, 255))
        headline = extra.strip()[:56] or f"عاجل: {name} يثير ضجة كبيرة داخل الكروب الآن!"
        _center(d, w, headline, 485, _font(34, True), (255, 255, 255))
        _center(d, w, "قناة 777 RTHON الإخبارية العاجلة • @Source_R777", 565, _font(24, True), (255, 210, 95))
        buf = io.BytesIO(); im.save(buf, format="JPEG", quality=92)
        return buf.getvalue(), "breaking_news_777.jpg"

    if kind == "tweet":
        w, h = 840, 420
        im = Image.new("RGB", (w, h), (16, 22, 30))
        d = ImageDraw.Draw(im)
        d.rounded_rectangle((20, 20, w - 20, h - 20), radius=28, fill=(22, 30, 42), outline=(45, 62, 84), width=3)
        av = _prep_avatar(avatar_raw, 96)
        mask = Image.new("L", (96, 96), 0); ImageDraw.Draw(mask).ellipse((0, 0, 95, 95), fill=255)
        im.paste(av, (52, 52), mask)
        disp_n = _rtl(name[:22]) if _has_ar(name) else name[:22]
        d.text((168, 56), disp_n, font=_font(32, True), fill=(255, 255, 255))
        d.text((168, 102), "@Source_R777 • Verified ✓", font=_font(22), fill=(95, 178, 255))
        body = extra.strip()[:90] or "الهدوء هو أقوى رد على كل ضجيج..."
        lines = textwrap.wrap(body, width=38)[:3]
        yy = 182
        for ln in lines:
            disp_l = _rtl(ln) if _has_ar(ln) else ln
            d.text((58, yy), disp_l, font=_font(32, True), fill=(240, 246, 252))
            yy += 46
        d.text((58, 345), f"{datetime.now().strftime('%I:%M %p · %Y-%m-%d')}   |   ❤️ {random.randint(1200,9900)}   🔁 {random.randint(200,2500)}", font=_font(22), fill=(138, 158, 178))
        buf = io.BytesIO(); im.save(buf, format="JPEG", quality=93)
        return buf.getvalue(), "tweet_777.jpg"

    if kind == "meme":
        im = _prep_avatar(avatar_raw, 720)
        d = ImageDraw.Draw(im)
        parts = [p.strip() for p in extra.split("|", 1)]
        top_t = parts[0] if parts and parts[0] else "لما تقول راح أنام من وقت"
        bot_t = parts[1] if len(parts) > 1 and parts[1] else "الساعة 4 الفجر وأنت بعدك صاحي"
        f_m = _font(44, True)
        _center(d, 720, top_t[:34], 64, f_m, (255, 255, 255))
        _center(d, 720, bot_t[:34], 656, f_m, (255, 255, 255))
        buf = io.BytesIO(); im.save(buf, format="JPEG", quality=92)
        return buf.getvalue(), "meme_777.jpg"

    if kind == "cert":
        w, h = 900, 620
        im = Image.new("RGB", (w, h), (248, 244, 232))
        d = ImageDraw.Draw(im)
        d.rectangle((24, 24, w - 24, h - 24), outline=(182, 138, 42), width=10)
        d.rectangle((42, 42, w - 42, h - 42), outline=(34, 48, 78), width=4)
        _center(d, w, "شهادة شكر وتقدير فخمة", 110, _font(48, True), (28, 44, 78), shadow=False)
        _center(d, w, "تُمنح هذه الشهادة بكل فخر إلى", 195, _font(30, True), (92, 92, 96), shadow=False)
        _center(d, w, name[:24], 280, _font(54, True), (168, 118, 22), shadow=False)
        reason = extra.strip()[:48] or "لتميزه الدائم وحضوره الفخم في المجموعة"
        _center(d, w, reason, 375, _font(32, True), (36, 44, 62), shadow=False)
        _center(d, w, f"التاريخ: {datetime.now().strftime('%Y-%m-%d')}   •   توقيع: 777 RTHON", 500, _font(26, True), (96, 86, 68), shadow=False)
        buf = io.BytesIO(); im.save(buf, format="JPEG", quality=93)
        return buf.getvalue(), "certificate_777.jpg"

    if kind == "marriage":
        w, h = 880, 620
        im = Image.new("RGB", (w, h), (38, 12, 26))
        d = ImageDraw.Draw(im)
        d.rounded_rectangle((24, 24, w - 24, h - 24), radius=32, outline=(248, 168, 198), width=8)
        _center(d, w, "وثيقة عقد زواج إلكتروني", 100, _font(46, True), (255, 206, 224))
        partner = extra.strip()[:22] or "نصفه الثاني"
        _center(d, w, f"{name[:18]}  ❤️  {partner}", 250, _font(44, True), (255, 255, 255))
        _center(d, w, f"المهر: {random.randint(10,99)} مليون + سفرة لتركيا", 365, _font(32, True), (255, 222, 132))
        _center(d, w, "نتمنى لكما حياة سعيدة خالية من النكد — 777 RTHON", 480, _font(26, True), (235, 196, 212))
        buf = io.BytesIO(); im.save(buf, format="JPEG", quality=93)
        return buf.getvalue(), "marriage_card_777.jpg"

    if kind == "iraqi_id":
        w, h = 860, 520
        im = Image.new("RGB", (w, h), (236, 244, 238))
        d = ImageDraw.Draw(im)
        d.rectangle((0, 0, w, 92), fill=(18, 86, 52))
        d.rectangle((0, 92, w, 102), fill=(210, 38, 38))
        _center(d, w, "جمهورية الكروب — البطاقة الوطنية الموحدة", 46, _font(34, True), (255, 255, 255))
        av = _prep_avatar(avatar_raw, 220)
        im.paste(av, (590, 150))
        d.rectangle((588, 148, 812, 372), outline=(18, 86, 52), width=4)
        job = extra.strip()[:24] or random.choice(["خبير چاي مهيل", "مهندس سهر", "قائد ديوان", "محلل فرفشة"])
        rows = [
            f"الاسم: {name[:20]}",
            f"الرقم الوطني: 777{random.randint(1000000,9999999)}",
            f"المهنة: {job}",
            f"الحالة: فخم ورايق 100%",
            f"المحافظة: بغداد — @Source_R777",
        ]
        yy = 155
        for r in rows:
            d.text((48, yy), _rtl(r) if _has_ar(r) else r, font=_font(30, True), fill=(22, 34, 28))
            yy += 62
        buf = io.BytesIO(); im.save(buf, format="JPEG", quality=93)
        return buf.getvalue(), "iraqi_id_777.jpg"

    if kind == "quote_card":
        w, h = 860, 540
        bg = _prep_avatar(avatar_raw, 860).crop((0, 160, 860, 700)).filter(ImageFilter.GaussianBlur(radius=8))
        ov = Image.new("RGBA", (w, h), (8, 12, 22, 165))
        im = Image.alpha_composite(bg.convert("RGBA"), ov).convert("RGB")
        d = ImageDraw.Draw(im)
        d.rounded_rectangle((36, 36, w - 36, h - 36), radius=24, outline=(245, 206, 92), width=4)
        txt = extra.strip()[:95] or "لا تنتظر الفرصة، اصنعها بنفسك."
        lines = textwrap.wrap(txt, width=32)[:3]
        yy = 210 - (len(lines) - 1) * 28
        for ln in lines:
            _center(d, w, ln, yy, _font(40, True), (255, 255, 255))
            yy += 60
        _center(d, w, f"— {name[:20]} —", 430, _font(30, True), (248, 212, 98))
        buf = io.BytesIO(); im.save(buf, format="JPEG", quality=93)
        return buf.getvalue(), "quote_777.jpg"

    if kind == "sticker_txt":
        w, h = 512, 512
        im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        d.rounded_rectangle((28, 96, w - 28, h - 96), radius=48, fill=(18, 24, 42, 242), outline=(0, 212, 255, 255), width=8)
        txt = extra.strip()[:60] or name
        lines = textwrap.wrap(txt, width=18)[:4]
        yy = 256 - (len(lines) - 1) * 32
        for ln in lines:
            _center(d, w, ln, yy, _font(42, True), (255, 255, 255))
            yy += 62
        buf = io.BytesIO(); im.save(buf, format="WEBP")
        return buf.getvalue(), "sticker_777.webp"

    if kind == "versus":
        w, h = 860, 460
        im = Image.new("RGB", (w, h), (14, 16, 28))
        d = ImageDraw.Draw(im)
        d.rectangle((0, 0, w // 2, h), fill=(18, 42, 86))
        d.rectangle((w // 2, 0, w, h), fill=(96, 20, 32))
        parts = [p.strip() for p in extra.split("|", 1)]
        p1 = parts[0] if parts and parts[0] else name[:14]
        p2 = parts[1] if len(parts) > 1 and parts[1] else "المنافس"
        _center(d, w // 2, p1, 230, _font(46, True), (255, 255, 255))
        d_r = _rtl(p2) if _has_ar(p2) else p2
        bb = d.textbbox((0, 0), d_r, font=_font(46, True))
        d.text((w // 2 + (w // 2 - (bb[2] - bb[0])) / 2 - bb[0], 205), d_r, font=_font(46, True), fill=(255, 255, 255))
        d.ellipse((w // 2 - 58, h // 2 - 58, w // 2 + 58, h // 2 + 58), fill=(255, 208, 62), outline=(255, 255, 255), width=6)
        _center(d, w, "VS", h // 2, _font(46), (18, 18, 22), shadow=False)
        buf = io.BytesIO(); im.save(buf, format="JPEG", quality=93)
        return buf.getvalue(), "versus_777.jpg"

    if kind == "level":
        w, h = 840, 340
        im = Image.new("RGB", (w, h), (16, 20, 34))
        d = ImageDraw.Draw(im)
        d.rounded_rectangle((18, 18, w - 18, h - 18), radius=28, fill=(24, 30, 48), outline=(0, 205, 255), width=4)
        av = _prep_avatar(avatar_raw, 190)
        mask = Image.new("L", (190, 190), 0); ImageDraw.Draw(mask).ellipse((0, 0, 189, 189), fill=255)
        im.paste(av, (48, 75), mask)
        d.ellipse((44, 71, 242, 269), outline=(255, 212, 86), width=5)
        lvl = random.randint(15, 99)
        xp = random.randint(45, 98)
        d.text((275, 68), _rtl(name[:20]) if _has_ar(name) else name[:20], font=_font(42, True), fill=(255, 255, 255))
        d.text((275, 134), f"LEVEL {lvl}   •   RANK #{random.randint(1,15)}", font=_font(30), fill=(255, 212, 86))
        d.rounded_rectangle((275, 205, 780, 242), radius=18, fill=(40, 48, 68))
        d.rounded_rectangle((275, 205, 275 + int(505 * xp / 100), 242), radius=18, fill=(0, 212, 255))
        d.text((275, 256), f"XP Progress: {xp}%  —  777 RTHON", font=_font(24), fill=(170, 200, 225))
        buf = io.BytesIO(); im.save(buf, format="JPEG", quality=93)
        return buf.getvalue(), "level_card_777.jpg"

    # greet card
    w, h = 860, 520
    im = Image.new("RGB", (w, h), (18, 28, 52))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((24, 24, w - 24, h - 24), radius=30, outline=(255, 212, 92), width=6)
    _center(d, w, "🎉 بطاقة تهنئة خاصة 🎉", 105, _font(44, True), (255, 215, 95))
    _center(d, w, name[:22], 225, _font(50, True), (255, 255, 255))
    msg = extra.strip()[:48] or "ألف مبروك ونتمنى لك كل التوفيق والسعادة"
    _center(d, w, msg, 345, _font(32, True), (150, 232, 255))
    _center(d, w, "مع أطيب التحيات • 777 RTHON", 445, _font(24, True), (210, 220, 235))
    buf = io.BytesIO(); im.save(buf, format="JPEG", quality=93)
    return buf.getvalue(), "greet_777.jpg"


async def _send_card(event, kind: str, cap: str, extra: str = ""):
    st = await edit_or_reply(event, "🎴 **جاري تصميم البطاقة بجودة HD...**")
    try:
        av, nm = await _fetch_target_avatar(event)
        data, fname = await asyncio.to_thread(_render_card, kind, av, nm, extra)
        bio = io.BytesIO(data); bio.name = fname
        await event.client.send_file(event.chat_id, bio, caption=f"✨ **{cap}** — 777 RTHON" if not fname.endswith(".webp") else None, reply_to=event.reply_to_msg_id)
        await st.delete()
    except Exception as exc:
        await edit_delete(st, f"❌ تعذر تصميم البطاقة: `{exc}`")


@rthon_bot.rthon_cmd(pattern=r"بطاقة مطلوب(?:\s+([\s\S]+))?$", command=("بطاقة مطلوب", plugin_category), info={"header": "تصميم بوستر مطلوب للعدالة WANTED على صورة العضو"})
async def c_wanted(e): await _send_card(e, "wanted", "بوستر مطلوب للعدالة", (e.pattern_match.group(1) or ""))

@rthon_bot.rthon_cmd(pattern=r"بطاقة ريب(?:\s+([\s\S]+))?$", command=("بطاقة ريب", plugin_category), info={"header": "تصميم بطاقة RIP ميم ساخرة على صورة العضو"})
async def c_rip(e): await _send_card(e, "rip", "بطاقة RIP للترفيه", (e.pattern_match.group(1) or ""))

@rthon_bot.rthon_cmd(pattern=r"بطاقة فيب(?:\s+([\s\S]+))?$", command=("بطاقة فيب", plugin_category), info={"header": "تصميم بطاقة عضوية VIP ذهبية باسم وصورة الشخص"})
async def c_vip(e): await _send_card(e, "vip", "بطاقة عضوية VIP ذهبية", (e.pattern_match.group(1) or ""))

@rthon_bot.rthon_cmd(pattern=r"خبر عاجل(?:\s+([\s\S]+))?$", command=("خبر عاجل", plugin_category), info={"header": "تصميم شاشة خبر عاجل على صورة الشخص أو الصورة المردود عليها"})
async def c_news(e): await _send_card(e, "news", "شاشة خبر عاجل", (e.pattern_match.group(1) or ""))

@rthon_bot.rthon_cmd(pattern=r"تغريدة وهمية(?:\s+([\s\S]+))?$", command=("تغريدة وهمية", plugin_category), info={"header": "تصميم صورة تغريدة X موثّقة باسم وصورة الشخص"})
async def c_tweet(e): await _send_card(e, "tweet", "تغريدة موثقة", (e.pattern_match.group(1) or ""))

@rthon_bot.rthon_cmd(pattern=r"ميم صورة(?:\s+([\s\S]+))?$", command=("ميم صورة", plugin_category), info={"header": "كتابة نص ميم فوق وتحت الصورة (نص فوق | نص تحت)"})
async def c_meme(e): await _send_card(e, "meme", "صورة ميم", (e.pattern_match.group(1) or ""))

@rthon_bot.rthon_cmd(pattern=r"شهادة مصورة(?:\s+([\s\S]+))?$", command=("شهادة مصورة", plugin_category), info={"header": "إصدار شهادة شكر وتقدير مصورة باسم الشخص"})
async def c_cert(e): await _send_card(e, "cert", "شهادة تقدير مصورة", (e.pattern_match.group(1) or ""))

@rthon_bot.rthon_cmd(pattern=r"عقد مصور(?:\s+([\s\S]+))?$", command=("عقد مصور", plugin_category), info={"header": "تصميم وثيقة عقد زواج مصورة للترفيه"})
async def c_mar(e): await _send_card(e, "marriage", "وثيقة زواج مصورة", (e.pattern_match.group(1) or ""))

@rthon_bot.rthon_cmd(pattern=r"هوية مصورة(?:\s+([\s\S]+))?$", command=("هوية مصورة", plugin_category), info={"header": "إصدار بطاقة وطنية فكاهية مصورة للعضو"})
async def c_id(e): await _send_card(e, "iraqi_id", "البطاقة الوطنية للكروب", (e.pattern_match.group(1) or ""))

@rthon_bot.rthon_cmd(pattern=r"اقتباس مصور(?:\s+([\s\S]+))?$", command=("اقتباس مصور", plugin_category), info={"header": "تصميم صورة اقتباس سينمائي فخم"})
async def c_quote(e): await _send_card(e, "quote_card", "بطاقة اقتباس سينمائي", (e.pattern_match.group(1) or ""))

@rthon_bot.rthon_cmd(pattern=r"ستيكر نص(?:\s+([\s\S]+))?$", command=("ستيكر نص", plugin_category), info={"header": "تحويل أي نص إلى ملصق شفاف WEBP فوري"})
async def c_stxt(e): await _send_card(e, "sticker_txt", "ملصق نص", (e.pattern_match.group(1) or ""))

@rthon_bot.rthon_cmd(pattern=r"بطاقة مقارنة(?:\s+([\s\S]+))?$", command=("بطاقة مقارنة", plugin_category), info={"header": "تصميم بطاقة مواجهة VS بين اسمين (أ | ب)"})
async def c_vs(e): await _send_card(e, "versus", "بطاقة مواجهة VS", (e.pattern_match.group(1) or ""))

@rthon_bot.rthon_cmd(pattern=r"بطاقة مستوى$", command=("بطاقة مستوى", plugin_category), info={"header": "تصميم بطاقة مستوى XP ورتبة مصورة للعضو"})
async def c_lvl(e): await _send_card(e, "level", "بطاقة المستوى والرتبة")

@rthon_bot.rthon_cmd(pattern=r"بطاقة تهنئة(?:\s+([\s\S]+))?$", command=("بطاقة تهنئة", plugin_category), info={"header": "تصميم بطاقة تهنئة فخمة مصورة باسم الشخص"})
async def c_grt(e): await _send_card(e, "greet", "بطاقة تهنئة خاصة", (e.pattern_match.group(1) or ""))
