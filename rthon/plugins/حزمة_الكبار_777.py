"""
777 RTHON — Adults Only (+18) Bold Games, Late-Night Couple Dares & Spicy Banter
Developer: @QQCQQC | Channel: @Source_R777
"""

from __future__ import annotations

import asyncio
import html
import random

from telethon.errors import FloodWaitError, MessageNotModifiedError

from rthon import rthon_bot
from ..core.managers import edit_delete, edit_or_reply
from ..sql_helper.globals import addgvar, delgvar, gvarstatus
from . import get_user_from_event

plugin_category = "الكبار"
DEV_ID = 5773122107
RIGHTS_BOX = "<blockquote>🔞 للكبار فقط (+18) | 👨‍💻 @QQCQQC | 📢 @Source_R777</blockquote>"


def _bar(pct: int) -> str:
    filled = max(0, min(10, round(pct / 10)))
    return "█" * filled + "░" * (10 - filled)


def _is_locked(chat_id: int) -> bool:
    return gvarstatus(f"ADULT_LOCK_{chat_id}") == "1"


async def _resolve_target(event):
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
    name = html.escape((getattr(target, "first_name", None) or getattr(target, "username", None) or "اللاعب").strip())
    m_html = f'<a href="tg://user?id={target.id}">{name}</a>'
    is_dev = (target.id == DEV_ID and me.id != DEV_ID)
    return target, m_html, is_dev


async def _anim(event, frames: list[str], final_html: str, delay: float = 0.24) -> None:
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


ADULT_TRUTHS = [
    "شنو أكثر شي جريء فكرت تسويه ويا شريكك بس استحيت تطلبه؟ 🔥",
    "بصراحة، كم مرة كذبت بخصوص مشاعرك حتى ترضي شخص ثاني؟ 😏",
    "شنو أكثر صفة جسدية أو صوتية تجذبك بالطرف المقابل فوراً؟ 🌶️",
    "هل سبق وعشت علاقة سرية ما أحد من أهلك أو أصدقائك يدري بيها؟ 🤫",
    "شنو أجرأ رسالة وصلتك بالخاص بنص الليل وبعدك متذكرها؟ 📱🔥",
    "تفضل الرومانسية الهادئة على ضوء الشموع لو الجرأة والمغامرة المجنونة؟ 🕯️⚡",
    "منو الشخص اللي إذا دزلك (تعال هسه) ما تفكر مرتين وتروح؟ 😏",
    "شنو نقطة ضعفك اللي تخليك تذوب وما تكدر ترفض بعدها أي طلب؟ 💋",
    "هل سبق وندمت على بوسة أو لحظة تهور؟ واحچي السبب بدون لف ودوران! 🔥",
    "تقييمك لنفسك بالرومانسية والجرأة من 10 بكل صراحة؟ 🌶️",
    "شنو أكثر حركة تخليك تغار وتفقد أعصابك بلحظة؟ 😡🔥",
    "لو تنحبس بغرفة وحدة لمدة 24 ساعة ويا شخص واحد، منو تختار وشنو أول شي تسويه؟ 🔒😏",
]

ADULT_DARES = [
    "دز فويس مدته 10 ثواني بصوت ناعم وهامس وكول عبارة غزل جريئة للشخص اللي قبلك 🎙️🔥",
    "اكتب اعتراف جريء ما كايله لأحد من قبل وخليه بالشات لمدة 3 دقائق بدون حذف ⏳🌶️",
    "منشن أكثر شخص يعجبك أسلوبه بالكروب وكوله: اليوم سهران وياك بالخاص 😏📱",
    "غيّر البايو مالتك لمدة 15 دقيقة إلى: (الليل طويل والجرأة واصلة 100% 🔥🔞)",
    "أرسل 3 إيموجيات تصف مزاجك السري هسه بدون أي شرح 😈💋🔥",
    "اوصف شريك أحلامك بـ 3 كلمات جريئة فقط بدون مجاملة 🌶️",
    "اطلب من الطرف المقابل طلب جريء واحد لازم ينفذه خلال دقيقتين ⏱️🔥",
    "اكتب رسالة غزل نارية للطرف الثاني وكأنكم وحدكم بالخاص 💋💌",
]

ADULT_WYR = [
    "لو خيروك: ليلة رومانسية فخمة بفندق 5 نجوم 🏨🔥 أم سهرة مجنونة على شاطئ البحر بنص الليل 🌊🌙؟",
    "لو خيروك: شريك غيور جداً وما يخليك تتنفس 🔥 أم شريك بارد وما يغار أبداً ❄️؟",
    "لو خيروك: تقرأ كل رسائل شريكك السرية 📱 أم يقرأ هو كل أفكارك لمدة ساعة 🧠😳؟",
    "لو خيروك: حب مجنون مليان شغف ومشاكل ⚡❤️ أم علاقة هادئة ومضمونة بس روتينية 🕊️؟",
    "لو خيروك: تنكشف أجرأ محادثة بتلفونك قدام الكل 😳 أم تعترف بأكبر سر بقلبك الآن 🤫؟",
    "لو خيروك: بوسة مفاجئة قدام الناس 💋 أم اعتراف جريء بالخاص الساعة 3 الفجر 🌙🔥؟",
]

ADULT_JOKES = [
    "واحد تزوج جديدة، بأول ليلة كاللها: شتحبين أناديك؟ كالتله: ناديني يا غزالتي! ثاني يوم من شافها بدون مكياج كاللها: كومي يا أبو صابر نسوي ريوك 😂🔥",
    "واحد سأل صاحبه المتزوج: شلون الحياة الزوجية؟ كاله: أول شهر أنت تحجي وهي تسمع، ثاني شهر هي تحجي وأنت تسمع، ثالث شهر اثنينكم تحجون والجيران يسمعون 😂🔞",
    "واحد بخيل تزوج، بشهر العسل سافر وحده! سألوه ليش ما أخذت مرتك؟ كالهم: هي شافت الصور بالتلفون وكالت كلش حلوة 😂💸",
    "متزوج كال لزوجته: تدرين أنتِ مثل الفلوس؟ فرحت وكالتله: ليش حبيبي غالية؟ كاللها: لا، بس تروحين بسرعة وتجيبين وجع راس 😂🔥",
    "واحد راح للدكتور النفسي كاله: دكتور كل ما أنام أحلم بزوجتي تطاردني! الدكتور كاله: سهلة، لا تنام 😂🛏️",
    "واحد سأل خطيبته: تحبين المفاجآت؟ كالتله: إي أموت عليها! كاللها: زين أنا مفلس وما عندي لا بيت ولا سيارة 😂💔",
    "وحدة كالت لزوجها: حبيبي شنو أحلى شي بيه، وجهي لو جسمي؟ باوعلها وكال: أحلى شي بيج خيالج الواسع 😂🔥",
    "اثنين متزوجين متعاركين، كتبلهة بورقة: كعديني الساعة 6 الصبح عندي شغل. كعد الساعة 9 لكه يم راسه ورقة مكتوب بيها: كوم صارت الساعة 6 😂⏰",
]

MARRIED_CHALLENGES = [
    "🔥 تحدي المتزوجين: كل واحد يكتب للثاني 3 شغلات تجذبه بيه وما كالها إله قبل اليوم!",
    "💋 تحدي الليلة: ممنوع التلفونات لمدة ساعة كاملة — فقط سهرة رومانسية، أضواء خافتة، وكلام من القلب للقلب.",
    "🌶️ تحدي الجرأة للزوجين: كل طرف يكتب أمنية جريئة واحدة والطرف الثاني لازم ينفذها هذا الأسبوع بدون أعذار!",
    "🍷 تحدي السهرة: جهّزوا مشروبكم المفضل وكل واحد يعترف بأكثر موقف خلاه يغار على الثاني.",
    "🫂 تحدي الـ 60 ثانية: حضن صامت ومستمر لمدة دقيقة كاملة بدون ولا كلمة — شوفوا التأثير!",
    "💌 تحدي الرسالة السرية: اكتب لزوجك/زوجتك رسالة جريئة ومليانة شوق وخليها مفاجأة قبل النوم.",
]

MIDNIGHT_QUESTIONS = [
    "الساعة متأخرة والكل صريح... شنو الشي اللي مشتاقله كلش هسه وما تكدر تحجيه؟ 🌙🔥",
    "شنو أكثر لحظة حسّيت بيها إن قلبك يدك بسرعة ألف من القرب أو النظرة؟ 💓🌶️",
    "تؤمن بالحب من أول نظرة لو الانجذاب الجريء يجي أولاً؟ 👀🔥",
    "لو يرجع الزمن لليلة وحدة عشتها ويا شخص غالي، يا ليلة تختار؟ ⏳❤️",
    "شنو الخط الأحمر اللي مستحيل تتجاوزه حتى لو جنت بعز الشغف؟ 🚦🔥",
]

ADULT_PENALTIES = [
    "🔥 عقاب جريء: تكتب رسالة غزل نارية من سطرين للطرف المقابل الآن!",
    "🌶️ عقاب السهرة: تجيب على أي سؤال جريء يختاره الشخص اللي قبلك بدون حق الرفض!",
    "💋 عقاب فوري: ترسل 5 قبلات وإيموجي نار للشخص اللي تحدى بيك مع كلمة (أنت فزت اليوم)!",
    "😈 عقاب الليلة: تكتب أكبر سر محرج صارلك بعمرك وتخليه بالشات!",
]


@rthon_bot.rthon_cmd(pattern=r"قفل الكبار$", command=("قفل الكبار", plugin_category))
async def lock_adult_cmd(event):
    addgvar(f"ADULT_LOCK_{event.chat_id}", "1")
    await edit_or_reply(event, "🔒 **تم قفل أوامر الكبار فقط (+18) في هذه المحادثة.**")


@rthon_bot.rthon_cmd(pattern=r"فتح الكبار$", command=("فتح الكبار", plugin_category))
async def unlock_adult_cmd(event):
    delgvar(f"ADULT_LOCK_{event.chat_id}")
    await edit_or_reply(event, "🔓 **تم فتح أوامر الكبار فقط (+18) في هذه المحادثة.**")


@rthon_bot.rthon_cmd(pattern=r"صراحة كبار$", command=("صراحة كبار", plugin_category))
async def adult_truth_cmd(event):
    if _is_locked(event.chat_id):
        return await edit_delete(event, "🔒 أوامر الكبار مقفلة هنا. افتحها بـ `.فتح الكبار`")
    await edit_or_reply(
        event,
        f"<b>🔞🔥 صراحة للكبار فقط</b>\n<blockquote>• {random.choice(ADULT_TRUTHS)}</blockquote>\n" + RIGHTS_BOX,
        parse_mode="html",
    )


@rthon_bot.rthon_cmd(pattern=r"(?:جرأة كبار|جراة كبار)$", command=("جرأة كبار", plugin_category))
async def adult_dare_cmd(event):
    if _is_locked(event.chat_id):
        return await edit_delete(event, "🔒 أوامر الكبار مقفلة هنا. افتحها بـ `.فتح الكبار`")
    await edit_or_reply(
        event,
        f"<b>🔞🌶️ جرأة للكبار فقط</b>\n<blockquote>• {random.choice(ADULT_DARES)}</blockquote>\n" + RIGHTS_BOX,
        parse_mode="html",
    )


@rthon_bot.rthon_cmd(pattern=r"لو خيروك كبار$", command=("لو خيروك كبار", plugin_category))
async def adult_wyr_cmd(event):
    if _is_locked(event.chat_id):
        return await edit_delete(event, "🔒 أوامر الكبار مقفلة هنا. افتحها بـ `.فتح الكبار`")
    await edit_or_reply(
        event,
        f"<b>🔞⚖️ لو خيروك — نسخة الكبار</b>\n<blockquote>• {random.choice(ADULT_WYR)}</blockquote>\n" + RIGHTS_BOX,
        parse_mode="html",
    )


@rthon_bot.rthon_cmd(pattern=r"نكت كبار$", command=("نكت كبار", plugin_category))
async def adult_jokes_cmd(event):
    if _is_locked(event.chat_id):
        return await edit_delete(event, "🔒 أوامر الكبار مقفلة هنا. افتحها بـ `.فتح الكبار`")
    await edit_or_reply(
        event,
        f"<b>🔞😂 نكتة للكبار والمتزوجين</b>\n<blockquote>{random.choice(ADULT_JOKES)}</blockquote>\n" + RIGHTS_BOX,
        parse_mode="html",
    )


@rthon_bot.rthon_cmd(pattern=r"سؤال جريء$", command=("سؤال جريء", plugin_category))
async def bold_question_cmd(event):
    if _is_locked(event.chat_id):
        return await edit_delete(event, "🔒 أوامر الكبار مقفلة هنا. افتحها بـ `.فتح الكبار`")
    await edit_or_reply(
        event,
        f"<b>🌙🔥 سؤال منتصف الليل الجريء</b>\n<blockquote>• {random.choice(MIDNIGHT_QUESTIONS)}</blockquote>\n" + RIGHTS_BOX,
        parse_mode="html",
    )


@rthon_bot.rthon_cmd(pattern=r"تحدي المتزوجين$", command=("تحدي المتزوجين", plugin_category))
async def married_challenge_cmd(event):
    if _is_locked(event.chat_id):
        return await edit_delete(event, "🔒 أوامر الكبار مقفلة هنا. افتحها بـ `.فتح الكبار`")
    await edit_or_reply(
        event,
        f"<b>💍🔥 تحدي السهرة للمتزوجين</b>\n<blockquote>{random.choice(MARRIED_CHALLENGES)}</blockquote>\n" + RIGHTS_BOX,
        parse_mode="html",
    )


@rthon_bot.rthon_cmd(pattern=r"لعبة السهرة$", command=("لعبة السهرة", plugin_category))
async def night_game_cmd(event):
    if _is_locked(event.chat_id):
        return await edit_delete(event, "🔒 أوامر الكبار مقفلة هنا. افتحها بـ `.فتح الكبار`")
    await edit_or_reply(
        event,
        "<b>🔞🎲 جولة لعبة السهرة الكاملة</b>\n"
        "<blockquote>"
        f"• <b>السؤال:</b> {random.choice(ADULT_TRUTHS)}\n"
        f"• <b>الجرأة:</b> {random.choice(ADULT_DARES)}\n"
        f"• <b>العقاب إذا رفضت:</b> {random.choice(ADULT_PENALTIES)}"
        "</blockquote>\n" + RIGHTS_BOX,
        parse_mode="html",
    )


@rthon_bot.rthon_cmd(pattern=r"اعتراف ليلي$", command=("اعتراف ليلي", plugin_category))
async def night_confession_cmd(event):
    if _is_locked(event.chat_id):
        return await edit_delete(event, "🔒 أوامر الكبار مقفلة هنا. افتحها بـ `.فتح الكبار`")
    await edit_or_reply(
        event,
        "<b>🌙🤫 كرسي الاعتراف الليلي (+18)</b>\n"
        "<blockquote>"
        "• القاعدة: جاوب بصراحة كاملة بدون تجميل!\n"
        f"• المطلوب: {random.choice(MIDNIGHT_QUESTIONS)}"
        "</blockquote>\n" + RIGHTS_BOX,
        parse_mode="html",
    )


@rthon_bot.rthon_cmd(pattern=r"(?:كشف الجرأة|كشف الجراة)(?:\s|$)([\s\S]*)", command=("كشف الجرأة", plugin_category))
async def boldness_scan_cmd(event):
    if _is_locked(event.chat_id):
        return await edit_delete(event, "🔒 أوامر الكبار مقفلة هنا. افتحها بـ `.فتح الكبار`")
    _, m_html, is_dev = await _resolve_target(event)
    if is_dev:
        return await edit_or_reply(event, "**╮ ❐ لك دي . . مطور السورس @QQCQQC هيبة وأدب 100% 👑 ❏╰**")
    bold = random.randint(20, 100)
    naughty = random.randint(15, 100)
    heat = random.randint(25, 100)
    verdict = "🔥🌶️ خطر أحمر! جرأة خارقة وسهران للصبح 😈" if (bold + naughty) >= 140 else "😏 متخفي بهدوء بس من جوه مصيبة 😂🔥"
    frames = [
        f"🔞 جاري فحص مستوى الجرأة لـ {m_html}...",
        "📡 مسح أفكار منتصف الليل... <code>45%</code>",
        "🔥 التحليل الحراري مكتمل <code>100%</code>!",
    ]
    final_html = (
        f"<b>🔞🔥 كاشف الجرأة والشقاوة لـ {m_html}</b>\n"
        "<blockquote>"
        f"• الجرأة 🌶️: <code>{bold}%</code> {_bar(bold)}\n"
        f"• الشقاوة 😈: <code>{naughty}%</code> {_bar(naughty)}\n"
        f"• حرارة السهرة 🔥: <code>{heat}%</code> {_bar(heat)}\n"
        f"• الحكم: <b>{verdict}</b>"
        "</blockquote>\n" + RIGHTS_BOX
    )
    await _anim(event, frames, final_html, delay=0.25)


@rthon_bot.rthon_cmd(pattern=r"مزاج الليل(?:\s|$)([\s\S]*)", command=("مزاج الليل", plugin_category))
async def night_mood_cmd(event):
    if _is_locked(event.chat_id):
        return await edit_delete(event, "🔒 أوامر الكبار مقفلة هنا. افتحها بـ `.فتح الكبار`")
    _, m_html, _ = await _resolve_target(event)
    vibe = random.choice([
        "🔥 مود سهرة جريئة وماكو نوم اليوم!",
        "🌙 مود رومانسي هادئ وأغاني على أضواء خافتة 🎶❤️",
        "😈 مود شقاوة ومقالب لحد الفجر!",
        "💭 مود حنين وسوالف عميقة بالخاص 💌",
    ])
    pct = random.randint(50, 100)
    await edit_or_reply(
        event,
        f"<b>🌙🔥 قراءة مزاج الليل لـ {m_html}</b>\n"
        "<blockquote>"
        f"• المود: <b>{vibe}</b>\n"
        f"• مؤشر الطاقة الليلية: <code>{pct}%</code> {_bar(pct)}"
        "</blockquote>\n" + RIGHTS_BOX,
        parse_mode="html",
    )


@rthon_bot.rthon_cmd(pattern=r"عقاب جريء(?:\s|$)([\s\S]*)", command=("عقاب جريء", plugin_category))
async def bold_penalty_cmd(event):
    if _is_locked(event.chat_id):
        return await edit_delete(event, "🔒 أوامر الكبار مقفلة هنا. افتحها بـ `.فتح الكبار`")
    _, m_html, is_dev = await _resolve_target(event)
    if is_dev:
        return await edit_or_reply(event, "**╮ ❐ لك دي . . ماكو عقاب على مطور السورس @QQCQQC 👑 ❏╰**")
    await edit_or_reply(
        event,
        f"<b>🔞⚖️ حكم العقاب الجريء على {m_html}</b>\n<blockquote>{random.choice(ADULT_PENALTIES)}</blockquote>\n" + RIGHTS_BOX,
        parse_mode="html",
    )


@rthon_bot.rthon_cmd(pattern=r"زرفة برو(?:\s|$)([\s\S]*)", command=("زرفة برو", plugin_category))
async def zarfa_pro_cmd(event):
    if _is_locked(event.chat_id):
        return await edit_delete(event, "🔒 أوامر الكبار مقفلة هنا. افتحها بـ `.فتح الكبار`")
    _, m_html, is_dev = await _resolve_target(event)
    if is_dev:
        return await edit_or_reply(event, "**╮ ❐ لك دي . . هذا مطور السورس @QQCQQC خط أحمر 👑 ❏╰**")
    frames = [
        "🎯 تفعيل وضع الزرفة برو +18...",
        "👉       👌",
        "👉     👌",
        "👉   👌",
        "👉 👌 🔥",
        "👉👌 💥",
        "👉   👌",
        "👉👌 💥🔥",
        "👉👌 💥💥🔞",
    ]
    final_html = (
        f"<b>🔞🔥 زرفة برو الاحترافية</b>\n"
        f"<blockquote>تم تنفيذ الزرفة النارية المضاعفة على {m_html} بنجاح ساحق 😂🎯🔥</blockquote>\n" + RIGHTS_BOX
    )
    await _anim(event, frames, final_html, delay=0.22)
