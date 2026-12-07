"""
777 RTHON — Couples & Married Suite (أوامر المتزوجين والعشاق)
Developer: @QQCQQC | Channel: @Source_R777
"""

from __future__ import annotations

import asyncio
import html
import random
from datetime import date

from telethon.errors import FloodWaitError, MessageNotModifiedError

from rthon import rthon_bot
from ..core.managers import edit_delete, edit_or_reply
from ..sql_helper.globals import addgvar, gvarstatus
from . import get_user_from_event

plugin_category = "المتزوجين"
DEV_ID = 5773122107
RIGHTS_BOX = "<blockquote>👨‍💻 @QQCQQC | 📢 @Source_R777</blockquote>"


def _bar(pct: int) -> str:
    filled = max(0, min(10, round(pct / 10)))
    return "█" * filled + "░" * (10 - filled)


async def _get_pair(event):
    me = await event.client.get_me()
    target = None
    if event.is_reply:
        rep = await event.get_reply_message()
        if rep:
            target = await rep.get_sender()
    else:
        arg = (event.pattern_match.group(1) if event.pattern_match and event.pattern_match.lastindex else "") or ""
        if arg.strip():
            try:
                target, _ = await get_user_from_event(event)
            except Exception:
                target = None
    if target is None:
        target = me
    me_name = html.escape((me.first_name or "حبيبي").strip())
    tg_name = html.escape((getattr(target, "first_name", None) or getattr(target, "username", None) or "شريك العمر").strip())
    me_m = f'<a href="tg://user?id={me.id}">{me_name}</a>'
    tg_m = f'<a href="tg://user?id={target.id}">{tg_name}</a>'
    return me, target, me_m, tg_m


async def _anim(event, frames: list[str], final_html: str, delay: float = 0.28) -> None:
    msg = await edit_or_reply(event, frames[0], parse_mode="html")
    for fr in frames[1:]:
        await asyncio.sleep(delay)
        try:
            await msg.edit(fr, parse_mode="html")
        except FloodWaitError as fwe:
            await asyncio.sleep(fwe.seconds)
            try:
                await msg.edit(fr, parse_mode="html")
            except Exception:
                pass
        except (MessageNotModifiedError, Exception):
            pass
    await asyncio.sleep(delay)
    try:
        await msg.edit(final_html, parse_mode="html")
    except Exception:
        pass


IRAQI_GHAZAL = [
    "يا بعد روحي وكل دنيتي، ضحكتك تسوى الكون كله وزيادة ❤️✨",
    "من شفتك عرفت إن الدنيا بعدها بخير، وإن القمر مو بس بالسماء 🌙🤍",
    "أحبك حب ما ينوصف بكلام، مثل حب العراقي لاستكان الچاي الصبح ❤️☕",
    "وجودك بحياتي نعمة أحمد الله عليها بكل نفس، الله لا يحرمني منك 💍🤍",
    "تدرين لو أختار من جديد؟ أختارك ألف مرة وبنفس الشغف وأكثر ❤️🔥",
    "عيونك وطن، وصوتك أمان، وقلبك أحلى مكان سكنت بيه 🏡❤️",
    "كل ما تزعلين الدنيا تظلم بعيني، اضحكي حتى تشرق الشمس من جديد ☀️💖",
    "أنتِ مو بس شريكة عمري، أنتِ راحتي وسندي وأجمل صدفة صارتلي 🌹💍",
    "بوجودك كل تعب اليوم يروح بثانية، يا أحلى وأغلى إنسان بقلبي 🤍✨",
    "لو يوزعون الجمال على العالم، نصه إلك والنص الثاني هم إلك 😍❤️",
]

COUPLE_APOLOGIES = [
    "آسف من كل قلبي إذا ضايقتك بدون قصد، زعلك غالي عليّ وما يهون 🤍🌹",
    "حقك عليّ يا أغلى الناس، الغلطة مني وأوعدك ما تتكرر، تعال نتصالح؟ 🥺❤️",
    "الدنيا ما تسوى نبقى زعلانين دقيقة وحدة، سامحني وخلينا نبدي صفحة جديدة 💐🤍",
    "أعتذرلك بحجم السماء، وجودك بقلبي أكبر من أي سوء تفاهم 💍❤️",
    "إذا رضاك بعزيمة عشاء أو حضن طويل، الاثنين جاهزين هسه بس لا تزعل 🥺🍽️❤️",
]

COUPLE_QUIZ = [
    "شنو أول شي لفت انتباهك بشريكك من أول يوم تعرفتوا بيه؟ 👀❤️",
    "إذا سافرتوا لأي دولة بالعالم باجر، وين تروحون؟ ✈️🌍",
    "منو بيكم يغار أكثر من الثاني بصراحة؟ 😏🔥",
    "شنو الأكلة اللي مستحيل يرفضها شريكك؟ 🍽️😋",
    "منو بيكم يصالح الثاني أسرع بعد أي زعل؟ 🥺🤍",
    "شنو أكثر صفة تحبها بشريكك، وشنو صفة وحدة ودك يغيرها؟ 💬💍",
    "لو ربحتم مليون دولار اليوم، شنو أول 3 شغلات تسووها سوا؟ 💰✨",
]

COUPLE_TITLES = [
    "👑 ملكة قلبي وتاج راسي",
    "💍 نصفي الثاني وأجمل قدري",
    "🌙 قمر لياليّ وراحتي",
    "🔥 نبض قلبي وسر سعادتي",
    "🤍 سندي وبيتي وأماني",
    "🌹 وردة عمري اللي ما تذبل",
]

MARRIAGE_DOWRIES = [
    "عزيمة مسكوف أسبوعياً + حضن يومي بدون تأخير 😂💍",
    "مليون بوسة + 500 استكان چاي مهيل + ممنوع الزعل أكثر من 5 دقائق ❤️☕",
    "سفرة لتركيا + مفاتيح القلب للأبد ✈️💖",
    "صندوق كاكاو فاخر + وفاء أبدي 100% 🍫💍",
    "وردة كل يوم جمعة + كلمة أحبك قبل النوم 🌹🌙",
]


@rthon_bot.rthon_cmd(pattern=r"عقد زواج(?:\s|$)([\s\S]*)", command=("عقد زواج", plugin_category))
async def marriage_contract_cmd(event):
    me, target, me_m, tg_m = await _get_pair(event)
    if target.id == me.id:
        return await edit_delete(event, "😂 ردّ على شريكك أو اكتب معرفه حتى نعقد القران!")
    contract_no = random.randint(10000, 99999)
    dowry = random.choice(MARRIAGE_DOWRIES)
    today_s = date.today().isoformat()
    frames = [
        "📜 جاري فتح سجل محكمة العشاق 777...",
        "💍 التحقق من موافقة الطرفين...",
        "✍️ توقيع الشهود وتوثيق المهر...",
        "🎉🎊 ألف مبروك! تم توثيق العقد رسمياً!",
    ]
    final_html = (
        f"<b>💍📜 عقد زواج رسمي — محكمة 777 RTHON</b>\n"
        "<blockquote>"
        f"• رقم العقد: <code>IQ-{contract_no}</code> | التاريخ: <code>{today_s}</code>\n"
        f"• الطرف الأول: {me_m}\n"
        f"• الطرف الثاني: {tg_m}\n"
        f"• المهر المتفق عليه: <b>{dowry}</b>\n"
        "• الحالة: <b>متزوجين رسمياً بالرفاه والبنين 🎉❤️</b>"
        "</blockquote>\n" + RIGHTS_BOX
    )
    await _anim(event, frames, final_html, delay=0.3)


@rthon_bot.rthon_cmd(pattern=r"طلاق(?:\s|$)([\s\S]*)", command=("طلاق", plugin_category))
async def divorce_cmd(event):
    me, target, me_m, tg_m = await _get_pair(event)
    if target.id == me.id:
        return await edit_delete(event, "❌ ردّ على الشخص أولاً.")
    if target.id == DEV_ID and me.id != DEV_ID:
        return await edit_or_reply(event, "**╮ ❐ لك دي . . ما يصير تطلق مطور السورس @QQCQQC 😂👑 ❏╰**")
    split = random.choice([
        "الشاي والقهوة للطرف الأول، والميمز والستيكرات للطرف الثاني 😂",
        "الحضانة المشتركة للكروب مع زيارة أسبوعية بالخاص ⚖️",
        "تعويض فوري بنفر كباب عراقي وفضّها سيرة 🍢😂",
    ])
    await edit_or_reply(
        event,
        "<b>💔📜 وثيقة طلاق إلكترونية ساخرة</b>\n"
        "<blockquote>"
        f"• الطرفان: {me_m} ✂️ {tg_m}\n"
        f"• تقسيم الممتلكات: <b>{split}</b>\n"
        "• ملاحظة القاضي: ارجعوا تصالحوا بعد 10 دقائق بلا دراما 😂⚖️"
        "</blockquote>\n" + RIGHTS_BOX,
        parse_mode="html",
    )


@rthon_bot.rthon_cmd(pattern=r"توافق الحب(?:\s|$)([\s\S]*)", command=("توافق الحب", plugin_category))
async def love_compat_cmd(event):
    _, target, me_m, tg_m = await _get_pair(event)
    seed_val = (event.sender_id or 1) + (target.id or 2)
    rng = random.Random(seed_val)
    romance = rng.randint(55, 100)
    trust = rng.randint(50, 100)
    jealousy = rng.randint(35, 100)
    fun = rng.randint(60, 100)
    overall = round((romance + trust + fun) / 3)
    verdict = (
        "ثنائي أسطوري ومكملين بعض 100% 💍🔥"
        if overall >= 85
        else ("علاقة حلوة بس تحتاج شوية اهتمام وطلعات 🌹✨" if overall >= 70 else "في شرارة قوية بس خففوا العناد 😂❤️")
    )
    await edit_or_reply(
        event,
        f"<b>❤️‍🔥 تقرير توافق العشاق</b>\n"
        "<blockquote>"
        f"• الثنائي: {me_m} 💞 {tg_m}\n"
        f"• التوافق العام: <code>{overall}%</code> {_bar(overall)}\n"
        f"• الرومانسية 🌹: <code>{romance}%</code> {_bar(romance)}\n"
        f"• الثقة والتفاهم 🤍: <code>{trust}%</code> {_bar(trust)}\n"
        f"• الغيرة 🔥: <code>{jealousy}%</code> {_bar(jealousy)}\n"
        f"• الكيمياء والضحك 😄: <code>{fun}%</code> {_bar(fun)}\n"
        f"• الخلاصة: <b>{verdict}</b>"
        "</blockquote>\n" + RIGHTS_BOX,
        parse_mode="html",
    )


@rthon_bot.rthon_cmd(pattern=r"نسبة الغيرة(?:\s|$)([\s\S]*)", command=("نسبة الغيرة", plugin_category))
async def jealousy_meter_cmd(event):
    _, _, _, tg_m = await _get_pair(event)
    pct = random.randint(40, 100)
    verdict = "🔥 غيرة نار وشرار، دير بالك تحجي ويا غيره 😂" if pct >= 80 else "❤️ غيرة حلوة ومتوازنة من حب واهتمام."
    frames = [
        f"🔥 جاري فحص جهاز الغيرة لـ {tg_m}...",
        "📡 قراءة نبضات القلب... <code>45%</code>",
        f"🚨 النتيجة النهائية: <code>{pct}%</code>",
    ]
    final_html = (
        f"<b>🔥 مقياس الغيرة لـ {tg_m}</b>\n"
        "<blockquote>"
        f"• مستوى الغيرة: <code>{pct}%</code> {_bar(pct)}\n"
        f"• التقييم: <b>{verdict}</b>"
        "</blockquote>\n" + RIGHTS_BOX
    )
    await _anim(event, frames, final_html, delay=0.25)


@rthon_bot.rthon_cmd(pattern=r"نسبة الوفاء(?:\s|$)([\s\S]*)", command=("نسبة الوفاء", plugin_category))
async def loyalty_meter_cmd(event):
    _, target, _, tg_m = await _get_pair(event)
    pct = 100 if target.id == DEV_ID else random.randint(60, 100)
    await edit_or_reply(
        event,
        f"<b>🤍 مقياس الوفاء والإخلاص</b>\n"
        "<blockquote>"
        f"• الشخص: {tg_m}\n"
        f"• نسبة الوفاء: <code>{pct}%</code> {_bar(pct)}\n"
        f"• الوصف: {'معدن ذهب أصلي ووفي للأبد 👑🤍' if pct >= 85 else 'وفي بس لا تختبر صبره هواية 😂🤍'}"
        "</blockquote>\n" + RIGHTS_BOX,
        parse_mode="html",
    )


@rthon_bot.rthon_cmd(pattern=r"(?:غزل عراقي|رسالة حب)(?:\s|$)([\s\S]*)", command=("غزل عراقي", plugin_category))
async def ghazal_cmd(event):
    _, target, _, tg_m = await _get_pair(event)
    prefix = f"إلى {tg_m} ❤️:\n" if event.is_reply else ""
    await edit_or_reply(
        event,
        f"<b>🌹 رسالة حب وغزل عراقي</b>\n<blockquote>{prefix}{random.choice(IRAQI_GHAZAL)}</blockquote>\n" + RIGHTS_BOX,
        parse_mode="html",
    )


@rthon_bot.rthon_cmd(pattern=r"اعتذار(?:\s|$)([\s\S]*)", command=("اعتذار", plugin_category))
async def apology_cmd(event):
    _, _, _, tg_m = await _get_pair(event)
    await edit_or_reply(
        event,
        f"<b>💐 بطاقة اعتذار ومصالحة</b>\n<blockquote>إلى {tg_m}:\n{random.choice(COUPLE_APOLOGIES)}</blockquote>\n" + RIGHTS_BOX,
        parse_mode="html",
    )


@rthon_bot.rthon_cmd(pattern=r"منو الغلطان(?:\s|$)([\s\S]*)", command=("منو الغلطان", plugin_category))
async def whos_wrong_cmd(event):
    me, target, me_m, tg_m = await _get_pair(event)
    if target.id == me.id:
        return await edit_delete(event, "❌ ردّ على شريكك حتى يحكم القاضي بينكم!")
    winner, loser = (me_m, tg_m) if random.random() < 0.5 else (tg_m, me_m)
    penalty = random.choice([
        "يعزم الثاني على عشاء فاخر اليوم 🍽️",
        "يكتب رسالة اعتذار حلوة مع 5 قلوب ❤️❤️❤️❤️❤️",
        "يسوّي چاي أو قهوة ويقدمها بابتسامة ☕😄",
        "يعطي حضن مصالحة فوري بدون نقاش 🫂❤️",
    ])
    await edit_or_reply(
        event,
        "<b>⚖️ حكم قاضي المتزوجين والعشاق</b>\n"
        "<blockquote>"
        f"• صاحب الحق اليوم: {winner} ✅\n"
        f"• الغلطان (لازم يراضي): {loser} 😅\n"
        f"• غرامة المصالحة: <b>{penalty}</b>"
        "</blockquote>\n" + RIGHTS_BOX,
        parse_mode="html",
    )


@rthon_bot.rthon_cmd(pattern=r"(?:ذكرى زواج|موعدنا)(?:\s+(\d{4}[-/]\d{1,2}[-/]\d{1,2}))?$", command=("ذكرى زواج", plugin_category))
async def anniversary_cmd(event):
    raw_date = (event.pattern_match.group(1) or "").strip()
    if raw_date:
        try:
            parts = [int(x) for x in raw_date.replace("/", "-").split("-")]
            d_obj = date(parts[0], parts[1], parts[2])
            addgvar("COUPLE_ANNIVERSARY", d_obj.isoformat())
        except Exception:
            return await edit_delete(event, "❌ صيغة التاريخ غير صحيحة. مثال: `.ذكرى زواج 2024-06-15`")
    saved = gvarstatus("COUPLE_ANNIVERSARY")
    if not saved:
        return await edit_delete(event, "💍 احفظ تاريخكم أولاً بالأمر:\n`.ذكرى زواج 2024-06-15`")
    d_obj = date.fromisoformat(saved)
    today = date.today()
    days_together = (today - d_obj).days
    years = max(0, days_together // 365)
    rem_months = max(0, (days_together % 365) // 30)
    next_anniv = date(today.year, d_obj.month, min(d_obj.day, 28 if d_obj.month == 2 else d_obj.day))
    if next_anniv < today:
        next_anniv = date(today.year + 1, d_obj.month, min(d_obj.day, 28 if d_obj.month == 2 else d_obj.day))
    days_left = (next_anniv - today).days
    await edit_or_reply(
        event,
        "<b>💍📅 عدّاد ذكراكم السعيدة</b>\n"
        "<blockquote>"
        f"• تاريخ البداية: <code>{saved}</code>\n"
        f"• معاً منذ: <code>{days_together:,}</code> يوم ({years} سنة و {rem_months} شهر) ❤️\n"
        f"• المتبقي للذكرى القادمة: <code>{days_left}</code> يوم 🎉"
        "</blockquote>\n" + RIGHTS_BOX,
        parse_mode="html",
    )


@rthon_bot.rthon_cmd(pattern=r"اختبار العشاق$", command=("اختبار العشاق", plugin_category))
async def couple_quiz_cmd(event):
    await edit_or_reply(
        event,
        f"<b>💞 سؤال اختبار العشاق والمتزوجين</b>\n<blockquote>• {random.choice(COUPLE_QUIZ)}</blockquote>\n" + RIGHTS_BOX,
        parse_mode="html",
    )


@rthon_bot.rthon_cmd(pattern=r"قلب نابض(?:\s|$)([\s\S]*)", command=("قلب نابض", plugin_category))
async def beating_heart_cmd(event):
    _, _, _, tg_m = await _get_pair(event)
    frames = ["❤️", "💖", "💓", "💗", "💞", "❤️‍🔥", "💓💗💖", f"❤️‍🔥 قلبي ينبض بحبك يا {tg_m} ❤️‍🔥"]
    final_html = f"<b>❤️‍🔥 نبض القلب</b>\n<blockquote>كل دقة قلب تقول اسمك يا {tg_m} 💓✨</blockquote>\n" + RIGHTS_BOX
    await _anim(event, frames, final_html, delay=0.22)


@rthon_bot.rthon_cmd(pattern=r"هدية حبيبي(?:\s|$)([\s\S]*)", command=("هدية حبيبي", plugin_category))
async def lover_gift_cmd(event):
    _, _, _, tg_m = await _get_pair(event)
    gift = random.choice(["باقة 100 وردة حمراء 💐🌹", "خاتم ألماس فاخر 💍✨", "عطر فرنسي فخم 🧴💖", "سفرة رومانسية لباريس ✈️🗼", "صندوق شوكولاتة ورسالة حب 🍫💌"])
    frames = ["🎁", "🎁✨", "🎀🎁✨", "🎊🎉💥"]
    final_html = f"<b>🎁✨ هدية خاصة لـ {tg_m}</b>\n<blockquote>الهدية التي طلعتلك: <b>{gift}</b> ❤️🎉</blockquote>\n" + RIGHTS_BOX
    await _anim(event, frames, final_html, delay=0.24)


@rthon_bot.rthon_cmd(pattern=r"لقب حبيبي(?:\s|$)([\s\S]*)", command=("لقب حبيبي", plugin_category))
async def lover_title_cmd(event):
    _, _, _, tg_m = await _get_pair(event)
    await edit_or_reply(
        event,
        f"<b>👑 وسام الحب الخاص</b>\n<blockquote>تم منح {tg_m} لقب: <b>{random.choice(COUPLE_TITLES)}</b></blockquote>\n" + RIGHTS_BOX,
        parse_mode="html",
    )
