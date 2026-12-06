"""
777 RTHON — Compact Blockquote Transparent Commands Menu
Developer: @QQCQQC (5773122107) | Channel: @TRalls
"""

from __future__ import annotations

import os
import re
import time

from telethon import Button, events
from telethon.events import CallbackQuery, InlineQuery

from rthon import __version__, rthon_bot
from ..Config import Config
from ..core import check_owner
from ..core.managers import edit_or_reply
from ..sql_helper.globals import gvarstatus
from . import mention


def _resolve_cmd_pic() -> str:
    custom = gvarstatus("CMD_PIC")
    if custom:
        return custom
    for candidate in ("TRalls/media/commands_777.jpg", "TRallstests/media/commands_777.jpg"):
        if os.path.isfile(candidate):
            return candidate
    return "TRalls/media/commands_777.jpg"


RTHON_CMD_PIC = _resolve_cmd_pic()
TG_BOT = Config.TG_BOT_USERNAME

# ==================== نصوص القوائم بنظام الاقتباس المضغوط ====================

MENU_PAGE_1 = (
    "<b>🌊 لوحة أوامر 777 RTHON الشفافة (1/2)</b>\n"
    "<blockquote>"
    "<b>❶</b> البحث والتحميل  |  <b>❷</b> أوامر البوت\n"
    "<b>❸</b> التوقيت التلقائي  |  <b>❹</b> حماية الكروب\n"
    "<b>❺</b> إدارة المجموعة  |  <b>❻</b> أوامر الحساب\n"
    "<b>❼</b> الميديا والصيغ  |  <b>❽</b> الفارات\n"
    "<b>❾</b> الخدمات العامة"
    "</blockquote>\n"
    "👨‍💻 <b>المطور:</b> @QQCQQC  |  📢 <b>القناة:</b> @TRalls"
)

MENU_PAGE_2 = (
    "<b>🌊 لوحة أوامر 777 RTHON الشفافة (2/2)</b>\n"
    "<blockquote>"
    "<b>❿</b> الألعاب  |  <b>⓫</b> التسلية القديمة\n"
    "<b>⓬</b> التحشيش  |  <b>⓭</b> الستوريات\n"
    "<b>⓮</b> الأفتارات  |  <b>⓯</b> أدوات احترافية 🆕\n"
    "<b>⓰</b> تسلية ذكية 🆕  |  <b>⓱</b> تفاعلات بحر 🆕\n"
    "<b>⓲</b> أوامر إضافية 🆕  |  <b>⓳</b> الذاتية التلقائية 🆕\n"
    "<b>⓴</b> أوامر السوبر ⚡"
    "</blockquote>\n"
    "👨‍💻 <b>المطور:</b> @QQCQQC  |  📢 <b>القناة:</b> @TRalls"
)

SECTIONS = {
    1: ("البحث والتحميل", ".بحث • .اغنيه • .فيديو • .تحميل صوت • .تحميل فيديو • .يوتيوب • .انستا • .صور • .متحركه • .فيس • .سناب • .لايكي • .بنترست"),
    2: ("أوامر البوت", ".فحص • .الفحص • .تشغيل • .اعاده تشغيل • .ايقاف البوت • .تحديث • .تحديث الان • .سورس • .777 • .المطور • .المبرمج"),
    3: ("التوقيت التلقائي", ".الاسم تلقائي • .البايو تلقائي • .البروفايل تلقائي • .ايقاف الاسم تلقائي • .ايقاف البايو تلقائي • .ايقاف البروفايل تلقائي • .وقتيه 1-17 • .الوقتي 1-14 • .اوامر الوقتي"),
    4: ("حماية الكروب", ".قفل البوتات • .قفل الاضافه • .قفل الدخول • .قفل الميديا • .قفل الفشار • .قفل الفارسيه • .قفل الروابط • .قفل المعرفات • .قفل الانلاين • .قفل الكل • .فتح الكل • .الحاله"),
    5: ("إدارة المجموعة", ".الرابط • .رسائلي • .رسائله • .حذف رسائلي • .غادر • .رفع مشرف • .تنزيل مشرف • .رفع مالك • .تاك • .ايقاف التاك • .احصائياتي • .كروباتي الكل • .قنواتي الكل • .المشرفين • .الاعضاء • .قروب • .المحذوفين • .مسح المحظورين"),
    6: ("أوامر الحساب والحماية", ".ايدي • .ا • .الايدي • .صورته • .رابطه • .كشف • .الاسماء • .تخزين الخاص تفعيل • .تخزين الكروبات تفعيل • .الحمايه تفعيل • .قبول • .رفض • .بلوك • .المقبولين • .حظر • .كتم • .طرد • .ح عام • .ك عام • .ط عام"),
    7: ("الميديا والصيغ", ".ملصق • .حزمه • .حزمة • .معلومات الملصق • .ملصقات • .لملصق • .لصوره • .دائري • .حول بصمه • .حول صوت • .لمتحركه • .لمتحرك • .ضغط • .لوجو"),
    8: ("أوامر الفارات", ".اوامر الفارات • .اضف صورة الفحص • .اضف صورة الاوامر • .اضف صورة الحماية • .اضف صورة الوقتي • .اضف كليشة الفحص • .اضف كليشة الحماية • .اضف البايو • .جلب • .حذف"),
    9: ("الخدمات العامة", ".الترحيب • .الردود • .الاذاعه • .توجيه للكروبات • .توجيه للخاص • .اذاعة للكل • .النشر • .المساعد • .الطقس • .صلاة • .الموقع • .تلكراف • .حاسبه • .ترجم • .تهجي • .مؤقت • .حافظة • .لصق"),
    10: ("الألعاب", ".بلاي • .كت • .اكس او • .نرد • .رمي_نرد • .سهم • .سله • .حظ • .خيرني • .تويت"),
    11: ("التسلية القديمة", ".تسليه • .تسليه1 • .تسليه2 • .تسليه3 • .تسليه4 • .تسليه5 • .تسليه7 • .تسليه8 • .تسليه9 • .حيوان • .زاحف • .مشهور • .مشهوره"),
    12: ("التحشيش", ".التحشيش • .اوصف • .هينه • .نسبه الحب • .نسبه الغباء • .نسبه النجاح • .رفع تاج • .رفع بقلبي • .رفع صاك • .رفع مدير • .رفع منشئ"),
    13: ("الستوريات", ".حالات واتس • .ستوري انمي • .ادت • .رياكشن • .ميمز • .غنيلي • .شعر • .رقيه"),
    14: ("الأفتارات", ".ولد انمي • .بنت انمي • .رمادي • .رماديه • .بيست • .حب • .ري اكشن • .معلومه"),
    15: ("الأدوات الاحترافية والسيرفر 🆕", ".بنك • .بنج • .حالة_السيرفر • .لوحة_المطور • .زخرفة • .عكس • .عدد • .كلمة_سر • .تذكير • .وقت_العراق • .نسخة_احتياطية • .تنظيف_مؤقت"),
    16: ("التسلية الذكية والألعاب 🆕", ".نكتة • .لغز • .حقيقة • .مثل • .بيت_شعر • .دعاء • .صراحة • .جرأة • .لو_خيروك • .روليت • .عجلة_حظ • .توافق"),
    17: ("تفاعلات ورسوم بحر 777 🆕", ".بوسه • .عناق • .وردة • .نسافر • .نلعب • .زرافه • .هاك • .طيارة • .سيارة • .صاروخ • .قنبلة • .اسد • .فراشة • .طائر • .حصان • .فيل • .ديناصور • .تنين • .شلال • .نافورة • .نجوم • .بحر • .شمس • .برق • .قوس_قزح • .شمعة • .بالون • .كعكة • .هدية • .تاج • .علم • .روبوت • .زومبي • .ساحر • .جنية • .عملاق • .قزم • .تزلج • .دراجة"),
    18: ("أوامر إضافية وأسعار وملاحظات 🆕", ".عملة [مبلغ] [من] [إلى] • .ذهب • .ملاحظة [اسم] [نص] • .ملاحظاتي • .حذف_ملاحظة [اسم] • .تشفير_نص • .فك_تشفير • .اختيار [خيار1 | خيار2] • .تقييم [شيء] • .اقتباس [نص]"),
    19: ("الذاتية التلقائية وإضافات بحر² 🆕", ".تفعيل الذاتيه • .تعطيل الذاتيه • .حالة الذاتيه • .اعادة_تشغيل • .احصائيات • .تنزيل • .حظر • .الغاء_حظر • .كتم • .فك_كتم • .طرد • .بث • .حاسبة • .كلمة_عشوائية • .حذف_رسائلي [عدد]"),
    20: (
        "أوامر السوبر ⚡",
        ".اوامر السوبر • .المطور • .المبرمج • .تكرار [العدد] [الوقت] [النص] • .ايقاف تكرار • .رساله مجدوله [العدد] [الوقت] [النص] • .ايقاف المجدولة • .المجدولة • .توجيه للكروبات • .توجيه للخاص • .اذاعة للكل • .نشر مؤقت [الوقت] [النص] • .ايقاف النشر المؤقت • .رسالة مؤقتة [الوقت] [النص] • .فحص السوبر • .فحص الاخطاء • .معلومات الشات • .منشن الكل • .ايقاف المنشن • .رابط الرسالة • .اختصار [رابط] • .تحليل النص [نص] • .عد تنازلي [ثواني]",
    ),
}


def _format_section(num: int) -> str:
    title, cmds = SECTIONS[num]
    return (
        f"<b>🌊 قسم ({num}) — {title}</b>\n"
        f"<blockquote expandable>{cmds}</blockquote>\n"
        f"👨‍💻 @QQCQQC  |  📢 @TRalls"
    )


def _buttons_page_1():
    return [
        [Button.inline("❶", data="rsec_1"), Button.inline("❷", data="rsec_2"), Button.inline("❸", data="rsec_3")],
        [Button.inline("❹", data="rsec_4"), Button.inline("❺", data="rsec_5"), Button.inline("❻", data="rsec_6")],
        [Button.inline("❼", data="rsec_7"), Button.inline("❽", data="rsec_8"), Button.inline("❾", data="rsec_9")],
        [Button.inline("التالي ⇒", data="rpage_2")],
    ]


def _buttons_page_2():
    return [
        [Button.inline("❿", data="rsec_10"), Button.inline("⓫", data="rsec_11"), Button.inline("⓬", data="rsec_12")],
        [Button.inline("⓭", data="rsec_13"), Button.inline("⓮", data="rsec_14"), Button.inline("⓯", data="rsec_15")],
        [Button.inline("⓰", data="rsec_16"), Button.inline("⓱", data="rsec_17"), Button.inline("⓲", data="rsec_18")],
        [Button.inline("⓳", data="rsec_19"), Button.inline("⓴ السوبر ⚡", data="rsec_20")],
        [Button.inline("⇐ السابق", data="rpage_1")],
    ]


def _has_valid_pic(pic: str | None) -> bool:
    return bool(pic and (pic.startswith("http") or os.path.isfile(pic)))


# ==================== Inline Handlers (.الاوامر / .777 / .سورس) ====================

@rthon_bot.tgbot.on(events.InlineQuery)
@check_owner
async def rthon_inline_menus(event):
    query = (event.text or "").strip()
    builder = event.builder
    pic = _resolve_cmd_pic()
    if query.startswith("الاوامر"):
        btns = _buttons_page_1()
        if _has_valid_pic(pic) and pic.endswith((".jpg", ".png")):
            res = builder.photo(pic, text=MENU_PAGE_1, buttons=btns, parse_mode="html")
        else:
            res = builder.article(title="777 RTHON — الأوامر", text=MENU_PAGE_1, buttons=btns, parse_mode="html")
        await event.answer([res])
    elif query.startswith("TRalls"):
        txt = (
            "<b>🌊 قنوات ومطور سورس 777 RTHON</b>\n"
            "<blockquote>👨‍💻 المطور: @QQCQQC\n📢 القناة الرسمية: @TRalls</blockquote>"
        )
        btns = [[Button.url("📢 قناة السورس @TRalls", "https://t.me/TRalls"), Button.url("👨‍💻 المطور @QQCQQC", "https://t.me/QQCQQC")]]
        if _has_valid_pic(pic) and pic.endswith((".jpg", ".png")):
            res = builder.photo(pic, text=txt, buttons=btns, parse_mode="html")
        else:
            res = builder.article(title="777 RTHON — TRalls", text=txt, buttons=btns, parse_mode="html")
        await event.answer([res])
    elif query.startswith("سورس"):
        tm = time.strftime("%I:%M %p")
        txt = (
            f"<b>🌊 سورس 777 RTHON OMEGA</b>\n"
            f"<blockquote>• الإصدار: <code>v{__version__}</code>\n"
            f"• الوقت: <code>{tm}</code>\n"
            f"• المطور: @QQCQQC\n"
            f"• القناة: @TRalls</blockquote>"
        )
        btns = [[Button.url("📢 @TRalls", "https://t.me/TRalls"), Button.url("👨‍💻 @QQCQQC", "https://t.me/QQCQQC")]]
        if _has_valid_pic(pic) and pic.endswith((".jpg", ".png")):
            res = builder.photo(pic, text=txt, buttons=btns, parse_mode="html")
        else:
            res = builder.article(title="777 RTHON Source", text=txt, buttons=btns, parse_mode="html")
        await event.answer([res])


@rthon_bot.tgbot.on(CallbackQuery(data=re.compile(rb"rpage_(1|2)$")))
@check_owner
async def cb_pages(event):
    page = event.pattern_match.group(1).decode()
    if page == "1":
        await event.edit(MENU_PAGE_1, buttons=_buttons_page_1(), parse_mode="html")
    else:
        await event.edit(MENU_PAGE_2, buttons=_buttons_page_2(), parse_mode="html")


@rthon_bot.tgbot.on(CallbackQuery(data=re.compile(rb"rsec_(\d+)$")))
@check_owner
async def cb_sections(event):
    num = int(event.pattern_match.group(1).decode())
    back = "rpage_1" if num <= 9 else "rpage_2"
    await event.edit(_format_section(num), buttons=[[Button.inline("⬅️ رجـوع", data=back)]], parse_mode="html")


# ==================== Userbot Commands (.الاوامر / .الأوامر / .م1 .. .م20) ====================

@rthon_bot.rthon_cmd(pattern="الاوامر(?: |$)(.*)")
async def cmd_inline_menu(event):
    tg_bot = Config.TG_BOT_USERNAME or TG_BOT
    res = await event.client.inline_query(tg_bot, "الاوامر")
    await res[0].click(event.chat_id)
    await event.delete()


@rthon_bot.rthon_cmd(pattern="(TRalls|ترالس|777)$")
async def cmd_channels(event):
    tg_bot = Config.TG_BOT_USERNAME or TG_BOT
    res = await event.client.inline_query(tg_bot, "TRalls")
    await res[0].click(event.chat_id)
    await event.delete()


@rthon_bot.rthon_cmd(pattern="سورس$")
async def cmd_source(event):
    tg_bot = Config.TG_BOT_USERNAME or TG_BOT
    res = await event.client.inline_query(tg_bot, "سورس")
    await res[0].click(event.chat_id)
    await event.delete()


@rthon_bot.rthon_cmd(pattern="الأوامر(?: |$)(.*)")
async def cmd_text_menu(event):
    lines = [f"<code>.م{k}</code> ➪ {v[0]}" for k, v in SECTIONS.items()]
    txt = (
        "<b>🌊 قائمة أوامر 777 RTHON (اضغط على رقم القائمة)</b>\n"
        "<blockquote expandable>" + "\n".join(lines) + "</blockquote>\n"
        "👨‍💻 @QQCQQC  |  📢 @TRalls"
    )
    await edit_or_reply(event, txt, parse_mode="html")


@rthon_bot.rthon_cmd(pattern=r"م(\d{1,2})(?: |$)(.*)")
async def cmd_menu_number(event):
    num = int(event.pattern_match.group(1))
    if num not in SECTIONS:
        return await edit_or_reply(event, "❌ رقم القائمة غير موجود. القوائم المتاحة من `.م1` إلى `.م20`.")
    await edit_or_reply(event, _format_section(num), parse_mode="html")
