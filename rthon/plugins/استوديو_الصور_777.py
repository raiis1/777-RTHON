"""
777 RTHON — Pro Image & Filters Studio (100% Local Pillow Engine)
Developer: @QQCQQC | Channel: @Source_R777
"""

from __future__ import annotations

import asyncio
import io
import os
import re

from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont, ImageOps, features

from rthon import rthon_bot
from ..core.managers import edit_delete, edit_or_reply

plugin_category = "استوديو_الصور"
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


async def _get_reply_image(event) -> tuple[bytes | None, str | None]:
    if not event.is_reply:
        return None, "❌ ردّ على صورة أو ملصق لتطبيق هذا الأمر."
    rep = await event.get_reply_message()
    if not rep or not rep.media:
        return None, "❌ الرسالة المردود عليها لا تحتوي على صورة."
    data = await event.client.download_media(rep, file=bytes)
    if not data:
        return None, "❌ تعذر تحميل الصورة."
    try:
        Image.open(io.BytesIO(data)).verify()
    except Exception:
        return None, "❌ الملف المردود عليه ليس صورة صالحة."
    return data, None


def _save_bytes(img: Image.Image, fmt: str = "JPEG") -> bytes:
    buf = io.BytesIO()
    if fmt == "JPEG":
        img.convert("RGB").save(buf, format="JPEG", quality=93, optimize=True)
    else:
        img.convert("RGBA").save(buf, format="PNG")
    return buf.getvalue()


def _proc_image(raw: bytes, op: str, arg: str = "") -> tuple[bytes, str]:
    im = Image.open(io.BytesIO(raw)).convert("RGBA")
    w, h = im.size
    if op == "gold_frame":
        bw = max(16, min(w, h) // 24)
        out = Image.new("RGB", (w + bw * 2, h + bw * 2), (18, 16, 12))
        out.paste(im.convert("RGB"), (bw, bw))
        d = ImageDraw.Draw(out)
        d.rectangle((4, 4, out.width - 5, out.height - 5), outline=(235, 192, 74), width=max(4, bw // 3))
        d.rectangle((bw - 3, bw - 3, out.width - bw + 2, out.height - bw + 2), outline=(255, 226, 130), width=3)
        return _save_bytes(out, "JPEG"), "gold_frame_777.jpg"

    if op == "circle":
        side = min(w, h)
        crop = im.crop(((w - side) // 2, (h - side) // 2, (w + side) // 2, (h + side) // 2))
        mask = Image.new("L", (side, side), 0)
        ImageDraw.Draw(mask).ellipse((0, 0, side - 1, side - 1), fill=255)
        out = Image.new("RGBA", (side, side), (0, 0, 0, 0))
        out.paste(crop, (0, 0), mask)
        return _save_bytes(out, "PNG"), "circle_777.png"

    if op == "sketch":
        gray = im.convert("L")
        inv = ImageOps.invert(gray)
        blur = inv.filter(ImageFilter.GaussianBlur(radius=14))
        g_px = gray.load()
        b_px = blur.load()
        res = Image.new("L", (w, h))
        r_px = res.load()
        for y in range(h):
            for x in range(w):
                bv = b_px[x, y]
                r_px[x, y] = 255 if bv == 255 else min(255, (g_px[x, y] * 255) // max(1, 255 - bv))
        return _save_bytes(res.convert("RGB"), "JPEG"), "sketch_777.jpg"

    if op == "pixel":
        lvl = int(arg) if arg.isdigit() else 28
        lvl = max(8, min(90, lvl))
        small = im.convert("RGB").resize((max(8, w // lvl), max(8, h // lvl)), Image.Resampling.BILINEAR)
        out = small.resize((w, h), Image.Resampling.NEAREST)
        return _save_bytes(out, "JPEG"), "pixel_777.jpg"

    if op == "sharpen":
        out = ImageEnhance.Sharpness(im.convert("RGB")).enhance(2.8)
        out = ImageEnhance.Contrast(out).enhance(1.15)
        return _save_bytes(out, "JPEG"), "hd_777.jpg"

    if op == "bright":
        val = float(arg) if re.fullmatch(r"\d+(?:\.\d+)?", arg) else 1.45
        val = max(0.2, min(3.0, val))
        return _save_bytes(ImageEnhance.Brightness(im.convert("RGB")).enhance(val), "JPEG"), "bright_777.jpg"

    if op == "contrast":
        val = float(arg) if re.fullmatch(r"\d+(?:\.\d+)?", arg) else 1.6
        val = max(0.2, min(3.5, val))
        return _save_bytes(ImageEnhance.Contrast(im.convert("RGB")).enhance(val), "JPEG"), "contrast_777.jpg"

    if op == "saturate":
        val = float(arg) if re.fullmatch(r"\d+(?:\.\d+)?", arg) else 1.9
        val = max(0.0, min(4.0, val))
        return _save_bytes(ImageEnhance.Color(im.convert("RGB")).enhance(val), "JPEG"), "color_777.jpg"

    if op == "sepia":
        rgb = im.convert("RGB")
        px = rgb.load()
        for y in range(h):
            for x in range(w):
                r, g, b = px[x, y]
                tr = min(255, int(0.393 * r + 0.769 * g + 0.189 * b))
                tg = min(255, int(0.349 * r + 0.686 * g + 0.168 * b))
                tb = min(255, int(0.272 * r + 0.534 * g + 0.131 * b))
                px[x, y] = (tr, tg, tb)
        return _save_bytes(rgb, "JPEG"), "vintage_777.jpg"

    if op == "neon":
        edges = im.convert("RGB").filter(ImageFilter.FIND_EDGES)
        edges = ImageEnhance.Brightness(edges).enhance(2.4)
        edges = ImageEnhance.Color(edges).enhance(2.5)
        return _save_bytes(edges, "JPEG"), "neon_777.jpg"

    if op == "fliph":
        return _save_bytes(ImageOps.mirror(im.convert("RGB")), "JPEG"), "fliph_777.jpg"

    if op == "flipv":
        return _save_bytes(ImageOps.flip(im.convert("RGB")), "JPEG"), "flipv_777.jpg"

    if op == "rotate":
        deg = int(arg) if re.fullmatch(r"-?\d{1,3}", arg) else 90
        return _save_bytes(im.convert("RGB").rotate(-deg, expand=True), "JPEG"), "rotate_777.jpg"

    if op == "watermark":
        txt = (arg.strip() or "@Source_R777")[:30]
        is_ar = _has_ar(txt)
        disp = _rtl(txt) if is_ar else txt
        overlay = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        d = ImageDraw.Draw(overlay)
        fnt = _font(max(24, min(w, h) // 14), arabic=is_ar)
        bb = d.textbbox((0, 0), disp, font=fnt)
        tw, th = bb[2] - bb[0], bb[3] - bb[1]
        x, y = w - tw - max(20, w // 25), h - th - max(20, h // 25)
        d.rounded_rectangle((x - 14, y - 10, x + tw + 14, y + th + 10), radius=12, fill=(0, 0, 0, 145))
        d.text((x - bb[0], y - bb[1]), disp, font=fnt, fill=(255, 224, 120, 235))
        out = Image.alpha_composite(im, overlay).convert("RGB")
        return _save_bytes(out, "JPEG"), "watermark_777.jpg"

    if op == "square":
        side = min(w, h)
        crop = im.convert("RGB").crop(((w - side) // 2, (h - side) // 2, (w + side) // 2, (h + side) // 2))
        return _save_bytes(crop, "JPEG"), "square_777.jpg"

    if op == "palette":
        quant = im.convert("RGB").resize((160, 160)).quantize(colors=6, method=Image.Quantize.MEDIANCUT)
        pal = quant.getpalette()[:18]
        colors = [(pal[i], pal[i + 1], pal[i + 2]) for i in range(0, 18, 3)]
        cw, ch = 780, 260
        card = Image.new("RGB", (cw, ch), (15, 18, 28))
        d = ImageDraw.Draw(card)
        f_lbl = _font(22)
        d.text((20, 14), "777 RTHON — Extracted Color Palette", font=f_lbl, fill=(255, 215, 100))
        sw = (cw - 40) // 6
        for idx, col in enumerate(colors):
            x0 = 20 + idx * sw + 4
            x1 = 20 + (idx + 1) * sw - 4
            d.rounded_rectangle((x0, 56, x1, 200), radius=14, fill=col, outline=(255, 255, 255), width=2)
            hx = "#{:02X}{:02X}{:02X}".format(*col)
            d.text((x0 + 10, 214), hx, font=_font(18), fill=(235, 240, 250))
        return _save_bytes(card, "JPEG"), "palette_777.jpg"

    if op == "resize":
        m = re.fullmatch(r"(\d{2,4})\s*[xX* ]\s*(\d{2,4})", arg.strip())
        nw, nh = (int(m.group(1)), int(m.group(2))) if m else (512, 512)
        nw, nh = max(32, min(2048, nw)), max(32, min(2048, nh))
        return _save_bytes(im.convert("RGB").resize((nw, nh), Image.Resampling.LANCZOS), "JPEG"), f"resized_{nw}x{nh}.jpg"

    return _save_bytes(im.convert("RGB"), "JPEG"), "out_777.jpg"


async def _run_img_cmd(event, op: str, caption: str, arg: str = ""):
    raw, err = await _get_reply_image(event)
    if err:
        return await edit_delete(event, err)
    st = await edit_or_reply(event, "🎨 **جاري معالجة الصورة في استوديو 777...**")
    try:
        out_bytes, fname = await asyncio.to_thread(_proc_image, raw, op, arg)
        bio = io.BytesIO(out_bytes)
        bio.name = fname
        await event.client.send_file(event.chat_id, bio, caption=f"✨ **{caption}** — 777 RTHON", reply_to=event.reply_to_msg_id)
        await st.delete()
    except Exception as exc:
        await edit_delete(st, f"❌ تعذرت معالجة الصورة: `{exc}`")


@rthon_bot.rthon_cmd(pattern=r"اطار ذهبي$", command=("اطار ذهبي", plugin_category), info={"header": "إضافة إطار ملكي ذهبي فاخر على الصورة"})
async def cmd_gold_frame(event):
    await _run_img_cmd(event, "gold_frame", "إطار ملكي ذهبي فاخر")


@rthon_bot.rthon_cmd(pattern=r"اطار دائري$", command=("اطار دائري", plugin_category), info={"header": "قص الصورة بشكل دائري شفاف PNG"})
async def cmd_circle_img(event):
    await _run_img_cmd(event, "circle", "قص دائري شفاف")


@rthon_bot.rthon_cmd(pattern=r"سكيتش$", command=("سكيتش", plugin_category), info={"header": "تحويل الصورة إلى رسم بقلم الرصاص"})
async def cmd_sketch_img(event):
    await _run_img_cmd(event, "sketch", "رسم بقلم الرصاص (سكيتش)")


@rthon_bot.rthon_cmd(pattern=r"بكسل صورة(?:\s+(\d+))?$", command=("بكسل صورة", plugin_category), info={"header": "تطبيق تأثير البكسل (تشفير) على الصورة"})
async def cmd_pixel_img(event):
    await _run_img_cmd(event, "pixel", "تأثير البكسل", (event.pattern_match.group(1) or "").strip())


@rthon_bot.rthon_cmd(pattern=r"توضيح صورة$", command=("توضيح صورة", plugin_category), info={"header": "رفع حدة ووضوح الصورة تلقائياً"})
async def cmd_sharpen_img(event):
    await _run_img_cmd(event, "sharpen", "توضيح ورفع الحدة HD")


@rthon_bot.rthon_cmd(pattern=r"سطوع صورة(?:\s+(\S+))?$", command=("سطوع صورة", plugin_category), info={"header": "رفع أو خفض سطوع الصورة (مثال 1.5 أو 0.6)"})
async def cmd_bright_img(event):
    await _run_img_cmd(event, "bright", "تعديل سطوع الصورة", (event.pattern_match.group(1) or "").strip())


@rthon_bot.rthon_cmd(pattern=r"تباين صورة(?:\s+(\S+))?$", command=("تباين صورة", plugin_category), info={"header": "تعديل تباين ألوان الصورة"})
async def cmd_contrast_img(event):
    await _run_img_cmd(event, "contrast", "تعديل تباين الصورة", (event.pattern_match.group(1) or "").strip())


@rthon_bot.rthon_cmd(pattern=r"تشبع صورة(?:\s+(\S+))?$", command=("تشبع صورة", plugin_category), info={"header": "تقوية تشبّع وحيوية ألوان الصورة"})
async def cmd_saturate_img(event):
    await _run_img_cmd(event, "saturate", "رفع تشبع الألوان", (event.pattern_match.group(1) or "").strip())


@rthon_bot.rthon_cmd(pattern=r"فلتر عتيق$", command=("فلتر عتيق", plugin_category), info={"header": "تطبيق فلتر كلاسيكي عتيق (سيبيا) على الصورة"})
async def cmd_sepia_img(event):
    await _run_img_cmd(event, "sepia", "فلتر كلاسيكي عتيق")


@rthon_bot.rthon_cmd(pattern=r"فلتر نيون$", command=("فلتر نيون", plugin_category), info={"header": "تطبيق فلتر خطوط النيون المضيئة على الصورة"})
async def cmd_neon_img(event):
    await _run_img_cmd(event, "neon", "فلتر خطوط النيون")


@rthon_bot.rthon_cmd(pattern=r"قلب افقي$", command=("قلب افقي", plugin_category), info={"header": "عكس الصورة أفقياً (مرآة)"})
async def cmd_fliph_img(event):
    await _run_img_cmd(event, "fliph", "قلب أفقي (مرآة)")


@rthon_bot.rthon_cmd(pattern=r"قلب عمودي$", command=("قلب عمودي", plugin_category), info={"header": "قلب الصورة رأساً على عقب"})
async def cmd_flipv_img(event):
    await _run_img_cmd(event, "flipv", "قلب عمودي")


@rthon_bot.rthon_cmd(pattern=r"تدوير صورة(?:\s+(-?\d{1,3}))?$", command=("تدوير صورة", plugin_category), info={"header": "تدوير الصورة بزاوية محددة (افتراضي 90)"})
async def cmd_rotate_img(event):
    await _run_img_cmd(event, "rotate", "تدوير الصورة", (event.pattern_match.group(1) or "90").strip())


@rthon_bot.rthon_cmd(pattern=r"علامة مائية(?:\s+([\s\S]+))?$", command=("علامة مائية", plugin_category), info={"header": "إضافة علامة مائية (حقوق) باسمك على الصورة"})
async def cmd_watermark_img(event):
    await _run_img_cmd(event, "watermark", "إضافة علامة مائية", (event.pattern_match.group(1) or "").strip())


@rthon_bot.rthon_cmd(pattern=r"قص مربع$", command=("قص مربع", plugin_category), info={"header": "قص الصورة بمقاس مربع 1:1 جاهز للبروفايل"})
async def cmd_square_img(event):
    await _run_img_cmd(event, "square", "قص مربع 1:1")


@rthon_bot.rthon_cmd(pattern=r"الوان الصورة$", command=("الوان الصورة", plugin_category), info={"header": "استخراج أهم 6 ألوان من الصورة مع أكواد HEX"})
async def cmd_palette_img(event):
    await _run_img_cmd(event, "palette", "لوحة ألوان الصورة المستخرجة")


@rthon_bot.rthon_cmd(pattern=r"مقاس صورة(?:\s+([\s\S]+))?$", command=("مقاس صورة", plugin_category), info={"header": "تغيير أبعاد الصورة (مثال: .مقاس صورة 512x512)"})
async def cmd_resize_img(event):
    await _run_img_cmd(event, "resize", "تغيير مقاس الصورة", (event.pattern_match.group(1) or "512x512").strip())


@rthon_bot.rthon_cmd(pattern=r"معلومات الصورة$", command=("معلومات الصورة", plugin_category), info={"header": "عرض الأبعاد والحجم والصيغة والنظام اللوني للصورة"})
async def cmd_info_img(event):
    raw, err = await _get_reply_image(event)
    if err:
        return await edit_delete(event, err)
    im = Image.open(io.BytesIO(raw))
    kb = len(raw) / 1024.0
    await edit_or_reply(
        event,
        "<b>🖼️ تفاصيل الصورة الفنية</b>\n"
        f"<blockquote>• الأبعاد: <code>{im.width} × {im.height}</code> بكسل\n"
        f"• الصيغة: <code>{im.format or 'غير معروف'}</code> | النظام اللوني: <code>{im.mode}</code>\n"
        f"• الحجم: <code>{kb:.1f} KB</code> ({len(raw):,} بايت)\n"
        f"• النسبة: <code>{im.width / max(1, im.height):.2f}</code></blockquote>\n" + RIGHTS_BOX,
        parse_mode="html",
    )
