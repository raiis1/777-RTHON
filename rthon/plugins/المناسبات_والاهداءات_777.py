"""
777 RTHON — Luxury Occasions, Celebrations, Greetings & Gifts Pack (14 Commands)
Developer: @QQCQQC | Channel: @Source_R777
"""

from __future__ import annotations

import html
import random

from rthon import rthon_bot
from ..core.managers import edit_or_reply

plugin_category = "المناسبات_والاهداءات"
RIGHTS_BOX = "<blockquote>👨‍💻 @QQCQQC | 📢 @Source_R777</blockquote>"


async def _who(e) -> str:
    if e.is_reply:
        rep = await e.get_reply_message()
        if rep:
            s = await rep.get_sender()
            if s:
                return f'<a href="tg://user?id={s.id}">{html.escape(getattr(s,"first_name",None) or "العزيز")}</a>'
    arg = (e.pattern_match.group(1) if e.pattern_match and e.pattern_match.lastindex else "") or ""
    if arg.strip():
        return f"<b>{html.escape(arg.strip()[:30])}</b>"
    return "<b>صديقي العزيز</b>"


@rthon_bot.rthon_cmd(pattern=r"تهنئة ميلاد(?:\s+([\s\S]+))?$", command=("تهنئة ميلاد", plugin_category), info={"header": "رسالة تهنئة فخمة لعيد الميلاد"})
async def oc_bday(e):
    m = await _who(e)
    await edit_or_reply(e, f"<b>🎂 كل عام وأنت بألف خير يا {m} 🎉</b>\n<blockquote>عقبال 100 سنة مليانة صحة وسعادة ونجاح وتحقيق كل أحلامك ✨🎁</blockquote>\n" + RIGHTS_BOX, parse_mode="html")

@rthon_bot.rthon_cmd(pattern=r"تهنئة زواج(?:\s+([\s\S]+))?$", command=("تهنئة زواج", plugin_category), info={"header": "تهنئة راقية بمناسبة الزواج"})
async def oc_wed(e):
    m = await _who(e)
    await edit_or_reply(e, f"<b>💍 ألف مبروك الزواج يا {m} 💐</b>\n<blockquote>بارك الله لكما وبارك عليكما وجمع بينكما في خير، حياة سعيدة ومليئة بالمودة والسكينة ❤️✨</blockquote>\n" + RIGHTS_BOX, parse_mode="html")

@rthon_bot.rthon_cmd(pattern=r"تهنئة نجاح(?:\s+([\s\S]+))?$", command=("تهنئة نجاح", plugin_category), info={"header": "تهنئة بمناسبة النجاح والتخرج"})
async def oc_grad(e):
    m = await _who(e)
    await edit_or_reply(e, f"<b>🎓 ألف مبروك النجاح والتفوق يا {m} 🏆</b>\n<blockquote>لكل مجتهد نصيب، وتعبك أثمر بأجمل نتيجة — منها للأعلى دائماً يا بطل 🌟👏</blockquote>\n" + RIGHTS_BOX, parse_mode="html")

@rthon_bot.rthon_cmd(pattern=r"تهنئة رمضان(?:\s+([\s\S]+))?$", command=("تهنئة رمضان", plugin_category), info={"header": "تهنئة مباركة لشهر رمضان"})
async def oc_ram(e):
    m = await _who(e)
    await edit_or_reply(e, f"<b>🌙 رمضان كريم يا {m} ✨</b>\n<blockquote>أعاده الله عليك وعلى أهلك بالخير واليمن والبركات، وتقبل الله منا ومنكم صالح الأعمال 🕌🤍</blockquote>\n" + RIGHTS_BOX, parse_mode="html")

@rthon_bot.rthon_cmd(pattern=r"تهنئة عيد(?:\s+([\s\S]+))?$", command=("تهنئة عيد", plugin_category), info={"header": "معايدة فخمة بمناسبة العيد"})
async def oc_eid(e):
    m = await _who(e)
    await edit_or_reply(e, f"<b>🎉 عيدكم مبارك وعساكم من عواده يا {m} 🌙</b>\n<blockquote>كل عام وأنتم بخير، وأيامكم كلها فرح وسرور وعافية 💐✨</blockquote>\n" + RIGHTS_BOX, parse_mode="html")

@rthon_bot.rthon_cmd(pattern=r"تهنئة ترقية(?:\s+([\s\S]+))?$", command=("تهنئة ترقية", plugin_category), info={"header": "تهنئة بمناسبة الترقية أو العمل الجديد"})
async def oc_promo(e):
    m = await _who(e)
    await edit_or_reply(e, f"<b>💼 ألف مبروك الترقية والمنصب الجديد يا {m} 🚀</b>\n<blockquote>تستاهل كل خير على جهدك وتميزك، وبالتوفيق في المرحلة القادمة 👑✨</blockquote>\n" + RIGHTS_BOX, parse_mode="html")

@rthon_bot.rthon_cmd(pattern=r"باقة ورد(?:\s+([\s\S]+))?$", command=("باقة ورد", plugin_category), info={"header": "إهداء باقة ورد فخمة لشخص عزيز"})
async def oc_flowers(e):
    m = await _who(e)
    await edit_or_reply(e, f"<b>💐 باقة ورد فخمة إهداء إلى {m}</b>\n<blockquote>🌹🌷🌸🌺🌻\nللأشخاص الذين يجعلون وجودهم في اليوم أجمل ❤️</blockquote>\n" + RIGHTS_BOX, parse_mode="html")

@rthon_bot.rthon_cmd(pattern=r"هدية مفاجئة(?:\s+([\s\S]+))?$", command=("هدية مفاجئة", plugin_category), info={"header": "سحب هدية فخمة عشوائية وإهداؤها للعضو"})
async def oc_gift(e):
    m = await _who(e)
    g = random.choice(["ساعة رولكس ذهبية ⌚👑", "تذكرة سفر مفتوحة لتركيا ✈️🇹🇷", "آيفون 17 برو ماكس 📱✨", "عطر فرنسي فاخر 🧴💎", "سيارة أحلامك الجديدة 🏎️🔥", "صندوق شوكولاتة بلجيكية 🍫❤️"])
    await edit_or_reply(e, f"<b>🎁 هدية مفاجئة إلى {m}</b>\n<blockquote>• فتحت الصندوق وطلعت لك:\n<b>{g}</b> 🎉</blockquote>\n" + RIGHTS_BOX, parse_mode="html")

@rthon_bot.rthon_cmd(pattern=r"دعوة خاصة(?:\s+([\s\S]+))?$", command=("دعوة خاصة", plugin_category), info={"header": "بطاقة دعوة فخمة لفعالية أو جلسة"})
async def oc_inv(e):
    m = await _who(e)
    await edit_or_reply(e, f"<b>💌 بطاقة دعوة VIP خاصة</b>\n<blockquote>يسعدنا ويشرفنا حضور {m} في جلستنا المميزة — وجودك يكمل الفرحة ويزيد المكان هيبة ✨👑</blockquote>\n" + RIGHTS_BOX, parse_mode="html")

@rthon_bot.rthon_cmd(pattern=r"بطاقة شكر(?:\s+([\s\S]+))?$", command=("بطاقة شكر", plugin_category), info={"header": "رسالة شكر وتقدير راقية"})
async def oc_thx(e):
    m = await _who(e)
    await edit_or_reply(e, f"<b>🤍 بطاقة شكر وتقدير لـ {m}</b>\n<blockquote>شكراً من القلب على موقفك الطيب ووقفتك الأصيلة، ما قصّرت أبد والله يجزيك كل خير ✨🌹</blockquote>\n" + RIGHTS_BOX, parse_mode="html")

@rthon_bot.rthon_cmd(pattern=r"صباح فخم(?:\s+([\s\S]+))?$", command=("صباح فخم", plugin_category), info={"header": "تحية صباحية راقية للأصدقاء والكروب"})
async def oc_gm(e):
    m = await _who(e)
    await edit_or_reply(e, f"<b>☀️ صباح الخير والبركة يا {m}</b>\n<blockquote>صباح يتنفس بالأمل والتوفيق والرزق الواسع — أتمنى لك يوماً جميلاً ومثمراً ☕✨</blockquote>\n" + RIGHTS_BOX, parse_mode="html")

@rthon_bot.rthon_cmd(pattern=r"مساء فخم(?:\s+([\s\S]+))?$", command=("مساء فخم", plugin_category), info={"header": "تحية مسائية راقية وهادئة"})
async def oc_ge(e):
    m = await _who(e)
    await edit_or_reply(e, f"<b>🌙 مساء الهدوء والروقان يا {m}</b>\n<blockquote>مساء جميل يشبه طيبة قلبك، وراحة بال تدوم لكل الليل ✨☕</blockquote>\n" + RIGHTS_BOX, parse_mode="html")

@rthon_bot.rthon_cmd(pattern=r"اهداء اغنية(?:\s+([\s\S]+))?$", command=("اهداء اغنية", plugin_category), info={"header": "بطاقة إهداء أغنية لطيفة لشخص"})
async def oc_song(e):
    m = await _who(e)
    s = random.choice(["محمود التركي — عاشق مجنون 🎶❤️", "إبراهيم تاتلسس — Yalan 🎵🌙", "كاظم الساهر — أحبيني 🎼✨", "حسين الجسمي — بالبنط العريض 🎶🔥"])
    await edit_or_reply(e, f"<b>🎧 إهداء موسيقي خاص إلى {m}</b>\n<blockquote>• الأغنية المهداة: <b>{s}</b>\n• استمع لها وابتسم 🎵✨</blockquote>\n" + RIGHTS_BOX, parse_mode="html")

@rthon_bot.rthon_cmd(pattern=r"رسالة امتنان(?:\s+([\s\S]+))?$", command=("رسالة امتنان", plugin_category), info={"header": "رسالة تقدير وامتنان مؤثرة"})
async def oc_grat(e):
    m = await _who(e)
    await edit_or_reply(e, f"<b>🌟 رسالة امتنان إلى {m}</b>\n<blockquote>بعض الأشخاص وجودهم في حياتنا نعمة حقيقية، وأنت واحد منهم — دمت بخير وعافية دائماً 🤍✨</blockquote>\n" + RIGHTS_BOX, parse_mode="html")
