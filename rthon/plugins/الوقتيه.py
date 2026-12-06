# @Source_R777 - 777 RTHON
# Copyright (C) 2022-2026 TRalls. All Rights Reserved
# <https://t.me/Source_R777> | <https://github.com/raiis1/777-RTHON/>

from __future__ import annotations

import asyncio

from rthon import rthon_bot
from ..core.managers import edit_or_reply
from ..sql_helper.globals import addgvar, gvarstatus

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

RTHON_VP_cmd = (
    "<b>⚡ أوامر التوقيت التلقائي والزخارف — 777 RTHON</b>\n"
    "<blockquote expandable>"
    "<b>🕒 تشغيل وإيقاف التلقائي:</b>\n"
    "• <code>.الاسم تلقائي [اسم]</code> | <code>.ايقاف الاسم تلقائي</code>\n"
    "• <code>.البايو تلقائي [نص]</code> | <code>.ايقاف البايو تلقائي</code>\n"
    "• <code>.البروفايل تلقائي [عنوان]</code> | <code>.ايقاف البروفايل تلقائي</code>\n\n"
    "<b>🎨 تغيير خط صورة البروفايل الوقتي:</b>\n"
    "• <code>.وقتيه 1</code> حتى <code>.وقتيه 17</code>\n\n"
    "<b>🔢 تغيير زخرفة أرقام الاسم والبايو الوقتي:</b>\n"
    "• <code>.الوقتي 1</code> حتى <code>.الوقتي 14</code>\n"
    "</blockquote>\n"
    "👨‍💻 @QQCQQC | 📢 @Source_R777"
)


@rthon_bot.rthon_cmd(
    pattern=r"وقتيه(?:\s|$)([\s\S]*)",
    command=("وقتيه", plugin_category),
    info={"header": "اختيار خط البروفايل الوقتي (1-17)", "usage": "{tr}وقتيه 1"},
)
async def set_pic_font(event):
    choice = (event.pattern_match.group(1) or "").strip()
    if choice not in FONT_STYLES:
        return await edit_or_reply(
            event,
            "<b>🎨 اختر رقم خط البروفايل الوقتي من 1 إلى 17</b>\n"
            "<blockquote>مثال: <code>.وقتيه 1</code> أو <code>.وقتيه 17</code></blockquote>",
            parse_mode="html",
        )
    font_path = FONT_STYLES[choice]
    existed = gvarstatus("DEFAULT_PIC") is not None
    addgvar("DEFAULT_PIC", font_path)
    action = "تغيير" if existed else "إضافة"
    await edit_or_reply(
        event,
        f"<b>✅ تم {action} خط البروفايل الوقتي ({choice}) بنجاح</b>\n"
        f"<blockquote>• الخط: <code>{font_path}</code>\n"
        f"• أرسل <code>.البروفايل تلقائي</code> لتفعيله مباشرة بدون إعادة تشغيل.</blockquote>",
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
    await edit_or_reply(
        event,
        f"<b>✅ تم تفعيل زخرفة الأرقام رقم ({choice}) بنجاح</b>\n"
        f"<blockquote>• الشكل: <code>{style}</code>\n"
        f"• يعمل تلقائياً وفوراً مع <code>.الاسم تلقائي</code> و <code>.البايو تلقائي</code> بدون إعادة تشغيل.</blockquote>",
        parse_mode="html",
    )


@rthon_bot.rthon_cmd(
    pattern=r"اوامر الوقتي$",
    command=("اوامر الوقتي", plugin_category),
    info={"header": "عرض قائمة أوامر التوقيت التلقائي والزخارف", "usage": "{tr}اوامر الوقتي"},
)
async def auto_time_help(event):
    await edit_or_reply(event, RTHON_VP_cmd, parse_mode="html")
