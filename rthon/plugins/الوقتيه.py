# @Source_R777 - 777 RTHON
# Copyright (C) 2022-2026 TRalls. All Rights Reserved
# <https://t.me/Source_R777> | <https://github.com/raiis1/777-RTHON/>

from __future__ import annotations

import asyncio
import io
import os
import sys

from PIL import Image, ImageDraw, ImageFont

from rthon import rthon_bot
from ..core.managers import edit_delete, edit_or_reply
from ..sql_helper.globals import addgvar, delgvar, gvarstatus

plugin_category = "الادوات"

FONT_STYLES = {
    "1": "rthon/helpers/styles/RThon.ttf",
    "2": "rthon/helpers/styles/Starjedi.ttf",
    "3": "rthon/helpers/styles/Papernotes.ttf",
    "4": "rthon/helpers/styles/Terserah.ttf",
    "5": "rthon/helpers/styles/Photography Signature.ttf",
    "6": "rthon/helpers/styles/Austein.ttf",
    "7": "rthon/helpers/styles/Dream MMA.ttf",
    "8": "rthon/helpers/styles/EASPORTS15.ttf",
    "9": "rthon/helpers/styles/KGMissKindergarten.ttf",
    "10": "rthon/helpers/styles/212 Orion Sans PERSONAL USE.ttf",
    "11": "rthon/helpers/styles/Alien-Encounters-Regular.ttf",
    "12": "rthon/helpers/styles/Cream Cake.otf",
    "13": "rthon/helpers/styles/Hello Valentina.ttf",
    "14": "rthon/helpers/styles/Linebeam.ttf",
    "15": "rthon/helpers/styles/PEPSI_pl.ttf",
    "16": "rthon/helpers/styles/Paskowy.ttf",
    "17": "rthon/helpers/styles/digital.ttf",
}

DIGIT_STYLES = {
    "1": "𝟭𝟮𝟯𝟰𝟱𝟲𝟳𝟴𝟵𝟬",
    "2": "𝟏𝟐𝟑𝟒𝟓𝟔𝟕𝟖𝟗𝟎",
    "3": "١٢٣٤٥٦٧٨٩٠",
    "4": "₁₂₃₄₅₆₇₈₉₀",
    "5": "¹²³⁴⁵⁶⁷⁸⁹⁰",
    "6": "➊➋➌➍➎➏➐➑➒✪",
    "7": "❶❷❸❹❺❻❼❽❾⓿",
    "8": "➀➁➂➃➄➅➆➇➈⊙",
    "9": "⓵⓶⓷⓸⓹⓺⓻⓼⓽⓪",
    "10": "①②③④⑤⑥⑦⑧⑨⓪",
    "11": "𝟣𝟤𝟥𝟦𝟧𝟨𝟩𝟪𝟫𝟢",
    "12": "𝟷𝟸𝟹𝟺𝟻𝟼𝟽𝟾𝟿𝟶",
    "13": "𝟙𝟚𝟛𝟜𝟝𝟞𝟟𝟠𝟡𝟘",
    "14": "１２３４５６７８９０",
}

THEME_NAMES = {
    "0": "بدون ثيم (الساعة صافية فقط) 🖤",
    "1": "سايبر أزرق وذهبي 💎",
    "2": "ملكي أسود وذهبي 👑",
    "3": "بنفسجي نيون مجرّي 🔮",
    "4": "زمردي فاخر 🌿",
    "5": "أحمر قرمزي ناري 🔥",
    "6": "تيتانيوم فضي فاخر 🌙",
    "7": "وردي روز قولد أنيق 🌸",
    "8": "أوشن فيروزي نيون 🌊",
    "9": "كاربون رياضي برتقالي 🏎️",
    "10": "لؤلؤي أبيض ملكي 🤍",
    "11": "نيون ماتريكس أخضر 💻",
    "12": "غروب ذهبي بنفسجي 🌅",
}

RTHON_VP_cmd = (
    "<b>⚡ أوامر التوقيت التلقائي والزخارف — 777 RTHON</b>\n"
    "<blockquote expandable>"
    "<b>🕒 تشغيل وإيقاف التلقائي:</b>\n"
    "• <code>.الاسم تلقائي</code> + اسم | <code>.ايقاف الاسم تلقائي</code>\n"
    "• <code>.الاسم الاخير تلقائي</code> + نص | <code>.ايقاف الاسم الاخير</code>\n"
    "• <code>.اسم متقطع</code> + اسم | <code>.ايقاف اسم متقطع</code>\n"
    "• <code>.البايو تلقائي</code> + نص | <code>.ايقاف البايو تلقائي</code>\n"
    "• <code>.بايو متغير</code> + عبارات بـ | | <code>.ايقاف بايو متغير</code>\n"
    "• <code>.البروفايل تلقائي</code> + اسم | <code>.ايقاف البروفايل تلقائي</code>\n\n"
    "<b>🎨 تغيير خط صورة البروفايل الوقتي:</b>\n"
    "• <code>.وقتيه 1</code> حتى <code>.وقتيه 17</code> | <code>.معاينة الخطوط</code>\n\n"
    "<b>🔢 تغيير زخرفة أرقام الاسم والبايو الوقتي:</b>\n"
    "• <code>.الوقتي 1</code> حتى <code>.الوقتي 14</code>\n\n"
    "<b>✨ الثيمات والوضع الصافي والتخصيص المتقدم:</b>\n"
    "• <code>.ثيم الوقتي 0</code> (بدون ثيم) أو <code>1</code> حتى <code>12</code> | <code>.معاينة الثيمات</code>\n"
    "• <code>.ثيم تلقائي</code> | <code>.الوضع الليلي الوقتي</code> | <code>.معاينة الوقتي</code>\n"
    "• <code>.ساعة عقارب</code> | <code>.شريط اليوم</code> | <code>.تحية الوقت</code>\n"
    "• <code>.عد تنازلي بروفايل</code> + تاريخ | عنوان | <code>.ايقاف عد تنازلي</code>\n"
    "• <code>.اسم الوقتي</code> + اسم/بدون | <code>.تاريخ الوقتي</code>\n"
    "• <code>.لون الوقت</code> + لون | <code>.موقع الوقت</code> + فوق/وسط/تحت | <code>.حجم الوقت</code> + صغير/وسط/كبير\n"
    "• <code>.خلفية الوقتي</code> (بالرد) | <code>.خلفية حسابي</code> | <code>.حذف خلفية الوقتي</code>\n"
    "• <code>.الوضع السريع</code> | <code>.وضع الامان</code> | <code>.ضبط الوقت</code>\n"
    "• <code>.فحص الوقت</code> | <code>.حالة الوقتي</code> | <code>.إعادة الوقت</code> | <code>.إحصائيات الوقت</code>\n"
    "</blockquote>\n"
    "👨‍💻 @QQCQQC | 📢 @Source_R777"
)


def _trigger_live_refresh(kind: str) -> None:
    mod = sys.modules.get("rthon.plugins.الوقتي")
    fn = getattr(mod, "trigger_instant_refresh", None) if mod is not None else None
    if callable(fn):
        try:
            fn(kind)
        except Exception:
            pass


def _render_fonts_gallery() -> bytes:
    cols, rows = 3, 6
    cell_w, cell_h = 340, 120
    pad = 16
    w = cols * cell_w + (cols + 1) * pad
    h = rows * cell_h + (rows + 1) * pad + 60

    img = Image.new("RGB", (w, h), (14, 18, 30))
    draw = ImageDraw.Draw(img)

    try:
        f_head = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 28)
        f_lbl = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 20)
    except Exception:
        f_head = f_lbl = ImageFont.load_default()

    draw.text((pad, 16), "777 RTHON — Clock Fonts Preview (1 - 17)", fill=(255, 210, 90), font=f_head)

    for idx in range(1, 18):
        key = str(idx)
        fp = FONT_STYLES[key]
        r = (idx - 1) // cols
        c = (idx - 1) % cols
        x0 = pad + c * (cell_w + pad)
        y0 = 64 + pad + r * (cell_h + pad)
        x1, y1 = x0 + cell_w, y0 + cell_h

        draw.rounded_rectangle((x0, y0, x1, y1), radius=16, fill=(24, 32, 52), outline=(0, 185, 235), width=2)
        draw.text((x0 + 14, y0 + 10), f"#{key}", fill=(255, 210, 90), font=f_lbl)

        try:
            f_sample = ImageFont.truetype(fp, 48) if os.path.isfile(fp) else f_head
        except Exception:
            f_sample = f_head

        sample = "12:30"
        bb = draw.textbbox((0, 0), sample, font=f_sample)
        tw, th = bb[2] - bb[0], bb[3] - bb[1]
        tx = x0 + (cell_w - tw) / 2 - bb[0]
        ty = y0 + 24 + (cell_h - 24 - th) / 2 - bb[1]
        draw.text((tx, ty), sample, fill=(255, 255, 255), font=f_sample)

    buf = io.BytesIO()
    img.save(buf, format="JPEG", quality=92)
    return buf.getvalue()


@rthon_bot.rthon_cmd(
    pattern=r"وقتي[هة](?:\s|$)([\s\S]*)",
    command=("وقتيه", plugin_category),
    info={"header": "اختيار خط البروفايل الوقتي (1-17)", "usage": "{tr}وقتيه 1"},
)
async def set_pic_font(event):
    choice = (event.pattern_match.group(1) or "").strip()
    if choice not in FONT_STYLES:
        return await edit_or_reply(
            event,
            "<b>🎨 اختر رقم خط البروفايل الوقتي من 1 إلى 17</b>\n"
            "<blockquote>• مثال: <code>.وقتيه 1</code> أو <code>.وقتيه 17</code>\n"
            "• لمشاهدة شكل كل الخطوط بصورة واحدة: <code>.معاينة الخطوط</code></blockquote>",
            parse_mode="html",
        )
    font_path = FONT_STYLES[choice]
    if not os.path.isfile(font_path):
        return await edit_delete(event, f"⚠️ ملف الخط رقم `{choice}` غير موجود على السيرفر: `{font_path}`")
    existed = gvarstatus("DEFAULT_PIC") is not None
    addgvar("DEFAULT_PIC", font_path)
    _trigger_live_refresh("pic")
    action = "تغيير" if existed else "إضافة"
    await edit_or_reply(
        event,
        f"<b>✅ تم {action} خط البروفايل الوقتي ({choice}) بنجاح</b>\n"
        f"<blockquote>• الخط: <code>{font_path}</code>\n"
        f"• تم التحديث الفوري تلقائياً (أرسل <code>.البروفايل تلقائي</code> أو <code>.معاينة الوقتي</code>).</blockquote>",
        parse_mode="html",
    )


@rthon_bot.rthon_cmd(
    pattern=r"الوقتي(?:\s|$)([\s\S]*)",
    command=("الوقتي", plugin_category),
    info={"header": "اختيار زخرفة أرقام الاسم والبايو الوقتي (1-14)", "usage": "{tr}الوقتي 1"},
)
async def set_digit_style(event):
    choice = (event.pattern_match.group(1) or "").strip()
    if choice not in DIGIT_STYLES:
        samples = "\n".join(f"• <code>.الوقتي {k}</code> ➪ {v}" for k, v in DIGIT_STYLES.items())
        return await edit_or_reply(
            event,
            f"<b>🔢 زخارف أرقام الوقت التلقائي (1 - 14)</b>\n<blockquote expandable>{samples}</blockquote>",
            parse_mode="html",
        )
    style = DIGIT_STYLES[choice]
    addgvar("ZI_FN", style)
    _trigger_live_refresh("name")
    _trigger_live_refresh("bio")
    _trigger_live_refresh("lname")
    _trigger_live_refresh("rbio")
    await edit_or_reply(
        event,
        f"<b>✅ تم تفعيل زخرفة الأرقام رقم ({choice}) بنجاح</b>\n"
        f"<blockquote>• الشكل: <code>{style}</code>\n"
        f"• يعمل تلقائياً وفوراً مع الاسم والاسم الأخير والبايو والبايو المتغير بدون إعادة تشغيل.</blockquote>",
        parse_mode="html",
    )


@rthon_bot.rthon_cmd(
    pattern=r"ثيم الوقتي(?:\s|$)([\s\S]*)",
    command=("ثيم الوقتي", plugin_category),
    info={"header": "اختيار ثيم البروفايل الوقتي (0 بدون ثيم، أو 1-12)", "usage": "{tr}ثيم الوقتي 0"},
)
async def set_pic_theme(event):
    choice = (event.pattern_match.group(1) or "").strip()
    if choice in ("بدون", "بدون ثيم", "صافي", "off", "none"):
        choice = "0"
    if choice not in THEME_NAMES:
        lines = "\n".join(f"• <code>.ثيم الوقتي {k}</code> ➪ {v}" for k, v in THEME_NAMES.items())
        return await edit_or_reply(
            event,
            f"<b>🎨 ثيمات البروفايل الوقتي الفخمة (0 - 12)</b>\n"
            f"<blockquote>{lines}\n\n"
            f"• لمعاينة جميع الثيمات بصورة واحدة: <code>.معاينة الثيمات</code></blockquote>",
            parse_mode="html",
        )
    delgvar("AUTOPIC_AUTO_THEME")
    delgvar("AUTOPIC_DAY_NIGHT")
    addgvar("AUTOPIC_THEME", choice)
    _trigger_live_refresh("pic")
    extra_hint = (
        "\n• يمكنك أيضاً وضع صورتك بـ <code>.خلفية حسابي</code> أو <code>.خلفية الوقتي</code> لتظهر الساعة صافية فوقها!"
        if choice == "0"
        else ""
    )
    await edit_or_reply(
        event,
        f"<b>✅ تم تفعيل ثيم البروفايل الوقتي رقم ({choice}) بنجاح</b>\n"
        f"<blockquote>• الثيم: <b>{THEME_NAMES[choice]}</b>\n"
        f"• تم التحديث فوراً (للمعاينة السريعة أرسل: <code>.معاينة الوقتي</code>).{extra_hint}</blockquote>",
        parse_mode="html",
    )


@rthon_bot.rthon_cmd(
    pattern=r"معاينة الخطوط$",
    command=("معاينة الخطوط", plugin_category),
    info={"header": "إرسال صورة تعرض شكل جميع خطوط البروفايل الوقتي (1-17)"},
)
async def preview_fonts_cmd(event):
    status = await edit_or_reply(event, "🎨 **جاري تجهيز لوحة معاينة الخطوط الـ 17...**")
    try:
        jpg_bytes = await asyncio.to_thread(_render_fonts_gallery)
        bio = io.BytesIO(jpg_bytes)
        bio.name = "fonts_preview_777.jpg"
        await event.client.send_file(
            event.chat_id,
            bio,
            caption="🎨 **معاينة جميع خطوط البروفايل الوقتي (1 - 17)**\nاختر رقم الخط بالأمر: `.وقتيه [الرقم]`",
        )
        await status.delete()
    except Exception as exc:
        await edit_delete(status, f"❌ تعذر إنشاء معاينة الخطوط: `{exc}`")


@rthon_bot.rthon_cmd(
    pattern=r"اوامر الوقتي$",
    command=("اوامر الوقتي", plugin_category),
    info={"header": "عرض قائمة أوامر التوقيت التلقائي والزخارف", "usage": "{tr}اوامر الوقتي"},
)
async def auto_time_help(event):
    await edit_or_reply(event, RTHON_VP_cmd, parse_mode="html")
