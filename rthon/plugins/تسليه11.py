# 777 RTHON — @Source_R777 | Dev: @QQCQQC
"""
777 RTHON — Authentic Iraqi Humor, Proverbs, Riddles & Meters (تسليه11)
"""

from __future__ import annotations

import asyncio
import html
import random

from rthon import rthon_bot
from ..core.managers import edit_or_reply
from . import get_user_from_event

plugin_category = "الترفيه"
DEV_ID = 5773122107
RIGHTS_BOX = "<blockquote>👨‍💻 @QQCQQC | 📢 @Source_R777</blockquote>"


def _bar(pct: int) -> str:
    n = max(0, min(10, round(pct / 10)))
    return "█" * n + "░" * (10 - n)


async def _resolve_target(event):
    me = await event.client.get_me()
    target = None
    custom_text = ""
    if event.is_reply:
        rep = await event.get_reply_message()
        target = await rep.get_sender() if rep else None
    elif event.pattern_match and event.pattern_match.lastindex:
        arg = (event.pattern_match.group(1) or "").strip()
        if arg:
            try:
                target, _ = await get_user_from_event(event)
            except Exception:
                custom_text = arg[:32]
    if custom_text:
        return None, f"<b>{html.escape(custom_text)}</b>", False
    if target is None:
        target = me
    name = html.escape((getattr(target, "first_name", None) or getattr(target, "username", None) or "الصديق").strip())
    mention_html = f'<a href="tg://user?id={target.id}"><b>{name}</b></a>'
    is_dev = (target.id == DEV_ID and me.id != DEV_ID)
    return target, mention_html, is_dev


_STATUSES = [
    "رايق وجاي يشرب چاي ويباوع على سوالف الكروب بصمت ☕😌",
    "شبعان نوم بس بعده يكول تعبان ومالي خلك 😴😂",
    "يفكر يسوي مشروع يصير بيه مليونير من باجر الصبح 💼💸",
    "فاتح تليغرام ومنتظر سالفة دسمة حتى يدخل على الخط 👀📱",
    "جوعان وحاير بين لفة كص لو صينية دولمة 🌯🍲",
    "كاشخ وطالع الجو مالته فوك النخل ✨🌴",
]

_IRAQI_ANALYSIS = [
    "شخصية ديوانية أصيلة: هادئ بالبداية بس من ياخذ ميانة يصير روح الكروب 🤍👑",
    "ذكي ولماح: يلزم السالفة وهي طايرة وصعب أحد يمشيها عليه 🕵️‍♂️⚡",
    "قلبه أبيض مثل كيمر السدة: يزعل دقيقتين ويرضى باستكان چاي ☕🤍",
    "راعي فزعة وسند: وقت الشدة أول واحد يوكفلك بلا تردد 💪🇮🇶",
    "ملِك السهر والفهاوة: يصحى بالليل وينام ويه صياح الديك 🌙😂",
]

_CARS = [
    "جكسارا V8 سوداء مظللة 🚙🖤",
    "مارسيدس G-Class 2027 👑🚘",
    "تشارجر هيلكات تهز الشارع 🏎️🔥",
    "بورش باناميرا فخمة ✨🚗",
    "ستوتة رياضية توربو مع شاشة أندرويد 😂🛵",
    "تاهو 2026 لوحة مميزة 777 🚘⚡",
]

_JOBS = [
    "مدير عام شركة ذهب وبترول 💼💰",
    "مبرمج وهاكر أخلاقي عالمي 💻⚡",
    "شيف مشويات وكباب 5 نجوم 🍢👨‍🍳",
    "رئيس ديوان الصلح بالكروب ⚖️👑",
    "تاجر سيارات وعقارات ببغداد 🏢🚘",
    "معلّق رياضي وكوميدي مشهور 🎙️😂",
]

_WHO_IN_GROUP = [
    "منو أكثر شخص بالكروب يقرأ الرسائل وما يرد؟ 👀📱",
    "منو أكثر شخص يسهر للصبح وينام الظهر؟ 🌙😴",
    "منو أسرع واحد يعصب وأسرع واحد يرضى؟ 😡➡️😊",
    "منو أكثر واحد يحب الأكل والعزايم بالكروب؟ 🍽️😋",
    "منو صاحب أطيب قلب وأكثر واحد يساعد الكل؟ 🤍✨",
    "منو أكثر واحد عنده سوالف تضحّك الكروب كله؟ 😂🎭",
    "منو أكثر واحد يتأخر عن المواعيد؟ ⏰🏃‍♂️",
]

_PROVERBS = [
    ("الباب اللي يجيك منه ريح سده واستريح", "ابتعد عن مصدر المشاكل وريح بالك."),
    ("اللي ما يعرف الصقر يشويه", "اللي ما يقدّر قيمة الشي الثمين يضيّعه."),
    ("مد رجلك على كد غطاك", "اعرف إمكانياتك ولا تبالغ فوق طاقتك."),
    ("الجار قبل الدار", "اختيار الناس الزينة حولك أهم من المكان."),
    ("تموت الحرة ولا تاكل بثديها", "عزة النفس والكرامة فوق كل حاجة."),
    ("حبل الكذب قصير", "الكذب ينكشف بسرعة مهما طال."),
    ("الصاحب ساحب", "صديقك يأثر بطبعك ومستقبلك فاختره صح."),
]

_RIDDLES = [
    ("شيء يمشي وياك بالنهار ويختفي بالليل، شنو هو؟", "الظل"),
    ("بيته أخضر وسكانه سود ومفتاحه حديد، شنو هو؟", "الرگي (البطيخ الأحمر)"),
    ("ياكل كلشي وما يشبع، وإذا شرب ماي يموت، شنو هو؟", "النار"),
    ("إله عين وحدة بس ما يشوف بيها، شنو هو؟", "الإبرة"),
    ("يطير بلا جناح ويبجي بلا عيون، شنو هو؟", "الغيم / السحاب"),
    ("كل ما تاخذ منه يكبر أكثر، شنو هو؟", "الحفرة"),
]

_STORIES = [
    "عراقي اشترى تلفون جديد وحطله لاصق حماية وكفر حديد وحطه بالكنتور وكال: حتى لا ينكسر! وظل يستخدم النوكيا 😂📱",
    "واحد فات للمطعم وكال: أريد نفر كباب بلا دهن وبلا بصل وبلا خبز... العامل كاله: عمي اشرب كلاص ماي واطلع 😂🍢",
    "اثنين راكبين كيا، السايق يمشي 140، الراكب كاله: خوية خفف شوية! كاله: لا تخاف أنا غمضت عيوني حتى ما أخاف 😂🚌",
    "واحد سأل صاحبه: ليش تكتب بالورقة وتضحك؟ كاله: جاي أدز رسالة لنفسي! كاله: وشنو بيها؟ كاله: ما أدري بعدني ما فتحتها 😂✉️",
]

_MEDALS = [
    "🏅 وسام روح الكروب وضحكته",
    "👑 وسام الهيبة والرزانة العراقية",
    "🔥 وسام الفزعة والوفاء الدرجة الأولى",
    "☕ وسام خبير الچاي والديوان",
    "🧠 وسام العقلية الذكية والردود السريعة",
]


@rthon_bot.rthon_cmd(pattern=r"شنو_وضعك(?:\s|$)([\s\S]*)", command=("شنو_وضعك", plugin_category))
async def status_iraq_cmd(event):
    _, m_html, _ = await _resolve_target(event)
    await edit_or_reply(
        event,
        f"<b>🇮🇶 تقرير وضع {m_html} الحالي</b>\n<blockquote>• {random.choice(_STATUSES)}</blockquote>\n" + RIGHTS_BOX,
        parse_mode="html",
    )


@rthon_bot.rthon_cmd(pattern=r"تحليل_عراقي(?:\s|$)([\s\S]*)", command=("تحليل_عراقي", plugin_category))
async def analysis_iraq_cmd(event):
    _, m_html, _ = await _resolve_target(event)
    await edit_or_reply(
        event,
        f"<b>🧠 تحليل شخصية عراقي — {m_html}</b>\n<blockquote>• {random.choice(_IRAQI_ANALYSIS)}</blockquote>\n" + RIGHTS_BOX,
        parse_mode="html",
    )


@rthon_bot.rthon_cmd(pattern=r"راتبك_الجاي(?:\s|$)([\s\S]*)", command=("راتبك_الجاي", plugin_category))
async def next_salary_cmd(event):
    _, m_html, is_dev = await _resolve_target(event)
    sal = "$50,000 / شهر 👑" if is_dev else random.choice(["3,500,000 دينار عراقي 💸", "$4,500 دولار شهرياً 💵", "12,000,000 دينار + سيارة شركة 🚘", "$10,000 شهرياً + حوافز 🔥", "750,000 دينار + وجبة غداء مجانية 😂"])
    await edit_or_reply(
        event,
        f"<b>💸 توقع الراتب المستقبلي — {m_html}</b>\n<blockquote>• الراتب المتوقع: <b>{sal}</b>\n• ملاحظة: لا تنسى تعزمنا بأول شهر 😂✨</blockquote>\n" + RIGHTS_BOX,
        parse_mode="html",
    )


@rthon_bot.rthon_cmd(pattern=r"سيارتك_المستقبلية(?:\s|$)([\s\S]*)", command=("سيارتك_المستقبلية", plugin_category))
async def future_car_cmd(event):
    _, m_html, _ = await _resolve_target(event)
    await edit_or_reply(
        event,
        f"<b>🚘 سيارتك المستقبلية — {m_html}</b>\n<blockquote>• السيارة اللي طلعتلك: <b>{random.choice(_CARS)}</b></blockquote>\n" + RIGHTS_BOX,
        parse_mode="html",
    )


@rthon_bot.rthon_cmd(pattern=r"وظيفتك_الجاية(?:\s|$)([\s\S]*)", command=("وظيفتك_الجاية", plugin_category))
async def future_job_cmd(event):
    _, m_html, _ = await _resolve_target(event)
    await edit_or_reply(
        event,
        f"<b>💼 وظيفتك المستقبلية — {m_html}</b>\n<blockquote>• المهنة الأنسب إلك: <b>{random.choice(_JOBS)}</b></blockquote>\n" + RIGHTS_BOX,
        parse_mode="html",
    )


@rthon_bot.rthon_cmd(pattern=r"منو_بالكروب$", command=("منو_بالكروب", plugin_category))
async def who_group_cmd(event):
    await edit_or_reply(
        event,
        f"<b>👥 فعالية الكروب — منشن الشخص الصح!</b>\n<blockquote>• {random.choice(_WHO_IN_GROUP)}</blockquote>\n" + RIGHTS_BOX,
        parse_mode="html",
    )


@rthon_bot.rthon_cmd(pattern=r"مثل_عراقي$", command=("مثل_عراقي", plugin_category))
async def iraqi_proverb_cmd(event):
    p, meaning = random.choice(_PROVERBS)
    await edit_or_reply(
        event,
        f"<b>🇮🇶 مثل عراقي أصيل</b>\n<blockquote>• <b>«{p}»</b>\n• المعنى: {meaning}</blockquote>\n" + RIGHTS_BOX,
        parse_mode="html",
    )


@rthon_bot.rthon_cmd(pattern=r"حزورة_عراقية$", command=("حزورة_عراقية", plugin_category))
async def iraqi_riddle_cmd(event):
    q, a = random.choice(_RIDDLES)
    msg = await edit_or_reply(
        event,
        f"<b>🧩 حزورة عراقية</b>\n<blockquote>• {q}\n• ⏳ <i>الإجابة تظهر بعد 6 ثوانٍ...</i></blockquote>",
        parse_mode="html",
    )
    await asyncio.sleep(6)
    try:
        await msg.edit(
            f"<b>🧩 حزورة عراقية</b>\n<blockquote>• {q}\n• ✅ <b>الإجابة:</b> <code>{a}</code></blockquote>\n" + RIGHTS_BOX,
            parse_mode="html",
        )
    except Exception:
        pass


@rthon_bot.rthon_cmd(pattern=r"سالفة_عراقية$", command=("سالفة_عراقية", plugin_category))
async def iraqi_story_cmd(event):
    await edit_or_reply(
        event,
        f"<b>😂 سالفة عراقية ع الطاير</b>\n<blockquote>{random.choice(_STORIES)}</blockquote>\n" + RIGHTS_BOX,
        parse_mode="html",
    )


_IRAQI_METERS = {
    "درجة_التعب": ("مقياس التعب والإرهاق 😮‍💨", "يحتاج إجازة أسبوع وسفرة للشمال 🏔️"),
    "نسبة_الرزالة": ("مقياس الرزالة والمشاغبة 😈", "مشاغب الكروب الأول بدون منافس 😂"),
    "نسبة_الفهاوة": ("مقياس الفهاوة والتسرح 🤪", "عايش بكوكب ثاني وما يدري بالدنيا 😂"),
    "نسبة_الكشخة": ("مقياس الكشخة والأناقة 😎✨", "ستايل وهيبة وحضور فخم 🔥"),
    "نسبة_الطيبة": ("مقياس طيبة القلب 🤍", "قلب صافي ونية طيبة الله يحفظك 🤍✨"),
}


@rthon_bot.rthon_cmd(
    pattern=r"(درجة_التعب|نسبة_الرزالة|نسبة_الفهاوة|نسبة_الكشخة|نسبة_الطيبة)(?:\s|$)([\s\S]*)",
    command=("نسبة_الكشخة", plugin_category),
)
async def iraqi_meters_cmd(event):
    key = event.pattern_match.group(1)
    title, comment = _IRAQI_METERS[key]
    _, m_html, is_dev = await _resolve_target(event)
    pct = (100 if key in ("نسبة_الكشخة", "نسبة_الطيبة") else 0) if is_dev else random.randint(20, 100)
    await edit_or_reply(
        event,
        f"<b>📊 {title}</b>\n"
        "<blockquote>"
        f"• العضو: {m_html}\n"
        f"• النتيجة: <code>{pct}%</code> {_bar(pct)}\n"
        f"• التعليق: {comment}"
        "</blockquote>\n" + RIGHTS_BOX,
        parse_mode="html",
    )


@rthon_bot.rthon_cmd(pattern=r"وسام_عراقي(?:\s|$)([\s\S]*)", command=("وسام_عراقي", plugin_category))
async def iraqi_medal_cmd(event):
    _, m_html, _ = await _resolve_target(event)
    await edit_or_reply(
        event,
        f"<b>🏅 تكريم ديوان 777</b>\n<blockquote>يُمنح {m_html} رسمياً: <b>{random.choice(_MEDALS)}</b> ✨🇮🇶</blockquote>\n" + RIGHTS_BOX,
        parse_mode="html",
    )


@rthon_bot.rthon_cmd(pattern=r"شهادة_تقدير(?:\s|$)([\s\S]*)", command=("شهادة_تقدير", plugin_category))
async def cert_cmd(event):
    _, m_html, _ = await _resolve_target(event)
    code = random.randint(1000, 9999)
    await edit_or_reply(
        event,
        "<b>📜✨ شهادة شكر وتقدير رسمية — 777 RTHON</b>\n"
        "<blockquote>"
        f"• تُمنح إلى: {m_html}\n"
        "• السبب: <b>حضوره المميز وروحه الجميلة وتفاعله الراقي في المجموعة</b> 🌟\n"
        f"• رقم التوثيق: <code>IQ-777-{code}</code> ✅"
        "</blockquote>\n" + RIGHTS_BOX,
        parse_mode="html",
    )


MENU_HTML = '<b>777 RTHON  COMMAND CENTER</b>\n🟢 ONLINE     PREMIUM COMMANDS\n<b>〔.تسليه11〕 اللهجة والمقالب العراقية الأصيلة (11) 🇮🇶🆕</b>\n<i>اضغط على الأمر لنسخه · الشرح لا يُنسخ</i>\n<blockquote expandable><code>.شنو_وضعك</code> + بالرد/نص — تقرير عراقي ساخر عن وضع الشخص الحالي\n<code>.تحليل_عراقي</code> + بالرد/نص — تحليل شخصية باللهجة العراقية\n<code>.راتبك_الجاي</code> + بالرد/نص — توقع راتب الشخص المستقبلي\n<code>.سيارتك_المستقبلية</code> + بالرد/نص — توقع السيارة اللي راح يشتريها\n<code>.وظيفتك_الجاية</code> + بالرد/نص — توقع المهنة المناسبة للشخص\n<code>.منو_بالكروب</code> — سؤال فعالية (منو أكثر شخص بالكروب...)\n<code>.مثل_عراقي</code> — مثل شعبي عراقي أصيل مع معناه\n<code>.حزورة_عراقية</code> — حزورة بغدادية مع الإجابة بعد 6 ثوانٍ\n<code>.سالفة_عراقية</code> — موقف وسالفة عراقية مضحكة\n<code>.درجة_التعب</code> + بالرد/نص — مقياس التعب والإرهاق اليومي\n<code>.نسبة_الرزالة</code> + بالرد/نص — مقياس الرزالة والمشاغبة\n<code>.نسبة_الفهاوة</code> + بالرد/نص — مقياس الفهاوة والتسرح\n<code>.نسبة_الكشخة</code> + بالرد/نص — مقياس الكشخة والأناقة\n<code>.نسبة_الطيبة</code> + بالرد/نص — مقياس طيبة القلب\n<code>.وسام_عراقي</code> + بالرد/نص — منح وسام عراقي مميز للشخص\n<code>.شهادة_تقدير</code> + بالرد/نص — إصدار شهادة تقدير فخمة للعضو</blockquote>\n<blockquote>👨\u200d💻 @QQCQQC | 📢 @Source_R777</blockquote>'


@rthon_bot.rthon_cmd(pattern=r"تسليه11$")
async def _taslia11_menu_cmd(rthon_ev):
    await edit_or_reply(rthon_ev, MENU_HTML, parse_mode="html")
