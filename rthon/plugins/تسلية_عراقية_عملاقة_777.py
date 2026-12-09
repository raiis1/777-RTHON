"""
777 RTHON — Mega Iraqi & Arab Fun, Diwan & Trolling Pack (24 Commands)
Developer: @QQCQQC | Channel: @Source_R777
"""

from __future__ import annotations

import asyncio
import html
import random

from rthon import rthon_bot
from ..core.managers import edit_or_reply

plugin_category = "تسلية_عراقية"
RIGHTS_BOX = "<blockquote>👨‍💻 @QQCQQC | 📢 @Source_R777</blockquote>"


async def _target(event) -> tuple[str, int]:
    arg = (event.pattern_match.group(1) if event.pattern_match and event.pattern_match.lastindex else "") or ""
    if event.is_reply:
        rep = await event.get_reply_message()
        if rep:
            s = await rep.get_sender()
            if s:
                nm = html.escape((getattr(s, "first_name", None) or getattr(s, "username", None) or "الصديق").strip())
                return f'<a href="tg://user?id={s.id}">{nm}</a>', s.id
    if arg.strip():
        return f"<b>{html.escape(arg.strip()[:30])}</b>", abs(hash(arg.strip()))
    me = await event.client.get_me()
    nm = html.escape((me.first_name or "البطل").strip())
    return f'<a href="tg://user?id={me.id}">{nm}</a>', me.id


def _bar(pct: int) -> str:
    filled = max(0, min(10, round(pct / 10)))
    return "█" * filled + "░" * (10 - filled)


@rthon_bot.rthon_cmd(pattern=r"فصل عشائري(?:\s+([\s\S]+))?$", command=("فصل عشائري", plugin_category), info={"header": "إصدار حكم فصل عشائري عراقي ساخر على العضو"})
async def iq_fasl(e):
    m, _ = await _target(e)
    fine = random.choice(["10 ملايين دينار + ذبيحتين", "عزيمة مسكوف لكل الكروب", "50 استكان چاي مهيل يومياً لمدة شهر", "سيارة لاندكروز موديل 2026 + طلي", "جدر دولمة لاجعة لكل أعضاء الديوان"])
    crime = random.choice(["التأخر عن الكروب بدون عذر", "السكوت والرقب من ورا الشاشة", "التكبر وعدم الرد على الرسائل", "فتح الكروب والخروج بدون سلام"])
    await edit_or_reply(e, f"<b>⚖️ حكم فصل عشائري رسمي</b>\n<blockquote>• المطلوب: {m}\n• التهمة: {crime}\n• قرار الشيوخ: <b>{fine}</b>\n• مهلة التنفيذ: 24 ساعة وإلا يطرد من الديوان 😂</blockquote>\n" + RIGHTS_BOX, parse_mode="html")


@rthon_bot.rthon_cmd(pattern=r"كعدة عشائرية(?:\s+([\s\S]+))?$", command=("كعدة عشائرية", plugin_category), info={"header": "فتح گعدة ومضيف عشائري للصلح بالكروب"})
async def iq_gaada(e):
    m, _ = await _target(e)
    msg = await edit_or_reply(e, f"⛺ <b>انفتح المضيف وانجمعت الشيوخ لـ {m}...</b>", parse_mode="html")
    await asyncio.sleep(1.1)
    await msg.edit(f"☕ <b>دارت دلة الكهوة العربية وصار النقاش حامي...</b>", parse_mode="html")
    await asyncio.sleep(1.1)
    verdict = random.choice(["تم الصلح وبوسة شوارب والعزيمة على حسابه! 🤝", "الشيوخ غلبوه بالحچي وطلع هو الغلطان 100%! 😂", "طلع بريء مثل براءة الذئب وطلعوله هلهولة! 👏"])
    await msg.edit(f"<b>⛺ نتيجة الـگعدة العشائرية</b>\n<blockquote>• المعني: {m}\n• النتيجة: {verdict}</blockquote>\n" + RIGHTS_BOX, parse_mode="html")


@rthon_bot.rthon_cmd(pattern=r"طرد عشيرة(?:\s+([\s\S]+))?$", command=("طرد عشيرة", plugin_category), info={"header": "إصدار قرار طرد مضحك من العشيرة"})
async def iq_tard(e):
    m, _ = await _target(e)
    await edit_or_reply(e, f"<b>📜 بيان رسمي من ديوان العشيرة</b>\n<blockquote>نعلن براءتنا الكاملة من المدعو {m} بسبب السهر الزايد والتقشمر بالكروب، ومن اليوم ما يمثل غير نفسه 😂🔥</blockquote>\n" + RIGHTS_BOX, parse_mode="html")


@rthon_bot.rthon_cmd(pattern=r"عقد بيع(?:\s+([\s\S]+))?$", command=("عقد بيع", plugin_category), info={"header": "عقد بيع صديق فكاهي بأرخص سعر"})
async def iq_sell(e):
    m, _ = await _target(e)
    price = random.choice(["ربع دينار وتوصيل مجاني", "لفة فلافل وبطل بيبسي", "250 دينار عراقي قابل للتفاوض", "مجاني بس خذوه وخلصونا منه", "استكان چاي وگلاص مي"])
    await edit_or_reply(e, f"<b>🏷️ عقد بيع مستعجل</b>\n<blockquote>• السلعة: {m}\n• الحالة: مستعمل نظيف بس هواي يضوج\n• السعر النهائي: <b>{price}</b> 😂\n• الملاحظة: البضاعة لا تُرد ولا تُستبدل!</blockquote>\n" + RIGHTS_BOX, parse_mode="html")


@rthon_bot.rthon_cmd(pattern=r"شهادة فقر(?:\s+([\s\S]+))?$", command=("شهادة فقر", plugin_category), info={"header": "إصدار شهادة فقر ساخرة للعضو"})
async def iq_poor(e):
    m, _ = await _target(e)
    await edit_or_reply(e, f"<b>💸 شهادة فقر معتمدة</b>\n<blockquote>نشهد بأن {m} جيبه فارغ من يوم 2 بالشهر ويعيش على الديْن والعزايم، يرجى التبرع له بلفة كص 🌯😂</blockquote>\n" + RIGHTS_BOX, parse_mode="html")


@rthon_bot.rthon_cmd(pattern=r"شهادة غنى(?:\s+([\s\S]+))?$", command=("شهادة غنى", plugin_category), info={"header": "إصدار شهادة ثراء ومليونيرية للعضو"})
async def iq_rich(e):
    m, _ = await _target(e)
    await edit_or_reply(e, f"<b>💎 شهادة ثراء فاحش</b>\n<blockquote>يُشهد بأن {m} من كبار الهوامير ورصيده يخرخش بالدولار، واليوم كل عزايم الكروب على حسابه 💵👑</blockquote>\n" + RIGHTS_BOX, parse_mode="html")


@rthon_bot.rthon_cmd(pattern=r"فحص المخ(?:\s+([\s\S]+))?$", command=("فحص المخ", plugin_category), info={"header": "أشعة مقطعية مضحكة لمحتويات دماغ العضو"})
async def iq_brain(e):
    m, _ = await _target(e)
    a, b, c = random.randint(25, 55), random.randint(15, 35), random.randint(5, 25)
    d = max(1, 100 - a - b - c)
    await edit_or_reply(e, f"<b>🧠 تقرير فحص المخ — {m}</b>\n<blockquote>• تفكير بالأكل والنوم: <code>{a}%</code>\n• سهر وتصفح تليغرام: <code>{b}%</code>\n• طموح وخطط مستقبلية: <code>{c}%</code>\n• ملفات فاضية وصدى صوت: <code>{d}%</code> 😂</blockquote>\n" + RIGHTS_BOX, parse_mode="html")


@rthon_bot.rthon_cmd(pattern=r"فحص الدم(?:\s+([\s\S]+))?$", command=("فحص الدم", plugin_category), info={"header": "تحليل فصيلة ومكونات دم العضو باللهجة العراقية"})
async def iq_blood(e):
    m, _ = await _target(e)
    await edit_or_reply(e, f"<b>🩸 مختبر 777 — تحليل دم {m}</b>\n<blockquote>• الفصيلة: <code>چاي مهيل +O</code>\n• نسبة النكد: <code>{random.randint(10,95)}%</code>\n• نسبة خفة الدم: <code>{random.randint(60,100)}%</code>\n• التشخيص: يحتاج دولمة فورية وسفرة ✈️</blockquote>\n" + RIGHTS_BOX, parse_mode="html")


async def _meter_cmd(e, title: str, emoji: str, comment_fn):
    m, _ = await _target(e)
    pct = random.randint(1, 100)
    await edit_or_reply(e, f"<b>{emoji} {title} — {m}</b>\n<blockquote>• النسبة: <code>{pct}%</code>\n• [{_bar(pct)}]\n• {comment_fn(pct)}</blockquote>\n" + RIGHTS_BOX, parse_mode="html")


@rthon_bot.rthon_cmd(pattern=r"قياس الهيبة(?:\s+([\s\S]+))?$", command=("قياس الهيبة", plugin_category), info={"header": "مقياس الهيبة والحضور بالديوان"})
async def iq_heba(e): await _meter_cmd(e, "مقياس الهيبة", "🦁", lambda p: "هيبة ملكية تكسر الصخر 👑" if p > 70 else ("هيبة محترمة ومعدلة 😎" if p > 35 else "هيبة على قد الحال 😂"))

@rthon_bot.rthon_cmd(pattern=r"قياس الچذب(?:\s+([\s\S]+))?$", command=("قياس الچذب", plugin_category), info={"header": "رادار قياس الصواريخ والچذب"})
async def iq_lie(e): await _meter_cmd(e, "رادار الچذب", "🚀", lambda p: "صواريخ عابرة للقارات! 🚀😂" if p > 70 else ("شوية بهارات بالسوالف 😅" if p > 35 else "صادق 100% وملاك 😇"))

@rthon_bot.rthon_cmd(pattern=r"قياس الكسل(?:\s+([\s\S]+))?$", command=("قياس الكسل", plugin_category), info={"header": "مقياس الكسل والبطانية"})
async def iq_lazy(e): await _meter_cmd(e, "مقياس الكسل", "🦥", lambda p: "ملك البطانية والمخدة بلا منازع 🛌" if p > 70 else ("يتحرك بس وقت الأكل 😂" if p > 35 else "نشيط وشعلة حركة ⚡"))

@rthon_bot.rthon_cmd(pattern=r"قياس الشجاعة(?:\s+([\s\S]+))?$", command=("قياس الشجاعة", plugin_category), info={"header": "مقياس الشجاعة والجرأة"})
async def iq_brave(e): await _meter_cmd(e, "مقياس الشجاعة", "⚔️", lambda p: "أسد ما يهاب شي 🦁🔥" if p > 70 else ("شجاع بس يخاف من الصرصر الطاير 😂" if p > 35 else "أول واحد يشرد وقت الجد 🏃‍♂️💨"))

@rthon_bot.rthon_cmd(pattern=r"قياس الطول(?:\s+([\s\S]+))?$", command=("قياس الطول", plugin_category), info={"header": "تخمين الطول بطريقة طريفة"})
async def iq_height(e):
    m, _ = await _target(e)
    cm = random.randint(148, 198)
    desc = "برج إيفل ما شاء الله 🗼" if cm >= 185 else ("طول مثالي وأنيق 👌" if cm >= 168 else "قصير بس هيبته جبيرة 😂")
    await edit_or_reply(e, f"<b>📏 قياس الطول — {m}</b>\n<blockquote>• الطول المتوقع: <code>{cm} سم</code>\n• التعليق: {desc}</blockquote>\n" + RIGHTS_BOX, parse_mode="html")

@rthon_bot.rthon_cmd(pattern=r"منو يحبك(?:\s+([\s\S]+))?$", command=("منو يحبك", plugin_category), info={"header": "كشف من يحب العضو بالسر"})
async def iq_lovewho(e):
    m, _ = await _target(e)
    ans = random.choice(["شخص يراقب ستورياتك بصمت كل يوم 👀❤️", "أكثر من 3 أشخاص بالكروب بس يستحون يحچون 🤭", "شخص أول حرف من اسمه قريب جداً منك ✨", "صاحبك المقرب يعزك أكثر من روحه 🤝", "الكراش يباوع على آخر ظهورك يومياً 💘"])
    await edit_or_reply(e, f"<b>💌 كاشف الحب السري — {m}</b>\n<blockquote>{ans}</blockquote>\n" + RIGHTS_BOX, parse_mode="html")

@rthon_bot.rthon_cmd(pattern=r"لقبك العراقي(?:\s+([\s\S]+))?$", command=("لقبك العراقي", plugin_category), info={"header": "اختيار لقب عراقي طريف للعضو"})
async def iq_title(e):
    m, _ = await _target(e)
    t = random.choice(["شيخ الديوان 👑", "أبو گلب الطيب ❤️", "صاحب الفزعات 🦁", "فيلسوف نص الليل 🌙", "ملك الـچاي المهيل ☕", "قناص الجبهات 🎯", "مضيع النعسة 🦉", "راعي الأوله 🔥"])
    await edit_or_reply(e, f"<b>🇮🇶 اللقب العراقي لـ {m}</b>\n<blockquote>• اللقب: <b>{t}</b></blockquote>\n" + RIGHTS_BOX, parse_mode="html")

@rthon_bot.rthon_cmd(pattern=r"شبيهك المشهور(?:\s+([\s\S]+))?$", command=("شبيهك المشهور", plugin_category), info={"header": "اكتشاف شبيهك من المشاهير"})
async def iq_celeb(e):
    m, _ = await _target(e)
    c = random.choice(["كريستيانو رونالدو ⚽", "توم كروز 🎬", "جوني ديب 🏴‍☠️", "السلطان سليمان 👑", "أرطغرل الغازي ⚔️", "ليونيل ميسي 🐐", "روبرت داوني (آيرون مان) 🦾", "براد بيت 🌟"])
    await edit_or_reply(e, f"<b>🌟 شبيهك من المشاهير — {m}</b>\n<blockquote>• الشبيه: <b>{c}</b>\n• نسبة الشبه: <code>{random.randint(72,99)}%</code> ✨</blockquote>\n" + RIGHTS_BOX, parse_mode="html")

@rthon_bot.rthon_cmd(pattern=r"مستقبلك(?:\s+([\s\S]+))?$", command=("مستقبلك", plugin_category), info={"header": "توقع مستقبلك بعد 10 سنوات"})
async def iq_future(e):
    m, _ = await _target(e)
    f = random.choice(["رجل أعمال عندك 3 شركات وفيلا على البحر 🏝️💼", "مشهور تيك توك وعندك 5 مليون متابع 📱🔥", "عايش بأوروبا ومستمتع بأحلى حياة ✈️❄️", "تفتح أكبر مطعم مسكوف ودولمة ببغداد 🐟🍲", "تتزوج حب حياتك وتعيش براحة بال 💍❤️"])
    await edit_or_reply(e, f"<b>🔮 مستقبلك بعد 10 سنوات — {m}</b>\n<blockquote>{f}</blockquote>\n" + RIGHTS_BOX, parse_mode="html")

@rthon_bot.rthon_cmd(pattern=r"حيوانك الداخلي(?:\s+([\s\S]+))?$", command=("حيوانك الداخلي", plugin_category), info={"header": "اكتشاف الحيوان الذي يعكس شخصيتك"})
async def iq_spirit(e):
    m, _ = await _target(e)
    a = random.choice(["الذئب 🐺 — ذكي ووفي لربعه وما ينغدر", "الأسد 🦁 — قائد بطبعك وهيبتك تسبقك", "الصقر 🦅 — نظرتك بعيدة وما يفوتك شي", "القطة 🐱 — هادئ ومزاجي بس محبوب", "الدب 🐻 — قوي بس تحب النوم والراحة"])
    await edit_or_reply(e, f"<b>🐾 حيوانك الداخلي — {m}</b>\n<blockquote>{a}</blockquote>\n" + RIGHTS_BOX, parse_mode="html")


async def _treat(e, title: str, frames: list[str]):
    m, _ = await _target(e)
    msg = await edit_or_reply(e, frames[0].format(m=m), parse_mode="html")
    for fr in frames[1:]:
        await asyncio.sleep(0.9)
        await msg.edit(fr.format(m=m), parse_mode="html")


@rthon_bot.rthon_cmd(pattern=r"نركيلة(?:\s+([\s\S]+))?$", command=("نركيلة", plugin_category), info={"header": "تجهيز نركيلة تفاحتين على الفحم"})
async def iq_shisha(e): await _treat(e, "نركيلة", ["🔥 جاري تشعيل الفحم لـ {m}...", "🍏 جاري لف راس تفاحتين فاخر...", "<b>💨 تفضل أحلى نركيلة تفاحتين على الفحم يا {m} — عاشت اللمة!</b>\n" + RIGHTS_BOX])

@rthon_bot.rthon_cmd(pattern=r"دومنة(?:\s+([\s\S]+))?$", command=("دومنة", plugin_category), info={"header": "تحدي طاولة دومنة عراقية بالكروب"})
async def iq_domino(e): await _treat(e, "دومنة", ["🁢 انفرشت الدومنة بينك وبين {m}...", "🁣 طگ الشيش بيش على الميز! 💥", f"<b>🁢 نهاية القيم مع {{m}}</b>\n<blockquote>الفائز: {random.choice(['أنت فزت عليه 101-20! 🏆', '{m} طگك صگلة وقفل اللعبة! 😂'])}</blockquote>\n" + RIGHTS_BOX])

@rthon_bot.rthon_cmd(pattern=r"طاولي(?:\s+([\s\S]+))?$", command=("طاولي", plugin_category), info={"header": "لعب طاولي زار عراقي بالكروب"})
async def iq_tawli(e): await _treat(e, "طاولي", ["🎲 انفتحت طاولة الطاولي مع {m}...", f"🎲 الزار جاب: <b>{random.choice(['شيش بيش (6-5)', 'دوبارة (6-6)', 'هب يك (1-1)', 'دوسة (2-2)'])}</b>!", "<b>🎲 خوش گيم طاولي بالمقهى ويا {m} وسط چاي مهيل ☕</b>\n" + RIGHTS_BOX])

@rthon_bot.rthon_cmd(pattern=r"ركي(?:\s+([\s\S]+))?$", command=("ركي", plugin_category), info={"header": "تقديم صينية ركي بارد بالصيف"})
async def iq_melon(e): await _treat(e, "ركي", ["🍉 جاري اختيار رگية حمرة شكر...", "🔪 طگت الرگية بالسكين وطلعت مثل العسل!", "<b>🍉 تفضل أحلى صينية رگي بارد ويا جبن عرب يا {m} ❄️❤️</b>\n" + RIGHTS_BOX])

@rthon_bot.rthon_cmd(pattern=r"شاورما(?:\s+([\s\S]+))?$", command=("شاورما", plugin_category), info={"header": "تقديم لفة شاورما دجاج بالثومية"})
async def iq_shawarma(e): await _treat(e, "شاورما", ["🌯 جاري تقطيع الشاورما من السيخ...", "🧄 ثومية زيادة وطرشي ومخلل...", "<b>🌯 تفضل أحلى لفة شاورما دجاج محمصة يا {m} — ألف عافية! 🔥</b>\n" + RIGHTS_BOX])

@rthon_bot.rthon_cmd(pattern=r"بيض وطماطة(?:\s+([\s\S]+))?$", command=("بيض وطماطة", plugin_category), info={"header": "أحلى ريوك عراقي بيض وطماطة بالطاوة"})
async def iq_eggs(e): await _treat(e, "بيض وطماطة", ["🍳 حمينه الطاوة والدهن الحر...", "🍅 ذبينه الطماطة والبيض ورشة ملح...", "<b>🍳 أحلى طاوة بيض وطماطة وصمون حار ويا چاي لـ {m} — بالعافية! ☕❤️</b>\n" + RIGHTS_BOX])
