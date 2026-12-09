"""
777 RTHON — Encyclopedia, Science/History/Tech Facts, Countries & Unit Converters (16 Commands)
Developer: @QQCQQC | Channel: @Source_R777
"""

from __future__ import annotations

import html
import random
import re

from rthon import rthon_bot
from ..core.managers import edit_delete, edit_or_reply

plugin_category = "الموسوعة_والثقافة"
RIGHTS_BOX = "<blockquote>👨‍💻 @QQCQQC | 📢 @Source_R777</blockquote>"

SPACE_FACTS = [
    "اليوم الواحد على كوكب الزهرة أطول من سنته الكاملة حول الشمس!",
    "الفضاء صامت تماماً لأنه لا يوجد هواء ينقل الموجات الصوتية.",
    "يستغرق ضوء الشمس حوالي 8 دقائق و20 ثانية للوصول إلى الأرض.",
    "يوجد في مجرة درب التبانة أكثر من 100 مليار نجم.",
    "لو وضعت كوكب زحل في بحر عملاق فإنه سيطفو لأن كثافته أقل من الماء!",
]

PSYCH_FACTS = [
    "العقل البشري يتذكر النهايات والمشاعر القوية أكثر من التفاصيل العادية.",
    "كتابة أهدافك على ورق ترفع احتمالية تحقيقها بنسبة تتجاوز 40%.",
    "الاستماع للموسيقى الهادئة أو أصوات الطبيعة يخفض هرمون التوتر خلال دقائق.",
    "الابتسامة حتى لو كانت مصطنعة ترسل إشارة للدماغ لتحسين المزاج.",
]

HIST_FACTS = [
    "بيت الحكمة في بغداد كان أكبر مركز علمي وترجمي في العالم خلال العصر الذهبي العباسي.",
    "جامعة القرويين في المغرب (859م) هي أقدم جامعة مستمرة في العالم.",
    "أول ساعة ميكانيكية مائية متطورة صممها العالم الجزري في القرن الثاني عشر.",
    "الخوارزمي هو مؤسس علم الجبر، ومن اسمه اشتُقّ مصطلح الخوارزميات (Algorithms).",
]

TECH_FACTS = [
    "أول حاسوب إلكتروني عملاق (ENIAC) كان يزن نحو 27 طناً ويملأ غرفة كاملة.",
    "أول رسالة بريد إلكتروني أُرسلت عام 1971 على يد راي توملينسون.",
    "لغة بايثون سُمّيت نسبة إلى فرقة الكوميديا Monty Python وليس الأفعى!",
    "أكثر من 90% من بيانات العالم أُنشئت خلال السنوات الأخيرة فقط.",
]

INVENTIONS = [
    ("الكاميرا (القمرة المظلمة)", "أسّس مبادئها العالم ابن الهيثم في كتاب المناظر."),
    ("الطابعة الحديثة", "اخترعها يوهانس غوتنبرغ عام 1440م وغيرت انتشار المعرفة."),
    ("الإنترنت (الويب WWW)", "اخترعه تيم بيرنرز لي عام 1989م."),
    ("المصباح الكهربائي العملي", "طوّره توماس إديسون للاستخدام التجاري عام 1879م."),
]

COUNTRIES = {
    "العراق": ("🇮🇶", "بغداد", "+964", "الدينار العراقي (IQD)", "بلاد الرافدين وأقدم حضارات التاريخ."),
    "السعودية": ("🇸🇦", "الرياض", "+966", "الريال السعودي (SAR)", "أكبر دولة عربية في شبه الجزيرة العربية."),
    "الإمارات": ("🇦🇪", "أبوظبي", "+971", "الدرهم الإماراتي (AED)", "مركز عالمي للتجارة والأبراج الحديثة."),
    "تركيا": ("🇹🇷", "أنقرة", "+90", "الليرة التركية (TRY)", "تربط قارتي آسيا وأوروبا وتشتهر بتاريخها."),
    "مصر": ("🇪🇬", "القاهرة", "+20", "الجنيه المصري (EGP)", "أرض النيل والأهرامات والحضارة الفرعونية."),
    "قطر": ("🇶🇦", "الدوحة", "+974", "الريال القطري (QAR)", "مضيفة كأس العالم 2022."),
    "الكويت": ("🇰🇼", "مدينة الكويت", "+965", "الدينار الكويتي (KWD)", "صاحبة أقوى عملة في العالم."),
    "الأردن": ("🇯🇴", "عمّان", "+962", "الدينار الأردني (JOD)", "تضم البتراء الوردية والبحر الميت."),
    "اليابان": ("🇯🇵", "طوكيو", "+81", "الين الياباني (JPY)", "بلد التكنولوجيا والأنمي والانضباط."),
    "هولندا": ("🇳🇱", "أمستردام", "+31", "اليورو (EUR)", "تشتهر بالقنوات المائية وطواحين الهواء والزهور."),
}

ELEMENTS = {
    "Au": ("الذهب", 79, "196.97"), "Ag": ("الفضة", 47, "107.87"), "Fe": ("الحديد", 26, "55.85"),
    "O": ("الأكسجين", 8, "16.00"), "H": ("الهيدروجين", 1, "1.008"), "C": ("الكربون", 6, "12.01"),
    "Cu": ("النحاس", 29, "63.55"), "Na": ("الصوديوم", 11, "22.99"), "Cl": ("الكلور", 17, "35.45"),
    "الذهب": ("Au", 79, "196.97"), "الفضة": ("Ag", 47, "107.87"), "الحديد": ("Fe", 26, "55.85"),
}

EN_PHRASES = [
    ("Consistency beats intensity.", "الاستمرارية تهزم الحماس المؤقت."),
    ("Actions speak louder than words.", "الأفعال أبلغ من الأقوال."),
    ("Better late than never.", "أن تصل متأخراً خير من ألا تصل أبداً."),
    ("Every cloud has a silver lining.", "رُبّ ضارة نافعة (في كل محنة منحة)."),
    ("Knowledge is power.", "العلم قوة."),
]

WORLD_PROVERBS = [
    ("مثل ياباني", "اسقط سبع مرات، وانهض ثمانياً."),
    ("مثل تركي", "الصبر مفتاح الفرج والنجاح."),
    ("مثل عربي", "من طلب العلا سهر الليالي."),
    ("مثل إنجليزي", "رحلة الألف ميل تبدأ بخطوة واحدة."),
]

SYNONYMS = {
    "سعيد": ("مسرور، مبتهج، فرح", "حزين، كئيب"),
    "شجاع": ("جريء، مقدام، باسل", "جبان، خائف"),
    "كريم": ("سخي، جواد، معطاء", "بخيل، شحيح"),
    "ذكي": ("فطن، نبيه، عبقري", "غبي، بليد"),
    "جميل": ("وسيم، رائع، بهي", "قبيح، دميم"),
    "قوي": ("متين، صلب، شديد", "ضعيف، واهن"),
    "سريع": ("عاجل، خاطف، مسرع", "بطيء، متمهل"),
}


@rthon_bot.rthon_cmd(pattern=r"حقيقة فضائية$", command=("حقيقة فضائية", plugin_category), info={"header": "حقيقة مدهشة عن الفضاء والكون"})
async def en_sp(e): await edit_or_reply(e, f"<b>🌌 حقيقة فضائية</b>\n<blockquote>{random.choice(SPACE_FACTS)}</blockquote>\n" + RIGHTS_BOX, parse_mode="html")

@rthon_bot.rthon_cmd(pattern=r"حقيقة نفسية$", command=("حقيقة نفسية", plugin_category), info={"header": "حقيقة مثيرة من علم النفس"})
async def en_ps(e): await edit_or_reply(e, f"<b>🧠 حقيقة نفسية</b>\n<blockquote>{random.choice(PSYCH_FACTS)}</blockquote>\n" + RIGHTS_BOX, parse_mode="html")

@rthon_bot.rthon_cmd(pattern=r"حقيقة تاريخية$", command=("حقيقة تاريخية", plugin_category), info={"header": "حقيقة تاريخية موثقة"})
async def en_hs(e): await edit_or_reply(e, f"<b>🏛️ حقيقة تاريخية</b>\n<blockquote>{random.choice(HIST_FACTS)}</blockquote>\n" + RIGHTS_BOX, parse_mode="html")

@rthon_bot.rthon_cmd(pattern=r"حقيقة تقنية$", command=("حقيقة تقنية", plugin_category), info={"header": "حقيقة عن التكنولوجيا والبرمجة"})
async def en_tc(e): await edit_or_reply(e, f"<b>💻 حقيقة تقنية</b>\n<blockquote>{random.choice(TECH_FACTS)}</blockquote>\n" + RIGHTS_BOX, parse_mode="html")

@rthon_bot.rthon_cmd(pattern=r"اختراع عالمي$", command=("اختراع عالمي", plugin_category), info={"header": "قصة اختراع غيّر تاريخ البشرية"})
async def en_inv(e):
    t, d = random.choice(INVENTIONS)
    await edit_or_reply(e, f"<b>💡 اختراع غيّر العالم: {t}</b>\n<blockquote>{d}</blockquote>\n" + RIGHTS_BOX, parse_mode="html")


@rthon_bot.rthon_cmd(pattern=r"معلومة دولة(?:\s+([\s\S]+))?$", command=("معلومة دولة", plugin_category), info={"header": "معلومات سريعة عن دولة (العاصمة والعملة والمفتاح)"})
async def en_cntry(e):
    q = (e.pattern_match.group(1) or "").strip()
    if q not in COUNTRIES:
        q = random.choice(list(COUNTRIES.keys()))
    fl, cap, code, cur, desc = COUNTRIES[q]
    await edit_or_reply(e, f"<b>{fl} بطاقة دولة: {q}</b>\n<blockquote>• العاصمة: <code>{cap}</code>\n• مفتاح الاتصال: <code>{code}</code>\n• العملة: <code>{cur}</code>\n• نبذة: {desc}</blockquote>\n" + RIGHTS_BOX, parse_mode="html")


@rthon_bot.rthon_cmd(pattern=r"مفتاح دولة(?:\s+([\s\S]+))?$", command=("مفتاح دولة", plugin_category), info={"header": "عرض رموز الاتصال الدولية لأبرز الدول"})
async def en_codes(e):
    q = (e.pattern_match.group(1) or "").strip()
    if q in COUNTRIES:
        fl, cap, code, _, _ = COUNTRIES[q]
        return await edit_or_reply(e, f"<b>📞 مفتاح {fl} {q}:</b> <code>{code}</code> (العاصمة: {cap})", parse_mode="html")
    lines = "\n".join(f"• {v[0]} {k}: <code>{v[2]}</code>" for k, v in COUNTRIES.items())
    await edit_or_reply(e, f"<b>📞 رموز الاتصال الدولية</b>\n<blockquote>{lines}</blockquote>\n" + RIGHTS_BOX, parse_mode="html")


@rthon_bot.rthon_cmd(pattern=r"عنصر كيميائي(?:\s+(\S+))?$", command=("عنصر كيميائي", plugin_category), info={"header": "معلومات عنصر من الجدول الدوري (مثال: .عنصر كيميائي Au أو الذهب)"})
async def en_elem(e):
    q = (e.pattern_match.group(1) or "").strip()
    key = q if q in ELEMENTS else (q.capitalize() if q.capitalize() in ELEMENTS else random.choice(["Au", "Ag", "Fe", "O", "H", "C"]))
    nm, num, wt = ELEMENTS[key]
    await edit_or_reply(e, f"<b>⚗️ الجدول الدوري — {key} ({nm})</b>\n<blockquote>• العدد الذري: <code>{num}</code>\n• الكتلة الذرية: <code>{wt}</code></blockquote>\n" + RIGHTS_BOX, parse_mode="html")


@rthon_bot.rthon_cmd(pattern=r"رقم روماني(?:\s+(\d{1,4}))?$", command=("رقم روماني", plugin_category), info={"header": "تحويل أي رقم (1-3999) إلى أرقام رومانية"})
async def en_roman(e):
    if not e.pattern_match.group(1):
        return await edit_delete(e, "❌ الصيغة: `.رقم روماني 2026`")
    num = max(1, min(3999, int(e.pattern_match.group(1))))
    orig = num
    vals = [(1000,"M"),(900,"CM"),(500,"D"),(400,"CD"),(100,"C"),(90,"XC"),(50,"L"),(40,"XL"),(10,"X"),(9,"IX"),(5,"V"),(4,"IV"),(1,"I")]
    out = []
    for v, s in vals:
        while num >= v:
            out.append(s); num -= v
    await edit_or_reply(e, f"<b>🏛️ التحويل للأرقام الرومانية</b>\n<blockquote><code>{orig}</code> ➪ <code>{''.join(out)}</code></blockquote>\n" + RIGHTS_BOX, parse_mode="html")


@rthon_bot.rthon_cmd(pattern=r"تحويل حرارة(?:\s+([\s\S]+))?$", command=("تحويل حرارة", plugin_category), info={"header": "تحويل درجة الحرارة بين مئوي وفهرنهايت وكلفن (مثال: .تحويل حرارة 40)"})
async def en_temp(e):
    m = re.search(r"(-?\d+(?:\.\d+)?)\s*([cCfFkK])?", e.pattern_match.group(1) or "")
    if not m: return await edit_delete(e, "❌ الصيغة: `.تحويل حرارة 37` أو `.تحويل حرارة 100F`")
    v, u = float(m.group(1)), (m.group(2) or "C").upper()
    c = v if u == "C" else ((v - 32) * 5 / 9 if u == "F" else v - 273.15)
    f, k = c * 9 / 5 + 32, c + 273.15
    await edit_or_reply(e, f"<b>🌡️ محول درجات الحرارة</b>\n<blockquote>• مئوية: <code>{c:.1f} °C</code>\n• فهرنهايت: <code>{f:.1f} °F</code>\n• كلفن: <code>{k:.2f} K</code></blockquote>\n" + RIGHTS_BOX, parse_mode="html")


@rthon_bot.rthon_cmd(pattern=r"تحويل سرعة(?:\s+(\d+(?:\.\d+)?))?$", command=("تحويل سرعة", plugin_category), info={"header": "تحويل السرعة من كم/ساعة إلى ميل/ساعة ومتر/ثانية"})
async def en_spd(e):
    if not e.pattern_match.group(1): return await edit_delete(e, "❌ الصيغة: `.تحويل سرعة 120`")
    kmh = float(e.pattern_match.group(1))
    await edit_or_reply(e, f"<b>🏎️ محول السرعة</b>\n<blockquote>• <code>{kmh:g} km/h</code>\n• <code>{kmh*0.621371:.2f} mph</code>\n• <code>{kmh/3.6:.2f} m/s</code></blockquote>\n" + RIGHTS_BOX, parse_mode="html")


@rthon_bot.rthon_cmd(pattern=r"تحويل مساحة(?:\s+(\d+(?:\.\d+)?))?$", command=("تحويل مساحة", plugin_category), info={"header": "تحويل المساحة من متر مربع إلى دونم عراقي وقدم مربع وهكتار"})
async def en_area(e):
    if not e.pattern_match.group(1): return await edit_delete(e, "❌ الصيغة: `.تحويل مساحة 2500` (بالمتر المربع)")
    m2 = float(e.pattern_match.group(1))
    await edit_or_reply(e, f"<b>📐 محول المساحة</b>\n<blockquote>• بالمتر المربع: <code>{m2:,.1f} م²</code>\n• بالدونم العراقي (2500 م²): <code>{m2/2500:.3f} دونم</code>\n• بالهكتار: <code>{m2/10000:.4f} هكتار</code>\n• بالقدم المربع: <code>{m2*10.7639:,.1f} ft²</code></blockquote>\n" + RIGHTS_BOX, parse_mode="html")


@rthon_bot.rthon_cmd(pattern=r"تحويل بيانات(?:\s+(\d+(?:\.\d+)?)\s*([kKmMgGtT][bB]?)?)?$", command=("تحويل بيانات", plugin_category), info={"header": "تحويل وحدات التخزين KB/MB/GB/TB (مثال: .تحويل بيانات 2 GB)"})
async def en_data(e):
    if not e.pattern_match.group(1): return await edit_delete(e, "❌ الصيغة: `.تحويل بيانات 2 GB` أو `.تحويل بيانات 1024 MB`")
    v = float(e.pattern_match.group(1))
    u = (e.pattern_match.group(2) or "GB").upper()
    mult = {"K": 1024, "KB": 1024, "M": 1024**2, "MB": 1024**2, "G": 1024**3, "GB": 1024**3, "T": 1024**4, "TB": 1024**4}.get(u, 1024**3)
    b = v * mult
    await edit_or_reply(e, f"<b>💾 محول وحدات البيانات</b>\n<blockquote>• KB: <code>{b/1024:,.2f}</code>\n• MB: <code>{b/1024**2:,.2f}</code>\n• GB: <code>{b/1024**3:,.4f}</code>\n• TB: <code>{b/1024**4:,.6f}</code></blockquote>\n" + RIGHTS_BOX, parse_mode="html")


@rthon_bot.rthon_cmd(pattern=r"جملة انكليزية$", command=("جملة انكليزية", plugin_category), info={"header": "تعلّم عبارة إنجليزية مفيدة مع ترجمتها العربية"})
async def en_phrase(e):
    en, ar = random.choice(EN_PHRASES)
    await edit_or_reply(e, f"<b>🇬🇧 جملة إنجليزية يومية</b>\n<blockquote>• <code>{en}</code>\n• الترجمة: <b>{ar}</b></blockquote>\n" + RIGHTS_BOX, parse_mode="html")


@rthon_bot.rthon_cmd(pattern=r"مثل عالمي$", command=("مثل عالمي", plugin_category), info={"header": "مثل وحكمة مترجمة من ثقافات العالم"})
async def en_prov(e):
    s, p = random.choice(WORLD_PROVERBS)
    await edit_or_reply(e, f"<b>🌍 {s}</b>\n<blockquote>«{p}»</blockquote>\n" + RIGHTS_BOX, parse_mode="html")


@rthon_bot.rthon_cmd(pattern=r"مرادف وضد(?:\s+(\S+))?$", command=("مرادف وضد", plugin_category), info={"header": "معرفة مرادفات وأضداد كلمة عربية"})
async def en_syn(e):
    w = (e.pattern_match.group(1) or "").strip()
    if w not in SYNONYMS:
        w = random.choice(list(SYNONYMS.keys()))
    syn, ant = SYNONYMS[w]
    await edit_or_reply(e, f"<b>📖 القاموس السريع — «{w}»</b>\n<blockquote>• المرادفات: <code>{syn}</code>\n• الأضداد: <code>{ant}</code></blockquote>\n" + RIGHTS_BOX, parse_mode="html")
