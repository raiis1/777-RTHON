"""
777 RTHON — Local Smart Entertainment & Interactive Games (100% Independent — No Dead Bots)
Developer: @QQCQQC (5773122107) | Channel: @TRalls
"""

from __future__ import annotations

import asyncio
import random

from rthon import rthon_bot
from ..core.managers import edit_or_reply

plugin_category = "الترفيه"

JOKES = [
    "واحد دخل المطعم وكال للجرسون: شنو عندكم؟ قال: سمك وروبيان. كال: لا سمك ولا روبيان، جيبلي چاي.",
    "واحد راح للدكتور قاله: دكتور كل ما أشرب شاي تألمني عيني. الدكتور: جرب تطلع الملعقة من الكوب.",
    "واحد سأل صاحبه: شلون تنام بسرعة؟ قال: أعد من واحد للعشرة وأنام. قال: جربتها وما نمت! قال: عد واحد، اثنين، فول، عدس، حمص...",
    "واحد قال لصاحبه: أنا عندي ذاكرة سمكة. صاحبه: من أنت؟ قال: ما أدري نسيت.",
    "مدرس سأل طالب: شنو الشي اللي يمشي بلا رجلين؟ الطالب: الوقت يا أستاذ.",
    "واحد اشترى ساعة غالية، سألوه ليش؟ كال حتى الوقت يمر أسرع.",
]

RIDDLES = [
    ("ما هو الشيء الذي كلما زاد نقص؟", "العمر"),
    ("ما له رقبة بلا رأس؟", "القميص"),
    ("شيء كلما أخذت منه كبر، ما هو؟", "الحفرة"),
    ("ما هو الشيء الذي يكتب ولا يقرأ؟", "القلم"),
    ("له أسنان ولا يعض، ما هو؟", "المشط"),
    ("شيء تذبحه وتبكي عليه، ما هو؟", "البصل"),
    ("ما هو الشيء الذي لا يبتل حتى لو دخل الماء؟", "الضوء"),
]

FACTS = [
    "العسل هو الطعام الطبيعي الوحيد الذي لا يفسد أبداً.",
    "الأخطبوط يمتلك ثلاثة قلوب وتسعة أدمغة.",
    "بصمة لسان كل إنسان فريدة تماماً مثل بصمة الإصبع.",
    "النحلة تستطيع تمييز وجوه البشر بدقة.",
    "القطط لا تستطيع تذوق الطعم الحلو.",
    "الماء الساخن قد يتجمد أسرع من البارد في ظروف معينة (تأثير مبيمبا).",
]

PROVERBS = [
    "الصبر مفتاح الفرج.",
    "من جد وجد ومن زرع حصد.",
    "وقت الشدة يظهر المعدن الأصيل.",
    "الجار قبل الدار.",
    "العلم في الصغر كالنقش على الحجر.",
    "رب ضارة نافعة.",
]

POEMS = [
    "أنا من ملأ الدنيا وشغل الورى *** وسجل التاريخ أول صفحتي",
    "نحن أناس لا توسط بيننا *** لنا الصدر دون العالمين أو القبر",
    "إذا الشعب يوماً أراد الحياة *** فلا بد أن يستجيب القدر",
    "على قدر أهل العزم تأتي العزائم *** وتأتي على قدر الكرام المكارم",
]

DUAS = [
    "سبحان الله وبحمده، سبحان الله العظيم.",
    "لا إله إلا أنت سبحانك إني كنت من الظالمين.",
    "اللهم صلِّ وسلم على نبينا محمد.",
    "أستغفر الله العظيم الذي لا إله إلا هو الحي القيوم وأتوب إليه.",
    "لا حول ولا قوة إلا بالله العلي العظيم.",
]

TRUTHS = [
    "ما هو أكبر خوف في حياتك؟",
    "لو استطعت تغيير قرار واحد في ماضيك، ما هو؟",
    "من هو الشخص الذي تتمنى أن تراه اليوم؟",
    "ما أكثر موقف محرج مرّ عليك؟",
    "هل تثق بسهولة بالناس أم لا؟",
]

DARES = [
    "أرسل رسالة لصديقك المقرّب واكتب له: أحتاجك بموضوع مهم!",
    "غيّر اسمك بتليغرام لاسم مضحك لمدة 10 دقائق.",
    "اكتب جملة كاملة بلهجة مختلفة عن لهجتك.",
    "أرسل آخر صورة التقطتها (إذا كانت مناسبة).",
]

WYR = [
    "تعيش بالصحراء أم بالقطب الجنوبي؟",
    "تتكلم كل لغات العالم أم تفهم لغة الحيوانات؟",
    "تعود للماضي أم تسافر للمستقبل؟",
    "تعيش بدون إنترنت سنة أم بدون هاتف شهر؟",
]


@rthon_bot.rthon_cmd(pattern="نكتة$", command=("نكتة", plugin_category))
async def joke_cmd(event):
    await edit_or_reply(event, f"😂 {random.choice(JOKES)}")


@rthon_bot.rthon_cmd(pattern="لغز$", command=("لغز", plugin_category))
async def riddle_cmd(event):
    q, a = random.choice(RIDDLES)
    msg = await edit_or_reply(event, f"🧩 **لغز:** {q}\n⏳ __(الإجابة بعد 5 ثوانٍ)__")
    await asyncio.sleep(5)
    await msg.edit(f"🧩 **لغز:** {q}\n✅ **الإجابة:** `{a}`")


@rthon_bot.rthon_cmd(pattern="حقيقة$", command=("حقيقة", plugin_category))
async def fact_cmd(event):
    await edit_or_reply(event, f"🔍 **هل تعلم؟**\n{random.choice(FACTS)}")


@rthon_bot.rthon_cmd(pattern="مثل$", command=("مثل", plugin_category))
async def proverb_cmd(event):
    await edit_or_reply(event, f"📜 **مثل وحكمة:**\n{random.choice(PROVERBS)}")


@rthon_bot.rthon_cmd(pattern="بيت_شعر$", command=("بيت_شعر", plugin_category))
async def poem_cmd(event):
    await edit_or_reply(event, f"📖 **بيت شعر:**\n{random.choice(POEMS)}")


@rthon_bot.rthon_cmd(pattern="دعاء$", command=("دعاء", plugin_category))
async def dua_cmd(event):
    await edit_or_reply(event, f"🤲 {random.choice(DUAS)}")


@rthon_bot.rthon_cmd(pattern="صراحة$", command=("صراحة", plugin_category))
async def truth_cmd(event):
    await edit_or_reply(event, f"🎤 **سؤال صراحة:**\n{random.choice(TRUTHS)}")


@rthon_bot.rthon_cmd(pattern="جرأة$", command=("جرأة", plugin_category))
async def dare_cmd(event):
    await edit_or_reply(event, f"🎯 **تحدي جرأة:**\n{random.choice(DARES)}")


@rthon_bot.rthon_cmd(pattern="لو_خيروك$", command=("لو_خيروك", plugin_category))
async def wyr_cmd(event):
    await edit_or_reply(event, f"🤔 **لو خيروك:**\n{random.choice(WYR)}")


@rthon_bot.rthon_cmd(pattern="روليت$", command=("روليت", plugin_category))
async def roulette_cmd(event):
    msg = await edit_or_reply(event, "🔫 جاري تدوير الأسطوانة...")
    await asyncio.sleep(1.5)
    if random.randint(1, 6) == 1:
        await msg.edit("💥 **بووم!** أصابتك الرصاصة.")
    else:
        await msg.edit("😅 **نقرة فارغة!** نجوت بأعجوبة.")


@rthon_bot.rthon_cmd(pattern="عجلة_حظ$", command=("عجلة_حظ", plugin_category))
async def wheel_cmd(event):
    prizes = ["💎 ماسة 777", "🚗 سيارة فاخرة", "🏝️ رحلة مالديف", "💰 مليون دولار", "👑 تاج الملك", "😅 حظ أوفر"]
    msg = await edit_or_reply(event, "🎡 جاري تدوير عجلة الحظ...")
    await asyncio.sleep(2)
    await msg.edit(f"🎉 **مبروك! ربحت:** `{random.choice(prizes)}`")


@rthon_bot.rthon_cmd(pattern="توافق$", command=("توافق", plugin_category))
async def compat_cmd(event):
    if not event.is_reply:
        return await edit_or_reply(event, "❌ ردّ على رسالة الشخص لقياس نسبة التوافق.")
    reply = await event.get_reply_message()
    user = await event.client.get_entity(reply.sender_id)
    pct = random.randint(10, 100)
    bar = "❤️" * (pct // 20) + "🤍" * (5 - pct // 20)
    await edit_or_reply(event, f"💞 **نسبة التوافق مع** [{user.first_name}](tg://user?id={user.id})\n{bar} **`{pct}%`**")
