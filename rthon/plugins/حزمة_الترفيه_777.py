"""
777 RTHON — Iraqi Entertainment, Interactive Animations, Pranks & Personality Meters
Developer: @QQCQQC | Channel: @Source_R777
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


def _bar(pct: int) -> str:
    filled = max(0, min(10, round(pct / 10)))
    return "█" * filled + "░" * (10 - filled)


async def _resolve_target(event):
    """Return (target_user, mention_html, is_dev_protected)."""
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
    name = html.escape((getattr(target, "first_name", None) or getattr(target, "username", None) or "الصديق").strip())
    mention_html = f'<a href="tg://user?id={target.id}">{name}</a>'
    is_dev_protected = (target.id == DEV_ID and me.id != DEV_ID)
    return target, mention_html, is_dev_protected


async def _run_anim(event, frames: list[str], final_html: str, delay: float = 0.25) -> None:
    msg = await edit_or_reply(event, frames[0], parse_mode="html")
    for frame in frames[1:]:
        await asyncio.sleep(delay)
        try:
            await msg.edit(frame, parse_mode="html")
        except FloodWaitError as fwe:
            await asyncio.sleep(fwe.seconds)
            try:
                await msg.edit(frame, parse_mode="html")
            except Exception:
                pass
        except (MessageNotModifiedError, Exception):
            pass
    await asyncio.sleep(delay)
    try:
        await msg.edit(final_html, parse_mode="html")
    except Exception:
        pass


# ==================== مكتبة النكت العراقية والعربية ====================

IRAQI_JOKES = [
    "واحد دخل المطعم وكال للجرسون: شنو عندكم؟ كال: سمك وروبيان. كال: لا سمك ولا روبيان، جيبلي چاي مهيل 😂",
    "عراقي راح للدكتور كاله: دكتور كل ما أشرب چاي تألمني عيني! الدكتور كاله: جرب تطلع الخاشوكة من الاستكان 😂",
    "واحد سأل صاحبه: شلون تنام بسرعة؟ كاله: أعد من الواحد للعشرة وأنام. كاله: جربتها وما نمت! كاله: عد واحد، اثنين، فول، عدس، باقلاء... 😂",
    "واحد كال لصاحبه: أنا عندي ذاكرة سمكة. صاحبه كاله: منو أنت؟ كاله: ما أدري نسيت 😂",
    "واحد اشترى ساعة غالية، سألوه ليش؟ كال حتى الوقت يمر أسرع من ينتظر الراتب 😂",
    "محشش سألوه: شنو عكس كلمة (تلميذات)؟ كال: لا تلمي ذات ولا تلمي غيرها 😂",
    "واحد دخل الصيدلية وكال: عندكم دواء للزهايمر؟ الصيدلي كاله: إي عندي. كال: زين بشنو جنت أريد؟ 😂",
    "أستاذ سأل طالب: ليش السمك ما يحجي؟ الطالب كاله: لأن حلكه متروس ماي أستاذ 😂",
    "واحد راح يشتري سيارة، البائع كاله: هاي السيارة تمشي 300 بالساعة! كاله: لا عمي أنا أريد وحدة تمشي بالشارع مو بالساعة 😂",
    "اثنين محششين كاعدين بالظلمة، واحد كال للثاني: أطفئ الضوء أريد أنام! الثاني كاله: ما أشوف الدكمة من الظلمة 😂",
    "واحد دك على المطعم كالهم: عدكم عشا؟ كالوله إي. كال: لعد ليش ما عزمتوني؟ 😂",
    "واحد سأل زوجته: شنو طابخة اليوم؟ كالتله: مفاجأة! فتح الجدر لكاه فارغ، كالتله: ها مو تفاجأت؟ 😂",
    "محشش راح للبنك كال للموظف: أريد أسحب مليون. الموظف كاله: ما عندك رصيد! كاله: عادي سحبلي من رصيدك ورجعلكياها 😂",
    "واحد كاعد بالكوفي، النادل كاله: تحب تشرب شي بارد؟ كاله: إي والله جيبلي إكس مالتي 😂",
    "طالب دخل الامتحان ما حافظ شي، كتب بالورقة: الصمت في حرم الجمال جمال... الأستاذ كتبله: والرسوب في حرم السقوط سقوط 😂",
    "واحد كال لصديقه: اليوم نمت ساعتين وحلمت بيك! صديقه كاله: خير؟ كاله: لا والله جنت متداين مني فلوس 😂",
    "عراقي سافر لأوروبا شاف واحد يركض، كاله: شكو؟ كاله: رياضة! كاله: عبالي وراك مطلوبة 😂",
    "واحد فتح ثلاجتهم بالليل شاف الجلي يرجف، كاله: لا تخاف جاي أشرب ماي بس 😂",
    "سألوا واحد بخيل: لو طاح منك ألف دينار بالماي شتسوي؟ كال: أشرب الماي كله 😂",
    "واحد كال للذكاء الاصطناعي: سوّيلي خطة أصير غني خلال يومين! الذكاء الاصطناعي سوّاله بلوك 😂",
]

MOODS = [
    ("رايق وفوق السحاب ☁️✨", "استمتع بهدوءك اليوم ووزّع طاقة إيجابية."),
    ("معصب على طارف 😤🔥", "اخذ نفس عميق واشرب استكان چاي واهدأ."),
    ("نعسان ومطفي 😴💤", "جسمك يطالبك بنومة 12 ساعة بلا منبه."),
    ("مفرفش وضحوكي 😄🎉", "اليوم يومك، الكروب ينور بسوالفك."),
    ("مود رومانسي وشاعري 🌙❤️", "تحتاج تسمع أغنية هادئة وتشرب قهوة."),
    ("مزاج متقلب 50/50 🎭⚡", "لا أحد يحارش بيك اليوم للسلامة العامة."),
    ("مود تداول وتركيز عالي 📊💼", "الهدوء والانضباط يجيبون أقوى نتائج."),
    ("فايق بس جوعان 🍔😋", "مشكلتك مو نفسية، مشكلتك بس تحتاج لفة كباب."),
]

PERSONALITY_TRAITS = [
    ("شخصية قيادية وهادئة 👑", "تحب الترتيب، ما تحب الهوسة، وتعرف تطلع من المواقف الصعبة بذكاء."),
    ("شخصية مرحة ومحبوبة 😄", "وين ما تدخل تسوي جو حلو، والناس ترتاح بسوالفك بسرعة."),
    ("شخصية غامضة وذكية 🕵️‍♂️", "تلاحظ التفاصيل الصغيرة اللي غيرك ما ينتبه إلها، وصعب أحد يضحك عليك."),
    ("شخصية عفوية وطيبة القلب 🤍", "تسامح بسرعة بس إذا انكسرت ثقتك صعب ترجع مثل قبل."),
    ("شخصية طموحة ومغامرة 🚀", "تحب التجربة والتطوير المستمر وما ترضى بالشي العادي."),
    ("شخصية واقعية وحاسمة ⚖️", "قراراتك مبنية على العقل أكثر من العاطفة، بس وفي لأصدقائك للآخر."),
]

CHALLENGES = [
    "اكتب رسالة تمدح بيها آخر شخص حچى بالكروب بدون ما تستخدم حرف (أ)!",
    "أرسل إيموجي يعبّر عن حالتك الحالية خلال 5 ثواني.",
    "اعترف بشيء بسيط سويته اليوم وما أحد يدري بيه.",
    "اكتب اسم أكلة عراقية تحبها، واللي بعدك يقيّمها من 10.",
    "غيّر حالتك أو اكتب حكمة من تأليفك هسه بالكروب.",
    "منشن أكثر شخص يضحكك بالكروب وكوله: أنت سبب السعادة!",
]

DAILY_LUCK = [
    "اليوم حظك ممتاز، خبر حلو أو فرصة زينة بالطريق إليك 🌟",
    "ابتعد عن النقاشات الفارغة اليوم وركّز على شغلك وراح ترتاح 💡",
    "مفاجأة بسيطة من شخص عزيز راح تعدّل مزاجك 🎁",
    "اليوم مثالي لإنهاء شغلة جنت مأجلها من فترة ✅",
    "الحذر واجب اليوم من التسرّع، خطوة هادئة أفضل من عشر خطوات سريعة ⚖️",
    "طاقتك اليوم عالية وحضورك ملفت وين ما تكون ⚡",
]


# ==================== القسم 25: الترفيه العراقي المطلوب ====================

@rthon_bot.rthon_cmd(pattern=r"(?:نكت|نكتة|نكته)$", command=("نكت", plugin_category))
async def iraqi_joke_cmd(event):
    await edit_or_reply(
        event,
        f"<b>😂 نكتة 777 RTHON</b>\n<blockquote>{random.choice(IRAQI_JOKES)}</blockquote>\n" + RIGHTS_BOX,
        parse_mode="html",
    )


@rthon_bot.rthon_cmd(pattern=r"هرمونات(?:\s|$)([\s\S]*)", command=("هرمونات", plugin_category))
async def hormones_cmd(event):
    target, m_html, is_dev = await _resolve_target(event)
    if is_dev:
        return await edit_or_reply(
            event,
            f"<b>🧪 فحص هرمونات المطور {m_html}</b>\n"
            "<blockquote>"
            "• هرمون الهيبة: <code>100%</code> ██████████\n"
            "• هرمون الذكاء: <code>100%</code> ██████████\n"
            "• هرمون الفخامة: <code>100%</code> ██████████\n"
            "• هرمون النكد: <code>0%</code> ░░░░░░░░░░"
            "</blockquote>\n" + RIGHTS_BOX,
            parse_mode="html",
        )
    h_happy = random.randint(15, 99)
    h_angry = random.randint(5, 95)
    h_love = random.randint(10, 99)
    h_lazy = random.randint(15, 98)
    h_drama = random.randint(5, 95)
    verdict = (
        "الهرمونات مستقرة والأمور لوز 😌"
        if h_happy >= h_angry
        else "تنبيه: هرمون العصبية والنكد مرتفع، ابتعدوا 5 أمتار ⚠️😂"
    )
    await edit_or_reply(
        event,
        f"<b>🧪 تحليل الهرمونات لـ {m_html}</b>\n"
        "<blockquote>"
        f"• السعادة 😄: <code>{h_happy}%</code> {_bar(h_happy)}\n"
        f"• العصبية 😡: <code>{h_angry}%</code> {_bar(h_angry)}\n"
        f"• الحب ❤️: <code>{h_love}%</code> {_bar(h_love)}\n"
        f"• الكسل 😴: <code>{h_lazy}%</code> {_bar(h_lazy)}\n"
        f"• الدراما 🎭: <code>{h_drama}%</code> {_bar(h_drama)}\n"
        f"• النتيجة: <b>{verdict}</b>"
        "</blockquote>\n" + RIGHTS_BOX,
        parse_mode="html",
    )


@rthon_bot.rthon_cmd(pattern=r"(?:عصبية|عصبيه)(?:\s|$)([\s\S]*)", command=("عصبية", plugin_category))
async def anger_cmd(event):
    _, m_html, is_dev = await _resolve_target(event)
    if is_dev:
        return await edit_or_reply(event, "**╮ ❐ لك دي . . مطور السورس دائماً هادئ ورايق 😌👑 ❏╰**")
    pct = random.randint(60, 100)
    frames = [
        f"🙂 جاري قياس عصبية {m_html}...",
        f"😒 بدأت الأعصاب تشتعل... <code>30%</code>",
        f"😤 ارتفع الضغط! <code>60%</code>",
        f"😡 تحذير خط أحمر! <code>85%</code>",
        f"🤬💥 انفجار عصبية كامل! <code>{pct}%</code>",
    ]
    final_html = (
        f"<b>😡 مقياس العصبية لـ {m_html}</b>\n"
        "<blockquote>"
        f"• مستوى العصبية: <code>{pct}%</code> {_bar(pct)}\n"
        "• الحالة: 🤬 <b>واصلة للخشم، جيبوله مي بارد بسرعة!</b>"
        "</blockquote>\n" + RIGHTS_BOX
    )
    await _run_anim(event, frames, final_html, delay=0.25)


@rthon_bot.rthon_cmd(pattern=r"حضن(?:\s|$)([\s\S]*)", command=("حضن", plugin_category))
async def hug_cmd(event):
    _, m_html, _ = await _resolve_target(event)
    frames = [
        "🤗",
        "🤗❤️",
        "🫂❤️",
        "🫂❤️❤️",
        f"🫂❤️ أحلى وأدفأ حضن لـ {m_html} ❤️🫂",
    ]
    final_html = (
        f"<b>🫂 حضن دافئ من القلب</b>\n"
        f"<blockquote>تم إرسال أقوى حضن إلى {m_html} 🤗❤️✨</blockquote>\n" + RIGHTS_BOX
    )
    await _run_anim(event, frames, final_html, delay=0.22)


@rthon_bot.rthon_cmd(pattern=r"(?:بوسة|بوسه)(?:\s|$)([\s\S]*)", command=("بوسة", plugin_category))
async def kiss_cmd(event):
    _, m_html, _ = await _resolve_target(event)
    frames = [
        "😘",
        "😘💋",
        "💋💋",
        "💋❤️💋",
        f"💋😘 أحلى بوسة إلى {m_html} ❤️💋",
    ]
    final_html = (
        f"<b>💋 بوسة سريعة وحلوة</b>\n"
        f"<blockquote>تم إرسال بوسة طايرة إلى {m_html} 😘💋❤️</blockquote>\n" + RIGHTS_BOX
    )
    await _run_anim(event, frames, final_html, delay=0.22)


@rthon_bot.rthon_cmd(pattern=r"(?:رقب|رقبة|رقبه)(?:\s|$)([\s\S]*)", command=("رقب", plugin_category))
async def raqab_cmd(event):
    _, m_html, is_dev = await _resolve_target(event)
    if is_dev:
        return await edit_or_reply(event, "**╮ ❐ لك دي . . ما تكدر تراقب أو تقترب من مطور السورس @QQCQQC 👑 ❏╰**")
    frames = [
        f"👀 جاري تشغيل رادار الرقب على {m_html}...",
        "📡🔍 المسح الحراري: <code>35%</code>",
        "🎯👀 تم تحديد موقع الهدف: <code>75%</code>",
        "🔒👁️ قفل الرقب 100% — كل تحركاتك مرصودة!",
    ]
    final_html = (
        f"<b>👀🎯 رادار الرقب والمراقبة — 777</b>\n"
        "<blockquote>"
        f"• الهدف المرصود: {m_html}\n"
        "• الحالة: <b>تحت الرقب والمراقبة المشددة 24/7 👁️‍🗨️</b>\n"
        "• ملاحظة: لا تتحرك، الكاميرا شغالة عليك 😂📸"
        "</blockquote>\n" + RIGHTS_BOX
    )
    await _run_anim(event, frames, final_html, delay=0.25)


@rthon_bot.rthon_cmd(pattern=r"(?:مزاجيات|مزاجي|مزاج)(?:\s|$)([\s\S]*)", command=("مزاجيات", plugin_category))
async def moods_cmd(event):
    _, m_html, _ = await _resolve_target(event)
    mood_title, mood_tip = random.choice(MOODS)
    pct = random.randint(25, 100)
    await edit_or_reply(
        event,
        f"<b>🎭 فحص المزاجيات لـ {m_html}</b>\n"
        "<blockquote>"
        f"• المزاج الحالي: <b>{mood_title}</b>\n"
        f"• نسبة الروقان: <code>{pct}%</code> {_bar(pct)}\n"
        f"• النصيحة: {mood_tip}"
        "</blockquote>\n" + RIGHTS_BOX,
        parse_mode="html",
    )


@rthon_bot.rthon_cmd(pattern=r"(?:زرفة|زرفه)(?:\s|$)([\s\S]*)", command=("زرفة", plugin_category))
async def zarfa_cmd(event):
    _, m_html, is_dev = await _resolve_target(event)
    if is_dev:
        return await edit_or_reply(event, "**╮ ❐ لك دي . . هذا مطور السورس @QQCQQC مو لعبة 👑 ❏╰**")
    frames = [
        "👉      👌",
        "👉     👌",
        "👉    👌",
        "👉   👌",
        "👉  👌",
        "👉 👌",
        "👉👌 💥",
        "👉  👌",
        "👉👌 💥💥",
    ]
    final_html = (
        f"<b>👉👌 تمت الزرفة بنجاح!</b>\n"
        f"<blockquote>تم تنفيذ حركة الزرفة الاحترافية على {m_html} بدقة 100% 😂🎯</blockquote>\n"
        + RIGHTS_BOX
    )
    await _run_anim(event, frames, final_html, delay=0.22)


# ==================== القسم 26: المقالب والتفاعلات الإضافية ====================

@rthon_bot.rthon_cmd(pattern=r"(?:صفعة|صفعه|كف)(?:\s|$)([\s\S]*)", command=("صفعة", plugin_category))
async def slap_cmd(event):
    _, m_html, is_dev = await _resolve_target(event)
    if is_dev:
        return await edit_or_reply(event, "**╮ ❐ لك دي . . هذا مطور السورس ما ينضرب 👑 ❏╰**")
    frames = ["🖐️      😐", "🖐️    😐", "🖐️  😐", "👋💥😵"]
    final_html = f"<b>👋💥 طراااخ!</b>\n<blockquote>تم تسليم كف عراقي معدل إلى {m_html} حتى يصحصح 😂</blockquote>\n" + RIGHTS_BOX
    await _run_anim(event, frames, final_html, delay=0.22)


@rthon_bot.rthon_cmd(pattern=r"(?:بوكس|لكمة|لكمه)(?:\s|$)([\s\S]*)", command=("بوكس", plugin_category))
async def punch_cmd(event):
    _, m_html, is_dev = await _resolve_target(event)
    if is_dev:
        return await edit_or_reply(event, "**╮ ❐ لك دي . . مطور السورس خط أحمر 👑 ❏╰**")
    frames = ["🥊      🤨", "🥊    🤨", "🥊  🤨", "🥊💥💫"]
    final_html = f"<b>🥊💥 ضربة قاضية!</b>\n<blockquote>{m_html} أخذ بوكس طيّره لخارج الكوكب 😂🥊</blockquote>\n" + RIGHTS_BOX
    await _run_anim(event, frames, final_html, delay=0.22)


@rthon_bot.rthon_cmd(pattern=r"تفجير(?:\s|$)([\s\S]*)", command=("تفجير", plugin_category))
async def boom_cmd(event):
    _, m_html, is_dev = await _resolve_target(event)
    if is_dev:
        return await edit_or_reply(event, "**╮ ❐ لك دي . . مطور السورس ضد التفجير 👑 ❏╰**")
    frames = [
        f"💣 تم زرع قنبلة عند {m_html}...",
        "⏳ 3...",
        "⏳ 2...",
        "⏳ 1...",
        "💥🔥💨 بووووووووم!",
    ]
    final_html = f"<b>💥 تم التفجير بنجاح</b>\n<blockquote>{m_html} اختفى من الخريطة مؤقتاً 😂💣</blockquote>\n" + RIGHTS_BOX
    await _run_anim(event, frames, final_html, delay=0.3)


@rthon_bot.rthon_cmd(pattern=r"مقلب(?:\s|$)([\s\S]*)", command=("مقلب", plugin_category))
async def prank_cmd(event):
    _, m_html, is_dev = await _resolve_target(event)
    if is_dev:
        return await edit_or_reply(event, "**╮ ❐ لك دي . . ما تشتغل المقالب على مطور السورس 👑 ❏╰**")
    frames = [
        f"⚠️ جاري سحب صلاحيات {m_html}...",
        "📡 الاتصال بسيرفر تليغرام... <code>40%</code>",
        "🗂️ جاري نسخ المحادثات... <code>80%</code>",
        "🚨 جاري تصفير الحساب... <code>99%</code>",
        "😂🎉 لا تخاف هذا مجرد مقلب من سورس 777!",
    ]
    final_html = f"<b>😂 مقلب 777 RTHON</b>\n<blockquote>ها {m_html}؟ وكف كلبك لو بعدك؟ 😂🎭</blockquote>\n" + RIGHTS_BOX
    await _run_anim(event, frames, final_html, delay=0.45)


@rthon_bot.rthon_cmd(pattern=r"(?:شاي|چاي)(?:\s|$)([\s\S]*)", command=("شاي", plugin_category))
async def tea_cmd(event):
    _, m_html, _ = await _resolve_target(event)
    frames = ["🫖 جاري تخدير الچاي...", "🫖💨🔥 الريحة وصلت...", "☕✨ استكان چاي مهيل جاهز!"]
    final_html = f"<b>☕🇮🇶 ضيافة چاي عراقي أصيل</b>\n<blockquote>تفضل يا {m_html} أحلى استكان چاي مهيل على الفحم، بالعافية! 🫖✨</blockquote>\n" + RIGHTS_BOX
    await _run_anim(event, frames, final_html, delay=0.25)


@rthon_bot.rthon_cmd(pattern=r"(?:قهوة|قهوه|كهوة|كهوه)(?:\s|$)([\s\S]*)", command=("قهوة", plugin_category))
async def coffee_cmd(event):
    _, m_html, _ = await _resolve_target(event)
    frames = ["☕ جاري تحضير القهوة...", "☕💨 رغوة فخمة...", "☕✨ تفضل!"]
    final_html = f"<b>☕✨ قهوة المساء</b>\n<blockquote>أفخم فنجان قهوة مخصوص لـ {m_html} حتى يتعدل المزاج 🤎</blockquote>\n" + RIGHTS_BOX
    await _run_anim(event, frames, final_html, delay=0.25)


@rthon_bot.rthon_cmd(pattern=r"عزيمة(?:\s|$)([\s\S]*)", command=("عزيمة", plugin_category))
async def invite_food_cmd(event):
    _, m_html, _ = await _resolve_target(event)
    dish = random.choice(["صينية مسكوف بغدادي 🐟🔥", "جدر دولمة لاجعة 🍲😋", "نفرين كباب عراقي ويا طرشي 🍢🔥", "باجة فاخرة من الصبح 🍖👑", "قوزي على التمن الأحمر 🍛✨"])
    await edit_or_reply(
        event,
        f"<b>🍽️ عزيمة 777 الفخمة</b>\n<blockquote>يا {m_html} اليوم العزيمة علينا: <b>{dish}</b> — حيّاك الله! 😍</blockquote>\n" + RIGHTS_BOX,
        parse_mode="html",
    )


@rthon_bot.rthon_cmd(pattern=r"شطب(?:\s|$)([\s\S]*)", command=("شطب", plugin_category))
async def crossout_cmd(event):
    _, m_html, is_dev = await _resolve_target(event)
    if is_dev:
        return await edit_or_reply(event, "**╮ ❐ لك دي . . اسم مطور السورس محفور بالذهب ما ينشطب 👑 ❏╰**")
    await edit_or_reply(
        event,
        f"<b>❌ تم الشطب مؤقتاً</b>\n<blockquote>تم شطب {m_html} من قائمة العاقلين بالكروب 😂📝</blockquote>\n" + RIGHTS_BOX,
        parse_mode="html",
    )


@rthon_bot.rthon_cmd(pattern=r"تهديد(?:\s|$)([\s\S]*)", command=("تهديد", plugin_category))
async def threat_cmd(event):
    _, m_html, is_dev = await _resolve_target(event)
    if is_dev:
        return await edit_or_reply(event, "**╮ ❐ لك دي . . ما تكدر تهدد مطور السورس @QQCQQC 👑 ❏╰**")
    lines = [
        f"اسمع يا {m_html}، إذا ما تصير عاقل اليوم راح أحذفلك النت 😂⚠️",
        f"تحذير أخير لـ {m_html}: الكروب مراقب، أي حركة غلط تنعزم على حسابك 😂🔥",
        f"يا {m_html} دير بالك، ترى سورس 777 ورا ظهري 😎⚡",
    ]
    await edit_or_reply(
        event,
        f"<b>⚠️ تهديد عراقي ساخر</b>\n<blockquote>{random.choice(lines)}</blockquote>\n" + RIGHTS_BOX,
        parse_mode="html",
    )


@rthon_bot.rthon_cmd(pattern=r"رقصة$", command=("رقصة", plugin_category))
async def dance_cmd(event):
    frames = ["🕺✨", "💃🎶", "🕺🔥💃", "💃🎉🕺", "🕺🎶💃🔥"]
    await _run_anim(event, frames, "<b>🕺💃 حفلة 777 RTHON شغالة! 🔥🎉</b>\n" + RIGHTS_BOX, delay=0.25)


@rthon_bot.rthon_cmd(pattern=r"تصفيق(?:\s|$)([\s\S]*)", command=("تصفيق", plugin_category))
async def clap_cmd(event):
    _, m_html, _ = await _resolve_target(event)
    frames = ["👏", "👏👏", "👏👏👏", "👏👏👏👏🔥"]
    final_html = f"<b>👏🔥 تصفيق حار!</b>\n<blockquote>أقوى تصفيق وتحية إلى {m_html} — مبدع والله! 🌟👏</blockquote>\n" + RIGHTS_BOX
    await _run_anim(event, frames, final_html, delay=0.22)


@rthon_bot.rthon_cmd(pattern=r"دعم(?:\s|$)([\s\S]*)", command=("دعم", plugin_category))
async def support_cmd(event):
    _, m_html, _ = await _resolve_target(event)
    msgs = [
        "أنت قدّها وقدود، استمر ولا توقف أبداً 🚀",
        "كل خطوة صغيرة اليوم تصنع فرق كبير باجر، واصل 💪",
        "حضورك جميل وتأثيرك إيجابي، الله يوفقك بكل خطواتك 🌟",
    ]
    await edit_or_reply(
        event,
        f"<b>🌟 رسالة دعم وتحفيز</b>\n<blockquote>إلى {m_html}: {random.choice(msgs)}</blockquote>\n" + RIGHTS_BOX,
        parse_mode="html",
    )


# ==================== القسم 27: المقاييس وتحليل الشخصية ====================

_METERS = {
    "مقياس_الجمال": ("مقياس الجمال ✨", "جمالك ما ينوصف 😍"),
    "مقياس_الذكاء": ("مقياس الذكاء 🧠", "عقلية جبارة ما شاء الله 🧠🔥"),
    "مقياس_الحظ": ("مقياس الحظ 🍀", "حظك اليوم ذهبي 🍀✨"),
    "مقياس_النكد": ("مقياس النكد 😒", "خفف نكد شوية الله يخليك 😂"),
    "مقياس_الصداقة": ("مقياس الصداقة 🤝", "صديق وفي وينشد بيه الظهر 🤍"),
}


@rthon_bot.rthon_cmd(
    pattern=r"(مقياس_الجمال|مقياس_الذكاء|مقياس_الحظ|مقياس_النكد|مقياس_الصداقة)(?:\s|$)([\s\S]*)",
    command=("مقياس_الجمال", plugin_category),
)
async def meters_cmd(event):
    cmd = event.pattern_match.group(1)
    title, note = _METERS[cmd]
    _, m_html, is_dev = await _resolve_target(event)
    if is_dev:
        pct = 0 if cmd == "مقياس_النكد" else 100
    else:
        pct = random.randint(15, 100)
    await edit_or_reply(
        event,
        f"<b>🎯 {title}</b>\n"
        "<blockquote>"
        f"• الشخص: {m_html}\n"
        f"• النتيجة: <code>{pct}%</code> {_bar(pct)}\n"
        f"• التعليق: {note}"
        "</blockquote>\n" + RIGHTS_BOX,
        parse_mode="html",
    )


@rthon_bot.rthon_cmd(pattern=r"تحليل_شخصية(?:\s|$)([\s\S]*)", command=("تحليل_شخصية", plugin_category))
async def personality_cmd(event):
    _, m_html, _ = await _resolve_target(event)
    trait_title, trait_desc = random.choice(PERSONALITY_TRAITS)
    await edit_or_reply(
        event,
        f"<b>🔮 تحليل شخصية {m_html}</b>\n"
        "<blockquote>"
        f"• النمط: <b>{trait_title}</b>\n"
        f"• التحليل: {trait_desc}"
        "</blockquote>\n" + RIGHTS_BOX,
        parse_mode="html",
    )


@rthon_bot.rthon_cmd(pattern=r"حظك_اليوم(?:\s|$)([\s\S]*)", command=("حظك_اليوم", plugin_category))
async def daily_luck_cmd(event):
    _, m_html, _ = await _resolve_target(event)
    score = random.randint(50, 100)
    await edit_or_reply(
        event,
        f"<b>🍀 حظ اليوم لـ {m_html}</b>\n"
        "<blockquote>"
        f"• نسبة التوفيق: <code>{score}%</code> {_bar(score)}\n"
        f"• القراءة: {random.choice(DAILY_LUCK)}"
        "</blockquote>\n" + RIGHTS_BOX,
        parse_mode="html",
    )


@rthon_bot.rthon_cmd(pattern=r"تحدي$", command=("تحدي", plugin_category))
async def challenge_cmd(event):
    await edit_or_reply(
        event,
        f"<b>🔥 تحدي الكروب — 777</b>\n<blockquote>• {random.choice(CHALLENGES)}</blockquote>\n" + RIGHTS_BOX,
        parse_mode="html",
    )


@rthon_bot.rthon_cmd(pattern=r"بطاقة_عضو(?:\s|$)([\s\S]*)", command=("بطاقة_عضو", plugin_category))
async def member_card_cmd(event):
    target, m_html, _ = await _resolve_target(event)
    uname = f"@{target.username}" if getattr(target, "username", None) else "لا يوجد"
    is_bot = "نعم 🤖" if getattr(target, "bot", False) else "لا 👤"
    is_prem = "بريميوم ⭐" if getattr(target, "premium", False) else "عادي"
    await edit_or_reply(
        event,
        f"<b>🪪 بطاقة تعريف العضو</b>\n"
        "<blockquote>"
        f"• الاسم: {m_html}\n"
        f"• المعرف: <code>{uname}</code>\n"
        f"• الآيدي: <code>{target.id}</code>\n"
        f"• نوع الحساب: {is_prem} | بوت: {is_bot}"
        "</blockquote>\n" + RIGHTS_BOX,
        parse_mode="html",
    )
