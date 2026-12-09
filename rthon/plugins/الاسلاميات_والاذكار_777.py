"""
777 RTHON — Islamic Daily Adhkar, Quran Verses, Hadith & Tasbih Suite
Developer: @QQCQQC | Channel: @Source_R777
"""

from __future__ import annotations

import asyncio
import random

from rthon import rthon_bot
from ..core.managers import edit_or_reply

plugin_category = "الاسلاميات"
RIGHTS_BOX = "<blockquote>👨‍💻 @QQCQQC | 📢 @Source_R777</blockquote>"

MORNING_ADHKAR = [
    "أصبحنا وأصبح الملك لله، والحمد لله، لا إله إلا الله وحده لا شريك له، له الملك وله الحمد وهو على كل شيء قدير.",
    "اللهم بك أصبحنا، وبك أمسينا، وبك نحيا، وبك نموت، وإليك النشور.",
    "اللهم أنت ربي لا إله إلا أنت، خلقتني وأنا عبدك، وأنا على عهدك ووعدك ما استطعت، أعوذ بك من شر ما صنعت.",
    "بسم الله الذي لا يضر مع اسمه شيء في الأرض ولا في السماء وهو السميع العليم (3 مرات).",
    "رضيت بالله رباً، وبالإسلام ديناً، وبمحمد ﷺ نبياً ورسولاً (3 مرات).",
    "يا حي يا قيوم برحمتك أستغيث، أصلح لي شأني كله ولا تكلني إلى نفسي طرفة عين.",
]

EVENING_ADHKAR = [
    "أمسينا وأمسى الملك لله، والحمد لله، لا إله إلا الله وحده لا شريك له، له الملك وله الحمد وهو على كل شيء قدير.",
    "اللهم بك أمسينا، وبك أصبحنا، وبك نحيا، وبك نموت، وإليك المصير.",
    "أعوذ بكلمات الله التامات من شر ما خلق (3 مرات).",
    "اللهم إني أمسيت أشهدك وأشهد حملة عرشك وملائكتك وجميع خلقك أنك أنت الله لا إله إلا أنت وحدك لا شريك لك.",
    "حسبي الله لا إله إلا هو عليه توكلت وهو رب العرش العظيم (7 مرات).",
]

SLEEP_ADHKAR = [
    "باسمك ربي وضعت جنبي وبك أرفعه، إن أمسكت نفسي فارحمها، وإن أرسلتها فاحفظها بما تحفظ به عبادك الصالحين.",
    "اللهم قني عذابك يوم تبعث عبادك (3 مرات).",
    "باسمك اللهم أموت وأحيا.",
    "قراءة آية الكرسي + المعوذات (الإخلاص والفلق والناس 3 مرات) + سبحان الله (33) والحمد لله (33) والله أكبر (34).",
]

QURAN_VERSES = [
    ("﴿فَإِنَّ مَعَ الْعُسْرِ يُسْرًا ۝ إِنَّ مَعَ الْعُسْرِ يُسْرًا﴾", "سورة الشرح: 5-6"),
    ("﴿وَمَن يَتَّقِ اللَّهَ يَجْعَل لَّهُ مَخْرَجًا ۝ وَيَرْزُقْهُ مِنْ حَيْثُ لَا يَحْتَسِبُ﴾", "سورة الطلاق: 2-3"),
    ("﴿أَلَا بِذِكْرِ اللَّهِ تَطْمَئِنُّ الْقُلُوبُ﴾", "سورة الرعد: 28"),
    ("﴿لَا يُكَلِّفُ اللَّهُ نَفْسًا إِلَّا وُسْعَهَا﴾", "سورة البقرة: 286"),
    ("﴿وَقُل رَّبِّ زِدْنِي عِلْمًا﴾", "سورة طه: 114"),
    ("﴿إِنَّ اللَّهَ مَعَ الصَّابِرِينَ﴾", "سورة البقرة: 153"),
    ("﴿وَلَسَوْفَ يُعْطِيكَ رَبُّكَ فَتَرْضَىٰ﴾", "سورة الضحى: 5"),
    ("﴿وَعَسَىٰ أَن تَكْرَهُوا شَيْئًا وَهُوَ خَيْرٌ لَّكُمْ﴾", "سورة البقرة: 216"),
    ("﴿فَاذْكُرُونِي أَذْكُرْكُمْ وَاشْكُرُوا لِي وَلَا تَكْفُرُونِ﴾", "سورة البقرة: 152"),
    ("﴿ادْعُونِي أَسْتَجِبْ لَكُمْ﴾", "سورة غافر: 60"),
]

HADITHS = [
    ("«خيركم من تعلم القرآن وعلمه»", "رواه البخاري"),
    ("«إنما الأعمال بالنيات، وإنما لكل امرئ ما نوى»", "متفق عليه"),
    ("«تبسمك في وجه أخيك لك صدقة»", "رواه الترمذي"),
    ("«من سلك طريقاً يلتمس فيه علماً سهّل الله له به طريقاً إلى الجنة»", "رواه مسلم"),
    ("«لا يؤمن أحدكم حتى يحب لأخيه ما يحب لنفسه»", "متفق عليه"),
    ("«الكلمة الطيبة صدقة»", "متفق عليه"),
    ("«المؤمن القوي خير وأحب إلى الله من المؤمن الضعيف وفي كل خير»", "رواه مسلم"),
    ("«أحب الأعمال إلى الله أدومها وإن قل»", "متفق عليه"),
    ("«من كان يؤمن بالله واليوم الآخر فليقل خيراً أو ليصمت»", "متفق عليه"),
]

ALLAH_NAMES = [
    ("الرحمن", "ذو الرحمة الواسعة التي شملت جميع الخلائق."),
    ("الرحيم", "المنعم برحمته الخاصة على عباده المؤمنين."),
    ("الملك", "المتصرف في ملكه كيف يشاء بلا شريك."),
    ("القدوس", "المنزّه عن كل نقص وعيب."),
    ("السلام", "السالم من كل نقص ومانح الأمان والطمأنينة."),
    ("العزيز", "القوي الغالب الذي لا يُغلب."),
    ("الرزاق", "الذي يرزق جميع المخلوقات ويتكفل بأقواتها."),
    ("الفتاح", "الذي يفتح أبواب الرزق والرحمة والفرج."),
    ("اللطيف", "البر بعباده الذي يوصل إليهم الخير من حيث لا يشعرون."),
    ("الودود", "المحب لعباده الصالحين والمحبوب في قلوبهم."),
    ("الشكور", "الذي يجازي على العمل القليل بالثواب الجزيل."),
    ("المجيب", "الذي يجيب دعاء الداعين ويغيث الملهوفين."),
]

PROPHET_STORIES = [
    ("نبي الله يوسف عليه السلام", "أُلقي في البئر صغيراً وبِيع عبداً وسُجن مظلوماً، فصبر وأحسن الظن بالله حتى جعله الله على خزائن الأرض وجمع شمله بأهله."),
    ("نبي الله أيوب عليه السلام", "ابتُلي في ماله وأهله وجسده سنوات طويلة فما جزع، بل نادى ربه: ﴿أَنِّي مَسَّنِيَ الضُّرُّ وَأَنتَ أَرْحَمُ الرَّاحِمِينَ﴾ فشفاه الله وأضعف له العطاء."),
    ("نبي الله يونس عليه السلام", "حين ابتلعه الحوت في ظلمات ثلاث لم ييأس، فسبّح ربه: ﴿لَا إِلَٰهَ إِلَّا أَنتَ سُبْحَانَكَ إِنِّي كُنتُ مِنَ الظَّالِمِينَ﴾ فأنجاه الله."),
    ("نبي الله موسى عليه السلام", "حين أدركه فرعون والبحر أمامه قال بيقين: ﴿كَلَّا إِنَّ مَعِيَ رَبِّي سَيَهْدِينِ﴾ فانفلق البحر العظيم له ولقومه."),
    ("نبي الله نوح عليه السلام", "دعا قومه 950 عاماً بصبرٍ عجيب، وبنى السفينة بأمر الله وسط سخرية قومه، فأنجاه الله ومن آمن معه من الطوفان."),
]

RELIGIOUS_FACTS = [
    "أطول سورة في القرآن الكريم هي سورة البقرة (286 آية) وأقصرها سورة الكوثر (3 آيات).",
    "السورة التي لا تبدأ بالبسملة هي سورة التوبة، بينما ذُكرت البسملة مرتين في سورة النمل.",
    "أول من أذّن في الإسلام هو الصحابي الجليل بلال بن رباح رضي الله عنه.",
    "تُعرف سورة يس بقلب القرآن، وتُعرف سورة الرحمن بعروس القرآن.",
    "عدد سور القرآن الكريم 114 سورة، منها 86 سورة مكية و28 سورة مدنية.",
    "أعظم آية في القرآن الكريم هي آية الكرسي (الآية 255 من سورة البقرة).",
]


@rthon_bot.rthon_cmd(pattern=r"اذكار الصباح$", command=("اذكار الصباح", plugin_category), info={"header": "عرض باقة أذكار الصباح اليومية"})
async def isl_morning(e):
    body = "\n\n".join(f"☀️ {x}" for x in MORNING_ADHKAR)
    await edit_or_reply(e, f"<b>🌅 أذكار الصباح المباركة</b>\n<blockquote expandable>{body}</blockquote>\n" + RIGHTS_BOX, parse_mode="html")


@rthon_bot.rthon_cmd(pattern=r"اذكار المساء$", command=("اذكار المساء", plugin_category), info={"header": "عرض باقة أذكار المساء اليومية"})
async def isl_evening(e):
    body = "\n\n".join(f"🌙 {x}" for x in EVENING_ADHKAR)
    await edit_or_reply(e, f"<b>🌆 أذكار المساء المباركة</b>\n<blockquote expandable>{body}</blockquote>\n" + RIGHTS_BOX, parse_mode="html")


@rthon_bot.rthon_cmd(pattern=r"اذكار النوم$", command=("اذكار النوم", plugin_category), info={"header": "عرض أذكار قبل النوم"})
async def isl_sleep(e):
    body = "\n\n".join(f"✨ {x}" for x in SLEEP_ADHKAR)
    await edit_or_reply(e, f"<b>🌌 أذكار النوم</b>\n<blockquote>{body}</blockquote>\n" + RIGHTS_BOX, parse_mode="html")


@rthon_bot.rthon_cmd(pattern=r"اية اليوم$", command=("اية اليوم", plugin_category), info={"header": "آية قرآنية مختارة للتأمل والسكينة"})
async def isl_ayah(e):
    v, s = random.choice(QURAN_VERSES)
    await edit_or_reply(e, f"<b>📖 آية اليوم</b>\n<blockquote>{v}\n\n— <i>{s}</i></blockquote>\n" + RIGHTS_BOX, parse_mode="html")


@rthon_bot.rthon_cmd(pattern=r"حديث شريف$", command=("حديث شريف", plugin_category), info={"header": "حديث نبوي شريف صحيح"})
async def isl_hadith(e):
    h, s = random.choice(HADITHS)
    await edit_or_reply(e, f"<b>🕌 حديث نبوي شريف</b>\n<blockquote>{h}\n\n— <i>{s}</i></blockquote>\n" + RIGHTS_BOX, parse_mode="html")


@rthon_bot.rthon_cmd(pattern=r"تسبيح(?:\s+(\d{1,2}))?$", command=("تسبيح", plugin_category), info={"header": "سبحة إلكترونية متحركة داخل الرسالة"})
async def isl_tasbih(e):
    n = max(3, min(15, int(e.pattern_match.group(1) or 7)))
    phrases = ["سبحان الله 🌿", "الحمد لله 🌸", "لا إله إلا الله ✨", "الله أكبر 🕌", "سبحان الله وبحمده 💎"]
    p = random.choice(phrases)
    msg = await edit_or_reply(e, f"<b>📿 سبحة 777 الإلكترونية</b>\n<blockquote>{p} — (1/{n})</blockquote>", parse_mode="html")
    for i in range(2, n + 1):
        await asyncio.sleep(0.9)
        await msg.edit(f"<b>📿 سبحة 777 الإلكترونية</b>\n<blockquote>{p} — ({i}/{n})</blockquote>\n" + RIGHTS_BOX, parse_mode="html")


@rthon_bot.rthon_cmd(pattern=r"اسماء الله$", command=("اسماء الله", plugin_category), info={"header": "عرض اسم من أسماء الله الحسنى مع معناه"})
async def isl_names(e):
    nm, desc = random.choice(ALLAH_NAMES)
    await edit_or_reply(e, f"<b>✨ من أسماء الله الحسنى</b>\n<blockquote><b>{nm}</b>\n• المعنى: {desc}</blockquote>\n" + RIGHTS_BOX, parse_mode="html")


@rthon_bot.rthon_cmd(pattern=r"استغفار$", command=("استغفار", plugin_category), info={"header": "صيغة استغفار مباركة"})
async def isl_istighfar(e):
    opts = [
        "أستغفر الله العظيم الذي لا إله إلا هو الحي القيوم وأتوب إليه.",
        "رب اغفر لي وتب عليّ إنك أنت التواب الرحيم.",
        "اللهم إني ظلمت نفسي ظلماً كثيراً ولا يغفر الذنوب إلا أنت فاغفر لي مغفرة من عندك وارحمني.",
    ]
    await edit_or_reply(e, f"<b>🤲 استغفار</b>\n<blockquote>{random.choice(opts)}</blockquote>\n" + RIGHTS_BOX, parse_mode="html")


@rthon_bot.rthon_cmd(pattern=r"صلوات$", command=("صلوات", plugin_category), info={"header": "تذكير بالصلاة على النبي ﷺ"})
async def isl_salawat(e):
    await edit_or_reply(e, "<b>💚 الصلاة على النبي ﷺ</b>\n<blockquote>اللهم صلِّ وسلم وبارك على نبينا محمد وعلى آله وصحبه أجمعين.</blockquote>\n" + RIGHTS_BOX, parse_mode="html")


@rthon_bot.rthon_cmd(pattern=r"دعاء الرزق$", command=("دعاء الرزق", plugin_category), info={"header": "دعاء التوفيق وسعة الرزق"})
async def isl_rizq(e):
    await edit_or_reply(e, "<b>🤲 دعاء الرزق والبركة</b>\n<blockquote>اللهم اكفني بحلالك عن حرامك، وأغنني بفضلك عمن سواك، وبارك لي فيما رزقتني.</blockquote>\n" + RIGHTS_BOX, parse_mode="html")


@rthon_bot.rthon_cmd(pattern=r"دعاء الامتحان$", command=("دعاء الامتحان", plugin_category), info={"header": "دعاء الدراسة والامتحانات"})
async def isl_exam(e):
    await edit_or_reply(e, "<b>📚 دعاء الامتحان والتوفيق</b>\n<blockquote>اللهم لا سهل إلا ما جعلته سهلاً، وأنت تجعل الحزن إذا شئت سهلاً، اللهم افتح عليّ فتوح العارفين وذكّرني ما نسيت.</blockquote>\n" + RIGHTS_BOX, parse_mode="html")


@rthon_bot.rthon_cmd(pattern=r"دعاء السفر$", command=("دعاء السفر", plugin_category), info={"header": "دعاء السفر المأثور"})
async def isl_travel(e):
    await edit_or_reply(e, "<b>✈️ دعاء السفر</b>\n<blockquote>سبحان الذي سخّر لنا هذا وما كنا له مقرنين وإنا إلى ربنا لمنقلبون، اللهم إنا نسألك في سفرنا هذا البر والتقوى ومن العمل ما ترضى.</blockquote>\n" + RIGHTS_BOX, parse_mode="html")


@rthon_bot.rthon_cmd(pattern=r"دعاء الفرج$", command=("دعاء الفرج", plugin_category), info={"header": "دعاء تفريج الهم والكرب"})
async def isl_faraj(e):
    await edit_or_reply(e, "<b>🕊️ دعاء تفريج الهم</b>\n<blockquote>لا إله إلا أنت سبحانك إني كنت من الظالمين، اللهم رحمتك أرجو فلا تكلني إلى نفسي طرفة عين وأصلح لي شأني كله.</blockquote>\n" + RIGHTS_BOX, parse_mode="html")


@rthon_bot.rthon_cmd(pattern=r"قصة نبي$", command=("قصة نبي", plugin_category), info={"header": "عبرة مختصرة من قصص الأنبياء"})
async def isl_story(e):
    t, b = random.choice(PROPHET_STORIES)
    await edit_or_reply(e, f"<b>📜 {t}</b>\n<blockquote>{b}</blockquote>\n" + RIGHTS_BOX, parse_mode="html")


@rthon_bot.rthon_cmd(pattern=r"مناسبات هجرية$", command=("مناسبات هجرية", plugin_category), info={"header": "أبرز المناسبات الإسلامية في السنة الهجرية"})
async def isl_events(e):
    await edit_or_reply(
        e,
        "<b>🗓️ أبرز المناسبات الهجرية</b>\n"
        "<blockquote>• 1 محرم — رأس السنة الهجرية\n"
        "• 10 محرم — يوم عاشوراء\n"
        "• 12 ربيع الأول — المولد النبوي الشريف\n"
        "• 1 رمضان — بداية شهر رمضان المبارك\n"
        "• 1 شوال — عيد الفطر المبارك\n"
        "• 9 ذي الحجة — يوم عرفة\n"
        "• 10 ذي الحجة — عيد الأضحى المبارك</blockquote>\n" + RIGHTS_BOX,
        parse_mode="html",
    )


@rthon_bot.rthon_cmd(pattern=r"معلومة دينية$", command=("معلومة دينية", plugin_category), info={"header": "معلومة إسلامية وثقافية سريعة"})
async def isl_fact(e):
    await edit_or_reply(e, f"<b>🕌 معلومة دينية</b>\n<blockquote>{random.choice(RELIGIOUS_FACTS)}</blockquote>\n" + RIGHTS_BOX, parse_mode="html")
