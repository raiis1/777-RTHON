"""
777 RTHON — Daily Horoscopes, MBTI Personality, Aura & Iconic Quotes (14 Commands)
Developer: @QQCQQC | Channel: @Source_R777
"""

from __future__ import annotations

import html
import random
import re

from rthon import rthon_bot
from ..core.managers import edit_or_reply

plugin_category = "الشخصية_والابراج"
RIGHTS_BOX = "<blockquote>👨‍💻 @QQCQQC | 📢 @Source_R777</blockquote>"

ZODIAC = {
    "الحمل": ("♈", "ناري", "طاقة عالية وفرصة جديدة بانتظارك اليوم؛ تحرك بثقة ولا تتردد."),
    "الثور": ("♉", "ترابي", "يوم هادئ ومناسب لترتيب أمورك المالية والشخصية بحكمة."),
    "الجوزاء": ("♊", "هوائي", "تواصل مميز وأخبار سارة تصلك من شخص قريب؛ استغل ذكاءك الاجتماعي."),
    "السرطان": ("♋", "مائي", "حدسك اليوم دقيق جداً؛ استمع لقلبك وامنح نفسك وقتاً للراحة."),
    "الأسد": ("♌", "ناري", "حضورك وكاريزمتك يخطفان الأنظار اليوم؛ يوم مثالي للقيادة والمبادرة."),
    "الاسد": ("♌", "ناري", "حضورك وكاريزمتك يخطفان الأنظار اليوم؛ يوم مثالي للقيادة والمبادرة."),
    "العذراء": ("♍", "ترابي", "دقتك بالتفاصيل تنقذك من موقف مهم؛ إنجاز عملي يرفع معنوياتك."),
    "الميزان": ("♎", "هوائي", "توازن جميل بعلاقاتك وقرار صائب يريح بالك؛ يوم لطيف ولين."),
    "العقرب": ("♏", "مائي", "قوة تركيزك اليوم خارقة؛ ركّز على هدفك بصمت وستفاجئ الجميع."),
    "القوس": ("♐", "ناري", "روح المغامرة والتفاؤل تفتح لك باباً جديداً؛ خطط لخطوة جريئة."),
    "الجدي": ("♑", "ترابي", "انضباطك وصبرك يبدآن بإعطاء نتائج ملموسة؛ استمر بنفس العزيمة."),
    "الدلو": ("♒", "هوائي", "أفكارك المبتكرة تلفت الانتباه اليوم؛ يوم ممتاز للإبداع والاختلاف."),
    "الحوت": ("♓", "مائي", "إحساسك العالي وهدوؤك يصنعان فرقاً جميلاً في محيطك اليوم."),
}

MBTI_LIST = [
    ("INTJ — المخطط العبقري", "استراتيجي، مستقل، يفكر 10 خطوات للأمام."),
    ("ENTJ — القائد الحازم", "طَموح، قيادي، يصنع الفرص ولا ينتظرها."),
    ("INFJ — المستشار العميق", "هادئ، يقرأ الناس بسهولة، صاحب مبدأ."),
    ("ENFP — المناضل الملهم", "حماسي، مبدع، ينشر الطاقة الإيجابية أينما حل."),
    ("ISTP — الحرفي البارد", "عملي، يحل الأزمات بهدوء، لا يرتبك أبداً."),
    ("ESTP — المغامر الجريء", "سريع البديهة، يحب التحدي واللحظة الحالية."),
    ("INFP — الحالم الأصيل", "وفي، حساس، يمتلك خيالاً واسعاً وقلباً طيباً."),
    ("ENTP — المحاور الذكي", "يعشق النقاش الذكي، سريع الفهم ومبتكر."),
]

AURAS = [
    ("الذهبي الملكي 🟡", "هالة قيادة وثقة وطموح عالٍ."),
    ("الأزرق السماوي 🔵", "هالة هدوء وذكاء وصدق بالمشاعر."),
    ("البنفسجي الكوني 🟣", "هالة غموض وإبداع وحدس قوي."),
    ("الزمردي الأخضر 🟢", "هالة طيبة قلب وتوازن وراحة للآخرين."),
    ("الأحمر الناري 🔴", "هالة شجاعة وحماس وحضور قوي."),
]

ANIME_QUOTES = [
    ("ناروتو أوزوماكي", "لن أتراجع أبداً عن كلمتي، فهذا هو طريقي في النينجا!"),
    ("إيتاتشي أوتشيها", "الناس يعيشون حياتهم مقيدين بما يقبلونه كصحيح وحقيقي."),
    ("مونكي دي لوفي", "إذا لم تخاطر بحياتك، فلن تستطيع صناعة المستقبل!"),
    ("رورونوا زورو", "الندوب على الظهر هي عار على السيّاف."),
    ("إيتشيغو كوروساكي", "إذا كان القدر يدار كعجلة، فسأحطمه بيدي."),
    ("أستا — بلاك كلوفر", "عدم الاستسلام هو سحري الحقيقي!"),
]

HIST_QUOTES = [
    ("أرطغرل الغازي", "العدالة هي أساس الملك، ومن ظلم هلك وإن طال زمانه."),
    ("السلطان محمد الفاتح", "إما أن أفتح القسطنطينية أو تفتحني!"),
    ("المؤسس عثمان", "طريق الحق صعب، لكنه الطريق الوحيد الذي يخلّد الرجال."),
    ("السلطان ألب أرسلان", "من توكّل على الله لن يقف أمامه جيش مهما عظم عدده."),
    ("الإمام الشافعي", "دع الأيام تفعل ما تشاء، وطب نفساً إذا حكم القضاء."),
]

MOTIV_QUOTES = [
    "الاستمرار يومياً بخطوة صغيرة يهزم الحماس المؤقت دائماً.",
    "لا تشرح خططك للناس؛ دع نتائجك تتكلم بالنيابة عنك.",
    "كل مرحلة صعبة تمر بها تبني النسخة الأقوى منك.",
    "الوقت سيمر سواء بدأت اليوم أو أجّلت، فابدأ الآن.",
    "النجاح ليس ضربة حظ، بل عادة يومية من الانضباط.",
]

PSYCH_TIPS = [
    "ابتعد عن النقاشات التي تستنزف طاقتك ولا تغيّر واقعاً؛ صمتك أحياناً أبلغ رد.",
    "قسّم أي هدف كبير إلى مهمة واحدة مدتها 15 دقيقة فقط لتكسر التسويف فوراً.",
    "تنظيم نومك وشرب الماء الكافي يرفع مزاجك وتركيزك أكثر من أي محفّز خارجي.",
    "لا تقارن بدايتك بموسم الحصاد لدى غيرك؛ كل شخص له توقيته الخاص.",
]


async def _who(e) -> str:
    if e.is_reply:
        rep = await e.get_reply_message()
        if rep:
            s = await rep.get_sender()
            if s:
                return f'<a href="tg://user?id={s.id}">{html.escape((getattr(s,"first_name",None) or "العضو"))}</a>'
    arg = (e.pattern_match.group(1) if e.pattern_match and e.pattern_match.lastindex else "") or ""
    if arg.strip():
        return f"<b>{html.escape(arg.strip()[:28])}</b>"
    me = await e.client.get_me()
    return f'<a href="tg://user?id={me.id}">{html.escape(me.first_name or "أنت")}</a>'


@rthon_bot.rthon_cmd(pattern=r"برجي(?:\s+([\s\S]+))?$", command=("برجي", plugin_category), info={"header": "قراءة حظ برجك اليومي (مثال: .برجي الأسد)"})
async def z_my(e):
    arg = (e.pattern_match.group(1) or "").strip()
    if arg not in ZODIAC:
        names = " • ".join(f"<code>{k}</code>" for k in ("الحمل", "الثور", "الجوزاء", "السرطان", "الأسد", "العذراء", "الميزان", "العقرب", "القوس", "الجدي", "الدلو", "الحوت"))
        return await edit_or_reply(e, f"<b>♈ اختر برجك بعد الأمر:</b>\n<blockquote>{names}\n\n• مثال: <code>.برجي الأسد</code></blockquote>", parse_mode="html")
    sym, elem, msg = ZODIAC[arg]
    await edit_or_reply(e, f"<b>{sym} برج {arg} ({elem})</b>\n<blockquote>• توقع اليوم: {msg}\n• رقم الحظ: <code>{random.randint(1,9)}</code> | نسبة التوفيق: <code>{random.randint(72,99)}%</code></blockquote>\n" + RIGHTS_BOX, parse_mode="html")


@rthon_bot.rthon_cmd(pattern=r"توافق الابراج(?:\s+([\s\S]+))?$", command=("توافق الابراج", plugin_category), info={"header": "قياس التوافق بين برجين (مثال: .توافق الابراج الأسد | القوس)"})
async def z_match(e):
    arg = (e.pattern_match.group(1) or "").strip()
    parts = [p.strip() for p in re.split(r"[|،,/\s]+", arg) if p.strip()]
    if len(parts) < 2:
        return await edit_or_reply(e, "❌ الصيغة: `.توافق الابراج الأسد | القوس`")
    b1, b2 = parts[0], parts[1]
    pct = random.randint(55, 99)
    await edit_or_reply(e, f"<b>💘 توافق الأبراج: {html.escape(b1)} ⇄ {html.escape(b2)}</b>\n<blockquote>• نسبة التوافق: <code>{pct}%</code>\n• النتيجة: {'انسجام عالٍ وكيمياء رائعة ✨' if pct >= 80 else 'توافق جيد مع شوية عناد لطيف 😊'}</blockquote>\n" + RIGHTS_BOX, parse_mode="html")


@rthon_bot.rthon_cmd(pattern=r"نمط شخصيتي(?:\s+([\s\S]+))?$", command=("نمط شخصيتي", plugin_category), info={"header": "تحليل نمط شخصيتك الترفيهي MBTI"})
async def z_mbti(e):
    m = await _who(e)
    t, d = random.choice(MBTI_LIST)
    await edit_or_reply(e, f"<b>🧠 نمط الشخصية لـ {m}</b>\n<blockquote>• النمط: <b>{t}</b>\n• الصفات: {d}</blockquote>\n" + RIGHTS_BOX, parse_mode="html")


@rthon_bot.rthon_cmd(pattern=r"لون هالتك(?:\s+([\s\S]+))?$", command=("لون هالتك", plugin_category), info={"header": "كشف لون هالتك وطاقتك الروحية"})
async def z_aura(e):
    m = await _who(e)
    c, d = random.choice(AURAS)
    await edit_or_reply(e, f"<b>🌈 لون هالة {m}</b>\n<blockquote>• اللون: <b>{c}</b>\n• الدلالة: {d}</blockquote>\n" + RIGHTS_BOX, parse_mode="html")


@rthon_bot.rthon_cmd(pattern=r"طاقتك اليوم(?:\s+([\s\S]+))?$", command=("طاقتك اليوم", plugin_category), info={"header": "فحص مستوى طاقتك ومزاجك اليوم"})
async def z_energy(e):
    m = await _who(e)
    p = random.randint(35, 100)
    await edit_or_reply(e, f"<b>⚡ مستوى طاقة {m} اليوم</b>\n<blockquote>• الشحن: <code>{p}%</code> 🔋\n• الحالة: {'طاقة فل ومستعد للإنجاز 🔥' if p >= 75 else 'يحتاج كوب قهوة أو چاي مهيل ☕'}</blockquote>\n" + RIGHTS_BOX, parse_mode="html")


async def _pct_card(e, lbl: str, ico: str):
    m = await _who(e)
    p = random.randint(40, 100)
    bar = "█" * round(p / 10) + "░" * (10 - round(p / 10))
    await edit_or_reply(e, f"<b>{ico} {lbl} — {m}</b>\n<blockquote>• النسبة: <code>{p}%</code>\n• [{bar}]</blockquote>\n" + RIGHTS_BOX, parse_mode="html")


@rthon_bot.rthon_cmd(pattern=r"قياس الكاريزما(?:\s+([\s\S]+))?$", command=("قياس الكاريزما", plugin_category), info={"header": "قياس قوة الكاريزما والجاذبية"})
async def z_charisma(e): await _pct_card(e, "مقياس الكاريزما", "👑")

@rthon_bot.rthon_cmd(pattern=r"نسبة الدلع(?:\s+([\s\S]+))?$", command=("نسبة الدلع", plugin_category), info={"header": "قياس نسبة الدلع"})
async def z_dalaa(e): await _pct_card(e, "مقياس الدلع", "🌸")

@rthon_bot.rthon_cmd(pattern=r"نسبة الثقل(?:\s+([\s\S]+))?$", command=("نسبة الثقل", plugin_category), info={"header": "قياس نسبة الثقل والرزانة"})
async def z_theql(e): await _pct_card(e, "مقياس الثقل والرزانة", "🗿")

@rthon_bot.rthon_cmd(pattern=r"نسبة الغموض(?:\s+([\s\S]+))?$", command=("نسبة الغموض", plugin_category), info={"header": "قياس نسبة الغموض في الشخصية"})
async def z_myst(e): await _pct_card(e, "مقياس الغموض", "🕶️")

@rthon_bot.rthon_cmd(pattern=r"رسالة مستقبل$", command=("رسالة مستقبل", plugin_category), info={"header": "رسالة ملهمة افتراضية من نفسك في المستقبل"})
async def z_fmsg(e):
    msgs = [
        "شكراً لأنك ما استسلمت باليوم اللي چان كلشي بيه صعب — وصلنا للمكان اللي حلمنا بيه! ✨",
        "كل تعبك الحالي صار هو السبب اللي يخلّيك مرتاح اليوم، كمّل بنفس القوة 💪",
        "راح تضحك على الأشياء اللي چنت شايل همها اليوم؛ القادم أجمل بهواي 🌟",
    ]
    await edit_or_reply(e, f"<b>📩 رسالة منك في المستقبل</b>\n<blockquote>{random.choice(msgs)}</blockquote>\n" + RIGHTS_BOX, parse_mode="html")

@rthon_bot.rthon_cmd(pattern=r"نصيحة نفسية$", command=("نصيحة نفسية", plugin_category), info={"header": "نصيحة عملية لصفاء الذهن والراحة النفسية"})
async def z_psych(e):
    await edit_or_reply(e, f"<b>🧘 نصيحة نفسية عملية</b>\n<blockquote>{random.choice(PSYCH_TIPS)}</blockquote>\n" + RIGHTS_BOX, parse_mode="html")

@rthon_bot.rthon_cmd(pattern=r"اقتباس انمي$", command=("اقتباس انمي", plugin_category), info={"header": "اقتباس أسطوري من أشهر شخصيات الأنمي"})
async def z_aq(e):
    c, q = random.choice(ANIME_QUOTES)
    await edit_or_reply(e, f"<b>⚔️ اقتباس أنمي</b>\n<blockquote>«{q}»\n\n— <i>{c}</i></blockquote>\n" + RIGHTS_BOX, parse_mode="html")

@rthon_bot.rthon_cmd(pattern=r"اقتباس تاريخي$", command=("اقتباس تاريخي", plugin_category), info={"header": "اقتباس ملهم من التاريخ والدراما التاريخية"})
async def z_hq(e):
    c, q = random.choice(HIST_QUOTES)
    await edit_or_reply(e, f"<b>🏰 اقتباس تاريخي</b>\n<blockquote>«{q}»\n\n— <i>{c}</i></blockquote>\n" + RIGHTS_BOX, parse_mode="html")

@rthon_bot.rthon_cmd(pattern=r"اقتباس تحفيزي$", command=("اقتباس تحفيزي", plugin_category), info={"header": "جرعة تحفيز يومية للعمل والإنجاز"})
async def z_mq(e):
    await edit_or_reply(e, f"<b>🔥 اقتباس تحفيزي</b>\n<blockquote>{random.choice(MOTIV_QUOTES)}</blockquote>\n" + RIGHTS_BOX, parse_mode="html")
