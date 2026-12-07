"""
777 RTHON — 4-Page Stylish Compact Blockquote Transparent Commands Menu (v6.1)
Developer: @QQCQQC | Channel: @Source_R777
"""

from __future__ import annotations

import os
import re
import time

from telethon import Button, events
from telethon.events import CallbackQuery

from rthon import __version__, rthon_bot
from ..Config import Config
from ..core import check_owner
from ..core.managers import edit_or_reply
from ..sql_helper.globals import gvarstatus

RIGHTS_BOX = "<blockquote>👨‍💻 @QQCQQC | 📢 @Source_R777</blockquote>"


def _resolve_cmd_pic() -> str:
    custom = gvarstatus("CMD_PIC")
    if custom:
        return custom
    for candidate in ("TRalls/media/commands_777.jpg", "TRallstests/media/commands_777.jpg"):
        if os.path.isfile(candidate):
            return candidate
    return "TRallstests/media/commands_777.jpg"


RTHON_CMD_PIC = _resolve_cmd_pic()
TG_BOT = Config.TG_BOT_USERNAME

# ==================== القوائم الرئيسية (4 صفحات متناسقة وبسيطة) ====================

# دليل الأقسام: يوضح وظيفة كل رقم فوق الأزرار قبل فتح القسم.
PAGE_SECTIONS = {
    1: [
        "01 البحث والتحميل", "02 أوامر البوت", "03 التوقيت التلقائي",
        "04 حماية الكروب", "05 إدارة المجموعة والتاك", "06 حماية الخاص والحساب",
        "07 الميديا والصيغ", "08 أوامر الفارات", "09 الخدمات والترحيب",
    ],
    2: [
        "10 الألعاب", "11 التسلية القديمة", "12 التحشيش", "13 الستوريات",
        "14 الأفتارات", "15 الأدوات الاحترافية والسيرفر",
        "16 التسلية الذكية والألعاب", "17 تفاعلات ورسوم بحر 777",
        "18 أسعار وملاحظات وإضافات", "19 الذاتية التلقائية وإضافات بحر²",
    ],
    3: [
        "20 أوامر السوبر", "21 التطوير الذكي", "22 الاحتراف والأمان",
        "23 النخبة والذكاء", "24 الانتحال والترجمة", "25 الترفيه العراقي",
        "26 المقالب والتفاعلات", "27 المقاييس وتحليل الشخصية",
    ],
    4: [
        "28 الأدوات الذكية والزخرفة", "29 ترحيب المطور والترتيبات",
        "30 المتزوجين والعشاق", "31 أوامر الكبار فقط",
        "32 أدوات تليغرام الخارقة", "33 المال والبيزنس والأمان",
        "34 ألعاب ومواقف تفاعلية", "35 إدارة الرسائل والميديا",
    ],
}

def _menu_page(page: int, subtitle: str) -> str:
    directory = "\n".join(f"<code>{_html_escape(item)}</code>" for item in PAGE_SECTIONS[page])
    return (
        "<b>777 RTHON</b>  <code>COMMAND CENTER</code>\n"
        "<blockquote>🟢 <b>ONLINE</b>     <i>PREMIUM GLASS INTERFACE</i></blockquote>\n"
        f"<b>{subtitle}</b>  <code>0{page} / 04</code>\n"
        f"<blockquote>{directory}</blockquote>\n"
        "<blockquote><i>اختر رقم القسم لعرض أوامره، ثم اضغط على أي اقتباس لنسخ الأمر</i></blockquote>"
    )

MENU_PAGE_1 = _menu_page(1, "القائمة الرئيسية")
MENU_PAGE_2 = _menu_page(2, "الأقسام الأساسية")
MENU_PAGE_3 = _menu_page(3, "الأقسام المتقدمة")
MENU_PAGE_4 = _menu_page(4, "الأقسام الإضافية")

SECTIONS = {
    1: ("البحث والتحميل", ".بحث • .اغنيه • .فيديو • .تحميل صوت • .تحميل فيديو • .يوتيوب • .انستا • .صور • .متحركه • .فيس • .سناب • .لايكي • .بنترست"),
    2: ("أوامر البوت", ".فحص • .الفحص • .تشغيل • .اعاده تشغيل • .ايقاف البوت • .تحديث • .تحديث الان • .سورس • .777 • .المطور • .المبرمج"),
    3: ("التوقيت التلقائي", ".الاسم تلقائي • .البايو تلقائي • .البروفايل تلقائي • .ايقاف الاسم تلقائي • .ايقاف البايو تلقائي • .ايقاف البروفايل تلقائي • .وقتيه 1-17 • .الوقتي 1-14 • .اوامر الوقتي"),
    4: ("حماية الكروب", ".قفل البوتات • .قفل الاضافه • .قفل الدخول • .قفل الميديا • .قفل الفشار • .قفل الفارسيه • .قفل الروابط • .قفل المعرفات • .قفل الانلاين • .قفل الكل • .فتح الكل • .الحاله"),
    5: ("إدارة المجموعة والتاك العراقي", ".تاك الكل • .تاك عراقي • .تاك احترافي • .تاك للمشرفين • .ايقاف التاك • .تفعيل الترحيب • .تعطيل الترحيب • .اضف ترحيب • .عرض الترحيب • .نشاط الكروب • .ملخص الكروب • .فحص البوتات • .صانع تصويت • .الرابط • .رسائلي • .رسائله • .حذف رسائلي • .غادر • .رفع مشرف • .تنزيل مشرف • .رفع مالك • .احصائياتي • .كروباتي الكل • .قنواتي الكل • .المشرفين • .الاعضاء • .المحذوفين • .مسح المحظورين"),
    6: ("حماية الخاص والحساب 🛡️", ".تفعيل الحماية • .تعطيل الحماية • .اضف رسالة حماية • .حذف رسالة حماية • .اضف صورة الحماية • .اضف رسالة الحظر • .عدد تحذيرات الحماية [العدد] • .حالة الحماية • .اوامر الحماية • .سماح • .قبول • .قبول مؤقت • .رفض • .رفض الكل • .كتم • .كتم الخاص • .فك كتم • .حظر • .بلوك • .الغاء حظر • .الغاء بلوك • .المقبولين • .المكتومين • .ايدي • .تفعيل ايدي الرد • .تفعيل ايدي الكروب • .صورته • .رابطه • .كشف • .الاسماء • .تخزين الخاص تفعيل • .تخزين الكروبات تفعيل"),
    7: ("الميديا والصيغ", ".ملصق • .حزمه • .حزمة • .معلومات الملصق • .ملصقات • .لملصق • .لصوره • .دائري • .حول بصمه • .حول صوت • .لمتحركه • .لمتحرك • .ضغط • .لوجو • .ملاحظة صوتية • .تحويل PDF • .صنع باركود • .بطاقة نص • .تعتيم صورة • .ابيض واسود • .عكس صورة"),
    8: ("أوامر الفارات", ".اوامر الفارات • .اضف رسالة حماية • .اضف رسائل الحماية • .اضف صورة الفحص • .اضف صورة الاوامر • .اضف صورة الحماية • .اضف صورة الوقتي • .اضف كليشة الفحص • .اضف البايو • .جلب • .حذف"),
    9: ("الخدمات والترحيب", ".تفعيل الترحيب • .تعطيل الترحيب • .اضف ترحيب • .عرض الترحيب • .اضف رد تلقائي • .حذف رد تلقائي • .الردود التلقائية • .الاذاعه • .توجيه للكروبات • .توجيه للخاص • .اذاعة للكل • .النشر • .المساعد • .حالة الطقس • .مواقيت الصلاة • .الموقع • .تلكراف • .حاسبه • .ترجم • .صوت جوجل • .مؤقت • .حافظة • .لصق • .سرعه النت"),
    10: ("الألعاب", ".بلاي • .كت • .اكس او • .نرد • .رمي_نرد • .سهم • .سله • .حظ • .خيرني • .تويت • .قرعة الكروب • .سؤال جماعي"),
    11: ("التسلية القديمة", ".تسليه • .تسليه1 • .تسليه2 • .تسليه3 • .تسليه4 • .تسليه5 • .تسليه7 • .تسليه8 • .تسليه9 • .حيوان • .زاحف • .مشهور • .مشهوره"),
    12: ("التحشيش", ".التحشيش • .اوصف • .هينه • .نسبه الحب • .نسبه الغباء • .نسبه النجاح • .رفع تاج • .رفع بقلبي • .رفع صاك • .رفع مدير • .رفع منشئ"),
    13: ("الستوريات", ".حالات واتس • .ستوري انمي • .ادت • .رياكشن • .ميمز • .غنيلي • .شعر • .رقيه"),
    14: ("الأفتارات", ".ولد انمي • .بنت انمي • .رمادي • .رماديه • .بيست • .حب • .ري اكشن • .معلومه"),
    15: ("الأدوات الاحترافية والسيرفر", ".بنك • .بنج • .حالة_السيرفر • .لوحة_المطور • .زخرفة • .عكس • .عدد • .كلمة_سر • .تذكير • .وقت_العراق • .توقيت دولي • .نسخة_احتياطية • .تنظيف_مؤقت"),
    16: ("التسلية الذكية والألعاب", ".نكت • .لغز • .حقيقة • .مثل • .بيت_شعر • .دعاء • .صراحة • .جرأة • .لو_خيروك • .روليت • .عجلة_حظ • .توافق"),
    17: ("تفاعلات ورسوم بحر 777", ".عناق • .وردة • .نسافر • .نلعب • .زرافه • .هاك • .طيارة • .سيارة • .صاروخ • .قنبلة • .اسد • .فراشة • .طائر • .حصان • .فيل • .ديناصور • .تنين • .شلال • .نافورة • .نجوم • .بحر • .شمس • .برق • .قوس_قزح • .شمعة • .بالون • .كعكة • .هدية • .تاج • .علم • .روبوت • .زومبي • .ساحر • .جنية • .عملاق • .قزم • .تزلج • .دراجة"),
    18: ("أسعار وملاحظات وإضافات", ".عملة [مبلغ] [من] [إلى] • .ذهب • .كريبتو • .سعر الصرف • .ملاحظة [اسم] [نص] • .ملاحظاتي • .حذف_ملاحظة [اسم] • .تشفير_نص • .فك_تشفير • .اختيار [خيار1 | خيار2] • .تقييم [شيء] • .اقتباس [نص]"),
    19: ("الذاتية التلقائية وإضافات بحر²", ".تفعيل الذاتيه • .تعطيل الذاتيه • .حالة الذاتيه • .اعادة_تشغيل • .احصائيات • .تنزيل • .حظر • .الغاء_حظر • .كتم • .فك_كتم • .طرد • .بث • .حاسبة • .كلمة_عشوائية • .حذف_رسائلي [عدد]"),
    20: (
        "أوامر السوبر ⚡",
        ".اوامر السوبر • .المطور • .المبرمج • .تكرار [العدد] [الوقت] [النص] • .ايقاف تكرار • .رساله مجدوله [العدد] [الوقت] [النص] • .ايقاف المجدولة • .المجدولة • .توجيه للكروبات • .توجيه للخاص • .اذاعة للكل • .نشر مؤقت [الوقت] [النص] • .ايقاف النشر المؤقت • .رسالة مؤقتة [الوقت] [النص] • .فحص السوبر • .فحص الاخطاء • .معلومات الشات • .منشن الكل • .ايقاف المنشن • .رابط الرسالة • .اختصار [رابط] • .تحليل النص [نص] • .عد تنازلي [ثواني]",
    ),
    21: (
        "حزمة التطوير الذكي 👑",
        ".اوامر التطوير • .تفعيل ايدي الرد • .تعطيل ايدي الرد • .تفعيل ايدي الكروب • .تعطيل ايدي الكروب • .تفعيل كاشف الحذف • .تعطيل كاشف الحذف • .تفعيل كاشف التعديل • .تعطيل كاشف التعديل • .اضف رد تلقائي [كلمة | رد] • .حذف رد تلقائي • .الردود التلقائية • .نشاط الكروب • .بحث رسائل [كلمة] • .فحص البوتات • .نسخ المحادثة [عدد] • .صانع تصويت [سؤال | خيار1 | خيار2] • .كتابة [نص] • .تأثير قلوب [نص] • .ساعة حية • .قرعة [الكروب / أسماء] • .سؤال جماعي • .توقيت دولي • .حساب نسبة [جزء] [كل]",
    ),
    22: (
        "حزمة الاحتراف والأمان 💎",
        ".اوامر الاحتراف • .فحص الامان • .الجلسات النشطة • .حالة القيود • .اخفاء الظهور • .اظهار الظهور • .قفل الخصوصية • .ملاحظة صوتية [نص] • .صنع باركود [نص/رابط] • .تحويل PDF • .ملخص الكروب • .استخراج الروابط [عدد] • .استخراج اليوزرات [عدد] • .تذكير ذكي [وقت] [نص] • .مواقيت الصلاة [المدينة] • .كريبتو • .ويكيبيديا [بحث] • .حالة الطقس [المدينة] • .لقطة موقع [رابط] • .تشفير سري [مفتاح | نص] • .فك سري [مفتاح | كود] • .زخرفة انكليزي [نص] • .كم باقي [تاريخ] • .حاسبة خصم [سعر] [نسبة] • .هاشتاك [كلمة]",
    ),
    23: (
        "حزمة النخبة والذكاء 🔮",
        ".اوامر النخبة • .حالة الدردشات • .قراءة الكل • .اضف مهمة [نص] • .مهامي • .انجاز مهمة [رقم] • .حذف مهامي • .بطاقة نص [نص/بالرد] • .تعتيم صورة • .ابيض واسود • .عكس صورة • .عمر الحساب • .فحص موقع [رابط] • .معلومات رابط [رابط] • .استخراج ارقام • .سعر الصرف [مبلغ] • .تحويل هجري • .تحويل وحدات [قيمة] [وحدة] • .مؤشر كتلة [وزن] [طول] • .حذف المكرر • .ترتيب اسطر • .نصيحة اليوم • .حكمة اليوم",
    ),
    24: (
        "الانتحال والترجمة المطوّرة 🌐",
        ".انتحال [بالرد/معرف] • .نسخ [بالرد/معرف] • .ايقاف انتحال • .ايقاف الانتحال • .اعاده • .حالة الانتحال • .ترجم [بالرد تلقائي] • .ترجم عربي • .ترجم انكليزي • .ترجم تركي • .ترجم فرنسي • .ترجم الماني • .ترجم فارسي • .ترجم كردي • .ترجم روسي • .ترجم [كود اللغة] • .صوت جوجل [ar/en ; نص]",
    ),
    25: (
        "الترفيه العراقي الجديد 🎭",
        ".نكت • .نكتة • .هرمونات [بالرد] • .عصبية [بالرد] • .حضن [بالرد] • .بوسة [بالرد] • .رقب [بالرد] • .مزاجيات [بالرد] • .مزاجي • .زرفة [بالرد]",
    ),
    26: (
        "المقالب والتفاعلات الممتعة 🔥",
        ".صفعة [بالرد] • .كف [بالرد] • .بوكس [بالرد] • .تفجير [بالرد] • .مقلب [بالرد] • .شاي [بالرد] • .چاي [بالرد] • .قهوة [بالرد] • .عزيمة [بالرد] • .شطب [بالرد] • .تهديد [بالرد] • .رقصة • .تصفيق [بالرد] • .دعم [بالرد]",
    ),
    27: (
        "المقاييس وتحليل الشخصية 🎯",
        ".مقياس_الجمال [بالرد] • .مقياس_الذكاء [بالرد] • .مقياس_الحظ [بالرد] • .مقياس_النكد [بالرد] • .مقياس_الصداقة [بالرد] • .تحليل_شخصية [بالرد] • .حظك_اليوم [بالرد] • .تحدي • .بطاقة_عضو [بالرد]",
    ),
    28: (
        "الأدوات الذكية والزخرفة ✨",
        ".كتابة_فخمة [نص/بالرد] • .زخرفة_اسمي [اسم] • .تنظيف_نص [نص/بالرد] • .تعداد_كلمات [نص/بالرد] • .حساب_عمر_دقيق [YYYY-MM-DD] • .توليد_يوزرات [كلمة] • .فحص_ايدي [بالرد/معرف] • .تثبيت_ذكي [صامت] • .مسح_سريع [عدد]",
    ),
    29: (
        "ترحيب المطور والترتيبات 👑",
        ".تفعيل ترحيب المطور • .تعطيل ترحيب المطور • .حالة ترحيب المطور • .كليشة ترحيب المطور [نص] • .حالة الانتحال • .فحص الاوامر • .ترتيب الحساب • .احصائيات السورس",
    ),
    30: (
        "أوامر المتزوجين والعشاق 💍❤️",
        ".عقد زواج [بالرد] • .طلاق [بالرد] • .توافق الحب [بالرد] • .نسبة الغيرة [بالرد] • .نسبة الوفاء [بالرد] • .غزل عراقي [بالرد] • .رسالة حب [بالرد] • .اعتذار [بالرد] • .منو الغلطان [بالرد] • .ذكرى زواج [YYYY-MM-DD] • .موعدنا • .اختبار العشاق • .قلب نابض [بالرد] • .هدية حبيبي [بالرد] • .لقب حبيبي [بالرد]",
    ),
    31: (
        "أوامر الكبار فقط 🔞🔥",
        ".صراحة كبار • .جرأة كبار • .لو خيروك كبار • .نكت كبار • .سؤال جريء • .تحدي المتزوجين • .لعبة السهرة • .اعتراف ليلي • .كشف الجرأة [بالرد] • .مزاج الليل [بالرد] • .عقاب جريء [بالرد] • .زرفة برو [بالرد] • .قفل الكبار • .فتح الكبار",
    ),
    32: (
        "أدوات تليغرام الخارقة (2026) ⚡",
        ".حفظ مقيد [رابط الرسالة] • .حفظ ستوري [معرف/بالرد] • .مترجم حي [عربي/انكليزي] • .مترجم رسائلي [لغة] • .ايقاف مترجم حي • .تفاعل تلقائي [إيموجي] • .ايقاف تفاعل • .رادار اونلاين [بالرد/معرف] • .ايقاف رادار • .رسائل متلاشية [ثواني] • .ايقاف متلاشية • .تفريغ صوت [بالرد] • .كروبات مشتركة [بالرد/معرف] • .وضع التركيز [سبب] • .ايقاف التركيز",
    ),
    33: (
        "المال والبيزنس والأمان 📊💼",
        ".لوحة الاسواق • .حاسبة اللوت [رصيد] [مخاطرة%] [ستوب] • .حاسبة اعلانات [ميزانية] [نقرات] [مبيعات] [ربح] • .صنع اقتباس [بالرد/نص] • .كشف شبح • .قائمة مهام [مهمة] • .تشييك [رقم] • .مسح قائمتي • .خزنة سرية [اسم | مفتاح | نص] • .فتح خزنة [اسم | مفتاح] • .خزنتي • .كشف رابط [رابط]",
    ),
    34: (
        "ألعاب ومواقف تفاعلية نادرة ⚖️🎲",
        ".كشف الكذب [بالرد] • .محكمة الكروب [بالرد] • .سجن [بالرد] • .افراج [بالرد] • .عراف [بالرد] • .حجرة • .ورقة • .مقص • .مافيا سريع [أسماء بـ |] • .توقع مباراة [فريق1 | فريق2] • .قصف جبهة [بالرد] • .تقييم بروفايل [بالرد] • .منو الاقوى [بالرد أو اسم1 | اسم2] • .سؤال عميق",
    ),
    35: (
        "إدارة الرسائل والميديا 🧰",
        ".تفاصيل الرسالة [بالرد] • .تفاعلات الرسالة [بالرد] • .المثبتة [عدد] • .احصاء الوسائط [عدد] • .تصدير المحادثة [عدد]",
    ),
}


def _format_section(num: int) -> str:
    title, raw_commands = SECTIONS[num]
    rows = []
    for raw in raw_commands.split("•"):
        item = raw.strip()
        if not item:
            continue
        # The command name is copyable; bracketed usage notes (e.g. [بالرد],
        # [نص], [عدد]) are displayed as guidance and are never part of the copy.
        match = re.match(r"^(.*?)(\s*\[.*\])$", item)
        if match:
            command, note = match.group(1).strip(), match.group(2).strip()
        else:
            command, note = item, ""
        command_html = _html_escape(command)
        note_html = f" <i>{_html_escape(note)}</i>" if note else ""
        rows.append(f"<blockquote><code>{command_html}</code>{note_html}</blockquote>")

    body = "\n".join(rows)
    return (
        "<b>777 RTHON</b>  <code>COMMAND CENTER</code>\n"
        "<blockquote>🟢 <b>ONLINE</b>     <i>PREMIUM COMMANDS</i></blockquote>\n"
        f"<b>〔{num:02d}〕 {_html_escape(title)}</b>\n"
        "<i>اضغط على الأمر لنسخه · الملاحظات للشرح فقط ولا تُنسخ</i>\n"
        f"{body}"
    )


def _html_escape(value: str) -> str:
    return (
        value.replace("&", "&amp;")
        .replace("<", "&lt;")
        .replace(">", "&gt;")
    )


def _section_button(num: int):
    # أزرار رقمية نظيفة بلا دوائر أو رموز لونية؛ ألوان خلفية الأزرار
    # تتحكم بها واجهة تيليجرام ولا يدعمها Telethon كتنسيق مخصص.
    return Button.inline(f"{num:02d}", data=f"rsec_{num}")


def _three_column_rows(first: int, last: int):
    numbers = list(range(first, last + 1))
    return [[_section_button(n) for n in numbers[i:i + 3]] for i in range(0, len(numbers), 3)]


def _buttons_page_1():
    return _three_column_rows(1, 9) + [
        [Button.inline("التالي  ›", data="rpage_2")]
    ]


def _buttons_page_2():
    return _three_column_rows(10, 19) + [
        [Button.inline("‹ السابق", data="rpage_1"), Button.inline("التالي  ›", data="rpage_3")]
    ]


def _buttons_page_3():
    return _three_column_rows(20, 27) + [
        [Button.inline("‹ السابق", data="rpage_2"), Button.inline("التالي  ›", data="rpage_4")]
    ]


def _buttons_page_4():
    return _three_column_rows(28, 35) + [
        [Button.inline("‹ السابق", data="rpage_3"), Button.inline("⌂ الرئيسية", data="rpage_1")]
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
    elif query.startswith("Source_R777") or query.startswith("TRalls"):
        txt = "<b>🌊 قناة ومطور سورس 777 RTHON</b>\n" + RIGHTS_BOX
        btns = [[Button.url("📢 قناة السورس @Source_R777", "https://t.me/Source_R777"), Button.url("👨‍💻 المطور @QQCQQC", "https://t.me/QQCQQC")]]
        if _has_valid_pic(pic) and pic.endswith((".jpg", ".png")):
            res = builder.photo(pic, text=txt, buttons=btns, parse_mode="html")
        else:
            res = builder.article(title="777 RTHON — @Source_R777", text=txt, buttons=btns, parse_mode="html")
        await event.answer([res])
    elif query.startswith("سورس"):
        tm = time.strftime("%I:%M %p")
        txt = (
            f"<b>🌊 سورس 777 RTHON OMEGA</b>\n"
            f"<blockquote>• الإصدار: <code>v{__version__}</code>\n"
            f"• الوقت: <code>{tm}</code>\n"
            f"• القوائم: <code>4 صفحات / 35 قسم متكامل</code>\n"
            f"• الحالة: آمن ومستقر 100% ✓</blockquote>\n"
            + RIGHTS_BOX
        )
        btns = [[Button.url("📢 @Source_R777", "https://t.me/Source_R777"), Button.url("👨‍💻 @QQCQQC", "https://t.me/QQCQQC")]]
        if _has_valid_pic(pic) and pic.endswith((".jpg", ".png")):
            res = builder.photo(pic, text=txt, buttons=btns, parse_mode="html")
        else:
            res = builder.article(title="777 RTHON Source", text=txt, buttons=btns, parse_mode="html")
        await event.answer([res])


@rthon_bot.tgbot.on(CallbackQuery(data=re.compile(rb"rpage_(1|2|3|4)$")))
@check_owner
async def cb_pages(event):
    page = event.pattern_match.group(1).decode()
    if page == "1":
        await event.edit(MENU_PAGE_1, buttons=_buttons_page_1(), parse_mode="html")
    elif page == "2":
        await event.edit(MENU_PAGE_2, buttons=_buttons_page_2(), parse_mode="html")
    elif page == "3":
        await event.edit(MENU_PAGE_3, buttons=_buttons_page_3(), parse_mode="html")
    else:
        await event.edit(MENU_PAGE_4, buttons=_buttons_page_4(), parse_mode="html")


@rthon_bot.tgbot.on(CallbackQuery(data=re.compile(rb"rsec_(\d+)$")))
@check_owner
async def cb_sections(event):
    num = int(event.pattern_match.group(1).decode())
    if num <= 9:
        back = "rpage_1"
    elif num <= 19:
        back = "rpage_2"
    elif num <= 27:
        back = "rpage_3"
    else:
        back = "rpage_4"
    await event.edit(_format_section(num), buttons=[[Button.inline("⬅️ رجـوع", data=back)]], parse_mode="html")


# ==================== Userbot Commands (.الاوامر / .الأوامر / .م1 .. .م34) ====================

@rthon_bot.rthon_cmd(pattern="الاوامر(?: |$)(.*)")
async def cmd_inline_menu(event):
    tg_bot = Config.TG_BOT_USERNAME or TG_BOT
    res = await event.client.inline_query(tg_bot, "الاوامر")
    await res[0].click(event.chat_id)
    await event.delete()


@rthon_bot.rthon_cmd(pattern="(Source_R777|رثون|777)$")
async def cmd_channels(event):
    tg_bot = Config.TG_BOT_USERNAME or TG_BOT
    res = await event.client.inline_query(tg_bot, "Source_R777")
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
        "<b>777 RTHON  ·  COMMAND CENTER</b>\n"
        "<blockquote>🟢 ONLINE</blockquote>\n"
        "<blockquote expandable>" + "\n".join(lines) + "</blockquote>"
    )
    await edit_or_reply(event, txt, parse_mode="html")


@rthon_bot.rthon_cmd(pattern=r"م(\d{1,2})(?: |$)(.*)")
async def cmd_menu_number(event):
    num = int(event.pattern_match.group(1))
    if num not in SECTIONS:
        return await edit_or_reply(event, "❌ رقم القائمة غير موجود. القوائم المتاحة من `.م1` إلى `.م35`.")
    await edit_or_reply(event, _format_section(num), parse_mode="html")
