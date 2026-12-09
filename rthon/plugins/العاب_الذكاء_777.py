"""
777 RTHON — Brain Challenges, Trivia Quizzes & Interactive Group Games (18 Commands)
Developer: @QQCQQC | Channel: @Source_R777
"""

from __future__ import annotations

import html
import random
import re

from rthon import rthon_bot
from ..core.managers import edit_delete, edit_or_reply

plugin_category = "العاب_الذكاء"
RIGHTS_BOX = "<blockquote>👨‍💻 @QQCQQC | 📢 @Source_R777</blockquote>"

EMOJI_COUNTRIES = [
    ("🇮🇶🌴🏛️", "العراق"), ("🇪🇬🔺🐪", "مصر"), ("🇯🇵🍣🗻", "اليابان"), ("🇮🇹🍕🍝", "إيطاليا"),
    ("🇫🇷🗼🥐", "فرنسا"), ("🇹🇷🕌🎈", "تركيا"), ("🇧🇷⚽🌴", "البرازيل"), ("🇸🇦🕋🌴", "السعودية"),
    ("🇦🇪🏙️🐪", "الإمارات"), ("🇰🇷🎵📱", "كوريا الجنوبية"), ("🇪🇸💃⚽", "إسبانيا"), ("🇬🇧🎡☔", "بريطانيا"),
]

EMOJI_FOODS = [
    ("🍇🍚🍋🥘", "دولمة"), ("🐟🔥🍋🍞", "مسكوف"), ("🥩🔥🧅🍅", "كباب عراقي"),
    ("🧀🍅🍕🔥", "بيتزا"), ("🌯🧄🐔🥒", "شاورما"), ("🥚🍅🍳🍞", "بيض وطماطة"),
    ("🍔🧀🍟🥤", "برغر"), ("🧆🥙🍋🌶️", "فلافل"), ("🍣🥢🐟🍚", "سوشي"),
]

EMOJI_PROVERBS = [
    ("🐦✋ > 🔟🌳", "عصفور باليد خير من عشرة على الشجرة"),
    ("⏰✂️⚔️", "الوقت كالسيف إن لم تقطعه قطعك"),
    ("🐵👀👩🦌", "القرد بعين أمه غزال"),
    ("🔥💨", "ماكو دخان بدون نار"),
    ("🤝👏", "إيد وحدة ما تصفگ"),
]

TRUE_FALSE = [
    ("الأخطبوط يمتلك 3 قلوب ودمه أزرق اللون.", "صح ✅"),
    ("الشمس تدور حول الأرض مرة كل 24 ساعة.", "خطأ ❌ (الأرض هي التي تدور حول الشمس)"),
    ("العسل الطبيعي لا يفسد أبداً حتى بعد آلاف السنين.", "صح ✅"),
    ("عدد عظام جسم الإنسان البالغ هو 350 عظمة.", "خطأ ❌ (206 عظمة فقط)"),
    ("اللغة العربية هي رابع أكثر لغة استخداماً على الإنترنت.", "صح ✅"),
    ("كوكب الزهرة هو أقرب كوكب للشمس.", "خطأ ❌ (عطارد هو الأقرب)"),
]

RIDDLES = [
    ("ما هو الشيء الذي يكتب ولا يقرأ؟", "القلم"),
    ("ما هو الشيء الذي كلما أخذت منه كبر؟", "الحفرة"),
    ("له أسنان ولا يعض، فما هو؟", "المشط"),
    ("يمشي بلا أرجل ويبكي بلا عيون؟", "السحاب"),
    ("ما هو الشيء الذي يرى كل شيء وليس له عيون؟", "المرآة"),
    ("يدخل الماء ولا يبتل؟", "الضوء"),
]

NO_DOT_WORDS = ["عمر", "سمر", "حلم", "علم", "سلام", "كلام", "اسد", "حسام", "سعد", "محمد", "احمد", "عسل", "مطر", "وطن", "كرم"]

SCRAMBLE_SENTENCES = [
    "العلم نور والجهل ظلام",
    "الصديق وقت الضيق دائما",
    "من جد وجد ومن زرع حصد",
    "النجاح يبدأ بخطوة واحدة",
    "بغداد دار السلام وعاصمة الحضارة",
]

ANIME_Q = [
    ("من هو الهوكاجي الرابع في أنمي ناروتو؟", "ميناتو ناميكازي"),
    ("ما اسم سيف زورو الذي ورثه من كوينا في ون بيس؟", "وادو إيتشيمونجي"),
    ("ما هو اسم والد لوفي في ون بيس؟", "مونكي دي دراغون"),
    ("ما اسم الزانباكتو الخاص بإيتشيغو في بليتش؟", "زانغيتسو"),
    ("من هو قائد فرقة الثور الأسود في بلاك كلوفر؟", "يامي سوكيهيرو"),
    ("ما اسم قرية ناروتو؟", "كونوها (قرية الورق المخفية)"),
]

FOOTBALL_Q = [
    ("أي منتخب فاز بأكثر عدد من بطولات كأس العالم؟", "البرازيل (5 مرات)"),
    ("ما هو النادي الأكثر تتويجاً بدوري أبطال أوروبا؟", "ريال مدريد"),
    ("في أي سنة فاز منتخب العراق بكأس آسيا؟", "عام 2007 🇮🇶🏆"),
    ("من هو الهداف التاريخي لكأس العالم للرجال؟", "ميروسلاف كلوزه (16 هدفاً)"),
    ("في أي بلد أُقيمت بطولة كأس العالم 2022؟", "قطر"),
]

TECH_Q = [
    ("ما هي اللغة التي صُمّم بها هذا البوت وسورس 777 RTHON؟", "Python 🐍"),
    ("ماذا تعني اختصاراً كلمة CPU؟", "وحدة المعالجة المركزية (Central Processing Unit)"),
    ("من هو مؤسس شركة تليغرام؟", "بافل دوروف"),
    ("ماذا تعني HTTP؟", "بروتوكول نقل النص التشعبي (HyperText Transfer Protocol)"),
    ("كم بايت يوجد في الكيلوبايت الواحد (النظام الثنائي)؟", "1024 بايت"),
]

HISTORY_Q = [
    ("من هو مؤسس مدينة بغداد المدورة عام 762م؟", "الخليفة العباسي أبو جعفر المنصور"),
    ("من هو القائد الذي فتح القسطنطينية عام 1453م؟", "السلطان محمد الفاتح"),
    ("أين ظهرت أول كتابة في تاريخ البشرية (المسمارية)؟", "في بلاد الرافدين — سومر (العراق)"),
    ("من هو مؤلف مسلة القوانين الشهيرة في بابل؟", "الملك حمورابي"),
]

GEO_Q = [
    ("ما هو أطول نهر في العالم؟", "نهر النيل"),
    ("ما هي أكبر قارة في العالم من حيث المساحة؟", "آسيا"),
    ("ما هي عاصمة تركيا؟", "أنقرة"),
    ("ما هي أصغر دولة في العالم مساحةً؟", "الفاتيكان"),
    ("ما هما النهران اللذان يلتقيان في شط العرب؟", "دجلة والفرات 🇮🇶"),
]

PENALTIES = [
    "غيّر اسمك بالكروب إلى «أحب الـچاي» لمدة 10 دقائق ☕",
    "أرسل رسالة صوتية تغني فيها سطر من أغنية 🎤",
    "اعترف بأطرف موقف محرج صار وياك 😂",
    "امدح آخر شخص كتب بالكروب بـ 3 أسطر فخمة ✨",
    "ممنوع تستخدم إيموجيات لمدة 15 دقيقة 🚫",
    "حط صورة قطة بروفايلك لمدة نص ساعة 🐱",
]

GROUP_CHALLENGES = [
    "أسرع شخص يكتب كلمة «بغداد دار السلام» بدون أخطاء يفوز! 🏆",
    "أول شخص يرسل إيموجي 🦁 ثم 👑 ثم 🔥 بالترتيب يفوز!",
    "اكتب 5 أسماء دول تبدأ بحرف الميم في رسالة واحدة!",
    "أسرع شخص يحل: (15 × 4) + 17 = ؟",
    "اذكر 3 أكلات عراقية بدون نقاط في أحرفها!",
]


@rthon_bot.rthon_cmd(pattern=r"خمن الرقم$", command=("خمن الرقم", plugin_category), info={"header": "لعبة تخمين رقم سري بين 1 و 50 مع الجواب المخفي"})
async def g_num(e):
    n = random.randint(1, 50)
    hint = "الرقم زوجي" if n % 2 == 0 else "الرقم فردي"
    await edit_or_reply(e, f"<b>🔢 لعبة خمن الرقم (1 - 50)</b>\n<blockquote>• تلميح: <b>{hint}</b> وأكبر من <code>{max(1, n-8)}</code> وأصغر من <code>{min(50, n+8)}</code>\n• الإجابة: <tg-spoiler>{n}</tg-spoiler></blockquote>\n" + RIGHTS_BOX, parse_mode="html")


@rthon_bot.rthon_cmd(pattern=r"تحدي رياضيات$", command=("تحدي رياضيات", plugin_category), info={"header": "مسألة حسابية سريعة للكروب مع الحل المخفي"})
async def g_math(e):
    a, b, c = random.randint(6, 25), random.randint(3, 12), random.randint(5, 40)
    ans = a * b + c
    await edit_or_reply(e, f"<b>🧮 تحدي الرياضيات السريع</b>\n<blockquote>• احسب الناتج: <code>({a} × {b}) + {c} = ؟</code>\n• الإجابة الصحيحة: <tg-spoiler>{ans}</tg-spoiler></blockquote>\n" + RIGHTS_BOX, parse_mode="html")


@rthon_bot.rthon_cmd(pattern=r"ايموجي دولة$", command=("ايموجي دولة", plugin_category), info={"header": "تخمين اسم الدولة من الإيموجي"})
async def g_ec(e):
    em, a = random.choice(EMOJI_COUNTRIES)
    await edit_or_reply(e, f"<b>🌍 خمن الدولة من الإيموجي</b>\n<blockquote>• اللغز: {em}\n• الإجابة: <tg-spoiler>{a}</tg-spoiler></blockquote>\n" + RIGHTS_BOX, parse_mode="html")


@rthon_bot.rthon_cmd(pattern=r"ايموجي اكلة$", command=("ايموجي اكلة", plugin_category), info={"header": "تخمين اسم الأكلة من الإيموجي"})
async def g_ef(e):
    em, a = random.choice(EMOJI_FOODS)
    await edit_or_reply(e, f"<b>🍽️ خمن الأكلة من الإيموجي</b>\n<blockquote>• اللغز: {em}\n• الإجابة: <tg-spoiler>{a}</tg-spoiler></blockquote>\n" + RIGHTS_BOX, parse_mode="html")


@rthon_bot.rthon_cmd(pattern=r"ايموجي مثل$", command=("ايموجي مثل", plugin_category), info={"header": "تخمين المثل الشعبي من الإيموجي"})
async def g_ep(e):
    em, a = random.choice(EMOJI_PROVERBS)
    await edit_or_reply(e, f"<b>🗣️ خمن المثل الشعبي</b>\n<blockquote>• اللغز: {em}\n• الإجابة: <tg-spoiler>{a}</tg-spoiler></blockquote>\n" + RIGHTS_BOX, parse_mode="html")


@rthon_bot.rthon_cmd(pattern=r"صح ام خطأ$", command=("صح ام خطأ", plugin_category), info={"header": "لعبة صح أم خطأ الثقافية"})
async def g_tf(e):
    q, a = random.choice(TRUE_FALSE)
    await edit_or_reply(e, f"<b>✅❌ صح أم خطأ؟</b>\n<blockquote>• العبارة: {q}\n• الإجابة: <tg-spoiler>{a}</tg-spoiler></blockquote>\n" + RIGHTS_BOX, parse_mode="html")


@rthon_bot.rthon_cmd(pattern=r"فزورة ذكية$", command=("فزورة ذكية", plugin_category), info={"header": "فزورة ولغز ذكاء مع الحل بالسبويلر"})
async def g_rid(e):
    q, a = random.choice(RIDDLES)
    await edit_or_reply(e, f"<b>🧩 فزورة ذكية</b>\n<blockquote>• السؤال: {q}\n• الحل: <tg-spoiler>{a}</tg-spoiler></blockquote>\n" + RIGHTS_BOX, parse_mode="html")


@rthon_bot.rthon_cmd(pattern=r"بدون نقاط$", command=("بدون نقاط", plugin_category), info={"header": "تحدي كتابة جملة أو كلمات بدون نقاط"})
async def g_nodot(e):
    w = random.choice(NO_DOT_WORDS)
    await edit_or_reply(e, f"<b>✍️ تحدي بدون نقاط</b>\n<blockquote>• المطلوب: اكتب 3 كلمات عربية بدون أي نقطة تبدأ بحرف <b>({w[0]})</b>!\n• مثال مساعد: <tg-spoiler>{w}</tg-spoiler></blockquote>\n" + RIGHTS_BOX, parse_mode="html")


@rthon_bot.rthon_cmd(pattern=r"ترتيب جملة$", command=("ترتيب جملة", plugin_category), info={"header": "تحدي ترتيب كلمات جملة مبعثرة"})
async def g_scr(e):
    s = random.choice(SCRAMBLE_SENTENCES)
    words = s.split()
    random.shuffle(words)
    await edit_or_reply(e, f"<b>🔀 رتب الجملة التالية</b>\n<blockquote>• المبعثرة: <code>{' — '.join(words)}</code>\n• الحل: <tg-spoiler>{s}</tg-spoiler></blockquote>\n" + RIGHTS_BOX, parse_mode="html")


@rthon_bot.rthon_cmd(pattern=r"لعبة الحروف$", command=("لعبة الحروف", plugin_category), info={"header": "لعبة اسم حيوان نبات جماد بلاد بحرف عشوائي"})
async def g_letters(e):
    ch = random.choice(list("ابجحدرسعفقكلمنهو"))
    await edit_or_reply(e, f"<b>🔤 لعبة (اسم · حيوان · نبات · جماد · بلاد)</b>\n<blockquote>• الحرف المختار: <b>« {ch} »</b>\n• أسرع شخص يجيب الخمسة صح يفوز! 🏆</blockquote>\n" + RIGHTS_BOX, parse_mode="html")


async def _quiz(e, title: str, pool: list[tuple[str, str]]):
    q, a = random.choice(pool)
    await edit_or_reply(e, f"<b>{title}</b>\n<blockquote>• السؤال: {q}\n• الإجابة: <tg-spoiler>{a}</tg-spoiler></blockquote>\n" + RIGHTS_BOX, parse_mode="html")


@rthon_bot.rthon_cmd(pattern=r"سؤال انمي$", command=("سؤال انمي", plugin_category), info={"header": "سؤال اختبار لعشاق الأنمي"})
async def g_an(e): await _quiz(e, "⚔️ سؤال أنمي", ANIME_Q)

@rthon_bot.rthon_cmd(pattern=r"سؤال كرة قدم$", command=("سؤال كرة قدم", plugin_category), info={"header": "سؤال اختبار لعشاق كرة القدم"})
async def g_fb(e): await _quiz(e, "⚽ سؤال كرة قدم", FOOTBALL_Q)

@rthon_bot.rthon_cmd(pattern=r"سؤال تقنية$", command=("سؤال تقنية", plugin_category), info={"header": "سؤال تقني وبرمجي سريع"})
async def g_tc(e): await _quiz(e, "💻 سؤال تقنية", TECH_Q)

@rthon_bot.rthon_cmd(pattern=r"سؤال تاريخ$", command=("سؤال تاريخ", plugin_category), info={"header": "سؤال تاريخي ممتع"})
async def g_hs(e): await _quiz(e, "🏛️ سؤال تاريخ", HISTORY_Q)

@rthon_bot.rthon_cmd(pattern=r"سؤال جغرافيا$", command=("سؤال جغرافيا", plugin_category), info={"header": "سؤال جغرافي سريع"})
async def g_ge(e): await _quiz(e, "🗺️ سؤال جغرافيا", GEO_Q)


@rthon_bot.rthon_cmd(pattern=r"تقسيم فريقين(?:\s+([\s\S]+))?$", command=("تقسيم فريقين", plugin_category), info={"header": "تقسيم قائمة أسماء عشوائياً إلى فريقين (أ | ب | ج | د)"})
async def g_teams(e):
    arg = (e.pattern_match.group(1) or "").strip()
    names = [x.strip() for x in re.split(r"[|،,\n]+", arg) if x.strip()]
    if len(names) < 2:
        return await edit_delete(e, "❌ اكتب اسمين على الأقل مفصولين بـ `|` مثل:\n`.تقسيم فريقين علي | أحمد | سجاد | نور`")
    random.shuffle(names)
    mid = (len(names) + 1) // 2
    t1, t2 = names[:mid], names[mid:]
    await edit_or_reply(
        e,
        "<b>⚔️ قرعة تقسيم الفريقين</b>\n"
        f"<blockquote>🔵 <b>الفريق الأول:</b> {' • '.join(html.escape(x) for x in t1)}\n"
        f"🔴 <b>الفريق الثاني:</b> {' • '.join(html.escape(x) for x in t2)}</blockquote>\n" + RIGHTS_BOX,
        parse_mode="html",
    )


@rthon_bot.rthon_cmd(pattern=r"عجلة العقوبات$", command=("عجلة العقوبات", plugin_category), info={"header": "سحب عقاب ترفيهي لطيف للخاسر بالكروب"})
async def g_pen(e):
    await edit_or_reply(e, f"<b>🎡 عجلة العقوبات الترفيهية</b>\n<blockquote>• الحكم على الخاسر:\n<b>{random.choice(PENALTIES)}</b></blockquote>\n" + RIGHTS_BOX, parse_mode="html")


@rthon_bot.rthon_cmd(pattern=r"تحدي الكروب$", command=("تحدي الكروب", plugin_category), info={"header": "طرح تحدي سرعة تفاعلي لأعضاء الكروب"})
async def g_chal(e):
    await edit_or_reply(e, f"<b>🔥 تحدي الكروب السريع</b>\n<blockquote>{random.choice(GROUP_CHALLENGES)}</blockquote>\n" + RIGHTS_BOX, parse_mode="html")
