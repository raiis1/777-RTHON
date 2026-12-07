# 777 RTHON — @Source_R777 | Dev: @QQCQQC
"""
777 RTHON — Iraqi Drama, Nakad (.نكد), Burn/Roast (.حرق) & Pranks (تسليه10)
"""

from __future__ import annotations

import asyncio
import html
import random

from telethon.errors import FloodWaitError, MessageNotModifiedError

from rthon import rthon_bot
from ..core.managers import edit_or_reply
from . import get_user_from_event

plugin_category = "الترفيه"
DEV_ID = 5773122107
RIGHTS_BOX = "<blockquote>👨‍💻 @QQCQQC | 📢 @Source_R777</blockquote>"


def _bar(pct: int, fill_ch: str = "█", empty_ch: str = "░") -> str:
    n = max(0, min(10, round(pct / 10)))
    return fill_ch * n + empty_ch * (10 - n)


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


async def _play(event, frames: list[str], final_html: str, delay: float = 0.36) -> None:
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


_NAKAD_REASONS = [
    "محد سأل عليه من الصبح وكلهم ناسينه! 😭💔",
    "الچاي برد قبل ما يشربه، الدنيا كلها ضده اليوم! 😭☕",
    "الشحن وصل 12% والنت ثكيل، شلون يكمل يومه؟ 😱📶",
    "حلم بيكم متعاركين وياه وكعد زعلان ومنكد من الفجر! 😭🎭",
    "الجو حار والمود ضارب 1000%، اليوم رسمياً يوم نكد! 😩🔥",
    "مشتهي كاكاو وآيس كوفي ومحد جابله، حقه ينكد! 😭🍫",
]

_NAKAD_FIXES = [
    "الحل الفوري: استكان چاي مهيل + لفة كباب + طبطبة وكلام حلو ☕🍢🤍",
    "تم إرسال فريق الطوارئ بـ كاكاو وورد حتى يروح الزعل فوراً 🍫💐✨",
    "تحذير للكروب: الكل يتعامل بلطف ودلال اليوم حتى لا ترجع نوبة اللطم 😂⚠️",
    "الأداء الدرامي يستحق جائزة الأوسكار بجدارة — صفقوله حتى يضحك 🏆👏😂",
]

_BURN_LINES = [
    "لو الذكاء يتوزع بالبطاقة التموينية، چان حصتك انقطعت من سنة 2003 😂🔥",
    "حضورك بالكروب مثل تحديث الويندوز — يجي فجأة ويعلّك الجهاز وما أحد يدري ليش 😂💻🔥",
    "شكلك من النوع اللي يكتب بالبحث (جوجل) داخل جوجل حتى يتأكد إنه شغال 😂🔥",
    "ثقتك بنفسك حلوة والله، لو عندي ربعها چان دخلت كأس العالم حارس مرمى 😂⚽🔥",
    "أنت نادر جداً بالكروب... بصراحة نادر ما تحجي سالفة بدون ما تنساهة بنصها 😂🔥",
    "من تشوف رسالتك الكروب كله يسوي نفسه ما شاف حتى لا تتطور السالفة 😂📱🔥",
    "جبهتك اليوم تحتاج إطفاء بغداد والدفاع المدني كله حتى تطفي 🚒🔥😂",
]

_SULK_SOLUTIONS = [
    "عزيمة فورية على عشاء فاخر بدون نقاش 🍽️✨",
    "آيس كوفي + شوكولاتة + رسالة اعتذار لطيفة 🧋🍫💌",
    "حضن مصالحة + ضحكة حلوة تنسيكم كل شي 🫂❤️",
    "كلاص چاي مهيل وكعدة رايقة بعيد عن الهوسة ☕🌸",
]


@rthon_bot.rthon_cmd(pattern=r"نكد(?:\s|$)([\s\S]*)", command=("نكد", plugin_category))
async def nakad_pro_cmd(event):
    _, m_html, is_dev = await _resolve_target(event)
    if is_dev:
        return await edit_or_reply(event, "**╮ ❐ لك دي . . مطور السورس @QQCQQC دايماً رايق وما ينكد 😌👑 ❏╰**")

    cry_pct = random.randint(80, 100)
    scream_pct = random.randint(82, 100)
    latam_cnt = random.randint(25, 99)
    reason = random.choice(_NAKAD_REASONS)
    fix = random.choice(_NAKAD_FIXES)

    frames = [
        f"😒💔 <b>إنذار نكد عاجل...</b>\n<blockquote>{m_html} زعل وقلب وجهه ودخل جو النكد الرسمي!</blockquote>",
        "🥺💧 <b>المرحلة الأولى — البجي والدموع:</b>\n<blockquote>إهيء إهيء إهيء 😭😭😭💧 ما أحد يحبني!</blockquote>",
        "😭😭🌊 <b>فيضان دموع خطير!</b>\n<blockquote>واااااااع واااااااع 😭💧💧💧🌊\nالكروب غرك بالدموع جيبوا قارب بسرعة! 🚣‍♂️</blockquote>",
        "😱📢💥 <b>المرحلة الثانية — انفجار الصراخ:</b>\n<blockquote>آآآآآآآآآآآآه ليييييش هيج لييييش! 🗣️🔊💥\nالشبابيك تكسرت والسماعات احتركت!</blockquote>",
        "🤦‍♂️💥 <b>المرحلة الثالثة — اللطم الدرامي الأسطوري:</b>\n<blockquote>طاخ 👋😖 طوخ 👋😭 يا بوووووي يا ويليييي 💥</blockquote>",
        "😵‍💫💨 <b>انكطع النفس من البجي واللطم...</b>\n<blockquote>جيبوا ماي بارد وكاكاو وورد حتى يهدأ الزعلان! ☕🍫💐</blockquote>",
    ]
    final_html = (
        f"<b>😭📢💥 تقرير نوبة النكد الاحترافي — {m_html}</b>\n"
        "<blockquote>"
        f"🎭 <b>سبب الزعل:</b> {reason}\n\n"
        f"😭 <b>مستوى البجي:</b> <code>{cry_pct}%</code>\n{_bar(cry_pct, '💧', '🤍')}\n"
        f"📢 <b>قوة الصراخ:</b> <code>{scream_pct}%</code>\n{_bar(scream_pct, '🔥', '🤍')}\n"
        f"🤦‍♂️ <b>سرعة اللطم:</b> <code>{latam_cnt} لطمة/دقيقة</code> 💥\n\n"
        f"✨ <b>العلاج:</b> <i>{fix}</i>"
        "</blockquote>\n" + RIGHTS_BOX
    )
    await _play(event, frames, final_html, delay=0.42)


@rthon_bot.rthon_cmd(pattern=r"حرق(?:\s|$)([\s\S]*)", command=("حرق", plugin_category))
async def burn_fun_cmd(event):
    _, m_html, is_dev = await _resolve_target(event)
    if is_dev:
        return await edit_or_reply(event, "**╮ ❐ لك دي . . مطور السورس @QQCQQC ضد الحرق والقصف 👑🛡️ ❏╰**")

    temp = random.randint(450, 999)
    dmg = random.randint(85, 100)
    roast = random.choice(_BURN_LINES)

    frames = [
        f"🔥 <b>جاري تسخين قاذفة الحرق على {m_html}...</b>",
        "⛽🔥 ضخ البنزين الترفيهي... <code>40%</code>",
        "🧨🔥🔥🔥 إطلاق شرارة الحرق القصوى... <code>85%</code>",
        f"💥🔥🔥🔥 <b>بوووووم! تم حرق الجبهة بنجاح!</b>\n🚒 الدفاع المدني بالطريق لـ {m_html}!",
    ]
    final_html = (
        f"<b>🔥💥 تقرير الحرق الترفيهي — {m_html}</b>\n"
        "<blockquote>"
        f"🎯 <b>القصفة النارية:</b> {roast}\n\n"
        f"🌡️ <b>حرارة الحرق:</b> <code>{temp}°C</code> 🔥\n"
        f"💥 <b>ضرر الجبهة:</b> <code>{dmg}%</code> {_bar(dmg, '🔥', '░')}\n"
        "🚒 <b>الحالة:</b> يحتاج ثلج ومطفأة حريق فوراً 😂🧊"
        "</blockquote>\n" + RIGHTS_BOX
    )
    await _play(event, frames, final_html, delay=0.36)


@rthon_bot.rthon_cmd(pattern=r"زعلان(?:\s|$)([\s\S]*)", command=("زعلان", plugin_category))
async def sulk_meter_cmd(event):
    _, m_html, _ = await _resolve_target(event)
    pct = random.randint(45, 100)
    await edit_or_reply(
        event,
        f"<b>🥺💔 فحص حالة الزعل — {m_html}</b>\n"
        "<blockquote>"
        f"• نسبة الزعل: <code>{pct}%</code> {_bar(pct)}\n"
        f"• التشخيص: <b>{'زعل ثقيل ويحتاج ترضية فورية 🥺' if pct >= 75 else 'زعل خفيف ويضحك بكلمة حلوة 😊'}</b>\n"
        f"• وصفة الترضية: <b>{random.choice(_SULK_SOLUTIONS)}</b>"
        "</blockquote>\n" + RIGHTS_BOX,
        parse_mode="html",
    )


@rthon_bot.rthon_cmd(pattern=r"مصالحة(?:\s|$)([\s\S]*)", command=("مصالحة", plugin_category))
async def reconcile_cmd(event):
    _, m_html, _ = await _resolve_target(event)
    frames = ["💐 جاري تجهيز باقة المصالحة...", "🍫☕ إضافة كاكاو وچاي مهيل...", f"🤍✨ تم إرسال رسالة الصلح إلى {m_html}!"]
    final_html = (
        f"<b>💐🤍 بطاقة مصالحة وترضية — {m_html}</b>\n"
        "<blockquote>يا أغلى الناس لا تزعل، الدنيا ما تسوى نبقى متضايقين دقيقة وحدة — حقك عليّ وهاي أحلى وردة وكاكاو 🌹🍫🤍</blockquote>\n"
        + RIGHTS_BOX
    )
    await _play(event, frames, final_html, delay=0.32)


@rthon_bot.rthon_cmd(pattern=r"طبطبة(?:\s|$)([\s\S]*)", command=("طبطبة", plugin_category))
async def pat_comfort_cmd(event):
    _, m_html, _ = await _resolve_target(event)
    frames = ["🤍", "🫂🤍", "✨🫂🤍✨", f"🤍🌸 كلشي يصير بخير يا {m_html}"]
    final_html = (
        f"<b>🫂🤍 طبطبة ومواساة لطيفة</b>\n"
        f"<blockquote>لا تشيل هم يا {m_html}، باجر أحلى والضيجة تروح وتبقى الضحكة — الله يجبر خاطرك ويسعدك 🌸✨</blockquote>\n"
        + RIGHTS_BOX
    )
    await _play(event, frames, final_html, delay=0.28)


@rthon_bot.rthon_cmd(pattern=r"قصف_ناري(?:\s|$)([\s\S]*)", command=("قصف_ناري", plugin_category))
async def fire_roast_cmd(event):
    _, m_html, is_dev = await _resolve_target(event)
    if is_dev:
        return await edit_or_reply(event, "**╮ ❐ لك دي . . جبهة مطور السورس @QQCQQC فولاذية 👑🛡️ ❏╰**")
    await edit_or_reply(
        event,
        f"<b>🎯🔥 قصف ناري مباشر على {m_html}</b>\n<blockquote>{random.choice(_BURN_LINES)}</blockquote>\n" + RIGHTS_BOX,
        parse_mode="html",
    )


@rthon_bot.rthon_cmd(pattern=r"فشلة(?:\s|$)([\s\S]*)", command=("فشلة", plugin_category))
async def fail_meter_cmd(event):
    _, m_html, is_dev = await _resolve_target(event)
    if is_dev:
        return await edit_or_reply(event, "**╮ ❐ لك دي . . مطور السورس @QQCQQC كله هيبة 👑 ❏╰**")
    pct = random.randint(50, 100)
    await edit_or_reply(
        event,
        f"<b>😳💥 مقياس الفشلة — {m_html}</b>\n"
        "<blockquote>"
        f"• حجم الفشلة: <code>{pct}%</code> {_bar(pct)}\n"
        "• النصيحة: <b>غيّر اسمك واطلع من الكروب 5 دقائق حتى ينسون 😂🏃‍♂️</b>"
        "</blockquote>\n" + RIGHTS_BOX,
        parse_mode="html",
    )


@rthon_bot.rthon_cmd(pattern=r"انفجار_ضحك(?:\s|$)([\s\S]*)", command=("انفجار_ضحك", plugin_category))
async def laugh_boom_cmd(event):
    _, m_html, _ = await _resolve_target(event)
    frames = ["😂", "😂😂😂", "🤣😂🤣😂🤣", "💀😂😂 متتتتت ضحك ما أقدر أتنفس!", "🚑😂 الإسعاف وصلت من كثر الضحك!"]
    final_html = f"<b>🤣💥 انفجار ضحك هستيري — {m_html}</b>\n<blockquote>ههههههههههههههههههه والله سالفة تموّت ضحك 😂🤣💀🔥</blockquote>\n" + RIGHTS_BOX
    await _play(event, frames, final_html, delay=0.25)


@rthon_bot.rthon_cmd(pattern=r"خيانة_النت$", command=("خيانة_النت", plugin_category))
async def bad_net_cmd(event):
    frames = [
        "📶 جاري فتح الببجي والبنغ 40ms... 😎",
        "⚠️ لحظة... البنغ صار <code>320ms</code> 🤨",
        "🔴 البنغ انفجر إلى <code>968ms</code>! واللاعب يمشي بالحايط! 😱",
        "💀❌ <b>تمت الخيانة العظمى من النت العراقي!</b> الراوتر طفى الضوة الأخضر 😂📡",
    ]
    final_html = "<b>📶💀 دراما خيانة النت العراقي</b>\n<blockquote>كل ما توصل لآخر واحد بالزون، الراوتر يقرر ياخذ استراحة محارب 😂📡⚡</blockquote>\n" + RIGHTS_BOX
    await _play(event, frames, final_html, delay=0.45)


@rthon_bot.rthon_cmd(pattern=r"كهرباء$", command=("كهرباء", plugin_category))
async def elec_iraq_cmd(event):
    frames = [
        "❄️ السبلت بارد والجو ثلج 18°C... 😌",
        "⚡ طكككك!! <b>طفت الوطنية!!</b> 😱🌑",
        "🥵 دقيقة... دقيقتين... أبو المولدة بعده نايم! 🔥",
        "🔌💡 <b>أخيييراً حولت المولدة!</b> بس على 4 أمبير والسبلت ما يشتغل 😂⚡",
    ]
    final_html = "<b>⚡🥵 مسرحية الكهرباء والمولدة العراقية</b>\n<blockquote>الوطنية راحت، والمولدة حولت، والسبلت ظل يباوع علينا بحسرة 😂🔌❄️</blockquote>\n" + RIGHTS_BOX
    await _play(event, frames, final_html, delay=0.45)


@rthon_bot.rthon_cmd(pattern=r"دبكة$", command=("دبكة", plugin_category))
async def dabka_cmd(event):
    frames = [
        "🥁🔥 الطبل دكّ بالكروب!",
        "🕺💃🕺 يلااااا الكل يكوم للدبكة!",
        "💃🕺💃🕺🔥 هوبااااا طكّ الرگبة والچتف!",
        "🥁🔥🕺💃🕺💃🔥 الكروب كله يهتز!",
    ]
    final_html = "<b>🥁🔥 حفلة دبكة 777 مشتعلة!</b>\n<blockquote>عاشت الأيادي والكل فرحان بالكروب 🕺💃🎶🔥</blockquote>\n" + RIGHTS_BOX
    await _play(event, frames, final_html, delay=0.32)


@rthon_bot.rthon_cmd(pattern=r"چوبي$", command=("چوبي", plugin_category))
async def chobi_cmd(event):
    frames = [
        "🥁🎶 استعدوا... بدأت حلقة الچوبي العراقي!",
        "🕺➡️🕺➡️🕺 هلا بالنشامى!",
        "🕺🔥🕺🔥🕺 لفة يمين... لفة يسار!",
        "🇮🇶🥁🔥 <b>أقوى چوبي عراقي أصيل بالكروب!</b>",
    ]
    final_html = "<b>🇮🇶🥁 حلقة چوبي عراقي أصيل</b>\n<blockquote>عاشوا الربع والديوان منور بحضوركم 🕺🔥🎶✨</blockquote>\n" + RIGHTS_BOX
    await _play(event, frames, final_html, delay=0.32)


@rthon_bot.rthon_cmd(pattern=r"هلهولة(?:\s|$)([\s\S]*)", command=("هلهولة", plugin_category))
async def ululation_cmd(event):
    _, m_html, _ = await _resolve_target(event)
    frames = ["🎊", "🎉 كلللللللوش!", "🎊🎉 كلللللللللللوشششش! 🔥👏", f"🎉👑 ألف مبروك لـ {m_html}!"]
    final_html = f"<b>🎊🎉 هلهولة عراقية فخمة — {m_html}</b>\n<blockquote>كللللللللوششش! ألف مبروك ويا رب دايماً الفرحة والأخبار الحلوة 🇮🇶✨👏</blockquote>\n" + RIGHTS_BOX
    await _play(event, frames, final_html, delay=0.28)


@rthon_bot.rthon_cmd(pattern=r"بخت(?:\s|$)([\s\S]*)", command=("بخت", plugin_category))
async def bakht_cmd(event):
    _, m_html, _ = await _resolve_target(event)
    pct = random.randint(20, 100)
    msg = "بختك ذهب صافي وما ينخاف عليك 👑✨" if pct >= 80 else ("بختك نص ونص، يحتاج شوية حرمل 😂🌿" if pct >= 50 else "بختك نايم بالزاوية، اكعده باستكان چاي 😂☕")
    await edit_or_reply(
        event,
        f"<b>🍀 قياس البخت العراقي — {m_html}</b>\n"
        "<blockquote>"
        f"• نسبة البخت: <code>{pct}%</code> {_bar(pct)}\n"
        f"• القراءة: <b>{msg}</b>"
        "</blockquote>\n" + RIGHTS_BOX,
        parse_mode="html",
    )


@rthon_bot.rthon_cmd(pattern=r"عين_حاسد(?:\s|$)([\s\S]*)", command=("عين_حاسد", plugin_category))
async def evil_eye_cmd(event):
    _, m_html, _ = await _resolve_target(event)
    frames = [f"🧿 جاري فحص العيون الحاسدة حول {m_html}...", "👁️‍🗨️🔍 تم رصد 3 عيون ليزر بالكروب!", "🧿✨ تم تفعيل الدرع الأزرق وطرد الحسد!"]
    final_html = f"<b>🧿✨ تحصين ضد العين الحاسدة — {m_html}</b>\n<blockquote>ما شاء الله تبارك الله، الله يحفظ {m_html} من كل عين حاسدة 🧿🤍✨</blockquote>\n" + RIGHTS_BOX
    await _play(event, frames, final_html, delay=0.32)


@rthon_bot.rthon_cmd(pattern=r"حرمل(?:\s|$)([\s\S]*)", command=("حرمل", plugin_category))
async def harmal_cmd(event):
    _, m_html, _ = await _resolve_target(event)
    frames = ["🔥 جاري تجهيز الفحم والحرمل...", "🌿💨 طكّ طكّ طكّ... الدخان ترس الكروب!", f"🧿🌿 تم تبخير {m_html} والكروب كله بالحرمل!"]
    final_html = f"<b>🌿💨 تبخير بالحرمل العراقي — {m_html}</b>\n<blockquote>طكّت الحرملة وراحت العين والضيجة — الله يبعد الشر عن {m_html} 🧿🤍✨</blockquote>\n" + RIGHTS_BOX
    await _play(event, frames, final_html, delay=0.32)


@rthon_bot.rthon_cmd(pattern=r"بلوك_وهمي(?:\s|$)([\s\S]*)", command=("بلوك_وهمي", plugin_category))
async def fake_block_cmd(event):
    _, m_html, is_dev = await _resolve_target(event)
    if is_dev:
        return await edit_or_reply(event, "**╮ ❐ لك دي . . ما تكدر تسوي بلوك لمطور السورس @QQCQQC 👑 ❏╰**")
    frames = [f"🚫 جاري إضافة {m_html} إلى قائمة الحظر...", "⏳ مسح المحادثة المشتركة... <code>60%</code>", "🔒 تم الحظر النهائي... لحظة!", "😂🎉 مقلب! لا تخاف ماكو بلوك، أنت غالي علينا 🤍"]
    final_html = f"<b>😂🚫 مقلب البلوك الوهمي — {m_html}</b>\n<blockquote>ها وكف كلبك لو بعدك؟ 😂🎭 هذا مجرد مقلب من سورس 777!</blockquote>\n" + RIGHTS_BOX
    await _play(event, frames, final_html, delay=0.45)


@rthon_bot.rthon_cmd(pattern=r"طرد_وهمي(?:\s|$)([\s\S]*)", command=("طرد_وهمي", plugin_category))
async def fake_kick_cmd(event):
    _, m_html, is_dev = await _resolve_target(event)
    if is_dev:
        return await edit_or_reply(event, "**╮ ❐ لك دي . . مطور السورس @QQCQQC ما ينطرد 👑 ❏╰**")
    frames = [f"⚖️ جاري استدعاء مشرفي الكروب لطرد {m_html}...", "👢 تجهيز الرفسة الجوية... <code>75%</code>", "✈️ تم الطرد بنجاح... لحظة!", "😂✨ مقلب! ارجع اكعد بمكانك، الكروب ما يحلى بلاك 🤍"]
    final_html = f"<b>😂👢 مقلب الطرد الوهمي — {m_html}</b>\n<blockquote>طمّن قلبك يا {m_html} مجرد مزحة، أنت من أهل الدار 😂🤍</blockquote>\n" + RIGHTS_BOX
    await _play(event, frames, final_html, delay=0.45)


MENU_HTML = '<b>777 RTHON  COMMAND CENTER</b>\n🟢 ONLINE     PREMIUM COMMANDS\n<b>〔.تسليه10〕 النكد والحرق والدراما العراقية (10) 🔥😭</b>\n<i>اضغط على الأمر لنسخه · الشرح لا يُنسخ</i>\n<blockquote expandable><code>.نكد</code> + بالرد/نص — حفلة النكد الاحترافية للزعلان (بجي وصراخ ولطم)\n<code>.حرق</code> + بالرد/نص — أمر الحرق الناري وقصف الجبهة للتسلية\n<code>.زعلان</code> + بالرد/نص — فحص مستوى الزعل وكيفية الترضية\n<code>.مصالحة</code> + بالرد/نص — مشهد ورسالة مصالحة فورية للزعلان\n<code>.طبطبة</code> + بالرد/نص — طبطبة ومواساة لطيفة تعدّل المزاج\n<code>.قصف_ناري</code> + بالرد/نص — قصف جبهة عراقي ناري مضحك\n<code>.فشلة</code> + بالرد/نص — مقياس ومشهد الفشلة المضحك\n<code>.انفجار_ضحك</code> + بالرد/نص — أنيميشن ضحك هستيري يهز الكروب\n<code>.خيانة_النت</code> — دراما ضعف النت وارتفاع البنغ بالعراق\n<code>.كهرباء</code> — دراما طفية الكهرباء والمولدة العراقية\n<code>.دبكة</code> — حفلة دبكة عراقية مشتعلة بالكروب\n<code>.چوبي</code> — حلقة چوبي عراقي حماسية\n<code>.هلهولة</code> + بالرد/نص — هلهولة عراقية للفرح والنجاح\n<code>.بخت</code> + بالرد/نص — فحص البخت والحظ العراقي\n<code>.عين_حاسد</code> + بالرد/نص — طرد العين الحاسدة عن العضو\n<code>.حرمل</code> + بالرد/نص — تبخير الكروب والعضو بالحرمل العراقي\n<code>.بلوك_وهمي</code> + بالرد/نص — مقلب حظر وهمي مضحك\n<code>.طرد_وهمي</code> + بالرد/نص — مقلب طرد وهمي من المجموعة</blockquote>\n<blockquote>👨\u200d💻 @QQCQQC | 📢 @Source_R777</blockquote>'


@rthon_bot.rthon_cmd(pattern=r"تسليه10$")
async def _taslia10_menu_cmd(rthon_ev):
    await edit_or_reply(rthon_ev, MENU_HTML, parse_mode="html")
