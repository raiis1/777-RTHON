"""
777 RTHON — Interactive Animated Pranks & Group Theatre (16 Commands)
Developer: @QQCQQC | Channel: @Source_R777
"""

from __future__ import annotations

import asyncio
import html
import random

from rthon import rthon_bot
from ..core.managers import edit_or_reply

plugin_category = "مسرح_المقالب"
RIGHTS_BOX = "<blockquote>👨‍💻 @QQCQQC | 📢 @Source_R777</blockquote>"


async def _who(e) -> str:
    if e.is_reply:
        rep = await e.get_reply_message()
        if rep:
            s = await rep.get_sender()
            if s:
                return f'<a href="tg://user?id={s.id}">{html.escape(getattr(s,"first_name",None) or "البطل")}</a>'
    arg = (e.pattern_match.group(1) if e.pattern_match and e.pattern_match.lastindex else "") or ""
    if arg.strip():
        return f"<b>{html.escape(arg.strip()[:28])}</b>"
    me = await e.client.get_me()
    return f'<a href="tg://user?id={me.id}">{html.escape(me.first_name or "البطل")}</a>'


async def _play(e, frames: list[str], delay: float = 0.85):
    m = await _who(e)
    msg = await edit_or_reply(e, frames[0].format(m=m), parse_mode="html")
    for fr in frames[1:]:
        await asyncio.sleep(delay)
        try:
            await msg.edit(fr.format(m=m), parse_mode="html")
        except Exception:
            break


@rthon_bot.rthon_cmd(pattern=r"سرقة بنك(?:\s+([\s\S]+))?$", command=("سرقة بنك", plugin_category), info={"header": "مسرحية سرقة بنك مضحكة بالأنيميشن"})
async def pr_bank(e):
    res = random.choice(["نجحت الخطة وهربتوا بـ 50 مليون دولار! 💰🚗💨", "انطفت الكهرباء ولزمكم الحارس وياكم مفك! 🚨😂"])
    await _play(e, ["🏦 <b>بدأت خطة سرقة البنك مع {m}...</b>", "🔓 <b>جاري فتح الخزنة السرية [█████░░░░░]</b>", f"<b>🏦 نتيجة العملية مع {{m}}</b>\n<blockquote>{res}</blockquote>\n" + RIGHTS_BOX])

@rthon_bot.rthon_cmd(pattern=r"هروب سجن(?:\s+([\s\S]+))?$", command=("هروب سجن", plugin_category), info={"header": "مغامرة هروب من السجن بالكروب"})
async def pr_escape(e):
    res = random.choice(["حفرتوا النفق وطلعتوا للحرية بنجاح! 🏃‍♂️💨", "حفرتوا النفق وطلع بوجه مكتب الضابط 😂🚨"])
    await _play(e, ["⛓️ <b>{m} بدأ يحفر نفق الهروب بالملعقة...</b>", "🔦 <b>الإنذار اشتغل! الكشافات تدور بالمكان...</b>", f"<b>⛓️ نتيجة الهروب — {{m}}</b>\n<blockquote>{res}</blockquote>\n" + RIGHTS_BOX])

@rthon_bot.rthon_cmd(pattern=r"غزو فضائي(?:\s+([\s\S]+))?$", command=("غزو فضائي", plugin_category), info={"header": "اختطاف فضائي ساخر لعضو بالكروب"})
async def pr_alien(e):
    await _play(e, ["🛸 <b>صحن طائر وصل فوق الكروب...</b>", "✨ <b>شعاع أخضر يسحب {m} للسماء! 🛸⬆️</b>", "👽 <b>الفضائيين فحصوا {m} ورجّعوه فوراً گالوا ما نتحمل سوالفه! 😂</b>\n" + RIGHTS_BOX])

@rthon_bot.rthon_cmd(pattern=r"معركة سيوف(?:\s+([\s\S]+))?$", command=("معركة سيوف", plugin_category), info={"header": "مبارزة سيوف ملحمية بالرد"})
async def pr_sword(e):
    w = random.choice(["فزت بالمبارزة بضربة سيّاف أسطورية ⚔️🏆", "{m} صدّ ضربتك وغلبك باللحظة الأخيرة ⚔️🔥"])
    await _play(e, ["⚔️ <b>انطلقت مبارزة السيوف ضد {m}!</b>", "💥 <b>تشانغ!! تشينغ!! الشرار يتطاير!</b>", f"<b>⚔️ نتيجة المبارزة</b>\n<blockquote>{w}</blockquote>\n" + RIGHTS_BOX])

@rthon_bot.rthon_cmd(pattern=r"قتال نينجا(?:\s+([\s\S]+))?$", command=("قتال نينجا", plugin_category), info={"header": "نزال نينجا سريع بالراسينغان والشوريكين"})
async def pr_ninja(e):
    await _play(e, ["🥷 <b>تفعيل تقنية السراب المتعدد ضد {m}!</b>", "🌀 <b>راسينغان مشتعلة تتجه نحو الهدف... 💥</b>", "<b>🥷 انتهى النزال بانتصار ساحق واختفاء بالدخان 💨🔥</b>\n" + RIGHTS_BOX])

@rthon_bot.rthon_cmd(pattern=r"كشف المتسلل(?:\s+([\s\S]+))?$", command=("كشف المتسلل", plugin_category), info={"header": "رادار كشف الجاسوس والمتسلل بالكروب"})
async def pr_spy(e):
    await _play(e, ["📡 <b>تشغيل رادار كشف المتسللين...</b>", "🔎 <b>فحص بصمات {m}...</b>", f"<b>🕵️ النتيجة لـ {{m}}</b>\n<blockquote>{random.choice(['طلع جاسوس يقرأ الرسائل بصمت ولا يرد! 👀😂', 'بريء 100% ومن أعمدة الكروب ✓'])}</blockquote>\n" + RIGHTS_BOX])

@rthon_bot.rthon_cmd(pattern=r"تحويل لضفدع(?:\s+([\s\S]+))?$", command=("تحويل لضفدع", plugin_category), info={"header": "تعويذة سحرية لتحويل العضو لضفدع"})
async def pr_frog(e):
    await _play(e, ["🪄 <b>جاري قراءة تعويذة التحويل على {m}...</b>", "✨💨 <b>بوووف!! دخان بنفسجي...</b>", "<b>🐸 تم تحويل {m} إلى ضفدع صغير يقول: نقيق نقيق 😂🪄</b>\n" + RIGHTS_BOX])

@rthon_bot.rthon_cmd(pattern=r"رمي بالبحر(?:\s+([\s\S]+))?$", command=("رمي بالبحر", plugin_category), info={"header": "مقلب رمي العضو في البحر"})
async def pr_sea(e):
    await _play(e, ["⛵ <b>صعدنا {m} بالزورق لنص البحر...</b>", "🌊 <b>واحد... اثنين... ثلاثة... طش!! 💦</b>", "<b>🦈 نزل {m} بالبحر وگام يسبح بأسرع من القرش 😂🌊</b>\n" + RIGHTS_BOX])

@rthon_bot.rthon_cmd(pattern=r"استدعاء الشرطة(?:\s+([\s\S]+))?$", command=("استدعاء الشرطة", plugin_category), info={"header": "مقلب استدعاء دورية شرطة للعضو"})
async def pr_police(e):
    await _play(e, ["🚨 <b>ويوو ويوو! تم إبلاغ الشرطة عن {m}...</b>", "🚔 <b>الدورية وصلت باب الكروب!</b>", "<b>👮 تم استجواب {m} بتهمة خفة الدم الزايدة وأُفرج عنه بكفالة استكان چاي 😂🚨</b>\n" + RIGHTS_BOX])

@rthon_bot.rthon_cmd(pattern=r"سحب النت(?:\s+([\s\S]+))?$", command=("سحب النت", plugin_category), info={"header": "مقلب قطع الإنترنت عن العضو"})
async def pr_net(e):
    await _play(e, ["📶 <b>جاري الاتصال براوتر {m}...</b>", "✂️ <b>تم فصل الكيبل... البنغ وصل 999ms!</b>", "<b>📵 انقطع النت عن {m} — روح طفي الراوتر وشغله 😂📶</b>\n" + RIGHTS_BOX])

@rthon_bot.rthon_cmd(pattern=r"تفليش موبايل(?:\s+([\s\S]+))?$", command=("تفليش موبايل", plugin_category), info={"header": "مقلب فورمات وهمي لموبايل العضو"})
async def pr_phone(e):
    await _play(e, ["📱 <b>جاري فحص موبايل {m}...</b>", "⚠️ <b>البطارية 1% والذاكرة ممتلئة بالميمز...</b>", "<b>😂 لا تخاف مقلب! موبايلك بخير بس امسح السكرينشوتات القديمة 📱✨</b>\n" + RIGHTS_BOX])

@rthon_bot.rthon_cmd(pattern=r"فحص الجيوب(?:\s+([\s\S]+))?$", command=("فحص الجيوب", plugin_category), info={"header": "تفتيش مضحك لمحتويات جيب العضو"})
async def pr_pocket(e):
    found = random.choice(["ربع دينار مشگوك + سماعة خربانة + علچ بالنعناع 😂", "مفتاح بيت + 50 ألف + فاتورة قهوة 💵", "خيوط ونساتل قديمة وشاحن ما يشتغل إلا بزاوية 45° 😂"])
    await _play(e, ["🔎 <b>جاري تفتيش جيوب {m}...</b>", f"<b>👖 نتيجة فحص جيوب {{m}}</b>\n<blockquote>لقينا بجيبه: <b>{found}</b></blockquote>\n" + RIGHTS_BOX])

@rthon_bot.rthon_cmd(pattern=r"مزاد علني(?:\s+([\s\S]+))?$", command=("مزاد علني", plugin_category), info={"header": "فتح مزاد علني طريف على العضو بالكروب"})
async def pr_auc(e):
    await _play(e, ["🔨 <b>افتُتح المزاد العلني على {m} بالساحة!</b>", "💰 <b>منو يزود؟ 500 دينار... 1000 دينار...</b>", "<b>🔨 بعت بعت!! انباع {m} مقابل صينية بقلاوة ودلة قهوة 😂✨</b>\n" + RIGHTS_BOX])

@rthon_bot.rthon_cmd(pattern=r"خطف بالكروب(?:\s+([\s\S]+))?$", command=("خطف بالكروب", plugin_category), info={"header": "مقلب خطف العضو وطلب فدية مضحكة"})
async def pr_kidnap(e):
    await _play(e, ["🚐 <b>سيارة سوداء وقفت يم {m}...</b>", "🎭 <b>تم خطف {m} بنجاح!</b>", "<b>💰 الفدية المطلوبة من الكروب لإطلاق سراح {m}: نفرين كباب وبيبسي بارد 😂🔥</b>\n" + RIGHTS_BOX])

@rthon_bot.rthon_cmd(pattern=r"انقاذ بطولي(?:\s+([\s\S]+))?$", command=("انقاذ بطولي", plugin_category), info={"header": "عملية إنقاذ بطولية للعضو بالهليكوبتر"})
async def pr_rescue(e):
    await _play(e, ["🚁 <b>طائرة الإنقاذ وصلت لإنقاذ {m}!</b>", "🪢 <b>نزل الحبل وتم سحب {m} بعملية سينمائية...</b>", "<b>🦸 تم إنقاذ {m} بسلام وعاد للكروب بطلاً! 👏✨</b>\n" + RIGHTS_BOX])

@rthon_bot.rthon_cmd(pattern=r"قنبلة ضحك$", command=("قنبلة ضحك", plugin_category), info={"header": "إطلاق قنبلة ضحك هستيرية بالكروب"})
async def pr_laugh(e):
    await _play(e, ["💣 <b>رميت قنبلة ضحك بنص الكروب...</b>", "💥😂😂😂 <b>بووووم!!</b>", "<b>😂😂😂😂😂😂😂😂\nماكو أحد گدر يلزم ضحكته! 777 RTHON 🔥</b>\n" + RIGHTS_BOX], 0.7)
